# 容器化部署、可观测性与线上故障排查调优

本模块聚焦 Python 后端从代码交付到生产高可用运维的全生命周期能力，涵盖 Docker 多阶段构建与 Uvicorn/Gunicorn 进程调优、优雅停机与零停机发布、日志/指标/链路追踪可观测性三大支柱，以及 6 大真实线上故障应急排障剧本，帮助中高级后端与全栈工程师从容应对生产级稳定性挑战。

## 目录

- **一、Docker 容器化与生产部署**
  - ★ 1. Python 生产级多阶段构建 Dockerfile 怎么写？如何用 `python:3.12-slim` + `uv` 优化缓存层并以非 root 用户运行？
  - 2. 镜像仅含环境（挂载代码）vs 不可变完整镜像（含代码与依赖）：生产环境如何选型？
  - 3. Docker Compose 生产关键配置：`restart` 策略、`healthcheck`、网络隔离以及 `docker compose restart` 不重载环境变量的陷阱？
  - ★ 4. Uvicorn + Gunicorn 进程数与并发数如何科学配置？纯异步 IO 与混杂 CPU/同步代码场景有何差异？
  - ★ 5. 优雅停机（Graceful Shutdown）：容器收到 `SIGTERM` 后如何完成在途请求并安全关闭数据库/Redis 连接池？
  - ★ 6. 蓝绿发布、金丝雀（灰度）发布与滚动发布有何区别？FastAPI + 数据库变更如何实现零停机部署？
  - 7. GitLab CI/CD 自动化流水线如何设计？构建、测试、镜像推送、部署与秒级回滚机制怎么做？
  - 8. Kubernetes 核心概念实战入门：Pod、Deployment、Service、HPA 各自负责什么？
  - 9. Kubernetes 探针深度解析：Liveness、Readiness 与 Startup Probe 在 FastAPI 中该如何正确配置？
- **二、可观测性三大支柱：日志、指标与链路追踪**
  - ★ 10. 结构化 JSON 日志选型（`structlog` / `loguru` / `logging`）与高并发下异步写日志不阻塞事件循环如何配置？
  - ★ 11. 全链路 `TraceId` 透传如何实现：从前端请求头 → Nginx → FastAPI `ContextVar` → SQL/Redis/下游 HTTP/Celery？
  - ★ 12. 可观测性核心指标：四黄金信号、RED 与 USE 方法论是什么？如何在 FastAPI 中接入 Prometheus 暴露指标？
  - 13. OpenTelemetry 分布式链路追踪原理是什么？如何自动插桩 FastAPI + SQLAlchemy + httpx + Redis？
  - 14. Sentry 异常聚合与告警治理：如何做 PII 脱敏、Release 版本关联与避免线上告警风暴？
- **三、Python 性能剖析与线上故障 6 大排障剧本**
  - ★ 15. Python 线上性能分析工具链：`py-spy`、`cProfile`、`tracemalloc`、`objgraph`、`memray` 分别适用什么场景？
  - 16. Linux 线上排障必备命令组合：`top`/`htop`/`ps`/`ss`/`lsof`/`vmstat`/`iostat`/`curl -v` 如何高效联动？
  - ★ 17. 剧本 1：线上 Python 服务 CPU 飙升 100% 排查全流程怎么做？
  - ★ 18. 剧本 2：容器内存持续上涨与 OOM Killed（Exit Code 137）排查全流程怎么做？
  - ★ 19. 剧本 3：接口响应时间 RT 突然毛刺或超时（慢 SQL / 锁等待 / 事件循环同步阻塞 / 下游超时）如何排查？
  - ★ 20. 剧本 4：数据库连接池打满报错 `QueuePool limit reached` 如何快速止血与根治？
  - ★ 21. 剧本 5：容器网络不通与端口绑定 `127.0.0.1` vs `0.0.0.0` 五跳排查法怎么走？
  - 22. 剧本 6：全链路压测实战与瓶颈定位：如何用 Locust / k6 设计真实压测模型并找准系统拐点？
  - 23. Python 事件循环阻塞检测与治理：如何在线上自动捕获耗时超过 100ms 的同步阻塞调用？
  - 24. 线上故障复盘（Postmortem）与 SLO/错误预算治理：如何避免同类故障二次发生？
- **本模块速记清单**

---

## 一、Docker 容器化与生产部署

### ★ 1. Python 生产级多阶段构建 Dockerfile 怎么写？如何用 `python:3.12-slim` + `uv` 优化缓存层并以非 root 用户运行？

**答案要点：**

核心结论：生产级 Python Dockerfile 追求 **四重目标：镜像小（150MB 级）、构建快（依赖层 99% 命中缓存）、安全强（非 root + 无编译工具链）、信号通（`exec` 形式直达 PID 1）**。2026 标准范式是 **`python:3.12-slim` 多阶段构建 + `uv` 冻结安装 + BuildKit 缓存挂载 + 非 root 用户运行**。

1. **为什么选 `python:3.12-slim` 而不是 `alpine` 或完整版？**
   - `python:3.12` 完整版接近 1GB，包含大量无用开发包与 CVE 漏洞面。
   - `python:3.12-alpine` 使用 `musl libc` 而非主流 `glibc`，安装 `numpy`、`cryptography`、`psycopg`、`pydantic-core` 等 C/Rust 扩展时经常无法命中 `manylinux` 预编译 wheel，导致镜像内现场编译耗时 10 分钟且运行时可能遇到内存分配器性能退化或 DNS 解析怪病。
   - **`slim`（Debian Bookworm）** 兼顾体积小（~130MB）、`glibc` 完美命中预编译 wheel、排障工具兼容好。
2. **多阶段构建 + 层缓存极致优化技巧**
   - **先拷锁文件装依赖，再拷业务代码**：`COPY pyproject.toml uv.lock ./` → `uv sync --frozen --no-install-project --no-dev` → 再 `COPY src ./src`；只要依赖没变，改业务代码重构建仅需 2 秒。
   - **BuildKit 缓存挂载**：`--mount=type=cache,target=/root/.cache/uv` 持久化 wheel 下载缓存。
   - **剥离构建工具**：Builder 阶段可以装 `gcc`、`build-essential` 与 `uv` 构建 `.venv`；Runtime 阶段只拷贝纯净的 `.venv` 和 `src`，不带编译器也不带 `uv`、`pip`，大幅减小攻击面。
   - **开启 `UV_COMPILE_BYTECODE=1`**：构建期预编译 `.pyc` 字节码，缩短容器冷启动时间。
3. **安全与运行细节红线**
   - 必须使用 `USER appuser`（非 root，UID ≥ 1000）运行进程，防止容器逃逸后拥有宿主机 root 权限。
   - 必须设置 `PYTHONUNBUFFERED=1`（stdout 日志实时刷出不缓存）和 `PYTHONDONTWRITEBYTECODE=1`（运行期不写无用 `.pyc`）。
   - `CMD` 必须用 **JSON 数组 exec 形式** `["uvicorn", ...]`，绝不用 shell 形式 `CMD uvicorn ...`，否则 `sh -c` 占据 PID 1 吞掉 `SIGTERM` 导致无法优雅停机。

**代码：**

```dockerfile
# syntax=docker/dockerfile:1.7
# ==================== Stage 1: Builder ====================
FROM python:3.12.8-slim AS builder

# 直接从官方极简镜像复制 uv 单二进制
COPY --from=ghcr.io/astral-sh/uv:0.5.14 /uv /uvx /bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# 1. 仅复制依赖清单，最大化命中 Docker 层缓存
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# 2. 复制业务源码并安装当前项目本体
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# ==================== Stage 2: Runtime ====================
FROM python:3.12.8-slim AS runtime

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 创建无登录 Shell 的非 root 运行用户
RUN groupadd --gid 10001 appgroup \
    && useradd --uid 10001 --gid appgroup --shell /usr/sbin/nologin --create-home appuser

WORKDIR /app

# 仅拷贝编译好的虚拟环境与源码，剥离构建期工具链
COPY --from=builder --chown=appuser:appgroup /app/.venv /app/.venv
COPY --from=builder --chown=appuser:appgroup /app/src /app/src

USER appuser
EXPOSE 8000

# exec 形式确保 gunicorn/uvicorn 直接作为 PID 1 接收 SIGTERM
CMD ["gunicorn", "app.main:app", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000", "--workers", "4"]
```

**追问点：**
- 为什么要配套写 `.dockerignore`？漏写会造成什么后果？ → 漏写 `.dockerignore` 会把本地 `.venv/`、`.git/`、`__pycache__/`、`.env`、测试数据全部打包进 Build Context 发送给 Docker Daemon，不仅构建巨慢，更严重的是可能把本地密钥 `.env` 打进镜像造成高危泄露！
- 运行期如果确实需要用 `curl` 做 `HEALTHCHECK` 但 `slim` 镜像里没有 `curl` 怎么办？ → 无需为了健康检查额外 `apt-get install curl` 增加体积和漏洞，直接用镜像自带的 Python 一行脚本即可：`HEALTHCHECK CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]`。

---

### 2. 镜像仅含环境（挂载代码）vs 不可变完整镜像（含代码与依赖）：生产环境如何选型？

**答案要点：**

核心结论：**开发环境用“基础镜像 + 挂载本地代码目录（Bind Mount + `--reload`）”追求秒级热重载；测试/预发/生产环境必须铁律使用“不可变完整镜像（Immutable Image，代码与依赖打包进镜像，按 Git Commit SHA 打唯一 Tag）”**，严禁在生产服务器挂载宿主机代码目录或直接 `git pull` 热改代码。

1. **两种模式全方位对比**

| 对比维度 | 仅含环境 + 挂载代码（Mutable） | 不可变完整镜像（Immutable，生产唯一标准） |
| :--- | :--- | :--- |
| **适用阶段** | 仅限本地开发（Docker Compose Dev） | Staging / Production / K8s / 多机集群 |
| **部署一致性** | 极差：多台宿主机可能出现代码版本漂移、残留旧 `.pyc` 文件 | 100% 确定性：测试环境验过的镜像 SHA256 与生产字节级一致 |
| **弹性扩容 (HPA)** | 几乎不可用：新扩容机器没有宿主机代码目录 | 秒级扩容：K8s 任意节点拉取镜像即刻启动 |
| **故障回滚速度** | 慢且易错：需 `git checkout` + 祈祷依赖版本没冲突 | 秒级原子回滚：镜像 Tag 切回上一版本（如 `v1.2.3`）即可 |
| **安全审计** | 宿主机文件可能被意外篡改，无法开启只读根文件系统 | 可配合 `read_only: true` 只读容器 + SBOM 漏洞扫描 + 镜像签名 |

2. **为什么很多小团队早期爱用“挂载代码”，后来都踩大坑？**
   - 典型惨案：某次发布既改了代码又升级了 `pydantic` 依赖，回滚代码时忘了回滚基础镜像里的包版本导致崩溃；或者 3 台机器有一台 `rsync` 失败没更新，线上出现“三分之一概率随机报错”的灵异事件。
   - **唯一允许生产挂载的内容**：无状态业务代码严禁挂载，只允许挂载**外部只读配置/密钥（ConfigMap/Secret）**或**持久化存储卷（如数据库 data、临时大文件目录 `/tmp`）**。
   - 前端类比：不可变镜像等价于前端每次 CI 构建产出带 Hash 的静态产物包（`dist/`）整体上传 OSS/CDN 原子切流，而不是 SSH 到服务器上直接 `vim index.js`。

**代码：**

```yaml
# docker-compose.dev.yml（仅用于本地开发：挂载源码 + 热重载）
services:
  api:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    volumes:
      - ./src:/app/src:ro  # 本地代码热同步

# docker-compose.prod.yml（生产环境：拉取带精确 Commit SHA 的不可变镜像）
services:
  api:
    image: registry.example.com/backend/order-api:sha-9f8a7c1
    read_only: true
    tmpfs:
      - /tmp:size=128m
```

**追问点：**
- 生产容器配置了 `read_only: true` 只读文件系统后，Python 写临时文件（如导出 CSV、PDF 解析、`multiprocessing` 共享内存）报错怎么办？ → 挂载一个内存临时卷 `tmpfs: /tmp` 或受限的 `emptyDir` 专供临时文件使用，同时日志全部输出到 `stdout/stderr` 由日志采集器（Fluent Bit / Filebeat）收集，应用层彻底不落盘本地日志文件。
- 镜像 Tag 用 `:latest` 在生产环境有什么致命隐患？ → `:latest` 是可变指针，不同节点在不同时间拉取可能拿到不同版本，且 K8s 默认 `imagePullPolicy` 下无法判断是否需要重新拉取，更无法一键回滚；生产必须强制使用 **不可变 Tag（Git Short SHA 或 SemVer）** 甚至 `@sha256:...` Digest。

---

### 3. Docker Compose 生产关键配置：`restart` 策略、`healthcheck`、网络隔离以及 `docker compose restart` 不重载环境变量的陷阱？

**答案要点：**

核心结论：在中小规模单机/双机生产部署中，Docker Compose 非常高效，但必须配齐 **重启策略、真实健康检查、服务启动依赖条件、资源硬限制、内部网络隔离与日志轮转** 六大要素，同时牢记运维高频坑：**修改 `.env` 或 `compose.yml` 后，执行 `docker compose restart` 不会生效！**

1. **六大生产关键配置**
   - **重启策略**：`restart: unless-stopped`（容器崩溃或宿主机重启后自动拉起，但手动 `stop` 不会瞎重启），避免 `always` 导致停机维护时被强行复活。
   - **健康检查 + 依赖就绪**：给 Postgres/Redis/API 配 `healthcheck`，应用服务通过 `depends_on: { db: { condition: service_healthy } }` 等待数据库真正可连，而不是仅等进程刚启动（`service_started` 会导致 API 连库瞬间报错崩溃）。
   - **网络隔离（前后端双网段）**：划分 `public_net`（Nginx + API）和 `internal_net`（`internal: true`，API + Postgres + Redis），数据库和 Redis **绝不配置 `ports:` 暴露到宿主机 `0.0.0.0`**！
   - **资源限制**：通过 `deploy.resources.limits` 限制单个容器 `cpus` 与 `memory`，防止单个内存泄漏容器把整台宿主机 OOM 拖垮（连 SSH 都登不进去）。
   - **日志轮转（极其关键！）**：Docker 默认 `json-file` 日志驱动**不限制文件大小**，跑几个月日志能写满整块磁盘导致全站宕机！必须配置 `max-size: "50m"` 和 `max-file: "5"`。
2. **高频大坑：`docker compose restart` 为什么不生效？**
   - `restart` 仅仅是对**已存在的旧容器**发重启信号（STOP + START），**不会重新读取 `docker-compose.yml` 和 `.env` 中的环境变量、端口映射、卷挂载或新镜像**！
   - **正确操作**：修改 `.env`、YAML 配置或拉取新镜像后，必须执行 **`docker compose up -d --force-recreate`**（或仅针对单个服务 `docker compose up -d --no-deps api`）重建容器才会加载新配置。

