# Stage 2：Python 镜像架构与依赖下载全解

> **本单元唯一目标**：彻底解开培训笔记里的两个高频困惑——
> 1. **“镜像里面只有环境？”**（搞懂 `gpu1` 常见的「环境镜像 + 代码挂载」与标准生产「不可变完整镜像」的取舍）
> 2. **“Python 很多种方式下载依赖，到底怎么选、怎么不卡死？”**（`pip` / `uv` / `micromamba` / `poetry` + 缓存 + 国内源 + 离线部署 + 大模型挂载）

---

## 1. 两种核心镜像模式：镜像里到底放不放代码？

```mermaid
flowchart TB
    subgraph A["模式 A：环境镜像 + 代码挂载（开发 / gpu1 AI 常见）"]
        AImg["Docker 镜像<br/>Linux + CUDA + Python + PyTorch/依赖"]
        AH["宿主机 /data/apps/dev/medical-kg_dev/"]
        AC["运行中容器"]
        AImg --> AC
        AH -->|"volumes: ./:/app"| AC
    end

    subgraph B["模式 B：不可变完整镜像（标准生产 CI/CD）"]
        BImg["Docker 镜像 tag: git-sha<br/>Linux + Python + 依赖 + 业务代码"]
        BC["运行中容器"]
        BImg --> BC
    end
```

| 对比维度 | 模式 A：仅环境镜像 + 代码挂载 | 模式 B：不可变完整镜像（环境 + 代码） |
| :--- | :--- | :--- |
| **镜像里有什么** | OS + CUDA + Python + 依赖库（**不含业务代码**） | OS + CUDA + Python + 依赖库 + **固定版本代码** |
| **代码怎么更新** | 宿主机 `git pull` / `rsync`，重启或热加载即生效 | 重新 `docker build` → `push Registry` → `pull` 重建 |
| **改动迭代速度** | **极快（秒级）**，适合 AI/KG 开发调试 | 中等（利用层缓存通常 10–40 秒） |
| **版本回滚能力** | 偏弱（靠宿主机 `git checkout` + 检查依赖是否漂移） | **极强**（改 tag 重启，30 秒回到历史任意版本） |
| **“我本地能跑”风险** | 有（若有人在宿主机手动改了文件或 `pip install`） | **极低**（镜像是不可变交付物，测试和生产一模一样） |
| **什么时候选** | `gpu1` 开发/实验/动辄 8GB CUDA 镜像不想天天 push | 测试/预发/生产环境、多台机器集群部署 |

> **关键认知**：**两种模式都不是绝对对错**！你公司 `gpu1` 上如果是“镜像里只有环境、代码挂在 `/data/apps/dev/medical-kg_dev/`”，这在 GPU/AI 团队非常常见——因为 PyTorch+CUDA 镜像动辄 5–15GB，代码改两行就重打重推太慢了。  
> **但记住一条铁律**：只要**新增或升级了 Python 包**，一定要改依赖文件并**重建环境镜像**（或写入 CI），**绝对不要**只靠 `docker exec ... pip install xxx` 手装——下次 `docker compose down && up -d` 就全没了！

---

## 2. 永远不要把大模型权重塞进镜像！

| 内容类型 | 应该放哪 | 为什么 |
| :--- | :--- | :--- |
| 系统库 / CUDA / Python / 三方包 | **Docker 镜像** | 环境可复现、分层共享 |
| 业务源代码 | 模式 A 挂载 / 模式 B 进镜像 | 体积小（几 MB） |
| **LLM / Embedding 模型权重（几 GB–几十 GB）** | **宿主机共享目录，`:ro` 只读挂载** | 放镜像里会导致 build/push/pull 灾难性变慢、爆盘；多个项目可共享同一份 `/data/models:/models:ro` |
| 日志 / 上传文件 / 数据库数据 | **Volume 挂载或命名卷** | 保证持久化，`down` 不丢 |

---

## 3. Python 依赖安装与下载的 4 种主流方式对比

你在网上和公司不同项目里看到的“很多种方式”，本质上就是下面 **4 选 1**：

