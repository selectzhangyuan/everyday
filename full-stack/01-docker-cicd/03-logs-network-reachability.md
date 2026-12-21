# Stage 3：服务可达性、日志与网络排障手册（On-Call 级）

> **本单元唯一目标**：以后不管是 `gpu1` 上服务起不来、接口连不上、返回 `502`/`Connection reset`、还是 `docker logs` 一片空白，你都能按 **「5 跳排查法」** 在 3 分钟内精准定位故障在哪一跳，告别瞎猜和盲目重启。

---

## 1. 「5 跳服务可达性排查法」全景图

访问一个容器化服务的请求路径，从里到外恰好有 **5 跳**。**永远从第 1 跳按顺序往外查**，上一跳不通，查下一跳全是浪费时间：

```mermaid
flowchart LR
    H1["第 1 跳<br/>容器进程活着吗?<br/>docker compose ps -a<br/>Exit Code"] --> H2["第 2 跳<br/>容器内监听对吗?<br/>0.0.0.0 vs 127.0.0.1<br/>端口对吗?"]
    H2 --> H3["第 3 跳<br/>容器间能互访吗?<br/>服务名 DNS<br/>kg-api:8001"]
    H3 --> H4["第 4 跳<br/>宿主机映射通吗?<br/>ports 映射 / 冲突<br/>curl -v 127.0.0.1"]
    H4 --> H5["第 5 跳<br/>外部/Nginx 通吗?<br/>防火墙 / proxy_pass<br/>超时 / CORS"]
```

---

## 2. 逐跳排查命令与高频死穴

### 第 1 跳：容器进程状态与退出码（Exit Code 字典）
```bash
docker compose ps -a
docker inspect <container_name> --format='Status={{.State.Status}} ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}} Error={{.State.Error}}'
```

| 退出码 | 真实含义 | 典型原因 |
| :---: | :--- | :--- |
| **`0`** | 正常退出 | 命令执行完了（比如误把前台服务加了 `&` 后台化，主进程 PID 1 退出容器就退） |
| **`1`** | 应用层报错退出 | Python 启动抛异常：`ImportError`、缺环境变量、配置文件路径错 |
| **`126`** | 有文件但没执行权限 | 挂载的 `entrypoint.sh` 忘了 `chmod +x` |
| **`127`** | 找不到命令 | `command:` 写错了可执行文件名，或路径不在 `PATH` |
| **`137`** | **被 `SIGKILL` 强杀** | **头号常见原因：`OOMKilled=true`（内存爆了，尤其加载大模型/图谱数据）**，或 `docker kill` |
| **`139`** | 段错误 `SIGSEGV` | C/C++/CUDA 扩展或 PyTorch 与驱动版本不兼容 |
| **`143`** | 正常收到 `SIGTERM` | `docker compose down` / `docker stop` 触发 |

### 第 2 跳：容器内监听地址陷阱（`0.0.0.0` vs `127.0.0.1`）
这是新手排障耗时最久的一号深坑！
- 容器有自己独立的网络命名空间。如果 uvicorn/Flask 在容器里绑定了 **`127.0.0.1:8000`**，意味着它**只接容器内部自己发给自己的请求**；宿主机转发过来的流量会被直接拒绝，表现通常是：`curl: (56) Recv failure: Connection reset by peer` 或 `Empty reply from server`！
- **解法**：容器内所有对外服务必须绑定 **`0.0.0.0`**（如 `uvicorn app:app --host 0.0.0.0 --port 8000`）。

```bash
# 查看容器里到底监听在哪个地址和端口
docker compose exec <svc> ss -tulpn
# 若容器内是 slim 镜像没装 ss，用 Python 测本机回环 + 看 /proc/net/tcp
docker compose exec <svc> python -c "import socket; s=socket.socket(); print('OK' if s.connect_ex(('127.0.0.1', 8000))==0 else 'CLOSED')"
```