**代码：**

```yaml
services:
  api:
    image: registry.example.com/order-api:v1.8.2
    restart: unless-stopped
    env_file: .env.prod
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - public_net
      - internal_net
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]
      interval: 15s
      timeout: 3s
      retries: 3
      start_period: 20s
    deploy:
      resources:
        limits:
          cpus: "2.0"
          memory: 1536M
    logging:
      driver: "json-file"
      options:
        max-size: "50m"
        max-file: "5"

  postgres:
    image: postgres:16-alpine
    restart: unless-stopped
    networks:
      - internal_net  # 仅内部网络可达，严禁暴露 ports 到公网
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $$POSTGRES_USER -d $$POSTGRES_DB"]
      interval: 10s
      timeout: 3s
      retries: 5

networks:
  public_net:
  internal_net:
    internal: true  # 禁止出公网与外部直连
```

**追问点：**
- `docker compose down -v` 在生产环境为什么是“删库跑路级”高危命令？ → `-v`（`--volumes`）会直接删除 Compose 声明的命名数据卷（例如 PostgreSQL 数据目录和 Redis RDB 卷），一旦误敲且没有异地备份，生产数据瞬间灰飞烟灭！生产日常更新只用 `up -d`，严禁随便敲 `down -v`。
- Docker 暴露端口 `ports: ["5432:5432"]` 时，明明宿主机开启了 UFW 防火墙只放行了 80/443，为什么外部还是能连上 5432？ → 因为 Docker 会直接操作宿主机 `iptables` 的 `DOCKER` 链，优先级高于 UFW 的 `INPUT` 链，绕过了常规防火墙规则！如需仅本机调试访问，必须显式绑定回环地址 `ports: ["127.0.0.1:5432:5432"]`。

---

### ★ 4. Uvicorn + Gunicorn 进程数与并发数如何科学配置？纯异步 IO 与混杂 CPU/同步代码场景有何差异？

**答案要点：**

核心结论：Python 受限于 GIL（全局解释器锁），单进程只能吃满 1 核 CPU，因此生产部署必须通过 **多进程（充分利用多核）+ 单进程内 `asyncio` 事件循环（支撑高并发 IO）** 的混合模型。在 **单机/裸容器** 用 `Gunicorn + UvicornWorker`（或 `uvicorn --workers N`）；在 **Kubernetes** 环境中，官方更推荐 **“单容器单进程 `uvicorn` + K8s Deployment 多副本（Replicas）+ HPA”**，让调度、健康检查和内存隔离粒度更清晰。

1. **核心配置公式与场景差异**

| 场景特征 | 推荐 Worker 进程数（按容器分配 CPU 核数 `C`） | 关键配套参数 | 底层原因 |
| :--- | :--- | :--- | :--- |
| **纯异步 IO 密集型**（FastAPI + `asyncpg` + `redis.asyncio` + `httpx`） | **`C` 或 `C + 1`**（如 4 核配 4~5 个 Worker） | 开启 `uvloop` + `httptools`，单进程可扛数千并发连接 | 每个 Worker 内部靠事件循环多路复用，过多进程反而增加内存翻倍与 CPU 上下文切换 |
| **混杂同步阻塞路由（`def`）或轻度 CPU 计算**（Pydantic 大体量校验、JSON 序列化、加密） | **`2 * C`（不超过 `2*C + 1`）**，且受容器内存上限约束 | 监控 AnyIO 默认线程池（每进程默认 40 线程） | 同步路由跑在线程池中会抢占 GIL，多开少量进程提高多核并行度 |
| **重 CPU / AI 推理 / 大文件解析** | **绝不放进 Web Worker！** | 拆到独立 Celery / 专用计算 Worker 池（`prefork`） | 避免单个重计算请求把整个事件循环卡死导致健康检查超时被杀 |

2. **必须关注内存约束与连接池乘法效应（极高频生产坑！）**
   - **内存上限反推 Worker 数**：若单个 FastAPI Worker 稳定占 250MB 内存，容器上限 `1.5GB`，最多只能开 `4` 个 Worker（留 500MB 给突发请求与操作系统页缓存），哪怕给了 8 核 CPU 也不能盲目开 9 个 Worker，否则立刻 OOM Killed！
   - **数据库连接池乘法效应**：总 DB 连接数 = `Pod 副本数 × 每 Pod Worker 数 × (pool_size + max_overflow)`。比如 3 个 Pod × 4 个 Worker × 30 连接 = **360 个连接**，瞬间打爆中小规格 Postgres/MySQL！必须按总预算反算每个 Worker 的 `pool_size`（或前面加 PgBouncer）。
3. **Gunicorn + Uvicorn 关键生产护栏参数**
   - `--max-requests 20000 --max-requests-jitter 2000`：单 Worker 处理满约 2 万请求后平滑自重启（加随机抖动防止所有 Worker 同时重启雪崩），有效兜底第三方 C 扩展引起的慢性内存碎片增长。
   - `--graceful-timeout 30`：给在途请求最多 30 秒完成时间。
   - `--keep-alive 5`：略大于上游 Nginx 的 `keepalive_timeout` 或与之协调，避免 502 Bad Gateway 竞态。
   - `--limit-concurrency`（Uvicorn）：单 Worker 最大在途请求硬上限，超限快速返回 503 自我保护而非堆积雪崩。

**代码：**

```bash
# 方式 A：单机 / Docker Compose 生产启动命令（4 核 2GB 容器示例）
gunicorn app.main:app \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --timeout 60 \
  --graceful-timeout 30 \
  --keep-alive 5 \
  --max-requests 20000 \
  --max-requests-jitter 2000 \
  --access-logfile - \
  --error-logfile -

# 方式 B：Kubernetes 推荐单进程模式（1 Pod = 1 Core = 1 Uvicorn，横向扩 Pod Replicas）
uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --loop uvloop \
  --http httptools \
  --proxy-headers \
  --forwarded-allow-ips="*" \
  --timeout-graceful-shutdown 30
```

**追问点：**
- 为什么 Uvicorn 已经有 `--workers 4` 了，以前大家还强调必须用 Gunicorn 管 UvicornWorker？ → 早期 Uvicorn 自带多进程管理器非常简陋，不支持 `--max-requests` 内存防泄漏轮转、不具备崩溃 Worker 监控拉起和信号平滑重载能力；在非 K8s 单机场景下 Gunicorn（或现代 Rust 实现的 `Granian`）进程管理依然更稳健；但在 K8s 中进程拉起由 kubelet 负责，直接单进程 `uvicorn` 更简单可控。
- 什么是 `uvloop`？它为什么能让 FastAPI 变快？ → `uvloop` 是用 Cython 封装 `libuv`（Node.js 底层同款事件循环引擎）替代 Python 标准库纯 Python 实现的 `asyncio` 事件循环，在网络 IO 密集场景下可提升 20%~40% 吞吐量并降低延迟抖动（Windows 不支持，Linux 容器安装 `uvicorn[standard]` 自动启用）。

---

### ★ 5. 优雅停机（Graceful Shutdown）：容器收到 `SIGTERM` 后如何完成在途请求并安全关闭数据库/Redis 连接池？

**答案要点：**

核心结论：没有优雅停机的发布，每次滚动更新都会瞬间造成大量用户看到 **502 Bad Gateway**、支付回调丢失、SSE 流被腰斩、数据库残留大量死连接。完整的优雅停机需要 **K8s/负载均衡器（摘流） + 容器信号直达（PID 1） + FastAPI/Uvicorn（排空在途请求） + `lifespan`（释放底层资源）** 四环严密配合。

1. **优雅停机标准时序（缺一不可）**
   1. **触发停机**：K8s 发送 `SIGTERM` 给容器 PID 1（同时并发把该 Pod 从 Service Endpoints / Nginx Upstream 中摘除）。
   2. **摘流缓冲（`preStop` Sleep 5~10s）**：**极高频大坑！** K8s 删 Endpoint 与 kube-proxy 刷新 iptables 规则是异步的，可能比发 `SIGTERM` 慢 2~5 秒；如果容器一收到 `SIGTERM` 就立刻拒收新连接，这 2~5 秒内已发往该 Pod 的新流量全会报 502！因此在 K8s 中必须配置 `lifecycle.preStop: sleep 5`（或 Readiness 立刻置 False 并延迟关监听）。
   3. **停止接收新请求，排空在途请求**：Uvicorn 收到 `SIGTERM` 后关闭监听 Socket 不再 Accept 新连接，但保持事件循环运行直到所有正在处理的 HTTP/SSE 请求执行完毕（最长等待 `--timeout-graceful-shutdown 30`）。
   4. **通知长连接（WebSocket / SSE）主动收尾**：对于 AI 流式问答 SSE 或 WebSocket，设置一个全局 `shutdown_event = asyncio.Event()`，循环检测到停机信号后尽快优雅发完当前 chunk 并关闭流，避免拖满 30 秒被强杀。
   5. **释放外部资源**：所有请求排空后，FastAPI 执行 `lifespan` 中 `yield` 之后的清理逻辑：刷盘异步日志缓冲区、关闭 `httpx.AsyncClient`、关闭 Redis 连接池、`await engine.dispose()` 归还所有数据库连接。
   6. **超时硬杀兜底**：若超过 K8s `terminationGracePeriodSeconds`（应大于 `preStop + graceful_timeout`，如设 45s），容器运行时发送 `SIGKILL` 强制终止。

2. **导致优雅停机失效的 3 大经典杀手**
   - Dockerfile 写了 `CMD uvicorn ...`（Shell 形式），`sh` 当了 PID 1 不转发 `SIGTERM`，死等 30 秒后惨遭 `SIGKILL`。
   - 长连接（SSE/WebSocket）没有监听停机事件，一直占着连接直到强杀。
   - `terminationGracePeriodSeconds` 默认 30s，但业务里有个 60s 的长接口，还没跑完就被强杀。

**代码：**

```python
import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import StreamingResponse


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.shutdown_event = asyncio.Event()
    # 初始化连接池（DB / Redis / HTTP）
    app.state.db_engine = init_async_engine()
    app.state.redis = init_async_redis()
    try:
        yield
    finally:
        # 1. 通知 SSE / 后台循环尽快优雅退出
        app.state.shutdown_event.set()
        # 2. 等待资源安全关闭与连接归还
        await app.state.redis.aclose()
        await app.state.db_engine.dispose()


app = FastAPI(lifespan=lifespan)


@app.get("/api/v1/chat/stream")
async def stream_chat():
    async def event_gen():
        async for token in fake_llm_stream():
            if app.state.shutdown_event.is_set():
                yield "event: shutdown\ndata: 请重试连接新实例\n\n"
                break
            yield f"data: {token}\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream")
```

```yaml
# K8s Deployment 中与优雅停机配套的关键配置
spec:
  terminationGracePeriodSeconds: 45  # 必须 > preStop(5s) + uvicorn graceful(30s)
  containers:
    - name: api
      lifecycle:
        preStop:
          exec:
            command: ["sh", "-c", "sleep 5"]  # 等待 kube-proxy/Ingress 摘除流量
```

**追问点：**
- Celery Worker 收到 `SIGTERM` 怎么实现优雅停机？ → Celery 收到第一次 `SIGTERM` 时进入 Warm Shutdown：不再从 Broker 拉取新任务，但会耐心等待当前正在执行的 Task 全部跑完再退出（若连发两次 `SIGTERM` 则立刻冷杀）；同时在 Task 上配置 `acks_late=True` + `reject_on_worker_lost=True` 保证万一强杀也能重新入队（前提是任务幂等）。
- 如果使用 Nginx 反向代理多台 Uvicorn 容器（无 K8s），怎么做到发版零 502？ → 先把即将下线的节点在 Nginx upstream 标记 `down` 并 `nginx -s reload`，或直接利用 Nginx `proxy_next_upstream error timeout http_502` 自动把瞬时失败的幂等读请求无感重试到健康节点，同时旧节点走 `SIGTERM` 优雅排空。

---

### ★ 6. 蓝绿发布、金丝雀（灰度）发布与滚动发布有何区别？FastAPI + 数据库变更如何实现零停机部署？

**答案要点：**

核心结论：三种主流零停机发布策略各有侧重，而真正让线上零停机发布“翻车”的 **80% 不是应用发版，而是数据库 Schema 变更不向前兼容**——必须严格遵循 **Expand-and-Contract（先扩后缩）三步法** 才能确保新旧版本代码共存期间零报错。

1. **三种零停机发布策略全景对比**

| 策略 | 工作原理 | 优点 | 缺点与适用场景 |
| :--- | :--- | :--- | :--- |
| **滚动发布 (Rolling Update)** | 逐批起新 Pod、等 Readiness 就绪后逐批下旧 Pod（K8s 默认） | **零额外机器成本**、自动化成熟 | 新旧版本短暂共存（要求 API 与 DB 双向兼容）；回滚需逐批耗时分钟级 |
| **蓝绿发布 (Blue-Green)** | 部署一套完整的绿色新集群，验证通过后网关/LB 一键切 100% 流量，蓝集群保留热备 | **秒级切换与秒级回滚**、无新旧代码混跑 | 瞬时需要 **2 倍计算资源**；适合中小型核心服务或大版本强变更 |
| **金丝雀/灰度发布 (Canary)** | 先引 1% → 5% → 20% → 100% 流量（或按内部员工 UID/Header 路由）到新版本，结合错误率/RT 自动放量或回滚 | **爆炸半径极小**、真实线上流量验证 | 需 Ingress/网关（Nginx/Envoy/Argo Rollouts）支持按比例/特征分流，监控配套要求高 |

2. **FastAPI + 数据库变更零停机黄金法则（Expand-and-Contract）**
   - **致命错误示范**：代码把 `users.full_name` 重命名为 `users.display_name`，发版前先跑 `ALTER TABLE RENAME COLUMN` → 旧版本 Pod 瞬间全线报 `column full_name does not exist` 500 崩溃！
   - **正确三阶段演进（以改列名 / 删列 / 加非空列为例）**：
     1. **Expand（扩张）**：仅新增可空列 `display_name`（或带默认值，MySQL 8 `ALGORITHM=INSTANT` / PG 11+ 秒级不锁表）；部署代码 v2 实现 **双写**（写两个列）+ **兼容读**（优先读新列，为空则读旧列）。
     2. **Migrate（回填）**：后台低峰期分批脚本（每次 1000 行 + `sleep` 防主从延迟）把历史老数据的 `full_name` 回填到 `display_name`，再给新列加上 `NOT NULL` 约束（PG 用 `NOT VALID` + `VALIDATE CONSTRAINT` 避免长锁全表）。
     3. **Contract（收缩）**：部署代码 v3 仅读写 `display_name`；确认全部旧实例下线且稳定观察 1~2 天后，再发一次独立 DDL 删除旧列 `full_name`。
   - **建索引零锁表铁律**：PostgreSQL 必用 `CREATE INDEX CONCURRENTLY`；MySQL 8 使用 `ALGORITHM=INPLACE, LOCK=NONE`（大表借助 `gh-ost` / `pt-online-schema-change`）。

