# Stage 0：心智模型与 `gpu1` 速查急救卡

> **本页定位**：1）用一张图把 Docker、Compose、目录挂载、网络、GitLab Runner 彻底摆正位置；2）收藏可直接复制在 `yzy-dev@gpu1:/data/apps/dev/medical-kg_dev/` 运行的安全命令。

---

## 1. 一张图看懂全链路心智模型

```mermaid
flowchart TB
    Dev["开发者电脑 (git push)"] --> GL["GitLab Server<br/>代码仓库 / .gitlab-ci.yml / 变量 / Registry"]
    GL -->|"拉取 Job (匹配 tags)"| Runner["GitLab Runner<br/>Shell 或 Docker Executor"]
    Runner -->|"更新代码 / 拉取镜像 / 触发编排"| Host

    subgraph Host["宿主机 gpu1 (/data/apps/dev/medical-kg_dev/)"]
        Daemon["Docker Daemon (dockerd)"]
        Img["Image 镜像 (只读层)<br/>OS + Python/CUDA + 依赖 (±代码)"]
        Vol["Volumes 挂载目录/命名卷 (持久化)<br/>代码 / logs / 大模型 / 数据库数据"]
        Net["Docker Network (bridge)<br/>内置 DNS: 127.0.0.11"]
        GPU["宿主机 GPU (nvidia-smi)"]

        subgraph C["Container 容器 (可销毁临时层)"]
            Proc["业务进程 (uvicorn/python)<br/>监听 0.0.0.0:8000"]
        end

        Daemon --> Img
        Img -->|"实例化"| C
        Vol <-->|"-v bind / named"| C
        Net <-->|"按服务名互访"| C
        GPU -.->|"CUDA 透传"| C
    end

    Client["浏览器 / 调用方 / Nginx"] -->|"宿主机端口 :18000 -> 容器 :8000"| C
```

**牢记 3 句人话**：
1. **镜像（Image）是“系统安装盘”**，只读不动；**容器（Container）是“开机跑起来的虚拟机实例”**，随时可删重建。
2. **数据与日志绝不放在容器临时层里**，必须通过 **Volume 挂载**放到宿主机或命名卷里，这样 `docker compose down` 重建才不丢东西。
3. **环境变量（`.env` / `environment`）在容器“创建那一刻”注入**——这就是为什么改了配置只做 `docker restart` 根本不生效！

---

## 2. `docker compose` 生命周期命令矩阵（安全必看）

> 下面所有命令默认先进入项目目录：`cd /data/apps/dev/medical-kg_dev/`（确保当前目录有 `docker-compose.yml` 或 `compose.yaml`）。

| 命令 | 停容器？ | 删容器？ | 重读 `.env` & YAML？ | 切新镜像？ | 删挂载数据卷？ | 适用场景 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `docker restart <c>` | 是 | 否 | **否** | **否** | 否 | 仅代码未变、配置未变，进程卡死想重启一下 |
| `docker compose restart <svc>` | 是 | 否 | **否** | **否** | 否 | 同上，按服务名重启 |
| `docker compose stop && start` | 是 | 否 | **否** | **否** | 否 | 临时停机保留现场 |
| `docker compose up -d` | 按需 | 按变更 | **是** | **是** | 否 | 增量更新（只重建有变化的服务，最省时间） |
| `docker compose up -d --no-deps --force-recreate <svc>` | 仅目标 | 仅目标 | **是** | **是** | 否 | **只重建单个服务**，不动旁边的 DB/Neo4j/Redis |
| `docker compose down && docker compose up -d` | 是 | 是 | **是** | **是** | 否 | **团队常规标准**：彻底清干净容器和旧网络后重建 |
| `docker compose down --remove-orphans` | 是 | 是 | — | — | 否 | 顺手清掉 YAML 里已经删掉的“孤儿旧容器” |
| `docker compose down -v` | 是 | 是 | — | — | **会删命名卷！** | **高危！慎用！** |

> [!CAUTION]
> **红线警告：`docker compose down -v` 会永久删除所有 named volumes（命名数据卷）！**
> 如果你的 `docker-compose.yml` 里给 PostgreSQL / MySQL / Neo4j / Redis 配了命名卷，加 `-v` 会直接清空数据库！平时**只用 `docker compose down`**，绝对不要顺手带 `-v`，除非你 100% 确认是在自己本地销毁测试数据。

---

## 3. 查看日志速查（`logs` / 挂载卷 / `-v`）

```bash
# 1. 看最近 100 行并持续滚动（带时间戳）
docker compose logs -f --tail=100 -t <service_name>

# 2. 只看最近 10 分钟，避免历史日志刷屏
docker compose logs --since 10m <service_name>

# 3. 同时盯多个服务并过滤报错
docker compose logs -f --tail=50 api worker | grep -iE "error|exception|traceback|killed"

# 4. 看容器退出码 & 是否被 OOM 杀掉（Exit 137）
docker compose ps -a
docker inspect <container_name> --format='Status={{.State.Status}} ExitCode={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}} StartedAt={{.State.StartedAt}}'

# 5. 如果日志写进了宿主机挂载目录（volumes 里的 ./logs:/app/logs）
ls -lh ./logs/
tail -n 100 -f ./logs/app.log
```

> **为什么日志有时候是空的？**
> - Python 默认缓冲 `stdout`，未设 `PYTHONUNBUFFERED=1` 时可能几分钟才吐出一行。
> - 也可能应用把日志写进了文件（如 `/app/logs/app.log`）而不是标准输出。

---

## 4. 5 跳服务可达性速查（从里到外逐跳排查）

```bash
# 第 1 跳：容器活着吗？有没有反复 Restarting？
docker compose ps -a

# 第 2 跳：容器里进程在监听 0.0.0.0 还是 127.0.0.1？
docker compose exec <service_name> ss -tulpn
# 如果容器里没装 ss/netstat，用 Python 一行探测本机端口：
docker compose exec <service_name> python -c "import socket; s=socket.socket(); print('OK' if s.connect_ex(('127.0.0.1', 8000))==0 else 'FAIL')"

# 第 3 跳：从 A 容器能不能连到 B 服务名？（验证 Docker 内置 DNS）
docker compose exec web python -c "import urllib.request; print(urllib.request.urlopen('http://kg-api:8001/health', timeout=3).read())"

# 第 4 跳：宿主机端口有没有映射出来？本机 curl -v（verbose 看完整握手与响应头）
ss -tulpn | grep 8080
curl -v http://127.0.0.1:8080/health

# 第 5 跳：从外部/Nginx 测试（注意防火墙与 proxy_read_timeout）
curl -v http://<gpu1-ip>:8080/health
curl -i https://你的域名/api/health
```

---

## 5. `gpu1` 目录、磁盘与 GPU 卫生检查（全只读安全命令）

```bash
# 确认当前用户、目录与文件权限（防止 root 污染目录）
whoami && id
pwd && ls -la /data/apps/dev/medical-kg_dev/

# 看宿主机磁盘剩多少 & Docker 占了多少（GPU 服务器爆盘头号元凶）
df -h / /data /var/lib/docker
docker system df

# 看 GPU 显存与驱动（宿主机 vs 容器内各跑一次确认透传正常）
nvidia-smi
docker compose exec <gpu_service> nvidia-smi

# 安全清理无用虚悬镜像（<none>），不删运行中容器和数据卷
docker image prune -f
```