| 工具 | 典型配置文件 | 核心优点 | 主要缺点 | 推荐适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **`pip`** | `requirements.txt` | 零学习成本、官方标配、兼容性最稳 | 依赖解析慢、不自带严格全量锁文件（除非配合 `pip-compile`） | 简单服务、传统遗留项目、离线 wheel 部署 |
| **`uv`** ⭐ | `pyproject.toml` + `uv.lock` | **Rust 写的，比 pip 快 10–100 倍**，自带锁文件与 Python 版本管理 | 新项目多，极少数冷门 C 扩展需测兼容 | **新 Python 后端 / FastAPI / KG 服务首选** |
| **`micromamba` / `conda`** | `environment.yml` | 能直接装 **CUDA、FAISS、RDKit、OpenCV 等非 Python 二进制/C++ 依赖** | `anaconda3` 镜像极大；求解慢（用 `micromamba` 可解决） | **AI / 深度学习 / 科学计算 / GPU 环境** |
| **`poetry`** | `pyproject.toml` + `poetry.lock` | 锁文件成熟、老牌工程规范 | 容器里慢，易踩 virtualenv 嵌套坑 | 已有 Poetry 规范的存量团队 |

### 容器里 3 个常见避坑细节
1. **在容器里使用 Poetry 时**，一定要设 `POETRY_VIRTUALENVS_CREATE=false`——容器本身已经是隔离环境了，再套一层 venv 只会徒增路径烦恼。
2. **用 Conda 系时优先 `mambaorg/micromamba`**，不要直接拉 `continuumio/anaconda3`（光基础镜像就 3GB+，且 `conda` 求解远慢于 `micromamba`）。
3. **固定基础镜像小版本**：写 `python:3.11-slim`，别写 `python:latest`（哪天上游升大版本直接把依赖炸穿）。

---

## 4. Dockerfile 分层缓存 & 下载加速（4 大实战绝招）

### 绝招 1：黄金分层顺序（改代码不重装依赖！）
Docker 构建是一层层缓存的，**只要上面某一行变了，下面所有行全部失效重跑**。

```dockerfile
# ❌ 错误示范：代码一改，pip install 全量重下！
COPY . /app
RUN pip install -r requirements.txt

# ✅ 正确示范：先把依赖清单单独 COPY 进来安装，最后再 COPY 代码
COPY requirements.txt /app/
RUN pip install -r requirements.txt
COPY . /app
```

### 绝招 2：BuildKit 缓存挂载（重装时不用重新联网下大包）
```dockerfile
# syntax=docker/dockerfile:1.7
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements.txt
```
> 即使 `requirements.txt` 改了一行，之前下好的 PyTorch/pandas wheel 还在 BuildKit 缓存里，**只下新增的那个包**！且缓存不占最终镜像体积。

### 绝招 3：国内镜像源 & 构建期代理（不把代理写死进最终镜像）
```dockerfile
# 国内 PyPI 源（清华 / 阿里二选一）
ARG PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple
RUN pip install -i ${PIP_INDEX_URL} -r requirements.txt
```
如果公司机器需要翻墙或走内网代理下载 HuggingFace / PyPI，**用构建参数传入，不要 `ENV` 写死**：
```bash
docker build \
  --build-arg HTTP_PROXY=http://10.0.0.1:7890 \
  --build-arg HTTPS_PROXY=http://10.0.0.1:7890 \
  -t my-app:v1 .
```
（小提示：Docker BuildKit 对 `HTTP_PROXY`/`HTTPS_PROXY` 作为预定义 build-arg 会自动在构建期生效、**且不会持久化到运行时容器**，非常安全。）

### 绝招 4：内网 / 离线服务器搬运（`gpu1` 无外网时的救命方案）
```bash
# 1) 在有网的机器上，把依赖全下载成 wheel 文件（注意平台与 Python 版本要一致！）
pip download -d ./wheels -r requirements.txt \
  --platform manylinux2014_x86_64 --python-version 3.11 --only-binary=:all:

# 2) 把 ./wheels 传到离线服务器后离线安装
pip install --no-index --find-links=./wheels -r requirements.txt

# 3) 或者直接搬运整个镜像：
# 有网机：
docker save my-app:v1 | gzip > my-app-v1.tar.gz
# 离线 gpu1：
docker load -i my-app-v1.tar.gz
```