### 第 3 跳：容器间互访与内置 DNS（`localhost` 陷阱）
- 同一个 `docker-compose.yml` 里的服务默认加入同一个自定义 bridge 网络，Docker 内置 DNS（`127.0.0.11`）会把**服务名**解析成对方容器的 IP。
- **常见错误**：在 `web` 容器里配置 `KG_API_URL=http://localhost:8001`——这会去找 `web` 容器自己，根本不是 `kg-api`！
- **正确配置**：`KG_API_URL=http://kg-api:8001`（用**服务名** + **对方容器内端口**，而不是宿主机映射端口！）。

```bash
# 从 web 容器直接探测 kg-api（无 curl 时用 Python 标准库最稳）
docker compose exec web python -c "import urllib.request; print(urllib.request.urlopen('http://kg-api:8001/health', timeout=3).read().decode())"

# 查看容器都在哪个网络里、各自 IP 是多少
docker network ls
docker network inspect <project>_default
```

> **如果容器需要访问宿主机上直接跑的服务（没装在 Docker 里）？**  
> 在 compose 里给该服务加上：
> ```yaml
> extra_hosts:
>   - "host.docker.internal:host-gateway"
> ```
> 然后容器里就可以用 `http://host.docker.internal:<宿主机端口>` 访问宿主机服务了（Linux Docker 必备，macOS/Windows 默认自带）。

### 第 4 跳：宿主机端口映射（`ports` vs `expose`）
- `expose: ["8000"]` **只在容器内部网络可见，宿主机根本访问不到**！
- `ports: ["127.0.0.1:18080:8000"]` **只允许 `gpu1` 本机访问，外部同事的电脑访问不到**。
- `ports: ["18080:8000"]`（等同 `0.0.0.0:18080:8000`）允许外部通过 `http://<gpu1-ip>:18080` 访问。
- 记住口诀：**`左边宿主机:右边容器内`**。如果右边写错成容器没监听的端口，照样 `Connection reset`！

```bash
# 查宿主机端口是不是已经被别人占用了（address already in use）
ss -tulpn | grep 18080

# 本机带 -v (verbose) 完整查看 DNS/握手/请求头/状态码/响应体
curl -v http://127.0.0.1:18080/health
```

### 第 5 跳：外部访问、防火墙与 Nginx 反向代理
- 若 `gpu1` 本机 `curl http://127.0.0.1:18080/health` 通了，但同事电脑 `curl http://<gpu1-ip>:18080/health` 超时：
  - 查防火墙：`sudo ufw status` 或 `sudo firewall-cmd --list-ports`（或公司内网安全组）。
  - 查 Nginx 代理：重点看 `proxy_pass` 结尾斜杠规则、以及 AI/知识图谱慢接口必备的 `proxy_read_timeout 300s;`（默认 60s 极易报 **`504 Gateway Time-out`**）。
- 查 HTTP 响应头里的 CORS、HTTPS 跳转、WebSocket Upgrade 头（`Connection: upgrade`）。

---

## 3. 日志排障全攻略（`logs` / 挂载日志 / `-v` / 无输出）

你的笔记里写了 `查看日志:v`——在实战里这通常对应 **3 个容易混淆的地方**：
1. **`docker compose logs`**：查看容器 `stdout` / `stderr` 标准输出（最常用）。
2. **`volumes`（`-v`）挂载的宿主机日志文件**：很多 Python 服务用 `logging.FileHandler` 把日志写到了 `/app/logs/app.log`，并不打到 `stdout`，这时候看 `docker logs` 是空的，必须去宿主机 `./logs/` 目录 `tail -f`！
3. **`curl -v` / 命令 `-v`（verbose）**：排查 HTTP 可达性时加 `-v` 看完整连接过程、TLS 握手和报错细节。

### 实用日志命令集合
```bash
# 持续跟踪最近 100 行，并带精确时间戳
docker compose logs -f --tail=100 -t api

# 查某个时间窗（例如发版后 15 分钟）
docker compose logs --since 15m api

# 高亮/筛查异常堆栈（保留报错前后 5 行上下文）
docker compose logs --tail=500 api | grep -iE -C 5 "error|exception|traceback|oom"

# 发现 stdout 为空？检查挂载的宿主机日志目录
ls -lh ./logs/ && tail -n 100 -f ./logs/*.log
```