**代码：**

```python
# Alembic 迁移脚本示例：PostgreSQL 零锁表创建索引（需关闭事务包裹）
from alembic import op


def upgrade() -> None:
    # CONCURRENTLY 不能在事务块内执行，必须使用 autocommit_block
    with op.get_context().autocommit_block():
        op.execute(
            "CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_user_status "
            "ON orders (user_id, status)"
        )


def downgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("DROP INDEX CONCURRENTLY IF EXISTS idx_orders_user_status")
```

**追问点：**
- 什么时候跑 `alembic upgrade head`？应该放在 Dockerfile 启动命令里吗？ → **绝对不要放在业务容器 `CMD` 启动脚本里！** 多副本 Pod 同时启动会并发抢跑迁移引发锁冲突或死锁；正确做法是在 CI/CD 流水线中作为独立部署前置阶段（或 K8s `pre-upgrade` Job / `initContainer` 配合分布式锁）单实例执行完毕后再滚动更新应用 Pod。
- 如果上线 5 分钟后发现新版本有严重 Bug 需要回滚，此时数据库已经执行过 Expand 迁移怎么办？ → 正因为遵循了 Expand-and-Contract（只增不删、只增可空列），旧版本代码**天然兼容**扩张后的表结构，因此回滚应用镜像时完全不需要冒险执行 `alembic downgrade` 删表删列，做到真正的零风险秒级回滚！

---

### 7. GitLab CI/CD 自动化流水线如何设计？构建、测试、镜像推送、部署与秒级回滚机制怎么做？

**答案要点：**

核心结论：一条生产级 Python CI/CD 流水线的核心目标是 **“快反馈、强门禁、一次构建多环境晋升（Build Once, Deploy Anywhere）、秒级可回滚”**。

1. **标准 5 阶段流水线设计**
   - **Stage 1：Static Check（静态门禁，15 秒内并行）**：`ruff check` + `ruff format --check` + `pyright` + `gitleaks` 密钥扫描 + `oasdiff` 契约破坏检查。
   - **Stage 2：Test（自动化测试，1~3 分钟）**：并行跑单元测试 + 真实 Postgres/Redis Service 集成测试，产出分支覆盖率报告（`diff-cover >= 85%`）。
   - **Stage 3：Build & Scan（不可变制品构建）**：使用 Docker Buildx（开启 Registry 缓存）构建多阶段生产镜像，以 `git commit short SHA` 打 Tag，推送到私有镜像仓库（Harbor / ECR），并跑 `Trivy` 镜像高危 CVE 扫描。
   - **Stage 4：Deploy Staging → Smoke Test**：自动部署预发环境，先单实例执行 `alembic upgrade head`，滚动更新服务，跑关键主链路 API 冒烟测试。
   - **Stage 5：Deploy Prod（人工审批或 Tag 触发）**：同一镜像（绝不重新 Build！）晋升到生产环境；配置健康探测自动验收。
2. **秒级回滚机制怎么落地？**
   - **K8s 环境**：`kubectl rollout undo deployment/order-api`（或 ArgoCD GitOps 回退上一个镜像 Tag Commit），旧版本镜像已在节点本地缓存，10 秒内恢复。
   - **Docker Compose 环境**：每次部署把当前稳定版本号记录在 `.release_history`，回滚脚本直接将 `IMAGE_TAG` 改回上一版并执行 `docker compose up -d --no-deps api`。
   - **数据库迁移配合**：依赖 Expand-and-Contract 保证应用回滚无需回滚 DB Schema。

**代码：**

```yaml
# .gitlab-ci.yml（精简生产级 Python 流水线模板）
stages: [lint, test, build, deploy_staging, deploy_prod]

variables:
  IMAGE_TAG: "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHORT_SHA"

lint_and_typecheck:
  stage: lint
  image: ghcr.io/astral-sh/uv:python3.12-bookworm-slim
  script:
    - uv sync --frozen
    - uv run ruff check .
    - uv run ruff format --check .
    - uv run pyright

pytest_integration:
  stage: test
  image: ghcr.io/astral-sh/uv:python3.12-bookworm-slim
  services:
    - name: postgres:16-alpine
      alias: postgres
  variables:
    POSTGRES_DB: test_db
    POSTGRES_USER: postgres
    POSTGRES_PASSWORD: secret
    DB__URL: "postgresql+asyncpg://postgres:secret@postgres:5432/test_db"
  script:
    - uv sync --frozen
    - uv run pytest --cov --cov-report=term-missing

build_image:
  stage: build
  image: docker:27
  only: [main]
  script:
    - docker login -u "$CI_REGISTRY_USER" -p "$CI_REGISTRY_PASSWORD" "$CI_REGISTRY"
    - docker build --cache-from "$CI_REGISTRY_IMAGE:cache" -t "$IMAGE_TAG" .
    - docker push "$IMAGE_TAG"

deploy_prod:
  stage: deploy_prod
  only: [main]
  when: manual  # 生产发布人工点击确认
  script:
    - kubectl set image deployment/order-api api="$IMAGE_TAG" -n prod
    - kubectl rollout status deployment/order-api -n prod --timeout=180s
```

**追问点：**
- 为什么说 “Build Once, Deploy Anywhere” 极其重要？如果在 Staging 构建一次、到 Prod 又重新 `docker build` 一次会有什么风险？ → 重新构建可能拉到上游基础镜像安全补丁变化或外部网络波动，导致上线运行的代码与测试通过的制品不一致；且重复构建浪费 CI 时间。正确做法是环境差异全部通过运行期环境变量注入，同一份镜像 SHA 从 Staging 晋升到 Prod。
- 怎么加速 GitLab CI / GitHub Actions 里每天跑几百次的 Python 依赖安装与 Docker 构建？ → ① 挂载 `uv` 全局缓存目录（以 `uv.lock` 哈希为 Cache Key）；② Docker 构建开启 BuildKit Registry Cache（`--cache-from`/`--cache-to type=registry,mode=max`）跨 Runner 节点复用镜像层。

---

### 8. Kubernetes 核心概念实战入门：Pod、Deployment、Service、HPA 各自负责什么？

**答案要点：**

核心结论：后端工程师不需要精通 K8s 底层源码，但必须清晰掌握应用交付最核心的 **6 个抽象对象及其协作链路**：`Ingress（外部流量入口） → Service（内部稳定负载均衡） → Deployment（声明式副本与滚动发布管家） → Pod（最小调度单元）`，外加 `ConfigMap/Secret`（配置）与 `HPA`（自动弹性扩缩容）。

1. **核心对象职责速查表**

| K8s 对象 | 核心职责 | 关键工程认知 | 前端/传统运维类比 |
| :--- | :--- | :--- | :--- |
| **Pod** | 最小调度与部署单元（共享同一 IP、端口空间与本地存储卷，通常 1 Pod = 1 主业务容器 + 可选 Sidecar） | **朝生夕死（Ephemeral）**：Pod 重建后 IP 会变，绝不能写死 Pod IP，也绝不在本地存状态 | 一台随时会被替换的无状态轻量虚拟机 |
| **Deployment** | 管理无状态 Pod 的期望副本数（`replicas`）、自愈重建、滚动更新与版本回滚（通过 ReplicaSet） | 声明“我要 4 个 v1.2 副本”，挂掉 1 个自动补 1 个 | 自动维护多台实例数量的编排管家 |
| **Service** | 为一组动态变化的 Pod 提供**稳定不变的虚拟 ClusterIP + 内部 DNS 名**（如 `order-svc.prod.svc.cluster.local`）及 L4 负载均衡 | 通过 `Label Selector` 动态发现健康 Pod（仅路由给 Readiness 通过的 Pod） | 内网动态 Nginx Upstream |
| **Ingress / Gateway API** | 集群外部 HTTP/HTTPS 七层流量入口（按域名、Path 路由、TLS 证书终结、限流） | 统一暴露 `api.example.com/orders` 到内部 `order-svc` | 边缘 Nginx / API Gateway |
| **HPA (Horizontal Pod Autoscaler)** | 根据 CPU、内存或自定义指标（如 QPS、Redis 队列堆积长度）自动增减 Deployment 的 Pod 数量 | 必须先给容器配置合理的 `resources.requests`，否则 HPA 无法计算使用率百分比！ | 云厂商弹性伸缩组 |
| **ConfigMap / Secret** | 解耦明文配置与加密凭据，以环境变量或只读文件挂载进容器 | 生产高安全场景配合 External Secrets Operator 对接 AWS Secrets Manager / Vault | 集中化 `.env` 与密钥库 |

2. **资源配额 `requests` vs `limits` 必懂差异**
   - **`requests`（保障下限）**：K8s 调度器用来找有足够空闲资源的节点放 Pod；同时是 HPA 计算 CPU 利用率的分母。
   - **`limits`（硬性上限）**：CPU 超过 `limits` 会被 Linux CFS **限流降速（Throttling，接口 RT 飙升！）**；内存超过 `limits` 会立刻被内核 **OOM Kill（Exit Code 137）**！
   - 2026 生产经验：内存 `requests == limits`（防止超卖挤爆节点导致随机 OOM），CPU 可合理设 `requests` 且避免把 CPU `limits` 设得过紧导致不必要的 CFS Throttling 抖动。

**代码：**

```yaml
# HPA 示例：当 CPU 平均使用率超过 65% 时，在 2~10 个 Pod 间自动弹性扩缩
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: order-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: order-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 65
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300  # 缩容冷静期 5 分钟，防止流量波动引发抖动
```

**追问点：**
- 为什么大促瞬间流量涨 10 倍时，光靠 CPU 指标触发 HPA 往往来不及救场？ → HPA 采集指标有延迟（默认 15~30s），加上拉镜像 + Python 冷启动还要 20~40s，突发脉冲流量在 Pod 起来前就已经打垮现有实例了；解法是：① 已知活动提前用定时伸缩（CronHPA）预热扩容；② 结合更敏感的自定义业务指标（如网关 QPS / 并发连接数 / Celery 队列长度，用 KEDA 驱动）提前触发扩容。
- 有状态组件（如 MySQL、Redis、Kafka）适合用 Deployment 部署吗？ → 不适合。有状态服务需要稳定的网络标识（固定主机名）、有序启停与独立持久化磁盘绑定，必须使用 **`StatefulSet`**（生产环境更推荐直接使用云厂商托管 RDS / ElastiCache 降低运维风险）。

---

### 9. Kubernetes 探针深度解析：Liveness、Readiness 与 Startup Probe 在 FastAPI 中该如何正确配置？

**答案要点：**

核心结论：K8s 三大探针各司其职——**Startup 管“慢启动免被误杀”，Readiness 管“能不能接流量”，Liveness 管“进程是不是死锁了需要重启”**。面试与生产中最致命的反模式是 **“在 Liveness 探针里检查数据库或 Redis 连通性”**，一旦数据库短暂抖动 5 秒，K8s 会把全集群所有 API Pod 全部重启，直接引发灾难级雪崩！

1. **三大探针精准分工与 FastAPI 端点设计**

| 探针类型 | 核心语义 | 失败后的 K8s 动作 | FastAPI 对应端点与检查内容 |
| :--- | :--- | :--- | :--- |
| **Startup Probe（启动探针）** | 应用是否完成冷启动（如加载大模型、预热缓存） | 在启动宽限期内屏蔽 Liveness/Readiness；超时仍未过则重启 | `/healthz/live`（宽容超时，如 `failureThreshold: 30 × 2s = 60s`） |
| **Liveness Probe（存活探针）** | **进程本身和事件循环是否还活着**（未死锁/卡死） | **重启容器（Restart）** | **`/healthz/live`：极简异步路由，直接返回 `200 {"status": "ok"}`，绝不查任何外部 DB/Redis！** |
| **Readiness Probe（就绪探针）** | 实例当前是否准备好承接外部业务流量 | **仅从 Service 摘流，不重启容器**（恢复后自动加回） | **`/healthz/ready`：检查必须依赖（本地关键连接池/是否处于 `shutdown_event` 停机中），带极短超时（1s）** |

2. **为什么 `/healthz/live` 必须是 `async def` 而不是 `def`？**
   - 如果事件循环被某段同步代码彻底卡死，`async def /healthz/live` 就会超时失败，准确反映进程已僵死；而纯内存返回 `{"status": "ok"}` 耗时不到 1ms，绝不会因为下游抖动误杀健康进程。
3. **Readiness 检查外部依赖时的注意边界**
   - 仅检查**本实例强依赖且具备隔离性**的状态（例如正在执行优雅停机、本地连接池彻底损坏）；如果全局共享的数据库短暂闪断，所有 Pod 同时 Readiness 失败也会导致全部 503，因此对于共享外部依赖，Readiness 检查应配合短暂缓存/退避或仅在启动预热期严格校验，避免探针流量本身反过来压垮数据库。

**代码：**

```python
from fastapi import APIRouter, Request, Response, status
from sqlalchemy import text

health_router = APIRouter(tags=["health"])


@health_router.get("/healthz/live")
async def liveness() -> dict[str, str]:
    # 存活探针：仅证明进程与 asyncio 事件循环仍在正常调度，绝不访问外部依赖
    return {"status": "alive"}


@health_router.get("/healthz/ready")
async def readiness(request: Request, response: Response) -> dict[str, str]:
    # 1. 若进入优雅停机流程，立刻返回 503 让网关停止分配新流量
    if getattr(request.app.state, "shutdown_event", None) and request.app.state.shutdown_event.is_set():
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "shutting_down"}

    # 2. 轻量探测核心连接池（带极短超时，防止阻塞）
    try:
        async with request.app.state.session_factory() as session:
            await session.execute(text("SELECT 1"))
        return {"status": "ready"}
    except Exception:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not_ready"}
```

```yaml
# K8s 容器探针配置示例
startupProbe:
  httpGet: { path: /healthz/live, port: 8000 }
  periodSeconds: 2
  failureThreshold: 30     # 最多允许冷启动 60 秒
livenessProbe:
  httpGet: { path: /healthz/live, port: 8000 }
  periodSeconds: 10
  timeoutSeconds: 2
  failureThreshold: 3
readinessProbe:
  httpGet: { path: /healthz/ready, port: 8000 }
  periodSeconds: 5
  timeoutSeconds: 2
  failureThreshold: 2
```

**追问点：**
- 如果 Liveness Probe 配得太激进（比如 `timeoutSeconds: 1, failureThreshold: 1`），线上会出现什么现象？ → 一旦发生一次轻微 GC 停顿或瞬时 CPU 尖峰导致 1.1 秒才响应探针，K8s 就会立刻重启 Pod，导致正在执行的请求全部中断，流量涌向剩余 Pod 引发连锁 `CrashLoopBackOff` 雪崩！因此 `failureThreshold` 至少设为 3，超时 2~3 秒。
- 探针请求疯狂打日志把 Access Log 刷爆怎么办？ → 在 Uvicorn / FastAPI 访问日志中间件中对 `/healthz/*` 和 `/metrics` 路径做静默过滤（仅在返回非 200 时才记录警告日志）。