---

## 5. 无时间限制 · 原子学习块（建议 2 块）

### 原子块 2.1（45 min）：对照 4 种 Dockerfile，吃透分层与挂载
- **0–10 min**：精读本页第 1–3 节，确定你们团队的 `medical-kg_dev` 属于「模式 A」还是「模式 B」。
- **10–35 min**：打开 [`labs/lab2-python-packaging/`](labs/lab2-python-packaging/)，把下面 4 个带详细注释的 Dockerfile 并排看一遍：
  - `Dockerfile.env-only`（只装环境，配合 `docker-compose.env-mount.yml` 挂代码和只读模型）
  - `Dockerfile.pip-cached`（分层缓存 + BuildKit cache + 国内源 + 完整镜像）
  - `Dockerfile.uv`（高速 `uv` 锁文件方案）
  - `Dockerfile.micromamba`（AI/CUDA 二进制依赖方案）
  - 如果本地 Docker 可用，试着跑 `docker compose -f docker-compose.env-mount.yml up --build`（或直接看 `Dockerfile.pip-cached` 改一行 `app.py` 重建验证缓存秒命中）。
- **35–45 min**：记录到 `logs/`：公司项目用的是哪种安装方式、镜像里有没有放代码、模型权重放宿主机哪个目录。

### 原子块 2.2（45 min）：盘点公司现有镜像体积与层结构
- **0–10 min**：复习本页第 4 节「4 大加速绝招」。
- **10–35 min**：在 `gpu1` 用**只读命令**巡检公司镜像（不改任何东西）：
  ```bash
  docker images | head -n 20
  docker history <你的镜像名:tag> | head -n 20
  ```
  观察哪一层体积最大（通常是 `nvidia/cuda`、PyTorch、或不小心 `COPY` 进来的模型/数据文件/未清理的缓存）。
- **35–45 min**：记录 1 个可优化点（例如“缺 `.dockerignore` 把 `.git` 和 `logs/` 打进了镜像”），便利贴写明晚第 1 步：`打开 03-logs-network-reachability.md 读 5 跳流程图`。

---

## 6. 🟡 保底档（10 分钟极简打卡）

1. **Q1**：你在运行中的容器里执行了 `docker compose exec api pip install httpx` 临时装了个包，代码调通了就下班了。结果第二天 CI 触发 `docker compose down && up -d`，线上直接报 `ModuleNotFoundError: No module named 'httpx'`。为什么？怎么根治？
   <details><summary>点我看答案</summary>因为手动 <code>pip install</code> 装在了容器的<b>可写临时层</b>里，<code>down</code> 会销毁临时层。根治方法：把 <code>httpx</code> 写进依赖清单（<code>requirements.txt</code> / <code>pyproject.toml</code> / <code>environment.yml</code>），并重新构建镜像。</details>
2. **Q2**：你的 Dockerfile 里把 `COPY . /app` 写在了 `RUN pip install -r requirements.txt` 前面，会带来什么后果？
   <details><summary>点我看答案</summary>每改一行任意业务代码，<code>COPY . /app</code> 的层缓存都会失效，连带着下面的 <code>pip install</code> 每次都全部重装！必须先单独 <code>COPY requirements.txt</code> 并安装，最后再 <code>COPY . /app</code>。</details>

---

## 7. 本阶段过关标准

- [ ] 能清晰说出「环境镜像 + 代码挂载」与「不可变完整镜像」各自的优缺点和回滚方式
- [ ] 知道为什么绝不能靠 `docker exec pip install` 永久装包，也不能把大模型权重打进镜像
- [ ] 分得清 `pip` / `uv` / `micromamba` / `poetry` 各自适合什么项目
- [ ] 会写正确的 Dockerfile 分层顺序（以及 BuildKit 缓存和国内源/离线 wheel 思路）
