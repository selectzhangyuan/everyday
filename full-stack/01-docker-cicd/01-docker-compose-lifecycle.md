# Stage 1：Docker Compose 生命周期与 `gpu1` 目录/权限机制

> **本单元唯一目标**：彻底讲透 **“为什么平时用 `docker compose down` + `up -d`，而不用 `docker restart`”**，读懂一份真实的 GPU/Python `docker-compose.yml`，并避开 `yzy-dev` 与容器 `root` 之间的文件权限坑。

---

## 1. 核心原理：为什么不用 `docker restart`？

很多新人以为 `docker restart` = “重新按最新配置启动”。**错！**

Docker 容器的生命周期里有一个极其关键的边界——**创建态（Create） vs 运行态（Start）**：

```mermaid
flowchart LR
    YAML["docker-compose.yml + .env + 最新镜像"] -->|"docker compose up -d<br/>读取并固化"| Spec["Container Config<br/>环境变量/端口/挂载/网络/镜像层 ID"]
    Spec -->|"Start"| Run["Running 进程"]
    Run -->|"docker restart<br/>只杀进程再原地拉起"| Run
    Run -.->|"docker compose down<br/>彻底销毁容器与网络"| Gone["已清理"]
    Gone -->|"docker compose up -d"| YAML
```

### `docker restart` 永远不会做的 5 件事
1. **不重新读取 `.env` 和 `environment:`**：改了数据库密码、模型路径、`PORT` 或 `DEBUG=false`，`restart` 后容器里还是旧值！
2. **不切换新镜像**：哪怕你刚 `docker pull` 了同名新镜像或重新 `docker build`，旧容器依然绑在**创建时的旧 Image ID（sha256）**上。
3. **不生效 `ports:` / `volumes:` / `networks:` 改动**：新加了日志目录挂载或换了宿主机端口，`restart` 完全无视。
4. **不清理旧容器的临时可写层脏状态**：比如残留的 `.pid` 锁文件、临时缓存、写爆的 `/tmp`。
5. **不清理孤儿容器**：你在 YAML 里删掉或改名了某个服务，旧容器不会自己消失。

### 那什么时候用什么命令？（精准决策）

| 场景 | 推荐命令 | 为什么 |
| :--- | :--- | :--- |
| 常规重新部署 / 改了 `.env` / 改了 YAML | `docker compose down && docker compose up -d` | 最干净，确保所有容器与网络按当前声明重建 |
| YAML 里删了/改名了服务 | `docker compose down --remove-orphans && docker compose up -d` | 顺手清除残留旧容器，防止端口被旧容器占着 |
| **只想重建 `api`，不想动旁边的 Neo4j / Redis / Postgres** | `docker compose up -d --no-deps --force-recreate api` | 避免数据库跟着反复断连重启，线上/联调最安全 |
| 只想验证新拉了镜像后直接更新 | `docker compose pull && docker compose up -d` | Compose 会对比镜像摘要，只重建变了的服务 |
| 没改任何配置，单纯 Python 进程卡死想急救一下 | `docker compose restart api` | 仅此一种情况适合用 `restart` |

> [!WARNING]
> 再提醒一次：**日常永远不要加 `-v`**（即不要随便跑 `docker compose down -v`）。`-v` 会销毁 YAML 里声明的所有命名卷（named volumes），可能导致数据库数据清零。

---

## 2. 逐行解剖一份真实的 `gpu1` Python/KG `docker-compose.yml`

假设目录是 `/data/apps/dev/medical-kg_dev/`：

```yaml
services:
  kg-api:
    # 方式 A（环境镜像 + 代码挂载）：指向公司预先打好的 CUDA + Python 环境镜像
    image: registry.internal/ai/python311-cuda12:v1.2
    container_name: medical-kg-api-dev
    working_dir: /app

    # 覆盖默认启动命令（注意：监听 0.0.0.0，绝不能是 127.0.0.1！）
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1

    # 环境变量优先级：shell环境 > environment > env_file > .env(仅用于YAML插值替换)
    env_file:
      - .env
    environment:
      - PYTHONUNBUFFERED=1        # 关键！让 Python 日志实时输出到 docker logs
      - TZ=Asia/Shanghai

    # 端口映射：左边宿主机端口(可通过 .env 配置)，右边容器内监听端口
    ports:
      - "${API_PORT:-18000}:8000"

    # 挂载三类目录：代码、日志、只读大模型权重
    volumes:
      - ./:/app                   # 宿主机代码实时映射进容器（改代码即生效）
      - ./logs:/app/logs          # 持久化文件日志到宿主机，down 重建不丢
      - /data/models:/models:ro   # :ro 只读！保护共享大模型权重不被容器误删

    # 健康检查：让 Compose 和 CI 知道“服务真正能回请求了”，而不只是进程没挂
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
      interval: 15s
      timeout: 5s
      retries: 3
      start_period: 30s           # KG/模型加载慢，前 30 秒失败不算挂

    # 依赖等待：等依赖服务 healthy（不只是 started）后再启动自己
    depends_on:
      neo4j:
        condition: service_healthy

    # GPU 透传（需要宿主机已装 NVIDIA Container Toolkit）
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              device_ids: ["0"]   # 绑定 0 号卡，避免占满同事的卡
              capabilities: [gpu]

    # 异常自动拉起，但手动 down 后不会诈尸
    restart: unless-stopped

    # 日志轮转：防止 json-file 把 gpu1 根目录撑爆！
    logging:
      driver: json-file
      options:
        max-size: "50m"
        max-file: "3"

  neo4j:
    image: neo4j:5-community
    volumes:
      - neo4j_data:/data          # 命名卷：down 安全，down -v 会删！
    healthcheck:
      test: ["CMD-SHELL", "wget -qO- http://127.0.0.1:7474 || exit 1"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  neo4j_data:
```