---

## 二、可观测性三大支柱：日志、指标与链路追踪

### ★ 10. 结构化 JSON 日志选型（`structlog` / `loguru` / `logging`）与高并发下异步写日志不阻塞事件循环如何配置？

**答案要点：**

核心结论：生产环境严禁使用 `print()` 或非结构化拼接字符串日志（如 `f"user {uid} failed"`），统一采用 **单行 JSON 结构化日志输出到 `stdout`**，方便 ELK / Loki / SLS 按字段精确检索与聚合告警；2026 年中大型 FastAPI 团队首选 **`structlog`（接管标准 `logging`）**，高并发下配合 **`QueueHandler` + `QueueListener`**（或 `loguru` 的 `enqueue=True`）把磁盘/管道写 IO 卸载到独立后台线程，防止写日志反压阻塞 `asyncio` 事件循环。

1. **三大日志库选型对比**

| 维度 | 标准库 `logging` + `python-json-logger` | `loguru` | `structlog`（2026 生产首选） |
| :--- | :--- | :--- | :--- |
| **上手成本** | 配置繁琐、需手写 Formatter | 极简开箱即用 | 中等，Processor 流水线设计极其优雅 |
| **结构化能力** | 需靠 `extra={}` 传字段，易漏 | `logger.bind()` 支持较好 | 原生 key-value 结构化，`contextvars` 绑定浑然一体 |
| **第三方库接管** | 原生接管 Uvicorn/SQLAlchemy | 需手动写 `InterceptHandler` 拦截标准 `logging` | 原生 `ProcessorFormatter` 无缝统一格式 |
| **性能与扩展** | 中等 | 内置 `enqueue=True` 异步队列，易用 | 极快（支持 `orjson` 序列化 + 统一脱敏 Processor） |

2. **高并发写日志为什么会阻塞 FastAPI 事件循环？如何根治？**
   - 容器中写 `stdout` 本质是向 Docker 日志管道写数据（同步系统调用 `write()`）；如果容器日志采集器短暂卡顿导致管道缓冲区满，或者本地文件轮转（`RotatingFileHandler`）触发磁盘 fsync，同步 `logger.info()` 会直接把整个 Uvicorn 事件循环卡住几百毫秒！
   - **根治方案**：
     1. 标准 `logging` / `structlog`：主协程仅将 `LogRecord` 放入内存无阻塞的 `queue.Queue`（`QueueHandler`），由独立后台线程 `QueueListener` 消费并执行 `orjson` 序列化与 `stdout` 写入；停机时在 `lifespan` 中调用 `listener.stop()` 刷完剩余日志。
     2. `loguru`：添加 sink 时设置 `enqueue=True, serialize=True`（底层同样通过队列 + 后台线程写出）。
     3. 统一在日志流水线挂载 **敏感信息脱敏 Processor**（自动打码 `password`、`token`、`phone`、`id_card`）。

**代码：**

```python
import logging
import logging.handlers
import queue
import sys
import orjson
import structlog

_log_queue: queue.Queue = queue.Queue(maxsize=10000)
_listener: logging.handlers.QueueListener | None = None


def _mask_sensitive(_, __, event_dict: dict) -> dict:
    # 统一脱敏处理器，防止敏感字段误入日志中心
    for key in ("password", "authorization", "api_key", "token"):
        if key in event_dict:
            event_dict[key] = "***MASKED***"
    return event_dict


def setup_logging(is_prod: bool = True) -> None:
    global _listener
    shared_processors = [
        structlog.contextvars.merge_contextvars,  # 自动合入当前请求的 trace_id / user_id
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        _mask_sensitive,
    ]
    renderer = (
        structlog.processors.JSONRenderer(serializer=lambda obj, **kw: orjson.dumps(obj).decode())
        if is_prod
        else structlog.dev.ConsoleRenderer()
    )
    structlog.configure(
        processors=[*shared_processors, structlog.stdlib.ProcessorFormatter.wrap_for_formatter],
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    formatter = structlog.stdlib.ProcessorFormatter(processor=renderer, foreign_pre_chain=shared_processors)
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)

    # 关键：主事件循环仅做非阻塞入队，后台线程负责实际 I/O 写出
    queue_handler = logging.handlers.QueueHandler(_log_queue)
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(queue_handler)
    root.setLevel(logging.INFO)

    _listener = logging.handlers.QueueListener(_log_queue, stream_handler, respect_handler_level=True)
    _listener.start()


def shutdown_logging() -> None:
    if _listener is not None:
        _listener.stop()  # 优雅停机时刷空队列，防日志丢失
```

**追问点：**
- 为什么容器化环境推荐把日志直接打到 `stdout/stderr`，而不是让 Python 自己用 `TimedRotatingFileHandler` 写本地文件？ → ① 多进程（Gunicorn 4 Workers）同时写同一个滚动日志文件会触发严重的文件锁竞争甚至日志截断覆盖；② 容器销毁后本地日志文件随之消失；③ 遵循 12-Factor 原则，应用只管输出到标准输出，收集、轮转、压缩、上传全部交给宿主机 DaemonSet（Fluent Bit / Vector / Filebeat）。
- 如果 `QueueHandler` 的内存队列设了 `maxsize=10000`，日志突发打满了队列怎么办？ → 线上绝不能因为日志队列满而无限阻塞业务请求，也不该无界增长把内存撑爆 OOM；应自定义 `NonBlockingQueueHandler` 在 `queue.Full` 时丢弃低级别（DEBUG/INFO）日志并递增 Prometheus `dropped_logs_total` 告警计数，优先保全核心业务与 ERROR 日志。

---

### ★ 11. 全链路 `TraceId` 透传如何实现：从前端请求头 → Nginx → FastAPI `ContextVar` → SQL/Redis/下游 HTTP/Celery？

**答案要点：**

核心结论：没有全链路 `TraceId`（或 W3C `traceparent`），分布式排障就像大海捞针。Python 异步高并发下绝对不能用 `threading.local()`（因为同一个线程里同时跑几百个协程会互相串台！），必须使用标准库 **`contextvars.ContextVar`**，它能为每个 `asyncio.Task` 维护独立上下文，并在 `create_task()` 时自动继承拷贝。

1. **全链路 6 跳透传全景图**
   1. **前端（浏览器 / App）**：Axios/Fetch 拦截器生成 `X-Request-Id`（UUIDv7/ULID）随请求发出；报错弹窗展示该 ID 方便客服工单精准回溯。
   2. **网关 / Nginx**：优先复用客户端传入的 `$http_x_request_id`（生产建议校验格式防日志注入），若缺失则用 Nginx 内置 `$request_id` 生成，并通过 `proxy_set_header X-Request-Id $trace_id;` 转发给上游且写入 Nginx access_log。
   3. **FastAPI ASGI 中间件**：从请求头提取或生成 `trace_id`，写入 `ContextVar`（及 `structlog.contextvars.bind_contextvars(trace_id=...)`），并在响应头回传 `X-Request-Id`；**务必用纯 ASGI 中间件**（不要用 `BaseHTTPMiddleware`，后者在老版本有流式响应阻塞与 `ContextVar` 上下文丢失隐患！）。
   4. **下游 HTTP 调用（`httpx`）**：注册 `httpx.AsyncClient(event_hooks={"request": [inject_trace_header]})`，每次外呼微服务/第三方自动把当前 `ContextVar` 里的 `trace_id` 塞进出站请求头。
   5. **SQL / Redis 关联**：SQLAlchemy 通过 `before_cursor_execute` 钩子自动在 SQL 末尾追加注释 `/* trace_id=abc123 */`（SQLCommenter 规范），让数据库慢查询日志直接反查对应请求！Redis 可在客户端日志包装器中带上 `trace_id`。
   6. **异步队列（Celery / RabbitMQ / Kafka）**：**最容易断链的一跳！** 发送任务时把当前 `trace_id` 塞进 Celery `headers={"trace_id": get_trace_id()}`（通过 `before_task_publish` 信号全局拦截），Worker 消费时在 `task_prerun` 信号里从 `request.headers` 取出重新绑定到 Worker 的 `ContextVar`，实现同步到异步的无缝串联。

**代码：**

```python
from contextvars import ContextVar
import uuid
import httpx
import structlog
from starlette.types import ASGIApp, Message, Receive, Scope, Send

trace_id_var: ContextVar[str] = ContextVar("trace_id", default="")


class TraceIdASGIMiddleware:
    """纯 ASGI 中间件：高性能、完美支持 SSE 流式响应且不丢失 ContextVar"""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        raw_tid = headers.get(b"x-request-id", b"").decode("latin1").strip()
        tid = raw_tid[:64] if raw_tid else uuid.uuid4().hex

        token = trace_id_var.set(tid)
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(trace_id=tid)

        async def send_with_trace_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                resp_headers = list(message.get("headers", []))
                resp_headers.append((b"x-request-id", tid.encode("latin1")))
                message["headers"] = resp_headers
            await send(message)

        try:
            await self.app(scope, receive, send_with_trace_header)
        finally:
            trace_id_var.reset(token)


# 下游 httpx 自动透传钩子
async def inject_trace_id(request: httpx.Request) -> None:
    if tid := trace_id_var.get():
        request.headers["X-Request-Id"] = tid
```

**追问点：**
- 为什么说 FastAPI/Starlette 里写自定义中间件尽量用纯 ASGI 类而不是继承 `BaseHTTPMiddleware`？ → `BaseHTTPMiddleware` 内部使用 AnyIO 内存流包装响应体，会带来明显的性能损耗、破坏大文件/SSE 流式传输的实时性，而且在中间件内设置的 `ContextVar` 变更有时无法正确传播到路由退出后的清理阶段或引发异常栈包装混乱。
- 如果在路由里用 `asyncio.to_thread()` 把同步函数扔到线程池执行，子线程能读到 `trace_id_var` 吗？ → Python 3.9+ 的 `asyncio.to_thread()` 底层会自动执行 `contextvars.copy_context().run(...)`，因此子线程**可以**读到调用瞬间的 `trace_id`；但如果手写原生 `ThreadPoolExecutor.submit()` 则不会自动拷贝，需手动 `ctx = copy_context(); executor.submit(ctx.run, fn)`。

---

### ★ 12. 可观测性核心指标：四黄金信号、RED 与 USE 方法论是什么？如何在 FastAPI 中接入 Prometheus 暴露指标？

**答案要点：**

核心结论：监控体系切忌“想到啥加啥”，业界公认三大方法论各司其职——**Google 四黄金信号（宏观全貌）**、**RED 方法（盯微服务/API 视角，用户体感）** 和 **USE 方法（盯底层基础设施资源瓶颈）**；FastAPI 生态通过 `prometheus-fastapi-instrumentator` + `prometheus_client` 在 `/metrics` 暴露标准文本格式，由 Prometheus 定期 Pull 拉取，Grafana 统一可视化告警。

1. **三大监控方法论精准对照**

| 方法论 | 适用对象 | 核心指标组成 | 线上实战关注点 |
| :--- | :--- | :--- | :--- |
| **四黄金信号 (Google SRE)** | 通用分布式服务 | **Latency（延迟）、Traffic（流量）、Errors（错误率）、Saturation（饱和度）** | 延迟必须看 **P95 / P99**，绝不能只看平均值（平均 50ms 可能隐藏着 1% 用户等了 8 秒） |
| **RED 方法** | API / 微服务 / 请求驱动型系统 | **Rate（每秒请求数 QPS）、Errors（5xx 错误率）、Duration（耗时分布 Histogram）** | 最贴近终端用户体验，用于驱动核心 SLO 告警 |
| **USE 方法** | CPU、内存、磁盘、网卡、连接池 | **Utilization（使用率）、Saturation（排队饱和度）、Errors（硬件/驱动错误）** | 定位“为什么接口变慢”的底层根因（如 DB 连接池等待队列长度、CPU Load） |

2. **FastAPI 接入 Prometheus 的 2 个极高频生产坑**
   - **坑 1：高基数灾难（High Cardinality Explosion）**
     - 绝对禁止把 `user_id`、`order_id`、`trace_id` 或**未参数化的原始 URL 路径**（如 `/orders/12345`）放进 Prometheus Label！几百万个唯一值会瞬间把 Prometheus 内存撑爆打挂！
     - 必须使用路由模板路径（`handler="/orders/{order_id}"`），且仅保留有限枚举维度（`method`、`status_code`、`handler`）。
   - **坑 2：Gunicorn 多进程部署下 `/metrics` 数据漂移！**
     - Gunicorn 开 4 个 Worker 时，每个 Worker 内存里的计数器是独立的，Prometheus 每次 Pull 轮询打到不同 Worker，图表就会像锯齿一样疯狂跳动完全失真！
     - **解法**：① 配置 `PROMETHEUS_MULTIPROC_DIR=/tmp/prom_metrics` 开启 `prometheus_client` 多进程共享聚合模式（启动前清空该目录，Worker 退出时调用 `multiprocess.mark_process_dead(worker.pid)`）；② 或在 K8s 中直接采用“单 Pod 单 Uvicorn 进程”彻底规避多进程聚合痛点。

**代码：**

```python
from fastapi import FastAPI
from prometheus_client import Counter, Gauge, Histogram
from prometheus_fastapi_instrumentator import Instrumentator

# 自定义业务黄金指标（严格控制低基数 Label）
LLM_REQUEST_DURATION = Histogram(
    "llm_request_duration_seconds",
    "大模型推理首字/总耗时分布",
    labelnames=["provider", "model", "status"],
    buckets=(0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0),
)
DB_POOL_CHECKED_OUT = Gauge("db_pool_checked_out_connections", "当前活跃占用的数据库连接数")
ORDER_CREATED_TOTAL = Counter("orders_created_total", "订单创建总数", labelnames=["channel"])


def setup_metrics(app: FastAPI) -> None:
    # 自动采集 HTTP RED 指标（默认使用路由模板 path，避免高基数爆炸）
    Instrumentator(
        should_group_status_codes=False,
        should_ignore_untemplated=True,
        excluded_handlers=["/metrics", "/healthz/live", "/healthz/ready"],
    ).instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)
```

**追问点：**
- Prometheus 中 `Counter`、`Gauge`、`Histogram`、`Summary` 四种指标类型怎么选？ → 累计只增不减（请求数、错误数）用 `Counter` 配合 `rate()` 算 QPS；可升可降的瞬时值（内存、在线连接数、队列深度）用 `Gauge`；需要跨多台机器聚合计算 P95/P99 分位数的耗时分布**必须用 `Histogram`**（`Summary` 是在客户端算死分位数，无法跨多 Pod 汇总！）。
- `/metrics` 端点直接暴露在公网上会有安全风险吗？ → 极高风险（暴露内部接口路径、业务量、技术栈）。生产中必须在 Nginx/Ingress 层拦截外网对 `/metrics` 的访问，或仅在独立内网端口（如 `9090`）暴露给 Prometheus 内网抓取。

