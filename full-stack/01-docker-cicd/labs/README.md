# 本地安全实验沙箱（Labs 1–4）

> **为什么要建这个沙箱？** 刚学时不敢在公司 `gpu1` 上试错（怕把同事的服务或库搞挂）。这里 4 个小实验**完全独立、零风险、无需 GPU、不装臃肿依赖**（Lab 1 和 Lab 3 全用 Python 标准库，几秒就能跑起来）。

---

## 前置条件

- 本地安装 **Docker Desktop**（Windows/Mac）或 **Docker Engine + Compose V2**（Linux）。
- Windows 下如果还没启动 Docker Desktop，先打开软件等左下角引擎变绿；或者你也可以把本目录拷到测试机上跑。
- 所有实验端口均使用 **`18081`–`18083`** 高位端口，避免和你日常前端开发端口（3000/5173/8000）冲突。

---

## 4 个实验一览

| 实验目录 | 对应阶段 | 亲手验证什么 | 是否需要联网拉重型包 |
| :--- | :---: | :--- | :---: |
| [`lab1-restart-vs-down/`](lab1-restart-vs-down/README.md) | Stage 1 | 改 `.env` 后 `docker restart` **不生效**、`docker compose down && up -d` **才生效** | 否（仅 `python:3.11-slim`） |
| [`lab2-python-packaging/`](lab2-python-packaging/README.md) | Stage 2 | 对比 4 种 Dockerfile：仅环境+挂代码、`pip` 缓存、`uv`、`micromamba` | 可选（只读对比或构建 `pip`/`uv`） |
| [`lab3-broken-network-logs/`](lab3-broken-network-logs/README.md) | Stage 3 | 故障靶场：亲手用 5 跳排查法捉住 **4 个高频真实 Bug**（含答案与修复版） | 否（仅 `python:3.11-slim`） |
| [`lab4-gitlab-ci-templates/`](lab4-gitlab-ci-templates/README.md) | Stage 4 | 两套逐行注释公司级 `.gitlab-ci.yml` 范本（Shell Runner & Registry 回滚流） | 纯阅读对照，无需 Docker |

---

## 每个实验用完怎么安全清理？

进入对应 lab 目录后运行（**不带 `-v` 是好习惯**）：
```bash
docker compose down
```
（如果是用 `-f` 指定了文件名，清理时也带上同一个 `-f`，例如 `docker compose -f docker-compose.broken.yml down`。）
