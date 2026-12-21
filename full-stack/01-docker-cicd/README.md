# Module 01：Docker + Python 镜像 + GitLab CI/CD 实战

> **模块目标**：彻底吃透公司 CI/CD 培训涉及的全链路——能独立在 `gpu1`（例如 `/data/apps/dev/medical-kg_dev/`）安全启停服务、看懂/改写 `docker-compose.yml` 与 `.gitlab-ci.yml`、分清「环境镜像 vs 完整镜像」与 Python 依赖下载方案，并具备 **5 跳服务可达性与日志/网络独立排障**能力。
>
> **节奏说明**：无时间限制，按原子块推进。每晚 **45 分钟标准档**或 **10 分钟保底档**均可推进一小步。

---

## 1. 上班急救入口（不想从头学，先救火）

如果现在人在公司服务器 `gpu1` 上急着启停服务、看日志、查接口通不通：

- 直接打开 **[`00-mental-model-and-cheatsheet.md`](00-mental-model-and-cheatsheet.md)**（全命令可直接复制，含防误删数据红线警示）。
- 遇到报错或看不懂配置：打开 **[`ai-coach-prompts.md`](ai-coach-prompts.md)**，发暗号 **`排障`** 或 **`读YAML`**。

---

## 2. 阶段地图（100% 对应你的培训笔记痛点）

| 阶段 | 文件入口 | 专治笔记里的哪个痛点 | 预计 45m 原子块 | 完成打卡 |
| :---: | :--- | :--- | :---: | :---: |
| **Stage 0** | [`00-mental-model-and-cheatsheet.md`](00-mental-model-and-cheatsheet.md) | 概念打架、忘命令、不敢在 `gpu1` 敲回车 | 1 块 | `[ ]` |
| **Stage 1** | [`01-docker-compose-lifecycle.md`](01-docker-compose-lifecycle.md) | **为什么用 `docker compose down` 不用 `docker restart`？** Compose 怎么管配置、挂载、GPU 与权限 | 2 块 | `[ ]` |
| **Stage 2** | [`02-python-image-and-deps.md`](02-python-image-and-deps.md) | **镜像里只有环境（代码挂载 vs 完整镜像）？Python 那么多下载方式怎么选？** 缓存、国内源、离线包、大模型挂载 | 2 块 | `[ ]` |
| **Stage 3** | [`03-logs-network-reachability.md`](03-logs-network-reachability.md) | **怎么看日志（`-v`/挂载日志/无输出）？怎么观察服务是否可达？** 网络、端口、`127.0.0.1` 陷阱、OOM 137 排障 | 2–3 块 | `[ ]` |
| **Stage 4** | [`04-gitlab-cicd-runner.md`](04-gitlab-cicd-runner.md) | **GitLab Server → Runner → `gpu1` 到底怎么串起来的？** Shell/Docker Executor、`.gitlab-ci.yml` 逐行拆解、回滚 | 2 块 | `[ ]` |

---

## 3. 配套沙箱、私教与复盘

- **安全本地实验沙箱（不动 `gpu1` 随便造）**：[`labs/README.md`](labs/README.md)
  - `lab1-restart-vs-down`：5 分钟亲眼验证改 `.env` 后 `docker restart` 无效、而 `down && up -d` 生效。
  - `lab2-python-packaging`：同一份 Python 服务，对比「仅环境镜像 + 代码挂载」与 `pip` 缓存 / `uv` / `micromamba` 4 种 Dockerfile。
  - `lab3-broken-network-logs`：内置 **4 个真实高频 Bug** 的故障靶场（端口、绑定地址、容器 DNS、Python 日志缓冲）。
  - `lab4-gitlab-ci-templates`：两套带逐行中文注释的公司级 `.gitlab-ci.yml` 范本（Shell Runner 环境挂载流 & Registry 不可变镜像流）。
- **AI DevOps 私教提示词**：[`ai-coach-prompts.md`](ai-coach-prompts.md)（支持 `排障` / `读YAML` / `盲测 U1–U4` / `演练` / `保底`）。
- **学习复盘日志模板**：[`logs/session-template.md`](logs/session-template.md)（每次复制一份记录，沉淀 `#错题标签`）。

---

## 4. 培训笔记关键词 ↔ 模块精准对照

| 你的笔记关键词 | 对应位置 |
| :--- | :--- |
| `docker compose down 一般用这个，不用 docker restart` | Stage 0 矩阵 + Stage 1 深度原理 + `lab1` |
| `目录: yzy-dev@gpu1:/data/apps/dev/edical-kg_dev/` | Stage 0 卫生检查 + Stage 1 UID/权限 + Stage 4 部署流 |
| `查看日志:v` | Stage 0 速查 + Stage 3 日志专题（`logs` / 挂载卷 / `curl -v` / `PYTHONUNBUFFERED=1`） |
| `观察服务是否可达` | Stage 3「5 跳服务可达性排查法」 + `lab3` |
| `镜像里面只有环境 (Python很多种方式)??下载?` | Stage 2「模式 A vs B」+ `pip/uv/micromamba/poetry` + 加速/离线方案 + `lab2` |
| `gitlab runner/server ->` | Stage 4 全链路图 + Executor + `.gitlab-ci.yml` + `lab4` |
| `排查日志、网络` | Stage 3 故障决策树 + `lab3` + AI 私教 `排障` |

---

## 5. 语法小贴士（V2 vs V1）

本模块统一使用现代 **Docker Compose V2** 语法：`docker compose ...`（中间是**空格**）。

如果登录 `gpu1` 后报 `unknown shorthand flag` 或 `'compose' is not a docker command`，说明那台服务器装的是旧版 V1 独立二进制，把 `docker compose` 替换成 **`docker-compose`**（中间是**短横线**）即可，参数几乎完全一致。