---

### 13. OpenTelemetry 分布式链路追踪原理是什么？如何自动插桩 FastAPI + SQLAlchemy + httpx + Redis？

**答案要点：**

核心结论：**OpenTelemetry（OTel）** 是 CNCF 事实标准的统一可观测性框架，它把一次跨微服务的请求抽象为一棵 **Trace（由多个有父子关系的 Span 组成）**，通过标准 **W3C `traceparent` HTTP 头**跨网络传递上下文，并以 **OTLP 协议异步批量推送**到 Jaeger / Tempo / Datadog / 阿里云 ARMS，让你一眼看穿“一个 2.5 秒的慢请求究竟是慢在 FastAPI 序列化、哪条 SQL、还是某次 Redis/下游 HTTP 调用”。

1. **核心模型与采样策略**
   - **Trace & Span**：每个 Trace 拥有全局唯一 128-bit `TraceId`；每个操作（HTTP 入口、SQL 执行、Redis GET、LLM 调用）是一个 `Span`，记录 `start_time`、`end_time`、`parent_span_id`、属性 `attributes`（如 `db.statement`、`http.status_code`）与错误状态。
   - **生产采样策略（极其关键，避免采集成本爆炸）**：
     - **头部采样（Head-based Sampling）**：入口按固定比例采样（如全量 5%~10%），简单低开销，但可能漏采罕见的慢请求和 500 错误。
     - **尾部采样（Tail-based Sampling，生产推荐）**：应用全量发给 OTel Collector 网关，Collector 等整个 Trace 结束后决策——**100% 保留所有 Error (5xx) 和慢请求（RT > 1s），正常快请求仅按 1%~5% 采样**，兼顾排障完备性与存储账单！
2. **零侵入自动插桩 + 手动业务 Span**
   - Python OTel 生态对 `FastAPI`、`SQLAlchemy`、`httpx`、`Redis`、`Celery`、`Asyncpg` 均有官方自动插桩库，几行初始化代码即可点亮整条调用瀑布图。
   - 必须使用 **`BatchSpanProcessor`**（后台批量异步导出），绝不在生产使用同步阻塞的 `SimpleSpanProcessor`。
   - **日志与 Trace 联动**：通过 `opentelemetry-instrumentation-logging` 或 `structlog` 处理器自动提取当前 `SpanContext` 的 `trace_id` 和 `span_id` 注入 JSON 日志，实现 Grafana 中“从慢 Trace 一键跳转关联日志”。

**代码：**

```python
from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def setup_otel(app: FastAPI, engine, otlp_endpoint: str) -> None:
    resource = Resource.create({"service.name": "order-api", "deployment.environment": "prod"})
    provider = TracerProvider(resource=resource)
    # 异步批量发送至 OTel Collector，避免阻塞主业务
    exporter = OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    # 零侵入自动插桩四大核心组件
    FastAPIInstrumentor.instrument_app(app, excluded_urls="healthz/.*,metrics")
    SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine)
    HTTPXClientInstrumentor().instrument()
    RedisInstrumentor().instrument()
```

**追问点：**
- 为什么代码里 SQLAlchemy 异步引擎插桩要传 `engine.sync_engine`？ → 因为 SQLAlchemy 2.0 的 `AsyncEngine` 底层只是包裹了一个同步核心 `sync_engine` 来分发驱动事件，OTel 的 SQLAlchemy 插桩钩子是挂载在核心引擎的 `before_cursor_execute`/`after_cursor_execute` 事件上的，直接传 `AsyncEngine` 会报错或无法捕获 SQL Span。
- OTel 插桩本身会有多大性能损耗？ → 典型场景 CPU 开销约 2%~5%（开启 `BatchSpanProcessor` + 合理采样）；若某接口单次循环触发 500 次 Redis 操作，产生 500 个细碎 Span 会显著放大开销，此时应先优化业务合并成 Pipeline 批处理，并合理配置最大 Span 数量限制。

---

### 14. Sentry 异常聚合与告警治理：如何做 PII 脱敏、Release 版本关联与避免线上告警风暴？

**答案要点：**

核心结论：日志中心（ELK/Loki）适合查“历史明细”，而 **Sentry** 专攻 **“未捕获异常实时聚类 + 源码上下文还原 + 责任版本定位 + 故障第一时间告警”**。但如果不加治理直接裸接 Sentry，极易遭遇 **隐私数据泄露（PII）** 与 **一次依赖抖动发 10 万条钉钉/飞书告警刷屏（告警疲劳）** 两大灾难。

1. **生产级 Sentry 四大治理要点**
   - **PII 敏感信息脱敏（`before_send` 钩子）**：关闭 `send_default_pii=False`（或在 `before_send` 中强制抹除 `Authorization` 头、`Cookie`、手机号、密码、JWT、大模型 Prompt 中的客户隐私数据），满足合规审计要求。
   - **过滤业务噪音，只报真正的“意外系统故障”**：客户端 4xx（参数校验失败 422、未登录 401、余额不足 400）属于正常业务分支，绝不能作为 Error 上报 Sentry！在 `before_send` 中直接忽略 `AppError` / `RequestValidationError` / `HTTPException(status < 500)`。
   - **Release 与 Git Commit 强关联**：初始化时传入 `release=f"order-api@{GIT_SHA}"` 和 `environment=settings.app_env`，上线 2 分钟内一旦爆发新异常，Sentry 立刻标注“由某 Commit 引入”并自动 @ 对应提交人，极大缩短 MTTR（平均恢复时间）。
   - **告警降噪防风暴**：在 Sentry 告警规则中设置 **“新 Issue 首次出现 / 5 分钟内影响超过 N 个独立用户 / 错误率突增 3 倍”** 才推飞书/钉钉/PagerDuty，而非“每发生 1 次错误就发一条消息”；同时配合 `traces_sample_rate` 控制性能采样比例不超配额。

**代码：**

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
from app.core.exceptions import AppError

SENSITIVE_KEYS = {"password", "authorization", "cookie", "api_key", "token", "secret"}


def _scrub_dict(data: dict) -> dict:
    return {
        k: ("[Filtered]" if k.lower() in SENSITIVE_KEYS else (_scrub_dict(v) if isinstance(v, dict) else v))
        for k, v in data.items()
    }


def _before_send(event: dict, hint: dict) -> dict | None:
    # 1. 过滤可预期业务异常，防止噪音淹没真正的 500 事故
    exc_info = hint.get("exc_info")
    if exc_info and isinstance(exc_info[1], AppError):
        return None

    # 2. 对请求头与 Body 强制脱敏
    if req := event.get("request"):
        if isinstance(req.get("headers"), dict):
            req["headers"] = _scrub_dict(req["headers"])
    return event


def setup_sentry(dsn: str, env: str, release: str) -> None:
    sentry_sdk.init(
        dsn=dsn,
        environment=env,
        release=release,
        send_default_pii=False,
        traces_sample_rate=0.05,  # 5% 性能采样
        integrations=[FastApiIntegration(), SqlalchemyIntegration()],
        before_send=_before_send,
    )
```

**追问点：**
- 前端 React/Vue 和后端 FastAPI 都接了 Sentry，怎么把一次用户报错的前后端异常串在一起？ → 前端在 Sentry SDK 中开启 `tracePropagationTargets` 透传 `sentry-trace` 和 `baggage` 请求头到后端，同时业务层共享 `X-Request-Id` 作为 Sentry Tag（`sentry_sdk.set_tag("trace_id", tid)`），在 Sentry 界面即可一键查看“前端白屏 → 后端哪个接口哪行 SQL 报错”的完整关联。
- 如果线上 Redis 崩了，1 秒钟抛出 5000 个 `RedisConnectionError`，Sentry SDK 会把应用自身内存或带宽打垮吗？ → Sentry SDK 内置了异步后台传输队列、429 限流退避和客户端去重/采样，不会无限阻塞主线程；但为了防止瞬时打光月度 Quota，建议配置 `ignore_errors` 或自建 Relay 代理做服务端限流采样。

---

## 三、Python 性能剖析与线上故障 6 大排障剧本

### ★ 15. Python 线上性能分析工具链：`py-spy`、`cProfile`、`tracemalloc`、`objgraph`、`memray` 分别适用什么场景？

**答案要点：**

核心结论：性能调优的第一铁律是 **“先测量，绝不盲猜（Profile before optimizing）”**。Python 分析工具按 **“能否安全挂载线上进程”** 与 **“查 CPU 还是查内存”** 精准选型，其中 **`py-spy`（查 CPU 火焰图）** 和 **`memray`（查原生+Python 内存泄漏）** 是 2026 年中高级后端必会的王牌利器。

1. **五大 Python 性能分析工具全景对照**

| 工具 | 分析维度 | 是否可安全用于线上生产？ | 核心原理与杀手锏场景 |
| :--- | :--- | :--- | :--- |
| **`py-spy`** | **CPU 热点 + 线程/协程卡顿** | **非常适合！**（Rust 编写，进程外采样，开销 < 1%，无需改代码重启） | 直接 `attach` 线上 PID 实时看 `top` 或生成 SVG **火焰图**；`py-spy dump` 瞬间打印卡死进程的所有调用栈！ |
| **`cProfile` + `snakeviz`** | **CPU 函数级精确耗时与调用次数** | **仅限开发/压测环境**（插桩拦截每次函数调用，开销高达 20%~200%） | 压测复现慢接口后，精确找出“哪个函数被循环调用了 100 万次” |
| **`memray`**（Bloomberg 开源） | **Python + C/C++/Rust 扩展全量内存分配** | **准生产/灰度节点极佳**（开销低，支持 Live 追踪与火焰图） | **唯一能抓出 C 扩展泄漏的神器**（如 `pandas`/`numpy`/`lxml`/`pydantic-core`/Pillow 未释放的原生堆内存） |
| **`tracemalloc`** | **纯 Python 对象内存分配对比** | **可短期按需开启**（标准库内置，无需装第三方包，开销约 10%~30%） | 通过在线触发两次 `take_snapshot()` 做 `compare_to()` Diff，定位哪行 Python 代码分配的对象持续暴涨 |
| **`objgraph`** | **Python 对象数量增长与循环引用链** | **仅限调试/复现环境**（遍历 GC 堆耗时较长） | `show_growth()` 看哪类对象只增不减；`show_backrefs()` 画出谁还死死引用着该对象导致 GC 无法回收 |

2. **线上实操注意（Docker/K8s 容器里跑 `py-spy` 的权限问题）**
   - `py-spy` 读取目标进程内存需要 Linux `SYS_PTRACE` 能力，普通最小权限容器默认禁止；排查时可在 K8s 使用 `kubectl debug` 启动带 `SYS_PTRACE` 权限的临时排障容器（Ephemeral Container）共享目标 Pod 进程命名空间进行无侵入采样，排完即毁，不影响生产镜像安全性。

**代码：**

```bash
# 1. py-spy：对线上 PID=1234 采样 30 秒生成 CPU 火焰图（支持 --subprocesses 抓多 Worker）
py-spy record -o profile.svg --pid 1234 --duration 30 --subprocesses --native

# 2. py-spy dump：进程疑似死锁/事件循环卡死时，1 秒打印所有线程当前精确堆栈
py-spy dump --pid 1234 --locals

# 3. memray：在测试/灰度节点追踪内存分配，并生成火焰图定位泄露源头
memray run -o mem.bin -m uvicorn app.main:app --port 8000
memray flamegraph mem.bin --leaks  # --leaks 只展示程序结束仍未释放的内存！
```

**追问点：**
- 为什么 `tracemalloc` 显示 Python 内存只占了 80MB，但 `docker stats` 显示容器 RSS 内存一路涨到了 2GB 然后 OOM 了？ → 两大高频原因：① **C 扩展原生内存泄漏**（如 `numpy`、PDF 解析库、`libxml2` 直接调 `malloc` 不经过 Python 分配器，`tracemalloc` 完全看不到，必须用 `memray` 抓）；② **glibc `malloc` 内存碎片/不归还 OS**（Python 释放对象后 arena 未归还操作系统，可尝试替换 `jemalloc` 验证）。
- `py-spy` 火焰图怎么看懂？宽的柱子代表什么？ → 火焰图纵轴是调用栈深度（下父上子），**横轴宽度代表该函数（及其子函数）在采样期间占用 CPU 时间的比例**（不是时间先后顺序！）；找最宽的“平顶山（Plateau）”，那就是消耗最多 CPU 的真正罪魁祸首函数。

---

### 16. Linux 线上排障必备命令组合：`top`/`htop`/`ps`/`ss`/`lsof`/`vmstat`/`iostat`/`curl -v` 如何高效联动？

**答案要点：**

核心结论：线上出故障时最怕瞎敲命令，必须养成 **“黄金 60 秒自顶向下排查法（USE 法则）”**：先看整机负载（CPU/内存/IO/网络谁异常）→ 再定位具体异常进程 → 最后下钻到连接、文件句柄和 HTTP 握手耗时。

1. **8 大排障神器的精准分工与组合拳**

| 排障维度 | 核心命令 | 关键指标解读 |
| :--- | :--- | :--- |
| **1. 整机负载与进程资源** | `top -H -p <pid>` / `htop` / `ps aux --sort=-%mem \| head` | 看 `us`（用户态 Python 计算高）、`sy`（内核态锁/切换高）、`wa`（磁盘 IO 等待高）、`RES`（真实物理内存） |
| **2. CPU/内存/上下文切换全景** | `vmstat 1 5` | 看 `r`（就绪队列 > CPU 核数说明 CPU 排队饱和）、`si/so`（发生 Swap 交换会直接把服务拖死）、`cs`（上下文切换暴增） |
| **3. 磁盘 IO 瓶颈** | `iostat -xz 1 5` | 看 `%util`（接近 100% 磁盘打满）、`await`（单次 IO 平均等待毫秒数） |
| **4. 网络端口与 TCP 状态统计** | `ss -tunap` & `ss -s` | 比古老的 `netstat` 快百倍！查监听地址是 `127.0.0.1` 还是 `0.0.0.0`；统计大量 `CLOSE_WAIT`（代码漏关连接）或 `TIME_WAIT`（短连接暴增未复用连接池） |
| **5. 进程打开的文件/Socket 句柄** | `lsof -p <pid>` & `ls /proc/<pid>/fd \| wc -l` | 排查 `Too many open files (EMFILE)` 句柄泄漏（如每次请求新建 `httpx.AsyncClient` 未 `aclose`） |
| **6. HTTP 逐阶段耗时解剖** | `curl -v -w`（自定义时间模板） | 精确拆分 DNS 解析、TCP 建连、TLS 握手、首字节返回（TTFB）与总耗时，一眼分清是网络慢还是后端业务慢 |

2. **两个极高频 TCP 状态异常秒懂**
   - **服务端出现大量 `CLOSE_WAIT`**：对方已经发 FIN 关连接了，但**我们自己的代码迟迟没有调用 `close()`**（典型 Bug：连接池泄漏、忘记 `async with` 关 `httpx` 响应流）。
   - **客户端出现大量 `TIME_WAIT` 导致端口耗尽**：高频向 Redis/DB/下游发短连接请求且没有开启长连接池复用（Keep-Alive）。

**代码：**

```bash
# 1. 一键统计当前机器 TCP 各状态连接数分布（排查连接泄漏/打满神技）
ss -tan | awk 'NR>1 {++S[$1]} END {for (a in S) print a, S[a]}' | sort -k2 -nr