### 为什么 Python 容器日志“迟迟不显示”？
Python 在输出对象不是交互终端（TTY）时，默认开启**全缓冲（block buffering）**——攒够几 KB 才吐出一次！
- **解法**：在 `docker-compose.yml` 的 `environment:` 或 `Dockerfile` 里加上：
  ```yaml
  environment:
    - PYTHONUNBUFFERED=1
  ```
  或者启动命令加 `-u`：`python -u app.py`。

### 别让日志撑爆 `gpu1` 硬盘
Docker 默认 `json-file` 驱动**不限制单个日志文件大小**！高频接口跑几个月就能把 `/var/lib/docker` 塞满导致整个服务器宕机。每个服务都应该加：
```yaml
logging:
  driver: json-file
  options:
    max-size: "50m"
    max-file: "3"
```

---

## 4. 容器里没有 `curl` / `ping` 怎么查网络？

现代精简镜像（`python:3.11-slim`）为了瘦身不装 `curl`、`wget`、`ping`、`netstat`、`ss`。别慌，有 2 招：

```bash
# 招式 1：直接用容器自带的 Python 测 HTTP 和 TCP 连通性（零安装！）
docker compose exec web python -c "import urllib.request; print(urllib.request.urlopen('http://kg-api:8001/health', timeout=3).status)"
docker compose exec web python -c "import socket; print(socket.getaddrinfo('kg-api', 8001))"

# 招式 2：把专业网络瑞士军刀 netshoot 挂到目标容器的“同一网络空间”里抓包/诊断
docker run --rm -it --network container:<目标容器名或ID> nicolaka/netshoot sh
# 进去后 curl / dig / ss / tcpdump 全都有，退出自动销毁容器，零污染！
```

### `bridge` vs `host` 网络简述
- **`bridge`（默认推荐）**：端口隔离清楚，通过服务名互访，需要显式写 `ports:`。
- **`network_mode: host`**：容器直接共享宿主机网络，没有 NAT 开销，也不用写 `ports:`；但容易**抢占宿主机端口**，在多服务共用一台 `gpu1` 时尽量慎用。

---

## 5. 症状 → 根因 → 修复速查决策表（建议收藏）

| 报错症状 | 最可能卡在第几跳 | 根因 | 快速修复 |
| :--- | :---: | :--- | :--- |
| `Restarting (1)` 无限重启 | 第 1 跳 | Python 启动报错/缺环境变量 | `docker compose logs --tail=50 <svc>` 看 traceback |
| `Exited (137)` | 第 1 跳 | **OOM 内存爆了** | `docker inspect` 确认 `OOMKilled=true`；加显存/内存限制或查泄漏 |
| `curl: Connection reset by peer` | 第 2 / 4 跳 | 容器内绑了 `127.0.0.1` 或右边端口映射错 | 改为 `--host 0.0.0.0` 并核对 `宿主机端口:容器监听端口` |
| `Connection refused`（容器调容器） | 第 3 跳 | 用了 `localhost` 或用了宿主机映射端口 | 改用 `http://<服务名>:<容器内端口>` |
| `Temporary failure in name resolution` | 第 3 跳 | 两容器不在同一 Docker 网络，或服务名拼错 | 检查 `docker network inspect` 与 YAML 服务名 |
| `Bind for 0.0.0.0:8080 failed: port is already allocated` | 第 4 跳 | 宿主机端口被其他进程或旧容器占用 | `ss -tulpn \| grep 8080` 查占用者，换端口或停旧服务 |
| 本机 `curl` 通，同事电脑访问超时 | 第 4 / 5 跳 | 绑了 `127.0.0.1:8080:8000` 或防火墙拦截 | 改为 `"8080:8000"`，检查 `ufw`/安全组 |
| `502 Bad Gateway`（Nginx） | 第 5 跳 | 上游容器挂了或端口配置与 Nginx 不一致 | 从第 1 跳开始检查上游容器和 `proxy_pass` |
| `504 Gateway Time-out`（Nginx） | 第 5 跳 | KG/LLM 接口推理太慢超过 Nginx 默认 60s | 调大 `proxy_read_timeout 300s;` 或改为异步任务 |
| `docker compose logs` 一片空白 | 日志 | Python `stdout` 缓冲或日志写进了文件 | 加 `PYTHONUNBUFFERED=1`，并排查 `./logs/` 目录 |
| `no space left on device` | 宿主机 | 镜像/构建缓存/日志把盘撑爆 | `df -h` + `docker system df` 定位清理 |
| `pip install` / `git clone` 构建超时 | 下载/网络 | 无代理/未配国内源/DNS 异常 | 配国内镜像源或 `--build-arg HTTP_PROXY=...` |

