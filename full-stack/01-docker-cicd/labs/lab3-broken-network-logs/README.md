# Lab 3：4-Bug 网络与日志故障靶场（先别看 SOLUTIONS.md！）

> **任务**：用 [Stage 3 的 5 跳排查法](../../03-logs-network-reachability.md)，独立找出为什么 `http://127.0.0.1:18083/search` 彻底挂了，而且 `docker compose logs` 还一片空白！

---

## 开始演练

```bash
cd full-stack/01-docker-cicd/labs/lab3-broken-network-logs
docker compose -f docker-compose.broken.yml up --build -d
```

现在依次观察 3 个故障现象：
1. 看日志：`docker compose -f docker-compose.broken.yml logs` —— **为什么一片空白？**（Bug #3）
2. 测外部入口：`curl -v http://127.0.0.1:18083/health` —— **为什么 `Connection reset` 或 `Empty reply`？**
3. 进容器查端口与互访：
   ```bash
   docker compose -f docker-compose.broken.yml exec web-gateway python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/search', timeout=3).read().decode())"
   ```
   **为什么会报 `502` / `Connection refused`？**（先顺着排查出 `web-gateway` 调 `kg-api` 的 URL 错了，修完再试——你还会撞见 `kg-api` 的另一个经典大坑！）

全部找到后，对照 [`SOLUTIONS.md`](SOLUTIONS.md) 复盘。

---

## 一键验证修复版 & 清理

```bash
# 先停掉故障版
docker compose -f docker-compose.broken.yml down

# 再起修复版验证
docker compose -f docker-compose.fixed.yml up -d
curl -s http://127.0.0.1:18083/search
docker compose -f docker-compose.fixed.yml logs --tail=20

# 完事清理
docker compose -f docker-compose.fixed.yml down
```