# 2. 精确剖析单个 API 请求在 DNS / TCP / TLS / TTFB 各阶段的耗时
curl -s -o /dev/null -w \
  "dns=%{time_namelookup}s tcp=%{time_connect}s tls=%{time_appconnect}s ttfb=%{time_starttransfer}s total=%{time_total}s code=%{http_code}\n" \
  https://api.example.com/api/v1/orders

# 3. 检查某 Python 进程当前已打开的文件描述符数量 vs 系统上限
ls /proc/<PID>/fd | wc -l && grep "Max open files" /proc/<PID>/limits
```

**追问点：**
- `top` 显示系统 Load Average 飙升到 30（4 核机器），但 CPU 使用率 `us + sy` 只有 10%，可能是什么原因？ → Linux 的 Load Average 不仅统计正在运行和等待 CPU 的进程，还统计处于 **不可中断睡眠态（`D` 状态，通常是等待磁盘 IO 或 NFS 网络存储响应）** 的进程！立刻用 `iostat -xz 1` 和 `ps aux | awk '$8 ~ /D/'` 检查磁盘或存储卷故障。
- 生产精简容器镜像（`slim`/`distroless`）里根本没有 `ss`、`lsof`、`curl` 这些命令，线上紧急排障怎么办？ → ① K8s 用 `kubectl debug -it <pod> --image=nicolaka/netshoot --target=<container>` 挂载自带全套网络排障工具的临时调试容器；② 无外部工具时，直接读 Linux 内核伪文件系统 `/proc/<pid>/fd`、`/proc/<pid>/status`、`/proc/net/tcp` 或用容器自带的 `python -c` 发起探测。

---

### ★ 17. 剧本 1：线上 Python 服务 CPU 飙升 100% 排查全流程怎么做？

**答案要点：**

核心结论：遇到线上 CPU 100% 告警，严格执行 **“止血保可用 → 抓现场火焰图 → 定位代码根因 → 验证修复与加固”** 四步闭环，**切忌一上来直接重启把犯罪现场销毁导致明天同一时间再次雪崩！**

1. **标准 4 步排查剧本**
   - **第 1 步：快速止血（优先恢复用户 SLA，1 分钟内）**
     - 先看监控确认是**单 Pod 异常**（偶发死循环/坏请求）还是**全集群同时飙升**（流量突增/刚发了新版本/缓存穿透）。
     - 若刚发版：直接**秒级回滚镜像**；若为流量洪峰：临时横向扩容 Pod 或网关开启限流降级；若是单 Pod 飙升：**先留 1 个异常 Pod 摘除流量保留现场用于采样**，其余副本重启/扩容顶上。
   - **第 2 步：无侵入抓取现场证据（30 秒）**
     - 登录节点/调试容器执行 `top -H -p <pid>` 确认是单个 Worker 满载还是所有 Worker 均满载。
     - 立即用 **`py-spy top --pid <pid>`** 实时看热点函数，同时跑 **`py-spy record -o cpu.svg --pid <pid> --duration 20 --native`** 留存火焰图，并拉取同一时间窗口的 Access Log 看是哪个 URL 和参数在高频轰炸。
   - **第 3 步：对照 Python CPU 100% 五大经典根因定位**
     1. **正则表达式灾难性回溯（ReDoS）**：某个输入触发了嵌套量词正则（如 `(a+)+$`），单次请求就把单核 CPU 死锁几十秒！火焰图直接停在 `re.search` / `_sre`。
     2. **业务代码死循环或高频空轮询**：`while True:` 中漏写 `await asyncio.sleep()` 或 Redis 订阅异常后死循环疯狂重试，把事件循环跑成 100% 忙等。
     3. **超大对象序列化 / 同步重计算误入主线程**：一次性把 10 万条 ORM 对象喂给 Pydantic `TypeAdapter.dump_json()`、同步跑超大文档切分/正则清洗/bcrypt 高轮次加密。
     4. **循环引用高频触发 GC 抖动**：大量含循环引用的短命大对象导致 Python 分代 GC 频繁 Full Collect（火焰图可见 `collect` / `gc` 占比极高）。
     5. **缓存击穿/热 Key 导致业务反复做重算**（如反复解析大 JSON 配置）。
   - **第 4 步：根治与防御加固**
     - 重写线性正则（或换 `google-re2`）、限制单次请求分页上限与 Payload 大小、CPU 密集任务剥离至独立进程池/Celery、在 CI 中补充性能基准测试。

**代码：**

```bash
# 剧本 1 现场取证三连（摘流保现场后执行）
# 1. 找到 CPU 最高的 Python Worker PID
ps -eo pid,ppid,pcpu,pmem,cmd --sort=-pcpu | grep -E "uvicorn|gunicorn|python" | head -n 10

# 2. 瞬间查看实时最耗 CPU 的 Python 函数（类似 top）
py-spy top --pid <HOT_PID>

# 3. 录制 20 秒火焰图（含 C 扩展栈），下载到本地浏览器打开分析平顶山
py-spy record -o /tmp/cpu_spike.svg --pid <HOT_PID> --duration 20 --native
```

**追问点：**
- 为什么说“发现单台容器 CPU 100% 时，先摘流量再取样，不要直接 kill”？ → 一旦直接重启，触发 100% CPU 的瞬时调用栈和恶意输入上下文全部消失；如果根因是某个用户的特定输入触发 ReDoS 或死循环，客户端重试后会把重启后的新实例再次打死，形成循环宕机。
- 如果 `py-spy` 发现 90% 的 CPU 都花在 `pydantic` 序列化或者 `json.dumps` 上怎么优化？ → ① 路由返回直接用 `ORJSONResponse` 替代标准 `json`（快 5~10 倍）；② 列表接口严控分页上限（`le=100`）并只查必要字段（SQLAlchemy `load_only` / 专用轻量 DTO），避免把 50 个冗余大文本字段全量反序列化后再丢弃。

---

### ★ 18. 剧本 2：容器内存持续上涨与 OOM Killed（Exit Code 137）排查全流程怎么做？

**答案要点：**

核心结论：容器进程突然消失、K8s Pod 状态显示 `OOMKilled` 且退出码为 **`137`**（`128 + 9`，即内核发送 `SIGKILL` 强杀），说明容器总 RSS 内存触碰了 cgroup `memory.limit`。排查核心在于区分 **“真内存泄漏（持续单调锯齿上升）”**、**“瞬时大对象峰值炸裂（如一次导出 50 万行进内存）”** 与 **“多 Worker 并发超配”** 三种模式。

1. **标准 4 步排查剧本**
   - **第 1 步：确认 OOM 证据与增长曲线形态**
     - 查 K8s 事件：`kubectl describe pod <pod>` 看 `Last State: Terminated, Reason: OOMKilled, Exit Code: 137`；或宿主机 `dmesg -T | grep -i -E "oom|killed process"`。
     - 看 Grafana 容器内存监控曲线：
       - **陡峭脉冲瞬间飙升**：典型是某个接口/任务一次性把大文件、大结果集全量读进内存（如 `await result.scalars().all()` 查了 20 万行或读整个 500MB 上传文件到 `bytes`）。
       - **缓慢线性单调上升永不回落**：典型是内存泄漏（全局变量/缓存无淘汰、C 扩展泄漏、未关闭资源引用）。
   - **第 2 步：快速止血（延长存活时间，稳住线上）**
     - 临时适度调大容器内存 `limits` 或减少单容器 Worker 数量（如 4 降为 2、多扩 Pod 副本）。
     - Gunicorn 临时开启 `--max-requests 10000 --max-requests-jitter 1000` 定期温和轮转 Worker 释放慢性泄漏内存，为深度排查争取时间。
   - **第 3 步：精准定位内存吃在哪里（Python 堆 vs C 原生堆）**
     - **检查纯 Python 泄漏**：在灰度/预发节点开启 `tracemalloc`，间隔 10 分钟抓两次快照对比 Diff，或用 `objgraph.show_growth()` 揪出只增不减的对象类型。
     - **检查 C/Rust 扩展原生泄漏**：用 **`memray attach` / `memray run` + `memray flamegraph --leaks`**，直接定位 C 层未释放内存（如 `pandas`/`lxml`/图像/AI Embedding 推理库）。
   - **第 4 步：对照 Python 内存暴涨 6 大高频元凶逐一消除**
     1. **无上限内存字典缓存**：手写全局 `CACHE: dict = {}` 或在实例方法上滥用 `@lru_cache`（记住：`@lru_cache` 挂在类方法上会强引用 `self`，导致整个实例永不释放！应用 `cachetools.TTLCache(maxsize=..., ttl=...)`）。
     2. **ORM 一次性全量加载**：忘记加分页限制或用 `.all()` 代替流式游标 `stream()` / `yield_per(1000)`。
     3. **大文件/大模型响应全量缓冲**：`await file.read()` 读几百 MB 文件进内存，未改为分块流式读写。
     4. **未消费/未关闭的生成器、后台 Task 或长连接状态字典**：WebSocket 断连后未从全局 `connections` dict 中 `pop` 清理。
     5. **循环引用 + `__del__` / 闭包捕获大对象**。
     6. **glibc 内存碎片不归还 OS**：在 Dockerfile 中配置 `LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libjemalloc.so.2` 换用 `jemalloc` 验证显著降低常驻 RSS。

**代码：**

```python
# 线上灰度节点按需触发的轻量 tracemalloc 快照对比诊断代码（仅限内网鉴权管理员调用）
import tracemalloc

_baseline_snapshot: tracemalloc.Snapshot | None = None


def capture_memory_diff(top_n: int = 10) -> list[str]:
    global _baseline_snapshot
    if not tracemalloc.is_tracing():
        tracemalloc.start(25)  # 记录 25 层调用栈
        _baseline_snapshot = tracemalloc.take_snapshot()
        return ["已开启 tracemalloc 基准快照，请在业务运行数分钟后再次调用查看增量 Diff"]

    current = tracemalloc.take_snapshot()
    stats = current.compare_to(_baseline_snapshot, "lineno")  # type: ignore[arg-type]
    _baseline_snapshot = current
    return [str(stat) for stat in stats[:top_n]]
```

**追问点：**
- 为什么说在类的普通方法上写 `@functools.lru_cache` 是 Python 经典内存泄漏陷阱？ → 因为 `lru_cache` 的缓存 Key 包含第一个参数 `self`，全局函数对象一直强引用着所有调用过该方法的实例 `self`，导致这些对象永远无法被引用计数回收，直到缓存满或进程结束！解法是缓存静态函数/纯函数，或用 `cachetools` 在实例自身 `__init__` 里维护私有缓存。
- `docker stats` 看到的内存使用量包含 Linux Page Cache（文件缓存）吗？容器会不会因为 Page Cache 涨高而被 OOM Kill？ → 早期 cgroup v1 的 `memory.usage_in_bytes` 含 Cache，但内核在真正触发 OOM 前会先主动回收可回收的 Page Cache，只有当 **匿名内存（RSS / `working_set`）+ 不可回收内核内存** 超过 limit 时才会触发 OOM Kill；因此在 Grafana 监控内存水位时应盯紧 `container_memory_working_set_bytes` 指标。

---

### ★ 19. 剧本 3：接口响应时间 RT 突然毛刺或超时（慢 SQL / 锁等待 / 事件循环同步阻塞 / 下游超时）如何排查？

**答案要点：**

核心结论：线上接口 P99 突然从 80ms 飙升到 5000ms 甚至报 504 Gateway Timeout，**本质只有四大方向：数据库慢/锁等待、Python 事件循环被同步阻塞、下游外部 API 拖慢、或底层资源（CPU 限流/连接池/GC）排队**。最快破案路径是 **先看全链路 Trace 瀑布图切分责任归属（哪一跳慢）→ 再下钻对应根因**。

1. **四大常见病因与精准识别特征**

| 病因类型 | 典型监控/日志现象 | 精准排查手段 | 根治方案 |
| :--- | :--- | :--- | :--- |
| **1. 慢 SQL / 缺失索引 / 执行计划突变** | 仅特定接口慢；OTel DB Span 耗时占 95%+；DB CPU 飙升 | 查 DB 慢查询日志 + `EXPLAIN (ANALYZE, BUFFERS)` 看是否全表扫描（Seq Scan / `type=ALL`） | 补联合索引、避免函数包裹索引列、解决深分页（改游标分页）、定期 `ANALYZE` 更新统计信息 |
| **2. 数据库行锁 / 表锁等待** | 接口平时 20ms，并发一高就偶发卡住 5s~30s 甚至死锁报错 | Postgres 查 `pg_stat_activity`（`wait_event_type='Lock'`）；MySQL 查 `performance_schema.data_lock_waits` / `SHOW ENGINE INNODB STATUS` | 严禁事务内调用外部 HTTP/LLM！缩小事务粒度、统一加锁顺序防死锁、加 `lock_timeout` |
| **3. 事件循环被同步代码阻塞** | **牵连效应明显！** 甚至最简单的 `/healthz/live` 和所有不相关的快接口同时出现毛刺 | 开启事件循环阻塞监控（Loop Lag 指标）；用 `py-spy dump` 抓主线程正在跑的同步调用（如 `requests.get`、同步驱动、大正则、大 PDF 解析） | 全部改用真异步驱动（`asyncpg`/`httpx`）；无法异步化的同步函数套 `await asyncio.to_thread()` 或丢进 Celery |
| **4. 下游第三方 / LLM / Redis 慢或大 Key** | OTel HTTP/Redis Span 拉长；伴随超时重试放大延迟 | 检查下游响应耗时；Redis 用 `SLOWLOG GET 20` 和 `--bigkeys` 查是否有人执行了 `KEYS *` 或读取 10MB 大 Hash | 下游调用必设严格分层超时（Connect 2s / Read 5s）+ 熔断降级 + 限制重试次数；拆分 Redis 大 Key |

2. **特别容易被忽视的隐蔽毛刺元凶：K8s CPU Throttling**
   - 如果接口纯 CPU 计算并不重，但在 Grafana 里发现 `container_cpu_cfs_throttled_periods_total` 飙高，说明容器 `cpu.limits` 配得太小（如 0.5 核），Linux CFS 周期性暂停容器进程 50~100ms 导致所有接口出现规律性 P99 毛刺！调大或合理规划 CPU Limit 立竿见影。

**代码：**

```sql
-- PostgreSQL 1 秒揪出当前正在阻塞其他查询的“罪魁祸首长事务”
SELECT
    blocked.pid AS blocked_pid,
    blocked.query AS blocked_query,
    blocking.pid AS blocking_pid,
    blocking.state AS blocking_state,
    now() - blocking.xact_start AS tx_duration,
    blocking.query AS blocking_query
