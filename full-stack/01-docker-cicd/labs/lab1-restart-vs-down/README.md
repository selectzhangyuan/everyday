# Lab 1：亲眼验证 `docker restart` vs `docker compose down && up -d`

> **预计耗时**：5 分钟  
> **实验目标**：亲手看到为什么改了 `.env` 后 `docker restart` 没反应，而 `docker compose down && docker compose up -d` 立刻生效（并观察 `container_hostname` 有没有变化！）。

---

## 实验步骤

先在终端进入本目录：`cd full-stack/01-docker-cicd/labs/lab1-restart-vs-down`

### 第 1 步：首次启动并看基线值
```bash
docker compose up --build -d
curl http://127.0.0.1:18081
```
记下输出的 **`app_version`**（`v1`）、**`message`**（`hello-from-v1`）和 **`container_hostname`**（容器 ID 前 12 位）。

### 第 2 步：修改 `.env`
打开 `.env`，改成：
```ini
APP_ENV=dev
APP_VERSION=v2
MESSAGE=updated-to-v2
HOST_PORT=18081
```

### 第 3 步：反面验证 —— 执行 `restart`
```bash
docker compose restart demo-api
curl http://127.0.0.1:18081
```
**你会看到**：
- `started_at_utc` 变了（进程确实重启了）；
- 但 `container_hostname` **没变**（还是同一个容器）；
- `app_version` **还是 `v1`**，`message` **还是 `hello-from-v1`**！`.env` 的改动被完全无视！

### 第 4 步：正面验证 —— 执行 `down && up -d`
```bash
docker compose down && docker compose up -d
curl http://127.0.0.1:18081
```
**你会看到**：
- `container_hostname` **换了新的**（容器已销毁重建）；
- `app_version` **变成 `v2`**，`message` **变成 `updated-to-v2`**！

### 拓展（可选）：只重建单个服务
```bash
# 在多服务 compose 里（例如有 Neo4j/Redis），推荐用这条替代全量 down：
docker compose up -d --no-deps --force-recreate demo-api
```

### 第 5 步：还原 `.env` 并安全清理
把 `.env` 改回 `v1`（方便以后再跑），然后清理：
```bash
docker compose down
```