---

## 6. 无时间限制 · 原子学习块（建议 2–3 块）

### 原子块 3.1（45 min）：打通故障靶场 `lab3`（亲手捉住 4 个真实 Bug！）
- **0–10 min**：读完本页第 1–3 节（重点记 5 跳顺序和 Python 日志缓冲）。
- **10–35 min**：进入 [`labs/lab3-broken-network-logs/`](labs/lab3-broken-network-logs/)，按 **不偷看答案** 的原则启动：
  ```bash
  docker compose -f docker-compose.broken.yml up --build -d
  ```
  用本页的 5 跳排查命令依次找出全部 **4 个 Bug**，最后再对照 [`SOLUTIONS.md`](labs/lab3-broken-network-logs/SOLUTIONS.md) 复盘！
- **35–45 min**：清理靶场 `docker compose -f docker-compose.broken.yml down`，在 `logs/` 记下你卡得最久的那个 Bug 和对应 `#错题标签`。

### 原子块 3.2（45 min）：对 `gpu1` 做一次纯只读“体检演练”
- **0–10 min**：过一遍第 4 节（无 `curl` 用 Python 测网）和第 5 节决策表。
- **10–35 min**：登录 `gpu1` 对一个运行中项目跑完整 5 跳只读巡检（不修改任何东西）：`ps -a` → `logs --since 10m` → 容器内端口检查 → 容器间 Python 探测 → 宿主机 `curl -v` → `df -h` / `docker system df`。
- **35–45 min**：记下你们项目实际的端口映射、日志位置和容器名规则；便利贴写明晚第 1 步：`打开 04-gitlab-cicd-runner.md 看架构图`。

---

## 7. 🟡 保底档（10 分钟极简打卡）

1. **Q1**：你在 `web` 容器里配置了 `API_URL=http://localhost:8001` 去调同 compose 文件里的 `kg-api` 服务（它宿主机映射成了 `18001:8001`），结果报错 `Connection refused`。正确的 URL 是什么？为什么？
   <details><summary>点我看答案</summary>应该是 <code>http://kg-api:8001</code>。同一 compose 网络下用<b>服务名</b>走内置 DNS，端口用对方<b>容器内部监听端口</b>（8001），既不是 <code>localhost</code> 也不是宿主机端口 18001。</details>
2. **Q2**：`docker compose ps -a` 显示某 AI 容器状态为 `Exited (137)`，你下一步最先敲哪条只读命令验证猜想？
   <details><summary>点我看答案</summary><code>docker inspect &lt;容器名&gt; --format='OOMKilled={{.State.OOMKilled}} ExitCode={{.State.ExitCode}}'</code>，优先确认是不是内存/显存超限被系统强杀。</details>

---

## 8. 本阶段过关标准

- [ ] 遇到“访问不了”能本能地从第 1 跳→第 5 跳按顺序排查
- [ ] 独立找出 `lab3` 里的全部 4 个故障 Bug
- [ ] 知道容器没装 `curl` 时怎么用一行 Python 或 `netshoot` 排障
- [ ] 知道日志为空时要查 `PYTHONUNBUFFERED=1` 和宿主机挂载 `./logs/` 目录