FROM pg_stat_activity blocked
JOIN pg_stat_activity blocking
  ON blocking.pid = ANY(pg_blocking_pids(blocked.pid));
```

```sql
-- MySQL 8 排查当前长事务与锁等待
SELECT trx_id, trx_state, trx_started, trx_mysql_thread_id, trx_query
FROM information_schema.innodb_trx
ORDER BY trx_started ASC;
```

**追问点：**
- 为什么“在数据库事务块 `async with session.begin():` 里调用了一个外部支付或 LLM HTTP 接口”是线上最惨烈的性能炸弹？ → 一旦外部接口慢了 10 秒，这条数据库连接和它持有的行锁（`FOR UPDATE`）就会死死占着 10 秒不放；并发稍高，瞬间把整个连接池耗光并阻塞所有并发更新同一行数据的请求，引发全站雪崩！事务内必须**只做纯 DB 读写**，外部 IO 全部移到事务外（配合状态机/发件箱保证最终一致）。
- 怎么区分一个慢请求是“慢在 Nginx 排队等待后端”还是“慢在 FastAPI 内部代码”？ → 对比 Nginx Access Log 里的 `$request_time`（总耗时，含客户端慢网传输）与 `$upstream_response_time`（后端实际处理耗时），以及 FastAPI 中间件记录的 `duration_ms`：若 `$upstream_response_time` 远大于 FastAPI 内部耗时，说明请求卡在了后端 Worker 队列排队等待 Accept（并发满载或事件循环阻塞）。

---

### ★ 20. 剧本 4：数据库连接池打满报错 `QueuePool limit reached` 如何快速止血与根治？

**答案要点：**

核心结论：SQLAlchemy 报错 `TimeoutError: QueuePool limit of size 20 overflow 10 reached, connection timed out, timeout 30.00` 的本质就一句话：**“借出连接的速率 × 单次连接平均持有时长 > 连接池容量”**。千万不要无脑把 `pool_size` 从 20 改成 200（那样会把数据库本体瞬间打挂！），必须先查清是 **连接泄漏（借了不还）**、**慢查询/事务内调外部 IO（借得太久）** 还是 **真实并发超出单机预算**。

1. **标准 4 步止血与根治流程**
   - **第 1 步：紧急止血（30 秒）**
     - 登录数据库查连接状态分布：
       - PostgreSQL：`SELECT state, count(*) FROM pg_stat_activity GROUP BY state;`
       - 若出现大量 **`idle in transaction`**（事务开了不提交，占着连接发呆）或长达数十秒的异常慢查询，优先 `SELECT pg_terminate_backend(pid)`（MySQL 用 `KILL <id>`）精准杀掉异常长连接，同时在网关对非核心/异常流量做临时限流。
       - 确认数据库 `max_connections` 水位，如确定是连接泄漏且已耗尽，灰度滚动重启受影响 Pod 先恢复服务。
   - **第 2 步：定位五大高频根因**
     1. **流式响应（SSE / `StreamingResponse`）与 `Depends(get_db)` 联用的隐形杀手（FastAPI 排名第一大坑！）**：路由通过 `Depends(get_db)` 拿了 DB Session，在查完数据后 `return StreamingResponse(llm_stream())`——FastAPI 的 `yield` 依赖默认直到 **整个 60 秒的 SSE 流彻底发完才会执行关闭归还连接**！100 个用户同时 AI 对话，100 条数据库连接全部白白占着发呆，连接池瞬间打满！
     2. **事务内调用外部 HTTP / LLM / 同步睡眠**：外部接口超时 15 秒，连接被白白攥住 15 秒。
     3. **手动创建 Session 忘记关闭或异常未 `rollback`**：没用 `async with session_factory() as session:` 上下文管理器。
     4. **慢 SQL / 缺索引 / 锁等待**：单条 SQL 从 5ms 退化到 5s，连接周转率暴跌 1000 倍。
     5. **多 Pod × 多 Worker 连接数超配 + 僵尸连接**：数据库连接被中间件防火墙静默断开但池子不知道（未配 `pool_pre_ping=True` 与 `pool_recycle`）。
   - **第 3 步：代码与架构层面彻底根治**
     - **SSE/长连接接口绝不用路由级 `Depends(get_db)` 贯穿全程**，改为在查库代码块内用局部 `async with session_factory() as session:` 查完立即释放连接，再开始流式输出！
     - 合理配置引擎防线参数：`pool_pre_ping=True`、`pool_recycle=1800`、`pool_timeout=10`（快速失败比傻等 30 秒更保护系统）、数据库侧强制配 `statement_timeout=10s` 和 `idle_in_transaction_session_timeout=15s`。
     - 高并发微服务集群在应用与 PostgreSQL 之间引入 **PgBouncer（Transaction Pooling 事务级连接池复用）**，将 1000 个应用逻辑连接收敛为 50 个真实物理 DB 连接！

**代码：**

```python
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

# 生产级 AsyncEngine 黄金防线配置
def create_prod_engine(dsn: str) -> AsyncEngine:
    return create_async_engine(
        dsn,
        pool_size=10,              # 按 Pod数 × Worker数 × (pool_size + max_overflow) < DB max_connections * 0.8 倒推
        max_overflow=10,
        pool_timeout=10,           # 10 秒拿不到连接即快速报错 503，防止雪崩排队
        pool_recycle=1800,         # 30 分钟主动回收重建连接，防云防火墙静默断连
        pool_pre_ping=True,        # 借出前轻量探活，避免拿到已断开的死连接
        connect_args={
            "server_settings": {
                "statement_timeout": "10000",                    # 单条 SQL 超过 10s 自动中断
                "idle_in_transaction_session_timeout": "15000",  # 事务空闲超过 15s 自动强杀防占坑
            }
        },
    )


# 正确姿势：SSE 流式接口中手动缩短 DB Session 作用域，绝不占着连接等 LLM 流式输出！
@app.post("/api/v1/rag/stream")
async def rag_stream(query: str, request: Request):
    # 1. 极短生命周期：查完权限与上下文立刻归还连接到池子
    async with request.app.state.session_factory() as session:
        context = await fetch_kb_context(session, query)

    # 2. 此时已零数据库连接占用，安心执行 30 秒的 SSE 流式生成
    return StreamingResponse(stream_llm_answer(context, query), media_type="text/event-stream")
```

**追问点：**
- 为什么把 `pool_size` 调得极大（比如单进程设 200）反而会让数据库性能暴跌？ → PostgreSQL 每个连接是一个独立 OS 进程、MySQL 每个连接是独立线程，过多活跃并发连接会导致严重的 CPU 上下文切换、内存暴涨与锁竞争（著名的“连接数过多导致吞吐下降拐点”）；最佳实践是数据库物理活跃连接数控制在 `CPU 核数 × 2 ~ 4` 左右，外层用 PgBouncer 排队复用。
- SQLAlchemy 配合 PgBouncer `transaction` 模式时，为什么 `asyncpg` 经常报 `DuplicatePreparedStatementError`？ → 因为 `asyncpg` 默认开启连接级 Prepared Statement 缓存，而在 PgBouncer 事务池模式下，同一客户端连接连续两条 SQL 可能被路由到不同的后端物理连接导致缓存错乱；必须设置 `connect_args={"statement_cache_size": 0}` 关闭预处理语句缓存。

---

### ★ 21. 剧本 5：容器网络不通与端口绑定 `127.0.0.1` vs `0.0.0.0` 五跳排查法怎么走？

**答案要点：**

核心结论：容器部署后访问报 `Connection refused`、`502 Bad Gateway` 或 `Timeout`，90% 以上都逃不出 **五跳物理/逻辑路径** 中的某一环：`客户端/浏览器 → 宿主机防火墙/云安全组 → Nginx/Docker 端口映射 → 容器内部监听地址 → 容器间 DNS 与跨网段连通性`。严格按 **由内向外（或由外向内）五跳排查法**，3 分钟必定位！

1. **高频第一杀手：`127.0.0.1` vs `0.0.0.0` 原理秒懂**
   - 容器有自己独立的 Network Namespace（独立回环网卡 `lo` 和虚拟网卡 `eth0`）。
   - Uvicorn 默认 `--host 127.0.0.1`，意味着进程**只监听容器内部的回环网卡 `lo`**！此时在容器内部 `curl 127.0.0.1:8000` 是通的，但从宿主机通过 `-p 8000:8000` 或从同网段 Nginx 容器访问 `http://api:8000`（流量进容器 `eth0`）会被内核直接拒绝（`Connection reset` / `502`）！
   - **铁律**：容器内运行的 Web 服务**必须绑定 `0.0.0.0`**（监听容器内所有网卡）；对外暴露控制交给 Docker `ports: ["127.0.0.1:8000:8000"]` 或安全组。

2. **容器网络不通五跳排查清单（按序逐跳验证，定位到第一个不通的环节即为故障点）**

| 跳数 | 验证点 | 验证命令 | 典型故障根因 |
| :--- | :--- | :--- | :--- |
| **第 1 跳：容器内部进程与监听地址** | 进程活着吗？监听的是 `0.0.0.0:8000` 还是 `127.0.0.1:8000`？ | `docker exec <c> ss -tlnp`（或看 `/proc/net/tcp`）+ 容器内探测 `127.0.0.1:8000/healthz` | 进程崩溃重启中（看 `docker logs`）；Uvicorn 漏传 `--host 0.0.0.0` |
| **第 2 跳：同 Docker 网络容器间互通与 DNS** | Nginx 容器能解析 `api` 域名并连上 `api:8000` 吗？ | `docker exec nginx curl -v http://api:8000/healthz` | 两个容器不在同一个自定义 `bridge` 网络（默认 `bridge` 不支持服务名 DNS 解析！）；或使用了 `localhost` 连另一个容器 |
| **第 3 跳：宿主机映射端口** | 宿主机本机能否访问映射端口？ | 宿主机执行 `curl -v http://127.0.0.1:8000/healthz` & `docker port <c>` | `ports` 映射写反（宿主机:容器）、宿主机端口被占用、容器启动后未暴露对应端口 |
| **第 4 跳：宿主机防火墙与云安全组** | 外部机器能否 TCP 三次握手通达宿主机 IP:Port？ | 外网机器执行 `nc -zv <公网IP> 443` 或 `telnet` | 阿里云/AWS 安全组未放行、宿主机 `firewalld`/`iptables` 拦截、Nginx `listen` 配置错误 |
| **第 5 跳：应用层代理配置（Nginx/Ingress）** | TCP 通了但返回 502 / 504 / 404？ | 看 Nginx `error.log` + `curl -v` 响应头 | `proxy_pass` 尾部斜杠 `/` 导致路径被吞变 404；上游超时 `proxy_read_timeout` 默认 60s 截断长 SSE 请求；SSL/CORS 配置问题 |

**代码：**

```bash
# 容器网络五跳快速诊断命令集
# Jump 1: 检查容器是否正常运行及监听地址（0.0.0.0:8000 才允许外部流入）
docker ps -a --filter "name=order-api"
docker exec order-api python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/healthz/live').read())"

# Jump 2: 核对容器挂载的 Docker 网络（必须同属一个自定义 bridge 网络才能用服务名互通）
docker inspect -f '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}={{$v.IPAddress}} {{end}}' order-api nginx

# Jump 3 & 4: 在容器内测试连外部数据库/下游端口是否 TCP 可达（无需装 nc/telnet）
docker exec order-api python -c "import socket; s=socket.create_connection(('postgres', 5432), timeout=3); print('TCP OK'); s.close()"
```

**追问点：**
- 为什么在容器里的 FastAPI 去连宿主机本机运行的 MySQL/Redis 时，填 `localhost:3306` 总是 `Connection refused`？ → 容器内的 `localhost` 指向的是**容器自己**，不是宿主机！本地开发桌面版 Docker 可用 `host.docker.internal`，Linux 宿主机需在 Compose 中加 `extra_hosts: ["host.docker.internal:host-gateway"]` 并确保宿主机服务未仅绑定 `127.0.0.1`。
- Nginx 反向代理给 FastAPI SSE 流式接口（AI 问答打字机效果），网络全通但前端卡住 15 秒最后一次性弹出全部文字，是什么原因？ → Nginx 默认开启了 `proxy_buffering on;` 会把后端分块输出缓存满缓冲区才发给浏览器！必须在 SSE 路由的 Nginx `location` 中显式配置 `proxy_buffering off; proxy_cache off; proxy_http_version 1.1; proxy_set_header Connection "";` 并在 FastAPI 响应头加 `X-Accel-Buffering: no`。

---

### 22. 剧本 6：全链路压测实战与瓶颈定位：如何用 Locust / k6 设计真实压测模型并找准系统拐点？

**答案要点：**

核心结论：没有经过压测评估容量的架构设计都是“纸上谈兵”。压测的真正目标不是把 QPS 刷得越高越好，而是 **在贴近真实生产流量分布的模型下，找到系统的性能拐点（RT 陡增 / 错误率破线点），定位第一瓶颈短板并确立单机承载水位线（如 4C4G 稳态承载 600 QPS、P99 < 150ms）**。

1. **工具选型：Locust vs k6**

| 维度 | Locust（Python 生态首选） | k6（Grafana 出品，Go 引擎 + JS 脚本） |
| :--- | :--- | :--- |
| **优势** | 纯 Python 编写，可直接复用后端签名逻辑/Pydantic 模型；自带直观 Web UI 实时调并发 | Go 原生单机轻松打数万并发（资源极省）；原生内置 Thresholds CI 门禁与 Prometheus/Grafana 导出 |
| **适用场景** | 复杂多步骤业务状态流转、Python 团队快速上手 | 超高并发网关压测、CI 自动化性能回归门禁 |

2. **设计高可信压测模型的 5 条黄金法则（避开“假压测”）**
   - **禁止只压单个固定 ID（缓存命中 100% 假象）**：必须准备 10 万+ 真实量级测试底表数据，按真实二八分布（20% 热 Key + 80% 随机冷 Key）发压，才能测出真实的 DB 索引与缓存穿透表现。
   - **配置真实读写混合比例与思考时间（Think Time）**：如 70% 浏览列表 + 20% 查详情 + 10% 下单写库，并设置真实分布的请求间隔，而不是无脑单接口死循环。
   - **阶梯加压（Ramp-up）找三大拐点**：从 50 → 100 → 200 → 500 → 1000 虚拟用户逐步爬坡，每阶梯稳态压 3 分钟，观察：
     1. **最佳性能点**：吞吐线性上升，P99 稳定低位。
     2. **拐点（Knee Point）**：吞吐增长停滞，但 P99 耗时开始指数级飙升（说明开始排队饱和）。
     3. **崩溃点**：5xx 错误率飙升、连接池超时、OOM。
   - **压测机自身不能成为瓶颈**：务必同时监控发压机 CPU/端口数，别把压测机打满了误以为被测服务到顶了！
   - **压测期间全链路监控联动**：同屏盯住 4 张图——应用 CPU/内存/Event Loop Lag、DB CPU/连接数/慢查询、Redis CPU/带宽、接口 P95/P99 与错误率；**谁先打满到 80%+，谁就是当前第一瓶颈**，修完再复测验证。

