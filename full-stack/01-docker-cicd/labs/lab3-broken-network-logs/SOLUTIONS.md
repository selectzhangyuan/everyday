# Lab 3 排查复盘与标准答案（4 个高频真实 Bug）

| 编号 | 卡在第几跳 | 故障配置（`broken.yml`） | 症状 | 诊断命令 | 修复方案（`fixed.yml`） |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **#1** | 第 4 跳（宿主机端口映射） | `ports: ["18083:9000"]` | `curl http://127.0.0.1:18083/health` 报 `Connection reset` / `Empty reply` | 对比 compose 中 `PORT=8000` 和右边映射端口 `9000`，不一致！ | 改为 `"18083:8000"` |
| **#2** | 第 3 跳（容器间 DNS） | `KG_API_URL=http://localhost:8001` | `web-gateway` 调 `/search` 报 `502` + `Connection refused` | `exec web-gateway` 用 Python 测 `http://localhost:8001`（找的是自己！）再测 `http://kg-api:8001` | 改为 `http://kg-api:8001`（服务名 + 容器内端口） |
| **#3** | 第 2 跳（容器内监听地址） | `kg-api` 的 `BIND_HOST=127.0.0.1` | 哪怕改成了 `http://kg-api:8001`，`web-gateway` 依然 `Connection refused`！ | 进 `kg-api` 容器测 `127.0.0.1:8001` 是通的，但从 `web-gateway` 跨容器连 `kg-api:8001` 被拒 | 改为 `BIND_HOST=0.0.0.0` |
| **#4** | 日志排障（stdout 缓冲） | 两个服务都未设 `PYTHONUNBUFFERED=1` | `docker compose logs` 一片空白，以为服务卡死没启动 | `docker compose ps` 明明 `Up`，但 logs 为空；对照 Python 默认 block buffering | 给所有 Python 服务加 `PYTHONUNBUFFERED=1`（或启动加 `python -u`） |

## 额外加分项（`fixed.yml` 顺手补上的工程基线）
- 给两个服务加上 **`healthcheck`**，并将 `depends_on` 升级为 **`condition: service_healthy`**，确保 `web-gateway` 等 `kg-api` 真能响应请求后再启动。
- 加上 **`logging.options.max-size: "10m"` / `max-file: "3"`**，防止长期运行撑爆磁盘。
