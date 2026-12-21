# Lab 2：Python 镜像模式与 4 种依赖安装方式对比

> **本目录定位**：同一份 FastAPI 小服务 `app.py`，并排提供 **4 份带逐行注释的 Dockerfile**，让你彻底分清「仅环境镜像 + 代码挂载」与「完整镜像 + `pip` / `uv` / `micromamba`」。

---

## 1. 先直接对照阅读这 4 份文件

| 文件 | 模式 | 安装工具 | 最适合什么场景 |
| :--- | :---: | :---: | :--- |
| [`Dockerfile.env-only`](Dockerfile.env-only) + [`docker-compose.env-mount.yml`](docker-compose.env-mount.yml) | 模式 A（挂代码） | `pip` | `gpu1` 开发机 / 动辄 8GB CUDA 环境不想反复 build |
| [`Dockerfile.pip-cached`](Dockerfile.pip-cached) | 模式 B（完整镜像） | `pip` + BuildKit | 标准 CI/CD 服务、需要离线 wheel 时最稳 |
| [`Dockerfile.uv`](Dockerfile.uv) | 模式 B（完整镜像） | `uv` | 新建 Python 后端 / FastAPI / KG 服务首选，快到飞起 |
| [`Dockerfile.micromamba`](Dockerfile.micromamba) | 模式 B（完整镜像） | `micromamba` | AI / GPU / 需要 CUDA、FAISS、OpenCV 等 C++ 依赖 |

---

## 2. 动手验证（可选，需联网下 FastAPI）

### 验证模式 A：仅环境镜像 + 改代码免构建热生效
```bash
mkdir -p mock-models && echo "fake weights" > mock-models/bge-m3.bin
docker compose -f docker-compose.env-mount.yml up --build -d
curl http://127.0.0.1:18082
```
现在直接修改 `app.py` 里的 `tip` 文字并保存——**不用重新 `docker build`**，再 `curl` 一次就已经变了！同时你会看到 `models_mounted` 里出现了只读挂载进来的 `bge-m3.bin`。

### 对比构建模式 B（国内网络可加清华源 build-arg）
```bash
# 1) pip + BuildKit 缓存
docker build -f Dockerfile.pip-cached \
  --build-arg PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
  -t lab2-pip:v1 .

# 2) uv 方案（需能访问 ghcr.io/astral-sh/uv）
docker build -f Dockerfile.uv -t lab2-uv:v1 .

# 对比镜像体积
docker images lab2-*
```

### 清理
```bash
docker compose -f docker-compose.env-mount.yml down
```