### 两个最容易混的 `.env` 概念
- **YAML 变量插值**：Compose 自动读取同目录 `.env` 文件，用来替换 YAML 里的 `${API_PORT}`；**它不会自动把 `.env` 里所有变量注入容器！**
- **注入容器环境变量**：必须显式写 `env_file: [.env]` 或在 `environment:` 里逐条映射。

---

## 3. `yzy-dev@gpu1` 目录与 UID/GID 权限陷阱

在共享开发机 `gpu1` 上，你可能遇到过：**容器跑起来后，`./logs/` 或 `__pycache__` 里新生成的文件归 `root` 所有，`yzy-dev` 用户改不动也删不掉！**

**原因**：容器内默认以 `root`（UID `0`）运行。宿主机和容器共享同一套 Linux 内核，文件权限只认数字 UID/GID——容器里的 UID 0 写到 bind mount 目录里的文件，宿主机看来就是 `root:root`。

**查法与解法**：
```bash
# 1. 查你在宿主机上的数字 UID 和 GID（比如 uid=1001, gid=1001）
id

# 2. 查挂载目录里是谁生成的文件
ls -la /data/apps/dev/medical-kg_dev/logs/

# 3. 两种根治方法：
# 方法 A：在 compose 服务里指定 user: "${UID:-1001}:${GID:-1001}"
#   （注意：部分镜像需要向 /root/.cache 写缓存，切用户前需把 HOME 或缓存目录指到可写路径）
# 方法 B：如果已被 root 锁住且无 sudo，可借容器临时改回属主（慎用，仅针对自己项目目录）：
#   docker run --rm -v $(pwd)/logs:/target alpine chown -R $(id -u):$(id -g) /target
```

---

## 4. 无时间限制 · 原子学习块（建议 2 块）

### 原子块 1.1（45 min）：亲手验证 `restart` vs `down && up -d`
- **0–10 min**：读完本页第 1 节流程图和对比表，合上文档用自己的话说出 3 件 `docker restart` 不做的事。
- **10–35 min**：打开本地沙箱 [`labs/lab1-restart-vs-down/README.md`](labs/lab1-restart-vs-down/README.md)，完整跑完实验：
  1. 启动后访问 `http://localhost:18081` 记下当前 `APP_VERSION` 和 `MESSAGE`。
  2. 修改 `.env` 改成 `v2`，先执行 `docker restart`，再刷新页面验证**没变**。
  3. 执行 `docker compose down && docker compose up -d`，再刷新页面验证**已变**。
- **35–45 min**：在 `logs/` 写下本次结论，并给 `gpu1` 记一个只读观察任务：下次登录看看公司项目的 `docker-compose.yml` 里有没有用 `env_file` 和 `logging`。

### 原子块 1.2（45 min）：拆解公司/参考 `docker-compose.yml`
- **0–10 min**：精读本页第 2 节和第 3 节（重点记 `depends_on: service_healthy`、`:ro` 只读挂载、`UID/GID`）。
- **10–35 min**：在 `gpu1` 或本地打开一份真实的 `docker-compose.yml`（或把 `lab1` 的 compose 贴给 AI 私教发暗号 **`读YAML`**），逐项对照检查：
  - 有没有写 `PYTHONUNBUFFERED=1`？
  - 有没有写 `logging` 限制 `max-size`？
  - 数据卷是 bind mount 还是 named volume？`down -v` 会不会炸库？
  - 有没有 `healthcheck`？
- **35–45 min**：把明晚第 1 步写到便利贴：`打开 02-python-image-and-deps.md，先看模式 A vs 模式 B 对比表`。

---

## 5. 🟡 保底档（10 分钟极简打卡）

今天累了不想敲命令？只做下面 2 道快问（想好答案再展开看解析）：

1. **Q1**：你在 `gpu1` 改了 `.env` 里的 API Key，顺手执行了 `docker compose restart api`，结果接口还是报旧 Key 无效。为什么？该跑哪条命令且不动数据库？
   <details><summary>点我看答案</summary>因为环境变量只在容器创建时注入，`restart` 只重启进程不重建容器。应该跑：<code>docker compose up -d --no-deps --force-recreate api</code>。</details>
2. **Q2**：同事跟你说“把环境清干净重起”，随手给了句 `docker compose down -v && docker compose up -d`。执行前你必须检查什么？
   <details><summary>点我看答案</summary>检查 YAML 顶层和各服务 <code>volumes:</code> 里有没有存放数据库/业务数据的 <b>named volume（命名卷）</b>。有就绝对不能加 <code>-v</code>，否则数据直接清空！</details>

---

## 6. 本阶段过关标准

- [ ] 能脱口说出 `docker restart` 与 `docker compose down && up -d` 的 3 个核心区别
- [ ] 在 `lab1` 亲眼验证过一次 `.env` 修改后 `restart` 失效、`down && up -d` 生效
- [ ] 牢记 `down -v` 的数据丢失红线，并知道如何只重建单个服务（`--no-deps --force-recreate`）
- [ ] 能看懂 `docker-compose.yml` 里的 `volumes`（含 `:ro`）、`env_file`、`healthcheck`、`logging`、`deploy.gpu`