**代码：**

```python
# locustfile.py：模拟真实读写混合流量模型（70% 读列表 / 20% 读详情 / 10% 创建订单）
import random
from locust import HttpUser, between, task


class OrderPlatformUser(HttpUser):
    wait_time = between(0.5, 2.0)  # 模拟真实用户思考停顿

    def on_start(self) -> None:
        # 模拟登录并携带 JWT（或从预生成 Token 池随机抽取避免单账号锁冲突）
        self.user_id = random.randint(1, 50_000)
        self.headers = {"Authorization": f"Bearer test-token-{self.user_id}"}

    @task(7)
    def list_products(self) -> None:
        page = random.randint(1, 20)
        self.client.get(f"/api/v1/products?page={page}&page_size=20", name="/api/v1/products")

    @task(2)
    def get_product_detail(self) -> None:
        # 二八分布：80% 流量命中前 200 个热门商品，20% 命中长尾商品
        pid = random.randint(1, 200) if random.random() < 0.8 else random.randint(201, 50_000)
        self.client.get(f"/api/v1/products/{pid}", name="/api/v1/products/[id]")

    @task(1)
    def create_order(self) -> None:
        with self.client.post(
            "/api/v1/orders",
            json={"product_id": random.randint(1, 500), "qty": 1},
            headers=self.headers,
            catch_response=True,
        ) as resp:
            if resp.status_code not in (200, 201, 409):  # 409 库存不足属正常业务保护
                resp.failure(f"非预期状态码: {resp.status_code}")
```

**追问点：**
- 线上压测（生产全链路压测）如何保证压测数据不污染真实用户账单、不触发真实扣款与发短信？ → 通过在请求头注入全局影子流量标记（如 `X-Stress-Test: 1`）并随全链路 `ContextVar` 透传：数据层路由到**影子库/影子表**和独立 Redis 前缀，外部支付/短信/LLM 网关识别到影子标记直接走 Mock 桩返回（模拟真实延迟分布），彻底隔离生产资金与数据。
- 单机压测一个 FastAPI 接口已经到了 2000 QPS，CPU 打满 100%，但 DB 压力只有 15%，下一步怎么优化？ → 说明瓶颈完全在 Python 应用层 CPU（而非 IO/DB）；立刻上 `py-spy` 看火焰图：通常优化路径是替换 `ORJSONResponse`、优化热点 Pydantic 大列表校验（或只做核心字段构造）、开启 `uvloop`/`httptools`、对高频热响应在网关/Nginx 层加短 TTL 微缓存，最后再横向扩容 Pod。

---

### 23. Python 事件循环阻塞检测与治理：如何在线上自动捕获耗时超过 100ms 的同步阻塞调用？

**答案要点：**

核心结论：FastAPI 异步架构最大的隐形阿喀琉斯之踵是 **“某位同学在 `async def` 里不小心调了一个同步阻塞库（如 `requests`、同步 `pymysql`、`boto3` 上传、大文件压缩或复杂正则）”**。因为单个 Worker 只有一个主事件循环线程，只要被同步卡住 500ms，该 Worker 上正在并发服务的其他 1000 个请求全部跟着白白冻住 500ms！线上必须建立 **“开发期防呆 + 运行期主动监测 Loop Lag + 慢回调精准告警”** 三道防线。

1. **如何在线上极低开销地监测事件循环是否被阻塞（Event Loop Lag）？**
   - **原理（心跳漂移检测）**：在 `lifespan` 启动一个极轻量的后台守护协程，每隔固定间隔（如 `interval = 0.1s`）记录高精度单调时钟 `t0 = loop.time()`，执行 `await asyncio.sleep(0.1)` 后记录 `t1 = loop.time()`。
   - 如果事件循环畅通，实际耗时 `t1 - t0` 约等于 `0.101s`（漂移 `lag ≈ 1ms`）；如果某同步函数霸占了事件循环 `600ms`，那么 `lag = (t1 - t0) - 0.1` 会瞬间跳升到 `0.6s`！
   - 将 `lag` 实时上报 Prometheus `Histogram`/`Gauge` 指标 `asyncio_event_loop_lag_seconds`，一旦 P99 漂移超过 `100ms` 立即触发告警。
2. **如何精准抓出究竟是哪行代码阻塞了事件循环？**
   - **测试/预发环境**：启动时开启 Python 调试模式 `PYTHONASYNCIODEBUG=1` 并设 `loop.slow_callback_duration = 0.1`，Python 标准库会自动在日志里警告打印超过 100ms 的慢协程名和文件行号！
   - **开发/CI 静态拦截**：开启 Ruff `ASYNC` 规则集，同时引入 `blockbuster` 测试插件（在 `pytest` 跑异步集成测试时自动 Hook `socket`/`time.sleep`/`os.open`，一旦发现事件循环内出现同步阻塞调用直接让测试失败报错！）。
   - **生产无侵入定位**：Loop Lag 告警触发时，用 `py-spy record --idle` 或监控线程在检测到卡顿瞬间抓取主线程 `sys._current_frames()` 堆栈打印到日志。

**代码：**

```python
import asyncio
import logging
from prometheus_client import Histogram

logger = logging.getLogger(__name__)
EVENT_LOOP_LAG = Histogram(
    "asyncio_event_loop_lag_seconds",
    "FastAPI 事件循环调度延迟（用于捕获同步阻塞）",
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5),
)


async def monitor_event_loop_lag(interval: float = 0.1, warn_threshold: float = 0.15) -> None:
    """在 FastAPI lifespan 中作为后台 Task 启动，近零开销监控主循环卡顿"""
    loop = asyncio.get_running_loop()
    while True:
        start = loop.time()
        await asyncio.sleep(interval)
        lag = max(0.0, (loop.time() - start) - interval)
        EVENT_LOOP_LAG.observe(lag)
        if lag >= warn_threshold:
            logger.warning("event_loop_blocked_detected", extra={"lag_seconds": round(lag, 3)})
```

**追问点：**
- FastAPI 中定义一个同步普通路由 `def sync_endpoint():` 和在异步路由 `async def async_endpoint():` 里调同步阻塞代码，有什么本质区别？ → FastAPI 会自动把普通 `def` 路由丢到 AnyIO 线程池（默认 40 线程）中执行，**不会阻塞主事件循环**（但线程池满 40 后会排队）；而在 `async def` 路由中直接调用同步阻塞代码则会**直接在主事件循环线程里运行**，瞬间卡死整个 Worker 的所有并发请求！
- 如果必须调用一个只有同步版本的第三方 SDK（如 `boto3` 或某个 PDF 库），在 `async def` 中怎么安全调用？ → 轻量短耗时 IO/计算使用 `await asyncio.to_thread(sync_func, arg1)` 卸载到线程池；如果是重 CPU 计算（受 GIL 限制会拖慢线程池）或长耗时任务，必须丢进 `ProcessPoolExecutor` 或独立 Celery 异步队列执行。

---

### 24. 线上故障复盘（Postmortem）与 SLO/错误预算治理：如何避免同类故障二次发生？

**答案要点：**

核心结论：中高级后端工程师与初级开发的分水岭，不仅在于“修 Bug 快”，更在于 **“能把一次线上故障转化为整个系统与团队的永久免疫力”**。业界公认的工程文化是 **无指责复盘（Blameless Postmortem）+ 量化 SLO/错误预算（Error Budget）驱动稳定性投入**。

1. **高质量 Blameless Postmortem（故障复盘文档）必含 6 大模块**
   - **故障摘要与定级（P0~P3）**：影响时长、影响用户比例、核心业务损失（如多少笔订单受影响）。
   - **精确时间线（Timeline）**：`故障发生 → 告警触达（MTTD） → 定位根因 → 止血恢复（MTTR）` 精确到分钟，明确暴露出是“监控盲区发现太晚”还是“缺少一键回滚止血太慢”。
   - **5 Whys 根因深挖**：绝不停留在“某开发粗心少写了一行 `where`”这种甩锅结论上，而是追问系统缺陷：“为什么少写一行能过 Code Review？为什么 CI 集成测试没拦住？为什么灰度 5% 时监控没自动回滚？”。
   - **做得好的地方 & 暴露的短板**：客观记录应急响应中起作用的手段（如全链路 TraceId 5 分钟锁定慢 SQL）。
   - **可落地 Action Items（强制带 Owner 与截止日期 DDL）**：拆解为三类改进——**监控告警补齐、自动化测试/静态检查门禁防复发、架构级容错加固（限流/熔断/降级）**，并纳入下周迭代跟踪闭环。
2. **SLI / SLO / Error Budget（错误预算）实战逻辑**
   - **SLI（服务质量指标）**：客观观测值，如“核心下单接口成功（非 5xx）且耗时 < 500ms 的请求占比”。
   - **SLO（内部质量目标）**：如月度可用性 **99.9%**（每月允许不可用时间 / 错误预算为 **43.2 分钟**，或每 10 万请求允许 100 次失败）。
   - **错误预算治理价值**：完美解决“产品要狂发新需求”与“研发要重构保稳定”的永恒矛盾——只要错误预算还充裕，全速推进业务迭代；一旦本月故障烧光了错误预算，自动触发**发布冻结期**，全员优先级切换为修稳定性债、补监控与压测，直到系统重新健康。

**代码：**

```markdown
# 生产故障复盘模板（Blameless Postmortem）
- **故障编号 / 等级**：INC-2026-042（P1 核心接口不可用 14 分钟）
- **故障时间线**：
  - 14:02 发版 `order-api:sha-8b2f1c`（新增 SSE 聊天接口）
  - 14:05 告警触发：`order-api` 5xx 率突破 5%，日志出现 `QueuePool limit reached`
  - 14:08 确认由新发版引起，执行 `kubectl rollout undo` 止血
  - 14:16 全部 Pod 回滚完成，错误率归零，总影响 14 分钟
- **根因分析（5 Whys）**：
  - 直接原因：新 SSE 路由使用 `Depends(get_db)` 导致 60s 流式响应期间一直霸占数据库连接。
  - 系统原因：缺少流式接口连接池专项压测；DB 连接池水位告警阈值（95%）偏高且未对 SSE 路由做静态检查约束。
- **改进 Action Items**：
  1. [架构] 重构 SSE 路由，DB 查询改为局部 `async with` 查完即释放（Owner: 张三, DDL: 04-18）
  2. [门禁] 在 `pyproject.toml`/自定义单测检查 `StreamingResponse` 路由禁止声明 `DBSessionDep`（Owner: 李四, DDL: 04-20）
  3. [监控] 新增 `db_pool_checked_out / pool_total > 75%` 预警，数据库开启 `idle_in_transaction_session_timeout=15s`（Owner: 王五, DDL: 04-19）
```

**追问点：**
- 为什么强调 **99.9%** 而不是盲目承诺 **99.999%（五个九）**？ → 四个九到五个九（全年停机不超过 5 分钟）需要跨区域多活、混沌工程、硬件冗余等指数级暴涨的研发和云成本，远超普通业务收益；SLO 应当围绕用户真正感知的容忍底线设定，且通常比对外合同 SLA（如 99.5%）更严格一档留出缓冲余量。
- 面试官问“讲一个你处理过的最棘手的线上故障”怎么答最高分？ → 使用 **STAR + 量化指标法**：简述业务背景与故障现象（Impact）→ 重点展现**先止血再定位**的冷静思路和具体排障工具链（如 `py-spy`/OTel/慢 SQL/连接池状态）→ 点明硬核底层根因 → 最后落脚到**系统性防复发加固（监控+门禁+架构改造）**，展现中高级工程师的全局工程素养。

---

## 本模块速记清单

1. **生产 Dockerfile 黄金法则**：`python:3.12-slim` 多阶段构建（避开 Alpine `musl` 编译坑）+ `uv sync --frozen --no-dev` 先依赖后源码命中缓存 + 非 root 用户 + `exec` 数组形式 `CMD` 确保 PID 1 收到 `SIGTERM`。
2. **不可变镜像与 Compose 避坑**：生产必须按 Git SHA 打不可变镜像，绝不挂载宿主机代码；改 `.env` 后 `docker compose restart` 不生效，必须 `up -d --force-recreate`；必配 `json-file` 日志轮转防写满磁盘。
3. **Worker 与连接池乘法预算**：纯异步 IO 配 `C ~ C+1` 个 Worker（K8s 推荐单 Pod 单 Uvicorn 横向扩副本）；牢记 `Pod 数 × Worker 数 × (pool_size + max_overflow) < DB max_connections × 0.8`。
4. **优雅停机四环配合**：K8s `preStop: sleep 5` 等摘流 → `SIGTERM` 直达 PID 1 → Uvicorn 排空在途请求（SSE 监听 `shutdown_event` 主动收尾）→ `lifespan` 关闭 DB/Redis 连接池并刷完异步日志队列。
5. **零停机 DB 变更铁律**：严格遵循 **Expand-and-Contract（先扩双写 → 后台回填 → 确认无旧流量再收缩删列）**，加索引用 `CONCURRENTLY` / `INPLACE`，确保应用回滚无需回滚数据库。
6. **K8s 探针防雪崩**：Liveness 只查进程与事件循环是否存活（纯内存 `async def` 200），**绝不查 DB/Redis**；Readiness 负责摘流；Startup 兜底慢启动。
7. **可观测性三大支柱**：`structlog` + `QueueHandler` 异步 JSON 日志输出 `stdout`；纯 ASGI 中间件 + `ContextVar` 实现全链路 `TraceId`（含 Celery Header）透传；Prometheus 避开高基数 Label 与多进程聚合坑；OTel 尾部采样 100% 保留慢请求与 5xx。
8. **Python 性能剖析利器**：线上低开销查 CPU 热点与卡死用 **`py-spy`**（火焰图 + `dump`）；抓纯 Python 泄漏用 `tracemalloc`/`objgraph`；抓 C/Rust 扩展原生堆泄漏必用 **`memray --leaks`**。
9. **线上 6 大排障核心铁律**：先止血保现场再分析；CPU 100% 看火焰图防 ReDoS/死循环；Exit Code 137 查 OOM 区分脉冲大对象与慢性泄漏；连接池打满重点查 **SSE + `Depends(get_db)` 占坑** 与事务内调外部 IO；容器网络不通先查是否绑定了 `0.0.0.0` 再走五跳排查。
