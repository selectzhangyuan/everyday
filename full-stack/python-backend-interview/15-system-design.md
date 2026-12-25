# 后端与全栈高频系统设计（16 大场景）

本模块精选 2026 年中高级 Python 后端与全栈面试最高频的 16 大系统设计真题，覆盖高并发流量与交易、企业中台、AI RAG 流式应用、实时通信与平台治理。每题统一按「需求澄清 → 架构设计（含流程图/表结构/API）→ 关键实现细节 → 高并发演进与边界兜底」展开，帮你建立可直接口述并落地的系统架构思维框架。

## 目录

- **一、高并发流量、交易与企业核心中台**
  - ★ 1. 短链生成与高并发跳转系统（发号器 / Base62 / 缓存防穿透 / 302 vs 301 / 统计异步化）
  - ★ 2. 高并发秒杀与防超卖系统（页面静态化 / 网关限流 / Redis Lua 预扣减 / MQ 异步落库 / 对账补偿）
  - ★ 3. 企业级多租户 RBAC 权限中台与行级数据权限（5 表模型 / 权限缓存失效 / Tenant 隔离）
  - ★ 4. 分布式 API 限流网关设计（多维度限流规则 / Redis Lua 令牌桶 / 动态配置下发）
  - ★ 5. 大文件分片上传、断点续传、秒传与 OSS 直传服务端架构（与前端分片上传端到端闭环）
- **二、AI 应用、异步任务与高并发计数调度**
  - ★ 6. 企业级 AI RAG 知识库流式问答系统设计（文档异步解析入库 / 混合检索 / SSE 断连 Cancel / 多租户隔离 / 引用溯源）
  - ★ 7. 大数据量异步导出与任务中心设计（Celery / 流式写 CSV / 进度查询 / OSS 临时链接 / 防 OOM）
  - ★ 8. 电商/业务订单超时自动取消系统（延迟队列 / Redis ZSet / 时间轮 / 兜底扫表 / 防并发状态冲突）
  - ★ 9. 高并发点赞、浏览量与热榜计数系统（Redis 写缓冲 / 批量落库 / ZSet 榜单 / 防刷）
- **三、全栈交互、实时通信与平台治理架构**
  - 10. 扫码登录全链路架构设计（二维码状态机 / Redis TTL / 长轮询 vs WebSocket / 防劫持）
  - 11. 实时消息通知与分布式 WebSocket 集群架构（连接路由 / Redis PubSub 或 MQ 广播 / 离线补偿）
  - 12. BFF 聚合层与后端微服务 API 边界划分（全栈视角：何时放 Node BFF、何时放 Python FastAPI）
  - 13. 高可靠 Webhook 开放平台回调推送系统（异步投递 / 指数退避重试 / 签名验签 / 熔断隔离）
  - 14. 读多写少详情页的多级缓存架构（本地缓存 + Redis + DB / 广播失效 / 热点探测）
  - 15. 灰度发布、A/B 实验与 Feature Flag 服务端设计（用户分桶哈希 / 配置热更新 / 监控回滚）
  - 16. 通用操作审计日志与数据变更 Diff 追踪系统（中间件 + 事件异步落库 / 敏感字段脱敏 / 检索归档）
- **本模块速记清单**

---

## 一、高并发流量、交易与企业核心中台

### ★ 1. 短链生成与高并发跳转系统（发号器 / Base62 / 缓存防穿透 / 302 vs 301 / 统计异步化）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：典型 **极度读多写少（读写比约 100:1）** 系统。支持将长 URL 压缩为 6~7 位短码（`https://s.cn/aB3x9K`），支持过期时间、点击 PV/UV 与来源统计。
- **容量预估**：假设日新增 100 万条短链（写 QPS 均值 ~12，峰值 500），日跳转 1 亿次（读 QPS 均值 ~1200，峰值 2 万+）；7 位 Base62 编码容量为 $62^7 \approx 3.52 \text{ 万亿}$，足够支撑数百年不耗尽；单条记录约 500B，5 年总存储约 `18 亿 × 500B ≈ 900GB`。

**2. 架构设计与核心模型**

```text
[写链路 POST /api/v1/short-links]
Client ──▶ API ──▶ 发号器(号段/Snowflake) ──▶ Base62编码 ──▶ 写 DB + 预热 Redis + 更新布隆过滤器

[读链路 GET /{code}]
Client ──▶ CDN/Nginx ──▶ FastAPI ──▶ 本地 LRU 缓存(热链) ──▶ 布隆过滤器防穿透
                                          │ Miss                 │ Hit
                                          ▼                      ▼
                                     Redis 缓存 ──Miss──▶ DB(分库分表)
                                          │
                                          ├──▶ 返回 HTTP 302 Location: {long_url}
                                          └──▶ 异步丢 Kafka/Redis Stream ──▶ ClickHouse/批量聚合统计
```

- **核心表结构**：`short_links (id BIGINT PK, code VARCHAR(10) UNIQUE, long_url TEXT, long_url_hash CHAR(64), expire_at TIMESTAMPTZ, status SMALLINT, created_at TIMESTAMPTZ)`。
- **核心 API**：`POST /api/v1/links`（创建短链）、`GET /{code}`（302 重定向跳转）。

**3. 关键实现细节**
- **发号器 + Base62（胜过 Hash 截断）**：
  - Hash（如 MurmurHash）截取 7 位存在冲突风险，每次生成都要查 DB 判重并加盐重试。
  - **推荐方案**：分布式号段发号器（如 Leaf-Segment，每次从 DB 领 10000 个连续整数缓存在应用内存原子自增）+ **Feistel 混淆或盐值映射后再 Base62 编码**（防止竞争对手通过递增短码 `aB1`、`aB2` 猜出公司日均业务量）。
- **302（临时重定向）vs 301（永久重定向）**：
  - **绝大多数业务必须选 302**！因为 301 会被浏览器强缓存，后续同一用户再点短链根本不经过服务端，彻底丧失点击统计、过期失效与违规链接封禁能力；只有完全无需统计且极度追求降低服务端压力的场景才用 301。
- **统计异步化**：跳转接口绝不能同步执行 `UPDATE short_links SET clicks = clicks + 1`（会引发极高热点行锁把 DB 打死），而是把 `{code, ip, ua, referer, ts}` 非阻塞推入 Kafka / Redis Stream，由下游消费者批量聚合写 ClickHouse 或按分钟批量更新 MySQL。

**4. 高并发演进与边界兜底**
- **防恶意穿透（随机扫不存在短码）**：前置 **Redis Bloom Filter（布隆过滤器）** + 对查库仍不存在的 Key 写入短 TTL 空值缓存（`NULL` 存 60 秒）+ 网关按 IP 限流。
- **防爆款热 Key 打垮单 Redis 分片**：FastAPI 进程内加一层短 TTL（如 30 秒）`TTLCache` 本地缓存热点短链，直接内存毫秒返回零网络开销。
- **安全合规兜底**：创建时校验 URL 协议白名单（仅允许 `http/https`，防 `javascript:` XSS）、对接恶意网址黑名单，并支持后台一键拉黑短码（同时广播失效本地缓存 + 删 Redis）。

**代码：**

```python
import string
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse

ALPHABET = string.digits + string.ascii_letters  # 62 字符


def encode_base62(num: int, min_len: int = 6) -> str:
    # 轻量混淆：避免连续自增 ID 直接暴露业务增长量
    obfuscated = (num * 1_677_7619) ^ 0x5A3C9E1B
    chars: list[str] = []
    while obfuscated > 0:
        obfuscated, rem = divmod(obfuscated, 62)
        chars.append(ALPHABET[rem])
    return "".join(reversed(chars)).rjust(min_len, ALPHABET[0])


@app.get("/{code}")
async def redirect_short_link(code: str, request: Request) -> RedirectResponse:
    redis = request.app.state.redis
    # 1. 先查进程内本地热缓存 -> 再查 Redis（生产可前置 BloomFilter）
    long_url = await redis.get(f"sl:{code}")
    if long_url == "__NULL__":
        raise HTTPException(status_code=404, detail="短链不存在或已过期")

    if long_url is None:
        record = await fetch_from_db(code)
        if not record or record.is_expired:
            await redis.set(f"sl:{code}", "__NULL__", ex=60)  # 防缓存穿透
            raise HTTPException(status_code=404, detail="短链不存在或已过期")
        long_url = record.long_url
        await redis.set(f"sl:{code}", long_url, ex=3600)

    # 2. 统计事件异步入队（Redis Stream / Kafka），不阻塞跳转主路径
    await redis.xadd("sl:click_events", {"code": code, "ua": request.headers.get("user-agent", "")[:120]}, maxlen=100_000)
    # 3. 使用 302 临时重定向，保留后续统计与封禁控制权
    return RedirectResponse(url=long_url, status_code=302)
```

**追问点：**
- 同一条长链被不同用户生成短链时，应该复用同一个短码还是各自生成独立短码？ → 如果业务需要分渠道统计投放效果（如抖音投放链接 vs 公众号投放链接）或各自控制过期时间，必须**每次生成独立短码**；仅在无归属全局压缩场景下才按 `long_url_hash` 复用。
- 单表超过 5000 万行后如何水平分库分表？ → 跳转只按 `code` 点查，因此直接按 `code`（或解码回的发号器原始 `id`）做 Hash 分片（如 16 库 × 16 表），写入和跳转均 100% 精准路由单分片，无跨库查询。

---

### ★ 2. 高并发秒杀与防超卖系统（页面静态化 / 网关限流 / Redis Lua 预扣减 / MQ 异步落库 / 对账补偿）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：热点商品（如 1000 件茅台）在整点 0 秒迎来 10 万~50 万瞬时并发抢购，要求 **绝对不超卖（库存 ≥ 0）、不漏卖、一人限购 N 件、抗住瞬间洪峰且不影响平台其他普通交易**。
- **流量漏斗思想**：数据库单机写 TPS 仅几千，秒杀架构的本质是 **“层层削峰、把 99.9% 的无效流量拦截在数据库之前”**。

**2. 架构设计与核心模型**

```text
[1. 前端/CDN层] 静态页 + 按钮防抖 + 开抢倒计时 + 动态加密秒杀 Token 验证码
        │ (拦截 80% 刷屏与未开抢流量)
        ▼
[2. 网关/Nginx层] 按 UID/IP 限流 + 恶意脚本风控拦截
        │ (拦截 15% 异常与超额流量)
        ▼
[3. FastAPI 秒杀服务] 本地内存"售罄标记(sold_out)"快速失败 ──▶ Redis Lua 原子执行(查限购 + 扣库存 + 记凭证)
        │ (仅放行等于库存数的 1000 个有效请求！)
        ▼
[4. Kafka / RabbitMQ 削峰] 异步投递建单消息
        │
        ▼
[5. 订单消费者集群] 幂等建单(UNIQUE(activity_id, user_id)) + DB 扣减真实库存 + 延迟超时取消归还库存
```

- **核心表结构**：`seckill_activities (id, sku_id, total_stock, remain_stock, start_at, end_at)`、`seckill_orders (id, order_no UNIQUE, activity_id, user_id, status, UNIQUE KEY uk_act_user (activity_id, user_id))`。

**3. 关键实现细节**
- **为什么不能直接用 DB `SELECT ... FOR UPDATE` 抗秒杀？**：10 万请求打到同一行热门商品库存记录，InnoDB 行锁等待队列瞬间打满并耗光数据库连接池，拖死整座商城。
- **Redis Lua 原子预扣减（防超卖核心）**：活动开始前将库存预热至 Redis（`seckill:stock:{act_id}`）；抢购时通过单段 Lua 脚本在 Redis 单线程中原子完成“判断是否重复购买（`SISMEMBER`）→ 判断库存是否充足（`tonumber(stock) >= qty`）→ 扣减库存（`DECRBY`）→ 记录已购用户（`SADD`）”，杜绝“查库存”与“扣库存”之间的并发竞态！
- **客户端异步轮询结果**：Redis 扣减成功投递 MQ 后，接口立即返回 `202 Accepted {status: "QUEUING"}`，前端轮询订单结果页（1~2 秒内消费者建单完成即可跳转支付）。
- **超时未支付库存回滚**：若用户 15 分钟未支付，延迟取消任务先在 DB 将订单状态 CAS 改为 `CLOSED` 并回加 DB 库存，**再同步 `INCRBY` 返还 Redis 预扣库存**并清除应用内存 `sold_out` 标记。

**4. 高并发演进与边界兜底**
- **本地内存售罄标记**：Redis Lua 返回库存为 0 后，通过 Redis Pub/Sub 通知所有秒杀 Pod 在本地内存置 `SOLD_OUT[act_id] = True`，后续 99% 流量连 Redis 网络都不走直接毫秒返回“已售罄”。
- **超热点单 Key 分桶拆分**：如果单品 QPS 超过 Redis 单分片极限（10 万+），将 1000 库存拆为 10 个子 Key（`stock:{id}:0..9`，各 100 件），按 `user_id % 10` 路由（单桶耗尽时顺延探测相邻桶）。
- **Redis 宕机/丢消息对账补偿**：若 Redis 扣减成功但投递 MQ 失败（或 Redis 主从切换丢失少量扣减），一方面通过 **定时对账任务** 比对 `Redis 已扣减数 vs DB 订单数` 修正差异，另一方面 DB 落库仍保留最终防线 `UPDATE stock SET remain = remain - 1 WHERE sku_id = ? AND remain >= 1` 兜底绝对不超卖！

**代码：**

```lua
-- seckill_deduct.lua：Redis 原子限购校验 + 防超卖预扣减脚本
-- KEYS[1] = seckill:stock:{act_id}
-- KEYS[2] = seckill:buyers:{act_id}
-- ARGV[1] = user_id, ARGV[2] = buy_qty
if redis.call("SISMEMBER", KEYS[2], ARGV[1]) == 1 then
    return -1  -- 已参与过秒杀，禁止重复抢购
end

local stock = tonumber(redis.call("GET", KEYS[1]) or "-1")
local qty = tonumber(ARGV[2])
if stock < qty then
    return 0   -- 库存不足
end

redis.call("DECRBY", KEYS[1], qty)
redis.call("SADD", KEYS[2], ARGV[1])
return 1       -- 预扣减成功
```

**追问点：**
- 如果 Redis Lua 扣减成功了，但下一行代码发 MQ 时应用容器突然断电崩溃，这部分库存岂不是“少卖”了？ → 解法有两种：① **Redis Stream / 事务预备凭证**：在 Lua 脚本里扣减的同时把 `{user_id, act_id, ts}` 写入一个 `seckill:pending` ZSet，后台对账任务扫描超过 30 秒仍在 pending 且 DB 无订单的记录，自动补发 MQ 或回滚库存；② 开启 MQ 发送确认（Producer Confirm），同步失败直接回滚 Redis `INCRBY` + `SREM`。
- 如何防止黄牛提前抓包拿到秒杀 URL 在 0 秒用脚本疯狂发请求？ → ① 隐藏真实下单地址：只有在开抢瞬间前端先调接口校验人机验证码并换取一个与 `user_id + act_id` 绑定、仅 60 秒有效的动态 `seckill_token`；② 网关层接入设备指纹、IP 维度 QPS 限流与黑名单风控。

---

### ★ 3. 企业级多租户 RBAC 权限中台与行级数据权限（5 表模型 / 权限缓存失效 / Tenant 隔离）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：B2B SaaS 企业中台，支持成千上万家独立企业租户（Tenant），要求：① **租户数据绝对物理/逻辑隔离（绝不能串租户！）**；② **功能权限（菜单、按钮、API 接口）** 基于 RBAC 灵活配置；③ **行级数据权限**（如销售只能看自己、主管看本部门及子部门、CEO 看全租户）。

**2. 架构设计与核心模型**

```text
[多租户 RBAC 经典 5 表模型（全部带 tenant_id 隔离）]
  users ──(N:M)── user_roles ──(N:M)── roles ──(N:M)── role_permissions ──(N:M)── permissions
                                         │
                                    data_scope (SELF / DEPT / DEPT_TREE / ALL)

[请求鉴权全链路]
Client(JWT含 uid+tenant_id) ──▶ Auth中间件(解析+绑定 ContextVar) ──▶ Redis 查用户权限集合
                                                                        │
                                                                        ▼
                                         [功能权限校验: require_perm("order:export")]
                                                                        │
                                                                        ▼
                          [数据权限注入: 自动拼装 WHERE tenant_id = ? AND dept_id IN (...)]
```

- **核心 5 表字段要点**：
  - `users (id, tenant_id, dept_id, status, ...)`
  - `roles (id, tenant_id, code, data_scope ENUM('SELF','DEPT','DEPT_TREE','ALL'))`
  - `permissions (id, code UNIQUE 如 'order:read', resource_type ENUM('MENU','BUTTON','API'), api_pattern)`
  - `user_roles (tenant_id, user_id, role_id)`、`role_permissions (tenant_id, role_id, permission_id)`。

**3. 关键实现细节**
- **如何彻底杜绝开发漏写 `WHERE tenant_id = ?` 导致灾难级跨租户数据泄露？**
  - **应用层全局自动注入**：通过 SQLAlchemy 2.0 `do_orm_execute` 全局事件监听，自动为所有继承 `TenantMixin` 的 ORM 查询强制追加 `with_loader_criteria(TenantMixin, lambda cls: cls.tenant_id == current_tenant_id)`。
  - **数据库层终极护盾（PostgreSQL RLS 行级安全策略）**：在数据库每次事务开始时执行 `SET LOCAL app.current_tenant_id = :tid`，PostgreSQL 内核强制执行 `CREATE POLICY tenant_isolation ON orders USING (tenant_id = current_setting('app.current_tenant_id'))`，哪怕开发手写原生 SQL 忘加 `WHERE`，数据库引擎也能 100% 拦截越权！
- **行级数据权限（部门树高效查询）**：给部门表 `departments` 增加物化路径字段 `ancestors_path`（如 `/1/12/45/`），查询“本部门及所有子部门”无需递归 CTE，直接走左前缀索引 `WHERE dept_path LIKE '/1/12/%'`，性能极高！
- **权限缓存与实时失效**：
  - 每次请求都 `JOIN` 5 张表太慢，将用户的 `{perms: set, data_scope, dept_ids}` 缓存到 Redis（如 `perm:{tenant_id}:{user_id}`，TTL 30 分钟），同时维护一个轻量版本号 `perm_ver:{tenant_id}:{role_id}`。
  - 管理员修改角色权限时，立即删除该角色下受影响用户的缓存（或直接递增 `tenant_perm_ver` 令全租户缓存失效），做到 **秒级实时生效**（绝不能把权限全塞进 2 小时过期的 JWT 里导致离职员工还能操作！）。

**4. 高并发演进与边界兜底**
- **多租户存储隔离演进**：中小租户共享数据库+共享表（`tenant_id` + PG RLS，成本最低）；超大 VIP 金融/政企客户支持 **独立 Schema 或独立专属数据库实例**（通过租户路由表动态切换 `AsyncEngine` 连接池）。
- **多角色权限合并原则**：同一用户身兼多个角色时，功能权限取 **并集**，数据权限取 **最大范围**（如同时拥有 `SELF` 和 `DEPT_TREE`，生效 `DEPT_TREE`）；对高危操作支持显式 `DENY` 优先于 `ALLOW`。

**代码：**

```python
from contextvars import ContextVar
from typing import Annotated
from fastapi import Depends, HTTPException, status
from sqlalchemy import event
from sqlalchemy.orm import Session, with_loader_criteria

current_tenant_var: ContextVar[str] = ContextVar("current_tenant_id")


# 1. SQLAlchemy 2.0 全局租户隔离过滤器：自动为所有带 tenant_id 的查询追加条件
@event.listens_for(Session, "do_orm_execute")
def _enforce_tenant_filter(execute_state) -> None:
    if execute_state.is_select and not execute_state.execution_options.get("bypass_tenant"):
        tenant_id = current_tenant_var.get()
        execute_state.statement = execute_state.statement.options(
            with_loader_criteria(TenantMixin, lambda cls: cls.tenant_id == tenant_id, include_aliases=True)
        )


# 2. FastAPI 声明式功能权限依赖工厂
def require_permission(perm_code: str):
    async def _checker(user: CurrentUserDep, perm_svc: PermServiceDep) -> None:
        user_perms = await perm_svc.get_cached_permissions(user.tenant_id, user.id)
        if perm_code not in user_perms and "*" not in user_perms:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"缺少权限: {perm_code}")

    return Depends(_checker)


# 路由上极简声明
@router.post("/orders/export", dependencies=[require_permission("order:export")])
async def export_orders(...):
    ...
```

**追问点：**
- 如果使用 PostgreSQL RLS + PgBouncer 事务连接池，设置租户变量为什么必须用 `SET LOCAL` 而不是 `SET`？ → 普通 `SET` 是会话（连接）级的，连接归还 PgBouncer 后会被下一个租户的请求复用，导致严重的串租户事故！而 `SET LOCAL` 仅在当前事务内有效，`COMMIT`/`ROLLBACK` 后自动销毁重置，100% 线程与连接安全。
- 管理员刚把某个核心员工封禁离职，如何让他的 JWT 在 1 秒内失效而不必等 Access Token 过期？ → JWT 保持短有效期（如 15 分钟），同时在 Redis 维护极轻量的 `user_token_revoked_before:{uid}` 时间戳（或 Token 黑名单 `jti`），鉴权中间件验证 `jwt.iat < revoked_before` 即刻踢下线。

---

### ★ 4. 分布式 API 限流网关设计（多维度限流规则 / Redis Lua 令牌桶 / 动态配置下发）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：为全公司 API 平台提供分布式限流能力，防刷、防突发流量打垮下游核心数据库/高成本 LLM 接口，要求支持 **多维度规则（全局、租户/API Key、用户 UID、客户端 IP、接口路径）**、**规则毫秒级热更新**、**限流自身耗时 < 3ms** 且 **Redis 故障时可降级放行（Fail-Open）或按业务保底（Fail-Close）**。

**2. 架构设计与核心模型**

```text
                                 [规则管理后台] ──▶ MySQL(规则持久化)
                                                        │ 发布变更
                                                        ▼
                                                 Redis Pub/Sub 广播
                                                        │ (毫秒级热推送)
                                                        ▼
Client ──▶ API 网关 / FastAPI 限流中间件 ──▶ [进程内规则缓存(Local Map)]
                                                        │ 命中规则
                                                        ▼
                                             [Redis Cluster + Lua 令牌桶]
                                                 │              │
                                             允许放行         触发限流
                                                 ▼              ▼
                                           正常路由执行    HTTP 429 Too Many Requests
                                                          + Retry-After / X-RateLimit-* 头
```

- **标准响应头契约（IETF RateLimit 草案规范）**：返回 `X-RateLimit-Limit`（窗口上限）、`X-RateLimit-Remaining`（剩余配额）、`X-RateLimit-Reset`（重置秒数），被限流时返回 `429 Too Many Requests` + `Retry-After`，前端/SDK 可据此自动退避重试。

**3. 关键实现细节**
- **四大限流算法选型对比**：
  - **固定窗口（Fixed Window）**：最简单（`INCR + EXPIRE`），但有**临界点双倍突刺问题**（0:59 打满 100 次，1:01 再打满 100 次，2 秒内涌入 200 次）。
  - **滑动窗口日志（Sliding Window Log，ZSet）**：精确无突刺，但高 QPS 下每个请求都要存成员占内存太大。
  - **漏桶（Leaky Bucket）**：绝对平滑匀速流出，但完全无法容忍合理的短时突发流量。
  - **令牌桶（Token Bucket，网关首选！）**：以恒定速率 `rate` 往桶里放令牌、桶最大容量 `capacity` 允许有限度突发（Burst），**仅需在 Redis 存 2 个数字（剩余令牌数 + 上次刷新时间戳）**，内存极省且无窗口边界突刺！
- **Redis Lua 原子执行与时间一致性**：必须在 Lua 内使用 **`redis.call("TIME")`**（Redis 服务端统一时钟）或传统一高精度毫秒时间戳，绝不能把“读令牌 → 算增量 → 写回”拆成多次网络往返导致并发超发。
- **动态规则热下发**：网关/FastAPI 启动时全量拉取规则到进程内存字典，同时订阅 Redis Pub/Sub `ratelimit:rules:updated` 频道（加每 60 秒全量兜底刷新），后台改完限流阈值 1 秒内全集群生效无需重启。

**4. 高并发演进与边界兜底**
- **超高 QPS 批次预支优化（消除 Redis 热点单 Key 瓶颈）**：对于单接口 QPS 达到 10 万级的全局限流，如果每次请求都打 Redis 会成为瓶颈——可改为 **进程本地令牌桶 + 批量向 Redis 申请配额**（每次向 Redis 批量扣 50 个令牌放进本地内存消费，Redis QPS 瞬间降低 50 倍！）。
- **容灾降级策略**：Redis 连接超时（设置极短超时 100ms）时，普通读接口采用 **Fail-Open（放行 + 降级启用进程内单机限流兜底）** 保证主业务不瘫痪；对于计费/短信发送/高危风控接口采用 **Fail-Close（拒绝）** 防止资损。

**代码：**

```lua
-- token_bucket.lua：生产级分布式令牌桶算法（支持突发 + 按权重消耗如 LLM Token 数）
-- KEYS[1] = rl:{rule_id}:{subject}
-- ARGV[1] = capacity(桶容量), ARGV[2] = refill_rate(每秒补充速率), ARGV[3] = requested(本次消耗,默认1)
local now_t = redis.call("TIME")
local now_ms = tonumber(now_t[1]) * 1000 + math.floor(tonumber(now_t[2]) / 1000)

local capacity = tonumber(ARGV[1])
local rate_per_ms = tonumber(ARGV[2]) / 1000.0
local requested = tonumber(ARGV[3])

local data = redis.call("HMGET", KEYS[1], "tokens", "ts")
local tokens = tonumber(data[1])
local last_ts = tonumber(data[2])

if tokens == nil then
    tokens = capacity
    last_ts = now_ms
else
    local elapsed = math.max(0, now_ms - last_ts)
    tokens = math.min(capacity, tokens + elapsed * rate_per_ms)
end

local allowed = 0
local retry_after_ms = 0
if tokens >= requested then
    tokens = tokens - requested
    allowed = 1
else
    retry_after_ms = math.ceil((requested - tokens) / rate_per_ms)
end

-- 设置合理 TTL 自动回收冷 Key，避免 Redis 内存堆积
local ttl_sec = math.ceil((capacity / tonumber(ARGV[2])) * 2) + 10
redis.call("HMSET", KEYS[1], "tokens", tokens, "ts", now_ms)
redis.call("EXPIRE", KEYS[1], ttl_sec)

return {allowed, math.floor(tokens), retry_after_ms}
```

**追问点：**
- 在 AI 大模型 API 网关中，除了按请求次数（RPM）限流，怎么做按 Token 数量（TPM）限流？ → 使用双桶令牌桶：请求进来前先估算 `prompt_tokens + max_tokens` 预扣 TPM 桶；流式响应结束后算出真实 `total_tokens`，如果少于预估值则把多扣的差额返还进令牌桶（或按实际消耗记账扣减下一次配额）。
- 多维度规则同时命中（比如全局限流 10000 QPS、某租户 500 QPS、单 IP 20 QPS）怎么避免先扣了全局桶却被单 IP 桶拒掉造成配额浪费？ → 按 **“粒度从细到粗（最容易触发的放前面）”** 依次校验：先查 IP 桶 → 再查用户桶 → 再查租户桶 → 最后查全局桶；或在单个 Lua 脚本中一次完成所有桶校验，任一不足则全部不扣减。

---

### ★ 5. 大文件分片上传、断点续传、秒传与 OSS 直传服务端架构（与前端分片上传端到端闭环）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：支持前端稳定上传 100MB~10GB 级别的视频、设计稿或企业知识库压缩包，要求：**不打爆后端 API 内存与带宽（数据面直传 OSS/S3）**、**同内容文件毫秒秒传**、**刷新/断网自动断点续传**、**自动清理未完成的僵尸分片防存储账单爆炸**。

**2. 架构设计与核心模型**

```text
[前端浏览器 / Web Worker]                       [FastAPI 控制面]                    [OSS / S3 数据面]
  1. 抽样/全量算 SHA256 ───POST /uploads/init───▶ 查 file_blobs 表
                                                   ├─ 已存在 ──▶ 直接关联引用，返回 instant=True (秒传!)
                                                   └─ 不存在 ──▶ 调 OSS CreateMultipartUpload 拿 upload_id
                                                                 入库 upload_tasks，返回已传分片列表(断点续传)
  2. 并发请求分片签名 ────GET /uploads/{id}/part-urls──▶ 生成预签名 PUT URL (Presigned URL, 15min 有效)
  3. 并发直传分片(4~6路) ──────────────────────────PUT 分片字节流(不经过 FastAPI!)───────────────────▶ 存储 Part + 返回 ETag
  4. 全部传完通知合并 ────POST /uploads/{id}/complete──▶ 校验全部 ETag ──▶ 调 OSS CompleteMultipartUpload
                                                         落库 file_blobs + 触发异步任务(转码/RAG解析)
```

- **核心表结构**：
  - `file_blobs (id, sha256 CHAR(64) UNIQUE, oss_key, size_bytes, mime_type, ref_count, created_at)`（内容寻址去重底表）
  - `upload_tasks (id, user_id, tenant_id, upload_id, file_sha256, file_name, total_size, chunk_size, status ENUM('INIT','UPLOADING','COMPLETED','ABORTED'), expire_at)`
  - `user_files (id, tenant_id, user_id, blob_id FK, display_name, created_at)`（多租户逻辑文件映射表）。

**3. 关键实现细节**
- **控制面与数据面分离（OSS/S3 预签名直传）**：文件二进制流**绝不经过 FastAPI 服务器中转**！FastAPI 仅负责鉴权、秒传判断、生成有时效的 S3/OSS Presigned PUT URL（或 STS 临时最小权限凭证）与最终合并回调，单台 2C4G FastAPI 就能轻松支撑上千人同时传 GB 级大文件。
- **全栈联动的秒传与断点续传闭环**：
  - **前端计算 Hash 不卡 UI**：用 Web Worker + `hash-wasm` 流式分块计算 SHA-256（大文件可先算“首尾+抽样快指纹”做预检，疑似命中再全量校验防 Hash 碰撞）。
  - **断点续传恢复**：前端重新选择同一文件调 `/uploads/init`，服务端按 `(user_id, file_sha256)` 查到未完成的 `upload_tasks`，调用 OSS `ListParts`（或查本地 `uploaded_parts` 记录）返回 `[1, 2, 3, 5]`，前端直接跳过已上传分片只补传缺失块！
- **分片大小与并发控制**：S3/OSS 协议要求除最后一片外每片 ≥ 5MB（常用 `5MB ~ 10MB`，最大支持 10,000 片即 100GB）；前端控制并发池 `4~6` 路并发上传，单分片失败按指数退避重试 3 次。

**4. 高并发演进与边界兜底**
- **僵尸分片自动清理（极其重要，直接省大钱！）**：用户传了一半直接关掉浏览器，已上传的分片在 OSS 里是**持续计费**的！必须在 OSS/S3 Bucket 配置 **Lifecycle 生命周期规则**（自动 Abort 并删除超过 3 天未合并的 Multipart Upload），同时服务端定时任务将过期 `upload_tasks` 标为 `ABORTED`。
- **安全与权限防越权**：
  - 秒传时仅允许返回“创建了属于当前租户的逻辑文件记录”，绝不能直接把其他租户的敏感私有文件路径暴露给未校验完真实完整 SHA-256 的恶意探测者（防“猜 Hash 窃取他人文件”攻击：高安全场景秒传仅限**同租户内去重**，或要求前端附带随机偏移字节挑战校验）。
  - 预签名 URL 严格限定 `Content-Length` 与 MIME 白名单，下载走私有 Bucket 临时签名 URL（5 分钟过期），绝不设 Bucket 为公共可读。

**代码：**

```python
import boto3
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

s3 = boto3.client("s3", endpoint_url="https://oss-cn-hangzhou.aliyuncs.com")
BUCKET = "enterprise-files-prod"
router = APIRouter(prefix="/api/v1/uploads", tags=["uploads"])


class InitUploadReq(BaseModel):
    file_name: str
    file_sha256: str
    file_size: int
    chunk_size: int = 5 * 1024 * 1024  # 5MB


@router.post("/init")
async def init_multipart_upload(req: InitUploadReq, user: CurrentUserDep, db: DBSessionDep):
    # 1. 同租户内秒传检查（避免跨租户 Hash 探测安全隐患）
    if existing_blob := await repo.find_blob_by_sha256(db, user.tenant_id, req.file_sha256):
        user_file = await repo.link_user_file(db, user, existing_blob, req.file_name)
        await db.commit()
        return {"instant": True, "file_id": user_file.id}

    # 2. 断点续传检查：复用未完成任务的 upload_id 并返回已传分片号
    if task := await repo.find_active_task(db, user.tenant_id, user.id, req.file_sha256):
        parts = s3.list_parts(Bucket=BUCKET, Key=task.oss_key, UploadId=task.upload_id).get("Parts", [])
        uploaded_nums = [p["PartNumber"] for p in parts]
        return {"instant": False, "task_id": task.id, "uploaded_parts": uploaded_nums}

    # 3. 初始化新的 OSS 分片上传会话
    oss_key = f"tenants/{user.tenant_id}/blobs/{req.file_sha256}"
    mp = s3.create_multipart_upload(Bucket=BUCKET, Key=oss_key)
    task = await repo.create_upload_task(db, user, req, oss_key, mp["UploadId"])
    await db.commit()
    return {"instant": False, "task_id": task.id, "uploaded_parts": []}


@router.get("/{task_id}/presign-part")
async def presign_part_url(task_id: str, part_number: int, user: CurrentUserDep, db: DBSessionDep):
    task = await repo.get_user_task_or_404(db, task_id, user.id)
    # 签发 15 分钟有效的单分片直传 URL（客户端直传 OSS，不经过 FastAPI 带宽）
    url = s3.generate_presigned_url(
        "upload_part",
        Params={"Bucket": BUCKET, "Key": task.oss_key, "UploadId": task.upload_id, "PartNumber": part_number},
        ExpiresIn=900,
    )
    return {"part_number": part_number, "upload_url": url}
```

**追问点：**
- 为什么前端把分片传给 OSS 后，浏览器拿不到响应头里的 `ETag` 导致无法调用 `/complete` 合并？ → 经典全栈 CORS 坑！OSS/S3 Bucket 的跨域配置（CORS）中，除了允许 `PUT` 方法外，必须显式配置 **`ExposeHeaders: ["ETag"]`**，否则浏览器安全策略会屏蔽 JS 读取 `ETag` 响应头！
- 两个用户在同一秒上传同一个 2GB 大文件，都没有命中秒传，并发走完合并怎么办？ → `file_blobs.sha256` 建唯一索引，第二个合并请求捕获唯一约束冲突后，直接使用已存在的 `file_blobs` 记录建立 `user_files` 关联，并异步删除自己重复上传的临时 OSS Key，天然幂等。

---

## 二、AI 应用、异步任务与高并发计数调度

### ★ 6. 企业级 AI RAG 知识库流式问答系统设计（文档异步解析入库 / 混合检索 / SSE 断连 Cancel / 多租户隔离 / 引用溯源）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：面向 B2B 企业客户的多租户知识库问答系统（支持 PDF/Word/Markdown/Excel 上传入库），要求：**高召回精准回答且严控幻觉（带可点击原文页码引用溯源）**、**首字延迟 TTFT < 1.5s 的流畅 SSE 打字机体验**、**用户点“停止生成”或关闭页面立刻取消上游 LLM 停止烧钱**、**严格多租户 + 知识库级权限隔离（绝不泄露他司机密文档！）**。

**2. 架构设计与核心模型**

```text
[离线/异步入库管道 Ingestion Pipeline]
文档直传 OSS ──▶ FastAPI 建文档记录(QUEUED) ──▶ 发 Celery/Kafka 任务
                                                    ▼
          [解析 Worker(Unstructured/MinerU/Docling)] ──▶ 语义/结构化分块(保留页码/标题元数据)
                                                    ▼
          [批量 Embedding] ──▶ 双写向量库(Qdrant/pgvector) + 全文检索(ES/BM25) ──▶ 更新文档 READY

[在线问答管道 Online RAG Pipeline]
前端(fetch+AbortController) ──POST /chat/stream──▶ FastAPI(校验租户/KB权限，立即释放 DB Session!)
                                                        │
                     ┌──────────────────────────────────┴──────────────────────────────────┐
                     ▼                                                                     ▼
        [1. Query 改写(结合多轮历史)]                                           [强制带 filter: tenant_id & kb_ids!]
                     ▼                                                                     │
        [2. 混合检索: 向量 Top50 + BM25 关键词 Top50] ──▶ RRF 融合 ──▶ Cross-Encoder Rerank Top5
                     ▼
        [3. 拼装带 [1][2] 编号的 Prompt] ──▶ AsyncOpenAI Stream ──▶ 监听 request.is_disconnected()
                     │                                                ├─ 断连/取消: 立刻 close 上游流止损!
                     ▼                                                └─ 正常输出: SSE 推送 citations + delta + usage
        [4. 流结束: 独立短事务落库消息 + Token 计费审计]
```

- **核心表结构**：`knowledge_bases (id, tenant_id, visibility)`、`documents (id, kb_id, tenant_id, status, file_hash, version)`、`document_chunks (id, doc_id, kb_id, tenant_id, chunk_index, page_no, section_title, content, embedding VECTOR(1536), tsvector)`、`chat_messages (id, session_id, role, content, citations JSONB, prompt_tokens, completion_tokens)`。

**3. 关键实现细节**
- **混合检索（Hybrid Search）+ Rerank（效果提升最显著的工程杠杆）**：纯向量检索对专有名词、型号编码（如 `ERR-5042`）、人名召回极差；必须将 **稠密向量检索 + BM25 关键词全文检索** 经 **RRF（Reciprocal Rank Fusion）** 融合，再用轻量 **Reranker（如 BGE-Reranker / Cohere Rerank）** 精排取 Top 5~8，召回准确率可从 65% 跃升至 90%+。
- **引用溯源协议设计**：给送入 LLM 的每个 Chunk 标上编号 `[1]`、`[2]`，Prompt 要求模型在事实陈述后标注 `[1]`；在 SSE 推送首条事件先发 `event: citations`（含每个编号对应的 `doc_id`、`filename`、`page_no`、`snippet`），随后流式推送 `event: delta`，前端实时把 `[1]` 渲染成可悬停/点击定位 PDF 原文页的角标。
- **SSE 断连 Cancel 与防 DB 连接池泄漏**：
  - 绝不在 SSE 路由参数上挂 `Depends(get_db)` 霸占整个 30 秒生成期的数据库连接！权限校验和历史拉取必须在极短 `async with session_factory()` 内完成释放。
  - 在流式迭代中并发监听 `await request.is_disconnected()`（或捕获 `asyncio.CancelledError`），一旦前端 `AbortController.abort()` 断连，立刻 `await llm_stream.close()` 中断上游 HTTP 连接，同时将已生成的部分内容按实记账。
- **多租户与细粒度权限过滤（Pre-Filtering）**：必须在向量检索和 BM25 查询的 **Pre-Filter 阶段**强制带上 `tenant_id == user.tenant_id AND kb_id IN authorized_kb_ids`，绝不能查出 Top 50 后再在 Python 里 Post-Filter（否则容易过滤完剩下 0 条且有信息侧漏风险）。

**4. 高并发演进与边界兜底**
- **语义缓存（Semantic Cache）降本提速**：对高频重复 FAQ（如“年假怎么请”），在租户维度下用 Redis Vector 做高阈值（相似度 > 0.96）语义缓存，命中直接毫秒级流式吐出，零 LLM Token 成本！
- **多 Provider 熔断与降级路由**：上游 OpenAI / DeepSeek / 通义千问出现 429 或超时（首字 > 8s）时，通过模型路由层自动故障转移至备用模型或备用地域 Endpoint；文档更新采用 **增量内容哈希比对 + 版本号原子切换**，避免更新期间用户查到一半旧块一半新块。

**代码：**

```python
import asyncio
import json
from collections.abc import AsyncIterator
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/api/v1/rag", tags=["rag"])


def sse_pack(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.post("/chat/stream")
async def rag_chat_stream(payload: ChatReq, request: Request, user: CurrentUserDep) -> StreamingResponse:
    # 1. 短事务完成权限校验与历史读取，立即归还 DB 连接池！
    async with request.app.state.session_factory() as db:
        authorized_kb_ids = await kb_service.verify_kb_access(db, user, payload.kb_ids)
        history = await chat_repo.get_recent_turns(db, payload.session_id, limit=6)

    # 2. 多租户 Pre-Filter 混合检索 + Rerank
    chunks = await rag_engine.hybrid_search_and_rerank(
        tenant_id=user.tenant_id,
        kb_ids=authorized_kb_ids,
        query=payload.query,
        top_k=5,
    )

    async def event_generator() -> AsyncIterator[str]:
        # 首帧推送引用溯源元数据，前端立即建立角标映射
        citations = [
            {"ref": idx + 1, "doc_id": c.doc_id, "title": c.title, "page": c.page_no, "snippet": c.content[:150]}
            for idx, c in enumerate(chunks)
        ]
        yield sse_pack("citations", {"items": citations})

        stream = await llm_client.stream_rag_answer(history=history, chunks=chunks, query=payload.query)
        collected: list[str] = []
        try:
            async for delta in stream:
                # 关键：感知客户端断连/点击“停止生成”，立即关闭上游 LLM 流省 Token！
                if await request.is_disconnected():
                    break
                collected.append(delta)
                yield sse_pack("delta", {"text": delta})
            yield sse_pack("done", {"finish_reason": "stop"})
        except asyncio.CancelledError:
            raise
        finally:
            await stream.aclose()
            # 异步短事务落库对话历史与 Token 用量（用 shield 防止取消导致计费丢失）
            if collected:
                await asyncio.shield(save_chat_turn(payload.session_id, "".join(collected), citations))

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},  # 禁用 Nginx 缓冲防卡顿
    )
```

**追问点：**
- 为什么企业知识库里的复杂表格和双栏 PDF，用普通 `PyPDF2` 提取文字后 RAG 回答质量极差？ → 普通纯文本提取会把表格行/列结构与双栏阅读顺序彻底打乱；生产级文档解析必须引入版面分析引擎（如 `MinerU` / `Docling` / `Unstructured` + 多模态 VLM 解析复杂图表）转为结构化 Markdown，再按 **Markdown 标题层级做父子文档分块（Parent-Child Chunking）**——用小块做精准检索，送给 LLM 时扩展回完整父段落保留表格完整性。
- 如果文档被删除或修改了某人对该知识库的权限，如何保证立刻不再被检索到？ → 文档软删/更新同步触发异步任务按 `doc_id` 清理向量库与 ES 索引；权限变更则在每次在线检索的 **Pre-Filter** 阶段动态传入实时查出的 `authorized_kb_ids`，权限回收毫秒级生效，无需重建向量索引！

---

### ★ 7. 大数据量异步导出与任务中心设计（Celery / 流式写 CSV / 进度查询 / OSS 临时链接 / 防 OOM）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：B 端运营后台导出 50 万~200 万行订单/财务明细报表（CSV / Excel），要求：**绝不阻塞 Web 请求（不报 504 超时）**、**绝不撑爆 Worker 内存（防 OOM 137）**、**统一“任务中心”实时查进度与取消**、**导出文件加密私有存储并通过短期签名 URL 下载，到期自动销毁**。

**2. 架构设计与核心模型**

```text
前端点"导出" ──POST /exports──▶ FastAPI 校验权限+并发配额(单人最多2个运行中)
                                   │ 落库 export_tasks(PENDING) + 发 Celery 任务(专用 export 队列!)
                                   ▼ 返回 202 {task_id}
前端任务中心 ──轮询/SSE──▶ GET /exports/{task_id} (查 Redis 实时进度 progress: 0~100%)

[独立 Celery Export Worker]
   1. 游标分页/流式查询(Keyset Pagination: WHERE id > last_id LIMIT 5000，绝不用 OFFSET!)
   2. 逐批流式写入本地 /tmp 压缩 CSV (csv.writer + gzip) 或流式分片上传 OSS
   3. 每处理 1 批更新 Redis 进度 + 检查任务取消标记(export:cancel:{task_id})
   4. 上传完成 ──▶ 更新 DB status=DONE, oss_key, row_count ──▶ 删除本地临时文件 ──▶ 推送站内信通知
```

- **核心表结构**：`export_tasks (id UUID PK, tenant_id, user_id, task_type, query_params JSONB, status ENUM('PENDING','RUNNING','SUCCESS','FAILED','CANCELLED'), total_rows, processed_rows, oss_key, error_msg, expire_at, created_at)`。

**3. 关键实现细节**
- **彻底防 OOM 的 3 个核心技术点**：
  1. **严禁 `SELECT ... OFFSET 500000 LIMIT 5000` 和 `.all()`**：深分页会把数据库拖死，`.all()` 会把 100 万个 ORM 对象塞爆 8GB 内存；必须使用 **服务端游标（Server-Side Cursor / `yield_per(5000)`）** 或 **主键游标分页（`WHERE id > :last_id ORDER BY id ASC LIMIT 5000`）**，且只查 Core `Tuple` 行而非重量级 ORM 对象！
  2. **流式写出 + 写完即删**：CSV 用 `csv.writer` 逐批写磁盘临时文件（或直接流式分片传 OSS）；若必须导出 `.xlsx`，务必用 `openpyxl(write_only=True)` 或 `xlsxwriter(constant_memory=True)`，内存恒定控制在 50MB 以内！
  3. **读写分离路由**：百万级报表扫描**强制路由到数据库只读从库（Read Replica / 分析库）**，绝不允许拖慢线上交易主库！
- **任务中心队列隔离与防刷**：
  - 导出任务必须路由到**专用 Celery 队列（`-Q export_heavy`）**，绝不能和短信、订单回调等秒级高优任务共用队列造成“队头阻塞”。
  - 同一租户/用户做 **相同参数去重防连点** + **并发数限流**（如单用户同时仅允许 2 个运行中导出任务）。
- **下载安全与合规**：下载接口实时校验 `task.tenant_id == user.tenant_id` 与权限，动态生成 **5 分钟有效** 的 OSS 预签名下载链接（强制 `Content-Disposition: attachment`）；同时做好 **CSV 公式注入防护**（对以 `=`、`+`、`-`、`@` 开头的单元格前加单引号转义防 Excel 宏攻击）。

**代码：**

```python
import csv
from pathlib import Path
from sqlalchemy import select
from app.celery_app import celery_app


def _sanitize_csv_cell(val: object) -> str:
    s = "" if val is None else str(val)
    # 防止 CSV 注入攻击（Excel 公式执行）
    return f"'{s}" if s and s[0] in ("=", "+", "-", "@") else s


@celery_app.task(queue="export_heavy", bind=True, max_retries=1, soft_time_limit=1800)
def run_orders_export(self, task_id: str, tenant_id: str, filters: dict) -> None:
    tmp_path = Path(f"/tmp/export_{task_id}.csv")
    last_id, processed, batch_size = 0, 0, 5000

    try:
        update_task_status(task_id, "RUNNING")
        # utf-8-sig 写入 BOM，确保 Windows Excel 双击打开中文绝不乱码
        with tmp_path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["订单号", "金额(元)", "状态", "创建时间"])

            while True:
                # 1. 支持用户中途取消导出任务
                if redis_sync.exists(f"export:cancel:{task_id}"):
                    update_task_status(task_id, "CANCELLED")
                    return

                # 2. 只读从库 + 主键游标分页（恒定 O(1) 索引定位，恒定低内存）
                rows = fetch_orders_batch_from_replica(tenant_id, filters, last_id, batch_size)
                if not rows:
                    break

                writer.writerows(
                    [_sanitize_csv_cell(r.order_no), r.amount / 100, r.status, r.created_at.isoformat()]
                    for r in rows
                )
                last_id = rows[-1].id
                processed += len(rows)
                redis_sync.hset(f"export:prog:{task_id}", mapping={"processed": processed})

        oss_key = upload_file_to_oss(tmp_path, f"exports/{tenant_id}/{task_id}.csv")
        update_task_status(task_id, "SUCCESS", oss_key=oss_key, processed_rows=processed)
    finally:
        tmp_path.unlink(missing_ok=True)  # 无论成败必清理容器临时盘
```

**追问点：**
- 为什么导出大表数据时，主从同步只读从库（PostgreSQL Standby）运行超过 30 秒突然报错 `canceling statement due to conflict with recovery`？ → PostgreSQL 从库在回放主库 WAL 清理旧版本元组时，会与从库上的长查询冲突；解法有二：① 拆成多个短事务主键游标批次（每批 `LIMIT 5000` 耗时仅 50ms，根本不构成长事务！）；② 或在从库适当调大 `max_standby_streaming_delay`。
- 如果导出 100 万行数据，Excel 单个 Sheet 的最大行数是多少？超过怎么处理？ → `.xlsx` 单个工作表硬上限是 **1,048,576 行**，且生成巨大 `.xlsx` CPU 极慢；超过 10 万行建议默认导出 `.csv`（或 `.csv.gz` 压缩包），若业务强要求 Excel 则按每 50 万行自动切分多个 Sheet 或打包成多文件 ZIP。

---

### ★ 8. 电商/业务订单超时自动取消系统（延迟队列 / Redis ZSet / 时间轮 / 兜底扫表 / 防并发状态冲突）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：用户下单后 15~30 分钟内未支付，系统自动关闭订单、释放锁定库存与退回优惠券。要求：**触发延迟精确在秒级（≤ 5s 误差）**、**绝对不漏单（高可靠）**、**绝不能出现“用户刚在 29 分 59 秒付完款，订单却被同时取消”的并发资金事故**！

**2. 架构设计与核心模型**

```text
[下单成功] ──▶ 1. DB 落库订单(status=PENDING, expire_at=now+15m)
           ──▶ 2. 投递延迟消息(主链路: RocketMQ/RabbitMQ 延迟插件 或 Redis ZSet)

[到期触发主链路]                              [兜底补偿链路(防 MQ/Redis 丢消息)]
延迟队列到期投递 ──▶ 取消消费者 Worker ◀──── 定时扫表 Job(每 1~5 分钟扫 expire_at < now-1m 的 PENDING 单)
                         │
                         ▼
       [终极并发防线: DB 乐观状态机 CAS 更新 + 查第三方支付网关状态]
       UPDATE orders SET status='CLOSED', version=version+1
       WHERE id=:id AND status='PENDING'
                         │
               ├─ affected_rows == 1 ──▶ 幂等归还库存 + 退回优惠券(带幂等流水号)
               └─ affected_rows == 0 ──▶ 订单已支付或已取消，静默跳过！
```

**3. 关键实现细节**
- **四大延迟调度方案深度对比与选型**：

| 方案 | 精度与吞吐 | 优点 | 缺点与适用规模 |
| :--- | :--- | :--- | :--- |
| **1. MQ 延迟消息**（RocketMQ 任意级定时消息 / RabbitMQ Delayed Exchange 或 TTL+DLX） | 秒级 / 极高吞吐 | 天然持久化、集群高可用、消费重试完备 | RabbitMQ 死信队列若不同订单超时时长混用会触发队头阻塞（需按固定档位建队列或装插件）；**中大型系统首选 RocketMQ / Kafka 时间轮** |
| **2. Redis ZSet 延迟队列**（`score = expire_ts`, `member = order_id`） | 秒级 / 中高吞吐 | 实现轻量、无需额外 MQ 组件 | 需靠 Lua 原子 `ZRANGEBYSCORE + ZREM` 防多 Worker 重复抢单；Redis 宕机可能丢极少量内存任务，**必须配 DB 兜底扫表**；**中小至中型 Python 团队性价比最高** |
| **3. 进程内时间轮（Timing Wheel）** | 毫秒级 / 极高 | O(1) 插入与触发、零外部 IO | 纯内存重启即丢失，通常作为 MQ 调度器内部底层引擎使用 |
| **4. 定时任务扫 DB 表** | 分钟级 / 低 | 100% 不丢单、极简 | 高频扫大表压力大、延迟粗糙；**绝不单独用于高并发主链路，但必须作为最终兜底补偿层！** |

- **最关键的并发冲突防护（“29 分 59 秒卡点支付 vs 自动取消”同时发生怎么办？）**：
  - **第一道锁（数据库原子 CAS 状态机）**：取消订单与支付回调更新订单状态时，**均必须带前置状态条件** `WHERE order_id = ? AND status = 'PENDING'`！数据库 InnoDB 行锁保证两者严格串行，绝不可能出现两者同时成功。
  - **第二道核验（关单前先向第三方支付网关查单 + 关单）**：真正执行关闭前，主动调用微信/支付宝 `query_order` 接口确认未支付，并调用 `close_order` 关闭第三方支付单，避免用户停留在旧二维码页面事后扫码成功形成“已关闭订单却收了钱”的幽灵单！
  - **第三道兜底（迟到支付回调自动原路退款）**：万一仍收到针对已 `CLOSED` 订单的异步支付成功回调，系统自动触发原路退款并记录异常账单告警，绝不吞用户钱。

**4. 高并发演进与边界兜底**
- **Redis ZSet 热点分片**：如果待支付订单量极大（百万级），将单个 ZSet 按 `hash(order_id) % 16` 拆分为 16 个分片桶，多 Worker 并行扫描拉取。
- **幂等归还库存与优惠券**：释放库存和退券必须以 `(order_id, 'CANCEL_RELEASE')` 建唯一幂等记录表，防止网络超时重试导致同一取消单把库存加回两次！

**代码：**

```lua
-- zset_pop_due.lua：多 Worker 并发安全原子拉取到期订单，彻底防重复消费
-- KEYS[1] = order:timeout:zset
-- ARGV[1] = now_timestamp, ARGV[2] = batch_limit
local due_ids = redis.call("ZRANGEBYSCORE", KEYS[1], "-inf", ARGV[1], "LIMIT", 0, ARGV[2])
if #due_ids > 0 then
    redis.call("ZREM", KEYS[1], unpack(due_ids))
end
return due_ids
```

```python
# 取消订单核心并发安全逻辑（CAS 乐观锁 + 幂等回滚）
async def cancel_expired_order(db: AsyncSession, order_id: int) -> bool:
    # 1. 先查第三方支付网关并关闭外部支付单（防用户在关单后仍用旧码付款）
    if await pay_gateway.is_paid_or_close_failed(order_id):
        return False

    # 2. 数据库原子 CAS 变更状态：与支付回调互斥，仅一个能成功
    stmt = (
        update(Order)
        .where(Order.id == order_id, Order.status == "PENDING")
        .values(status="CLOSED", closed_at=func.now())
    )
    res = await db.execute(stmt)
    if res.rowcount == 0:
        # 说明订单已被支付或已被其他协程取消，直接幂等退出
        return False

    # 3. 同一事务内写库存归还流水（带唯一键防重复释放）并释放库存
    await stock_repo.release_stock_idempotent(db, order_id=order_id)
    await db.commit()
    return True
```

**追问点：**
- 如果 Redis ZSet Lua 脚本 `ZREM` 弹出了一批订单 ID 后，Worker 进程还没来得及执行 DB 关单就突然 OOM 崩了，这批订单是不是永远不取消了？ → 不会！因为架构里有两层保障：① 弹出后先把任务放入一个短期 `processing` 列表（或改用 Redis Stream `XREADGROUP + XACK`）；② 更根本的是有 **低频兜底扫表任务**（给 `(status, expire_at)` 建联合索引，每 2 分钟扫描 `status='PENDING' AND expire_at < NOW() - INTERVAL 1 MINUTE` 的漏网之鱼），保证最终 100% 不漏单！
- 扫表兜底任务如果线上有 5000 万历史订单，会扫全表拖垮数据库吗？ → 不会，只要建了 `(status, expire_at)` 联合索引（PostgreSQL 更可建极小的 **部分索引** `CREATE INDEX idx_pending_expire ON orders(expire_at) WHERE status = 'PENDING'`！），索引里永远只存当前未支付的几千条活跃订单，毫秒级完成扫描零压力。

---

### ★ 9. 高并发点赞、浏览量与热榜计数系统（Redis 写缓冲 / 批量落库 / ZSet 榜单 / 防刷）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：内容社区/短视频/商品详情页的点赞（严格一人一赞、支持取消、需查“当前用户是否已点赞”）、浏览量 PV/UV（允许极轻微最终一致误差）与实时 24 小时热榜 Top 100。
- **核心痛点**：爆款帖子每秒数万次点赞与浏览，如果直接写 MySQL `UPDATE posts SET likes = likes + 1`，瞬间触发极度严重的 InnoDB 热点行锁冲突把数据库打瘫。

**2. 架构设计与核心模型**

```text
[写链路：点赞 / 浏览]
Client ──▶ FastAPI ──▶ 防刷风控(IP/UID令牌桶 + 重复操作拦截)
                          │
            ┌─────────────┴─────────────┐
            ▼                           ▼
  [Redis 写缓冲层(毫秒级)]         [异步事件流 Kafka/Stream]
  - like:users:{post_id} (Set/Bitmap)    │ (按 post_id 聚合 5~10s 窗口)
  - post:cnt:{post_id} (Hash: likes/pv)  ▼
  - post:uv:{post_id} (HyperLogLog)  [批量落库消费者]
  - hot:rank:24h (ZSet 实时热榜)       ──▶ 批量 MERGE / ON DUPLICATE KEY UPDATE MySQL
                                           (将 10 万次单行更新合并为 1 次批量写!)
```

- **核心表结构**：`post_likes (id, post_id, user_id, status SMALLINT, updated_at, UNIQUE KEY uk_post_user (post_id, user_id))`、`post_counters (post_id PK, like_count BIGINT, view_count BIGINT, updated_at)`。

**3. 关键实现细节**
- **三种计数场景的 Redis 数据结构黄金选型**：
  - **点赞关系与数量**：
    - 普通帖子：Redis `Set`（或超爆款上百万赞用 **Redis Bitmap / RoaringBitmap**，`SETBIT like:{post_id} {user_id} 1`，100 万用户仅占 125KB 内存！）判断用户是否已点赞；配合 Hash `HINCRBY post:cnt:{post_id} likes 1` 维护总数；Lua 脚本保证“判重 + 置位 + 计数增减 + 写变更脏集合”四步原子完成。
  - **浏览量 PV / UV**：
    - PV 直接 `HINCRBY` 累加并定时刷库；UV（独立访客去重）使用 **Redis HyperLogLog（`PFADD` / `PFCOUNT`）**，标准误差仅 0.81%，无论 1 万还是 1 亿独立访客，**固定仅占 12KB 内存**！
  - **实时热榜（带时间衰减）**：
    - 用 Redis `ZSet`（按小时分桶 `hot:rank:2026041514`），点赞/评论/浏览按权重加分（`ZINCRBY`），用 `ZUNIONSTORE` 合并近 24 小时并赋予近期更高衰减权重（如牛顿冷却/Hacker News 重力公式），查询 Top 100 仅需 `ZREVRANGE 0 99`（O(log N) 毫秒级）。
- **Write-Back（写缓冲批量落库）防丢与一致性**：
  - 后台定时/流式聚合器每隔 5~10 秒从脏集合或 Kafka 拉取增量，合并同一 `post_id` 的增量（如 5 秒内收到 +300 和 -20，合并为单条 `UPDATE post_counters SET like_count = like_count + 280`），对 DB 写压力直降 100~1000 倍！
  - 点赞明细流水发往 Kafka 批量 `INSERT ... ON DUPLICATE KEY UPDATE` 落库，防止 Redis 淘汰冷帖数据时丢失历史点赞关系。

**4. 高并发演进与边界兜底**
- **冷热数据分离（防 Redis 内存被 5 年前老帖子撑爆）**：Redis 只缓存近 7 天活跃帖子的点赞状态与计数（加 TTL）；冷帖 Cache Miss 时先从 DB 回源加载，或用单条点查 `post_likes` 兜底。
- **防恶意刷赞/刷浏览**：① 同一用户对同一帖 1 秒内疯狂点击/取消做防抖限流；② PV 统计按 `(ip_or_uid, post_id)` 加 60 秒 Redis 去重标记防 F5 狂刷；③ 结合风控模型识别黑产机刷账号，对可疑账号执行 **“影子点赞”**（给刷手自己返回成功+计数+1，实际不计入全局热榜与真实落库）。

**代码：**

```lua
-- toggle_like.lua：原子切换点赞状态 + 同步计数与热榜权重 + 标记脏数据待刷库
-- KEYS[1]=like:set:{pid}, KEYS[2]=post:cnt:{pid}, KEYS[3]=hot:rank:cur, KEYS[4]=like:dirty_pids
-- ARGV[1]=user_id, ARGV[2]=post_id
local is_member = redis.call("SISMEMBER", KEYS[1], ARGV[1])
local delta = 0
if is_member == 1 then
    redis.call("SREM", KEYS[1], ARGV[1])
    delta = -1
else
    redis.call("SADD", KEYS[1], ARGV[1])
    delta = 1
end

local new_count = redis.call("HINCRBY", KEYS[2], "likes", delta)
if new_count < 0 then
    redis.call("HSET", KEYS[2], "likes", 0)
    new_count = 0
end
redis.call("ZINCRBY", KEYS[3], delta * 5, ARGV[2])  -- 点赞权重为 5 分
redis.call("SADD", KEYS[4], ARGV[2])                -- 记入脏集合供异步批量刷库
return {delta == 1 and 1 or 0, new_count}
```

**追问点：**
- 列表页一次返回 20 篇帖子，如何高效批量判断当前登录用户对这 20 篇分别点没点赞？ → 绝不能在循环里发 20 次 Redis 请求！使用 **Redis Pipeline** 一次性发出 20 条 `SISMEMBER`（或 `GETBIT`）命令，单次 RTT（< 2ms）拿回全部布尔状态；未命中缓存的冷帖合并成一条 `SELECT post_id FROM post_likes WHERE user_id = ? AND post_id IN (...)` 查库回填。
- 如果点赞明细从 `Set` 切换到 `Bitmap`，但 `user_id` 是雪花算法生成的 64 位超大整数（如 `18293012938123`）怎么办？ → 严禁直接拿超大 64 位整数做 `SETBIT` 偏移量，否则一条命令直接申请几百 MB 连续内存撑爆 Redis！必须使用连续自增内部 ID、或将用户分片桶映射、或直接使用 Redis 模块 **RoaringBitmap**（稀疏压缩位图）。

---

## 三、全栈交互、实时通信与平台治理架构

### 10. 扫码登录全链路架构设计（二维码状态机 / Redis TTL / 长轮询 vs WebSocket / 防劫持）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：PC Web 端展示二维码，已登录的手机 App 扫码 → 手机端展示“确认登录”弹窗 → 用户点击确认 → PC 端自动获得登录态进入系统。要求：**安全防劫持/防重放**、**状态切换实时（< 1s）**、**二维码 2 分钟自动过期**、**零数据库写压力（全走 Redis 短周期状态机）**。

**2. 架构设计与核心模型**

```text
[二维码状态机（Redis Key: qr:login:{qr_id}，TTL = 120s）]
  WAITING (待扫码) ──App扫码──▶ SCANNED (已扫码待确认) ──App点确认──▶ CONFIRMED (签发一次性 ticket)
         │                             │                                      │
         └────────── 120s超时 ─────────┴──App取消──▶ CANCELLED / EXPIRED      ▼
                                                                     PC 用 ticket 换 JWT/Cookie

[全链路交互时序]
1. PC Web ──POST /auth/qr/create──▶ FastAPI 生成随机 qr_id(高熵256bit) + nonce 存 Redis(WAITING, 120s)
2. PC Web ──GET  /auth/qr/poll?qr_id=..──▶ 长轮询(挂起最多25s等待状态变更，或 WebSocket 推送)
3. 手机App ──POST /auth/qr/scan (带App自身JWT)──▶ 校验状态为 WAITING → 原子改为 SCANNED + 签发 confirm_token
4. 手机App ──POST /auth/qr/confirm (带JWT + confirm_token)──▶ 校验同人操作 → 改为 CONFIRMED + 生成一次性 auth_ticket
5. PC Web 长轮询收到 CONFIRMED + auth_ticket ──▶ POST /auth/qr/exchange 换取 PC 端 HttpOnly Cookie / JWT (立即销毁 qr_id!)
```

**3. 关键实现细节**
- **长轮询（Long Polling）vs WebSocket / SSE 选型**：
  - 扫码登录是 **极低频、短生命周期（最多 2 分钟）且单向通知** 的场景；维持全双工 WebSocket 连接架构过重。
  - **2026 推荐选型**：**SSE（Server-Sent Events）或轻量长轮询（Long Polling + Redis Pub/Sub 唤醒）**——PC 发起 `GET /qr/wait?qr_id=xxx`，FastAPI 订阅 `qr:event:{qr_id}` 并挂起等待最多 25 秒，手机一扫码立刻通过 Pub/Sub 秒级唤醒返回新状态，既零轮询浪费又无需维护复杂 WS 集群！
- **核心安全防线（面试官最爱深挖的 3 大攻击防护！）**：
  1. **防二维码劫持 / 钓鱼诱导攻击（QRLJacking）**：攻击者把登录二维码截图发给受害者骗其扫码。防御措施：① 缩短二维码 TTL（60~120 秒）且只能被扫一次（`SCANNED` 后拒绝二次扫码）；② 手机端确认页必须醒目展示 **PC 端发起方的 IP 归属地、浏览器设备信息**，强制二次点击确认；③ 敏感系统可要求手机端展示 2 位数字验证码或 PC 与手机绑定同设备防代扫。
  2. **防偷换确认人**：步骤 3 扫码时在 Redis 绑定 `scanned_by_uid` 并返回一个临时 `confirm_token` 给手机，步骤 4 确认时必须同时校验 `current_uid == scanned_by_uid` 且 `confirm_token` 匹配。
  3. **防中间人截获登录态**：`CONFIRMED` 阶段不直接把长效 Refresh Token 暴露在明文轮询结果里，而是返回仅 30 秒有效、**绑定了初始 PC 浏览器 `client_nonce` Cookie** 的一次性 `auth_ticket`，PC 用它走 POST 接口原子消费（`GETDEL`）换取 `HttpOnly + Secure + SameSite=Lax` 登录 Cookie！

**4. 高并发演进与边界兜底**
- **防止海量挂起连接耗尽资源**：长轮询必须跑在异步 FastAPI 协程中（单 Worker 轻松挂起数千个等待协程，几乎零 CPU 占用），同时做好单 IP 生成二维码频率限流（防恶意刷爆 Redis 内存）。
- **Pub/Sub 丢通知竞态兜底**：长轮询请求进来时，先订阅 `qr:event:{qr_id}` **再**查一次 Redis 当前状态（Double-Check），避免“刚查完是 `WAITING`，还没来得及 `SUBSCRIBE`，手机就已经扫完了”导致白白傻等 25 秒！

**代码：**

```python
import asyncio
import json
import secrets
from fastapi import APIRouter, HTTPException, Request

router = APIRouter(prefix="/api/v1/auth/qr", tags=["qr-auth"])


@router.get("/poll")
async def poll_qr_status(qr_id: str, expected_status: str, request: Request):
    """基于 Redis Pub/Sub 唤醒的异步长轮询（近零空转、毫秒级响应）"""
    redis = request.app.state.redis
    key, channel = f"qr:login:{qr_id}", f"qr:evt:{qr_id}"

    pubsub = redis.pubsub()
    await pubsub.subscribe(channel)
    try:
        # Double-Check：先订阅再查当前态，彻底消灭状态切换通知丢失竞态
        raw = await redis.get(key)
        if not raw:
            return {"status": "EXPIRED"}
        data = json.loads(raw)
        if data["status"] != expected_status:
            return data

        # 挂起等待最多 25 秒，或直到手机端触发状态变更唤醒
        async with asyncio.timeout(25):
            async for msg in pubsub.listen():
                if await request.is_disconnected():
                    return {"status": "DISCONNECTED"}
                if msg["type"] == "message":
                    return json.loads(msg["data"])
    except TimeoutError:
        return {"status": expected_status}  # 超时返回当前态，前端自动发起下一轮长轮询
    finally:
        await pubsub.unsubscribe(channel)
        await pubsub.aclose()
```

**追问点：**
- 如果 PC 端创建二维码时被脚本恶意刷了 100 万次 `POST /auth/qr/create`，会有什么后果？怎么防？ → 可能导致 Redis 内存瞬间被打满驱逐正常业务 Key！必须对 `/qr/create` 做严格 IP 级令牌桶限流（如单 IP 每分钟最多 10 次），同时给二维码 Key 设置短 TTL（120s）并独立划分 Redis 实例或配置 `volatile-ttl` 淘汰策略。
- 手机扫码后如果用户直接杀掉 App 既不点确认也不点取消，PC 页面怎么恢复？ → Redis Key 本身保留初始 120 秒 TTL（扫码时不无限续期），到期自动变为 `EXPIRED`，PC 端展示“二维码已过期，点击刷新”蒙层重新拉取新码。

---

### 11. 实时消息通知与分布式 WebSocket 集群架构（连接路由 / Redis PubSub 或 MQ 广播 / 离线补偿）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：为站内信、审批提醒、在线协作通知、客服 IM 提供低延迟双向推送，支撑 **10 万~50 万同时在线长连接**，支持 **多端同时在线**（同用户 PC + 手机同时收到）、**单节点发版重启断线自动重连不丢消息**、**离线消息上线精准补偿**。

**2. 架构设计与核心模型**

```text
                       [业务服务: 订单/审批/AI任务完成]
                                    │ 1. 先落库 notifications 表(生成全局递增 seq_id)
                                    │ 2. 发 MQ / 查用户路由表定向推送
                                    ▼
                        [消息推送网关 / 分发中心]
                      查 Redis 路由: ws:route:{uid} -> {gw_node_1, gw_node_3}
                                    │
            ┌───────────────────────┴───────────────────────┐
            ▼ (定向发布至节点专属 Channel: gw:push:node_1)     ▼ (gw:push:node_3)
   [FastAPI WS 节点 1]                             [FastAPI WS 节点 3]
   本地内存 ConnectionManager                       本地内存 ConnectionManager
   {uid -> set[WebSocket]}                         {uid -> set[WebSocket]}
            │                                               │
            ▼ (实时下发 + 附带 seq_id)                        ▼
        [用户 PC 浏览器]                                 [用户 手机端]
```

- **核心表结构**：`notifications (id BIGINT PK, user_id, tenant_id, type, payload JSONB, is_read BOOLEAN, created_at)`（持久化消息底表，主键或用户维度单调递增 `seq_id` 是防丢消息的定海神针！）。

**3. 关键实现细节**
- **为什么单机 WebSocket 一旦扩到 2 台以上就会失效？如何做跨节点路由？**
  - WebSocket 是**有状态长连接**，用户 A 连在 Node 1，业务请求落到 Node 2 想给 A 推消息时，Node 2 本地内存里根本没有 A 的 Socket！
  - **小中型集群（< 20 节点）**：所有 WS 节点订阅同一个 Redis Pub/Sub 通道（或按节点 ID 订阅专属通道 `gw:node:{node_id}`），同时在 Redis 维护轻量路由表 `SADD ws:route:{uid} {node_id}`（心跳续期 TTL 60s），发消息时**精准定向推给目标所在节点**（避免全集群无脑广播浪费 CPU 与带宽！）。
  - **超大型集群（百万连接）**：引入专门的无状态接入网关层（Go/Rust 写的 `Centrifugo` 或自研网关），Python FastAPI 只做纯无状态业务逻辑，通过 gRPC/HTTP 调网关发消息，彻底解放 Python 内存与发版负担！
- **心跳保活（Heartbeat）与防僵尸连接**：
  - TCP 半开连接（如用户进电梯突然断网）服务端无法立刻感知，必须实现应用层心跳：客户端每 25 秒发 `{"type":"ping"}`，服务端回 `pong` 并续期路由 TTL；服务端若 60 秒未收到心跳主动 `close()` 清理内存引用防 OOM。
- **不丢消息与离线/断线重连补偿（拉推结合，极其关键！）**：
  - **推只是加速，拉才是可靠兜底**！每条消息落库分配单调递增 `seq_id`（或 `id`）；前端本地持久化记录已收到的最大 `last_seq_id`。
  - 无论是用户离线重新上线、还是服务端发版导致断线重连，建连成功第一件事就是发 `GET /notifications/sync?after_seq={last_seq_id}` 增量拉取期间漏掉的所有消息，客户端按 `id` 去重渲染，做到 **100% 必达不丢、绝不重复**！

**4. 高并发演进与边界兜底**
- **WS 网关发版惊群重连防护（Thundering Herd）**：节点重启导致 2 万连接同时断开，如果前端统一写死“断线后 1 秒重连”，瞬间 2 万个握手+拉离线消息请求会把集群直接打死！前端必须采用 **指数退避 + 随机抖动（Exponential Backoff + Full Jitter，如 1~15s 随机分散重连）**。
- **单连接慢消费防 OOM**：对网络极差的客户端，每个 WS 绑定有界发送队列（如 `asyncio.Queue(maxsize=100)`），队列满时直接踢掉慢连接让其走重连增量拉取，防止堆积百万条未发消息把 WS 节点撑爆。

**代码：**

```python
import asyncio
import json
from collections import defaultdict
from fastapi import FastAPI, WebSocket, WebSocketDisconnect


class DistributedWSManager:
    def __init__(self, node_id: str, redis) -> None:
        self.node_id = node_id
        self.redis = redis
        self.local_conns: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, user_id: str, ws: WebSocket) -> None:
        await ws.accept()
        self.local_conns[user_id].add(ws)
        # 注册用户 -> 当前网关节点路由（多端在线可对应多个节点）
        await self.redis.sadd(f"ws:route:{user_id}", self.node_id)
        await self.redis.expire(f"ws:route:{user_id}", 90)

    async def disconnect(self, user_id: str, ws: WebSocket) -> None:
        self.local_conns[user_id].discard(ws)
        if not self.local_conns[user_id]:
            self.local_conns.pop(user_id, None)
            await self.redis.srem(f"ws:route:{user_id}", self.node_id)

    async def publish_to_user(self, user_id: str, payload: dict) -> None:
        # 定向查出目标用户所在的所有节点，精准投递避免全集群广播风暴
        nodes = await self.redis.smembers(f"ws:route:{user_id}")
        msg = json.dumps({"user_id": user_id, "payload": payload}, ensure_ascii=False)
        for nid in nodes:
            await self.redis.publish(f"ws:node:{nid}", msg)

    async def start_node_subscriber(self) -> None:
        # 每个节点仅监听自己的专属频道，收到后分发给本机活跃 Socket
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(f"ws:node:{self.node_id}")
        async for raw in pubsub.listen():
            if raw["type"] == "message":
                data = json.loads(raw["data"])
                for ws in list(self.local_conns.get(data["user_id"], ())):
                    try:
                        await ws.send_json(data["payload"])
                    except Exception:
                        await self.disconnect(data["user_id"], ws)
```

**追问点：**
- WebSocket 握手请求不支持浏览器原生自定义 `Authorization` HTTP Header，怎么安全做鉴权？ → 严禁把长效 JWT 直接拼在 URL query（`wss://.../ws?token=eyJ...`，会完整明文留在 Nginx Access Log 和浏览器历史里造成泄密！）；正确做法有两种：① 同域 Web 复用 `HttpOnly + Secure` Cookie 自动随握手发送；② 跨域或 App 端先通过普通 HTTPS POST 换取一个 **10 秒有效、仅可使用一次的一次性 `ws_ticket`** 拼在 URL，或建连后首帧必须在 3 秒内发送 Auth 认证包否则断开。
- 为什么 Redis Pub/Sub 本身不保证可靠性，在这个架构里却可以放心使用？ → 因为消息的可靠性是由 **先落库 DB + 断线重连按 `after_seq` 拉取补偿** 保证的！Redis Pub/Sub 只承担“在线态实时触达加速通道”的角色，哪怕极端瞬间丢了一次广播，客户端下次心跳或拉取同步依然能 100% 补齐，这就是经典的 **“推拉结合”** 设计精髓。

---

### 12. BFF 聚合层与后端微服务 API 边界划分（全栈视角：何时放 Node BFF、何时放 Python FastAPI）

**答案要点：**

**1. 需求澄清与核心痛点**
- **核心场景**：中大型团队往往同时维护 Web 管理后台、H5 移动端、小程序、App 等多端，且底层拆分为用户、订单、商品、AI、支付等多个微服务。全栈架构中最常见的争议是：**“页面接口聚合、字段裁剪、SSR 数据预取到底放 Next.js/Node BFF 层，还是直接由 Python FastAPI 对外提供？”**

**2. 架构设计与职责边界模型**

```text
  [PC Web / Next.js]        [App / 小程序]        [第三方开放 API]
          │                       │                       │
          ▼                       ▼                       │
  ┌─────────────────────────────────────────┐             │
  │   BFF 层 (Next.js Server / Node / FastAPI BFF)        │
  │   职责: 多端差异化裁剪 / 并行接口聚合 / SSR直出 / UI适配 │
  └───────────────────┬─────────────────────┘             │
                      │ (内部 RPC / HTTP + OpenAPI 契约)    ▼
  ┌───────────────────┴─────────────────────────────────────┐
  │       领域核心服务层 (Python FastAPI / Go / Java)         │
  │   职责: 领域规则 / 事务一致性 / 数据权限 / AI 编排 / 计费  │
  └─────────────────────────────────────────────────────────┘
```

**3. 关键实现细节（清晰决策矩阵）**

| 能力维度 | 放在 **Node / Next.js BFF** | 放在 **Python FastAPI 领域后端** |
| :--- | :--- | :--- |
| **核心优势场景** | 1. **SSR / RSC 服务端首屏渲染直出**（SEO 与极速 LCP）<br>2. **按端裁剪聚合**（同一商品详情，PC 吐 40 个字段，小程序只吐 8 个字段）<br>3. 前端 UI 强耦合的数据整形（如拼装树形导航菜单、前端路由鉴权 Cookie 转发）<br>4. 与前端共享 Zod/TS 类型与表单规则 | 1. **所有核心业务不变量与写事务**（下单、扣款、库存、状态机）<br>2. **统一认证授权与行级数据权限**（绝不信任 BFF 传来的裸 `user_id`）<br>3. **重数据/重计算/AI 生态**（SQLAlchemy、RAG、向量检索、报表导出、Celery）<br>4. **跨多端复用的标准领域 API 与对外开放 API** |
| **绝对禁止放入的事** | ❌ 直连业务主库写 SQL 绕过后端领域校验<br>❌ 编写核心计费/权限/状态机逻辑<br>❌ 成为全链路性能单点（同步串行调 10 个接口） | ❌ 为某个页面的临时按钮文案/前端表格列顺序疯狂加专属奇葩字段<br>❌ 承担 HTML 模板渲染与多端 UI 强绑定拼装 |

- **全栈团队何时需要独立 BFF，何时直接 FastAPI 一体打通？**
  - **1~15 人敏捷团队 / 单一 Web 端（如中后台 SaaS）**：**不要硬上独立 Node BFF！** 增加一层网络跳数、一套运维监控和一次类型转换纯属过度设计；FastAPI 本身极轻快，直接通过 OpenAPI 生成前端 TS SDK 即可高效闭环（或者直接用 Next.js RSC Server Component 充当轻量 BFF 调 FastAPI）。
  - **多端差异极大（PC + App + 小程序）或微服务超过 5 个**：引入 BFF 价值极高——通过 `Promise.allSettled` / `asyncio.gather` 在内网并行聚合多个微服务并实现**非核心模块优雅降级**（比如“推荐猜你喜欢”服务挂了，BFF 吞掉局部错误返回空列表，保证商品核心详情与下单按钮 100% 可用！）。

**4. 高并发演进与边界兜底**
- **BFF 并发聚合与局部降级**：所有下游调用必须并行（绝不串行 `await`）+ 独立短超时（非核心模块超时 300ms 直接降级兜底）。
- **防止鉴权与 TraceId 在 BFF 断链**：BFF 必须将用户的原始 `Authorization` / `Cookie` 和 `X-Request-Id` 原样透传给后端领域服务，领域服务独立完成最终权限判定（零信任原则）。

**代码：**

```python
import asyncio
import httpx
from fastapi import APIRouter

router = APIRouter(prefix="/bff/v1", tags=["bff"])


@router.get("/dashboard/{user_id}")
async def get_dashboard_aggregate(user_id: str, http: HttpClientDep) -> dict:
    """聚合层典范：内网并行拉取核心+非核心下游，非核心超时自动局部降级不拖垮整页"""
    core_task = http.get(f"http://order-svc/internal/users/{user_id}/summary", timeout=1.5)
    rec_task = http.get(f"http://ai-rec-svc/internal/users/{user_id}/recs", timeout=0.4)
    banner_task = http.get("http://cms-svc/internal/banners", timeout=0.4)

    core_res, rec_res, banner_res = await asyncio.gather(
        core_task, rec_task, banner_task, return_exceptions=True
    )

    # 核心数据失败才向上报错；推荐与营销位失败静默降级为空，保障首屏高可用
    if isinstance(core_res, Exception) or core_res.status_code != 200:
        raise RuntimeError("核心账户汇总服务不可用")

    recs = rec_res.json() if not isinstance(rec_res, Exception) and rec_res.status_code == 200 else []
    banners = banner_res.json() if not isinstance(banner_res, Exception) and banner_res.status_code == 200 else []
    return {"summary": core_res.json(), "recommendations": recs, "banners": banners, "degraded": not recs}
```

**追问点：**
- BFF 模式和 GraphQL 有什么关系？什么情况下选 GraphQL 替代手写 BFF？ → 两者都在解决“客户端过度获取（Over-fetching）与多次往返（Under-fetching）”问题；如果前端页面形态极其多变（如多维 BI 面板、复杂社交图谱）选 GraphQL，但 GraphQL 会带来 N+1 查询（需 DataLoader）、缓存难以走 HTTP CDN 和复杂度攻击（恶意深嵌套查询）等治理成本；大多数企业级全栈项目使用 **FastAPI OpenAPI + 按需轻量 BFF** 的工程可控性更高。
- 全栈项目引入 Next.js RSC 作为 BFF 层后，怎么避免用户登录 Cookie 转发时的安全隐患？ → 采用 **BFF Token Handler 模式**：前端浏览器只持有 `HttpOnly` Session Cookie（JS 完全读不到 Access Token，免疫 XSS 窃取），Next.js BFF 服务端根据 Session Cookie 换取/附带内网 JWT 转发给 Python FastAPI，做到安全与体验双赢。

---

### 13. 高可靠 Webhook 开放平台回调推送系统（异步投递 / 指数退避重试 / 签名验签 / 熔断隔离）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：参考 Stripe / GitHub / 支付网关的开放平台 Webhook 引擎——当业务发生事件（如 `order.paid`、`invoice.created`），向商户配置的外部回调 URL 实时推送 JSON 事件。要求：**至少一次投递（At-Least-Once）且可幂等去重**、**防恶意 SSRF 攻击内网**、**防某个故障慢商户把整个平台的推送队列拖死（隔离+熔断）**、**提供完整投递日志与一键手动重放**。

**2. 架构设计与核心模型**

```text
[业务主库事务]
  1. 写业务表 + 同事务写 outbox_events(事务发件箱，保事件零丢失!)
        │ (CDC / Outbox Relay 异步转发)
        ▼
[Webhook 调度中心] ──▶ 匹配商户订阅 webhook_endpoints ──▶ 生成 webhook_deliveries(PENDING)
        │ (写入高优正常队列 / 延迟重试队列 / 慢商户隔离队列)
        ▼
[异步推送 Worker (httpx)]
  ├─ 校验目标 IP 非内网(防 SSRF!) + 检查该 Endpoint 熔断器状态
  ├─ 计算 HMAC-SHA256 签名(t=ts, v1=sig) + 附带全局唯一 event_id
  ├─ 严格短超时 POST (Connect 3s, Read 10s, 禁止自动跟随 302 重定向!)
  ├─ 收到 2xx ──▶ 标记 DELIVERED + 记录响应摘要
  └─ 非 2xx / 超时 ──▶ 指数退避重试(1m → 5m → 30m → 2h → 6h → 24h)
                        ├─ 连续失败达阈值(如连续 50 次) ──▶ 自动熔断禁用 Endpoint + 发邮件告警
                        └─ 超过最大重试 ──▶ 进死信 DLQ，支持商户控制台人工一键 Replay
```

- **核心表结构**：`webhook_endpoints (id, tenant_id, url, secret_encrypted, subscribed_events TEXT[], status ENUM('ACTIVE','DISABLED','CIRCUIT_OPEN'), consecutive_failures)`、`webhook_deliveries (id, event_id, endpoint_id, payload JSONB, attempt_count, next_retry_at, status, last_http_status, last_latency_ms)`。

**3. 关键实现细节**
- **安全签名防篡改 + 防重放（Stripe 行业标准）**：
  - 请求头携带 `X-Webhook-Id`（幂等去重键）、`X-Webhook-Timestamp`（Unix 秒级时间戳）、`X-Webhook-Signature`（`HMAC-SHA256(secret, f"{timestamp}.{raw_body}")`）。
  - 接收方验签两步走：① 校验 `abs(now - timestamp) <= 300s`（防重放攻击）；② 使用常量时间比较 **`hmac.compare_digest()`**（防时序侧信道攻击！），并支持双密钥滚动切换（Rotating Secrets）。
- **防 SSRF（服务端请求伪造）致命安全漏洞**：
  - 商户可能把 Webhook URL 恶意填成 `http://169.254.169.254/latest/meta-data/`（窃取云主机元数据凭证）或 `http://10.0.0.5:6379/`（攻击内网 Redis）！
  - **防御铁律**：每次发请求前解析 DNS 后校验目标 IP **严禁落在私网/回环/链路本地网段**（`ip.is_private or ip.is_loopback or ip.is_link_local`），且强制 `follow_redirects=False`（防止外网 URL 返回 302 跳转到内网 IP 绕过检查！），生产更推荐出口流量统一走隔离的无内网权限 NAT/Squid 出网代理。
- **防“慢商户/故障商户”引发队头阻塞（Noisy Neighbor 隔离）**：
  - 按 `endpoint_id` 限制最大并发投递数（如单商户最多 5 并发），将失败重试流量与首次实时投递流量拆分到**独立队列**，避免某商户宕机堆积 10 万条重试消息堵死全平台正常商户的实时通知；连续失败超标直接触发熔断并邮件通知商户修复。

**4. 高并发演进与边界兜底**
- **事务发件箱（Transactional Outbox）保不丢事件**：支付成功落库与写入 `outbox_events` 在同一个数据库事务内原子提交，彻底杜绝“DB 提交成功但发 MQ 前进程崩溃导致永不回调商户”的事故。
- **商户端幂等约定**：明确告知商户系统为 At-Least-Once 投递，商户侧必须以 `X-Webhook-Id` 作为幂等键落表去重，且要求商户收到后先立刻返回 `200 OK` 再异步处理自身重逻辑（避免超过 10 秒超时触发我方重复推送）。

**代码：**

```python
import hashlib
import hmac
import ipaddress
import socket
import time
from urllib.parse import urlparse
import httpx


def sign_webhook_payload(secret: str, timestamp: int, raw_body: bytes) -> str:
    signed_content = f"{timestamp}.".encode() + raw_body
    sig = hmac.new(secret.encode(), signed_content, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={sig}"


def assert_safe_public_url(url: str) -> None:
    """SSRF 严格防护：禁止回调指向内网/本机/云元数据 IP"""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("非法 Webhook URL")
    for info in socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM):
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise ValueError(f"禁止向内网/保留地址发起 Webhook: {ip}")


async def deliver_once(client: httpx.AsyncClient, url: str, secret: str, event_id: str, raw_body: bytes) -> int:
    assert_safe_public_url(url)
    ts = int(time.time())
    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Id": event_id,
        "X-Webhook-Timestamp": str(ts),
        "X-Webhook-Signature": sign_webhook_payload(secret, ts, raw_body),
    }
    # 严禁自动跟随重定向，防 302 跳转到内网 IP 绕过 SSRF 校验
    resp = await client.post(
        url, content=raw_body, headers=headers, timeout=httpx.Timeout(10.0, connect=3.0), follow_redirects=False
    )
    return resp.status_code
```

**追问点：**
- 仅仅在请求前校验了一次 `socket.getaddrinfo` 就能 100% 防住 DNS Rebinding（DNS 重绑定）攻击吗？ → 不能！攻击者可配置 TTL=0 的恶意域名，第 1 次校验解析返回公网 IP，下一毫秒 `httpx` 真正发请求二次解析时返回 `127.0.0.1` 绕过防线；最高安全级别应将校验后拿到的**确定公网 IP 直接绑定连接**（自定义 Transport 指定目标 IP + 保留 `Host` 头与 TLS SNI），或全量出网流量经隔离的专用外网代理节点发出（该节点网络层彻底禁止路由到内网网段）。
- 商户需要轮换 Webhook 签名密钥（Secret），如何在不停业务、不丢回调的前提下平滑切换？ → 支持每个 Endpoint 存在两个有效期重叠的 Secret（当前主密钥 + 24 小时宽限期的旧密钥），过渡期平台同时签出 `v1=new_sig,v1=old_sig` 两个签名，商户无感升级到新密钥后再废弃旧密钥。

---

### 14. 读多写少详情页的多级缓存架构（本地缓存 + Redis + DB / 广播失效 / 热点探测）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：电商爆款商品详情页、热点资讯/活动配置页，特点是 **极高读 QPS（10 万~50 万/秒）、极低写频次（改价/改文案）**，单凭 Redis 集群也扛不住超大热 Key（某个明星官宣帖或 1 元秒杀品瞬间 30 万 QPS 全砸到同一台 Redis 分片节点，瞬间打爆网卡带宽！）。

**2. 架构设计与核心模型**

```text
Client ──▶ [L0: CDN / Nginx 静态与边缘微缓存 (可拦截非个性化静态骨架)]
                 │ Miss
                 ▼
          [FastAPI 业务节点集群]
                 │
    ┌────────────┴─────────────────────────────────────────────┐
    ▼ [L1: 进程内本地缓存 TTLCache (亚毫秒, 0网络开销, TTL 15~60s)]
    │ Miss
    ▼ [L2: Redis 分布式缓存 (1~3ms, TTL 10~30min + 随机抖动)]
    │ Miss ──▶ Singleflight 进程内合并 + 分布式互斥锁(仅放行 1 个回源 DB!)
    ▼ [L3: MySQL / PostgreSQL 主从只读库]

[数据更新与多级缓存一致性广播链路]
管理后台修改详情 ──▶ 1. 更新 DB ──▶ 2. 删除 L2 Redis Key
                                 ──▶ 3. Redis Pub/Sub(或 Binlog Canal + MQ) 广播全集群
                                        ──▶ 所有 FastAPI Pod 同步删除各自 L1 本地缓存!
```

**3. 关键实现细节**
- **为什么 L1 本地缓存必须配“广播失效 + 极短兜底 TTL”？**
  - L1 缓存在每个 Pod 进程内存里（如 `cachetools.TTLCache(maxsize=5000, ttl=30)`），如果不广播失效，后台改完商品价格后，不同 Pod 会展示新旧不一的脏数据；通过 **DB 更新后删 Redis + Redis Pub/Sub 推送 `cache:evict:{key}`**，所有 Pod 在 10ms 内清空自己的 L1 缓存；即便极端情况某 Pod 漏收广播，30 秒极短 TTL 也能兜底最终一致！
- **缓存三大经典灾难的一体化防线**：
  1. **防击穿（热 Key 过期瞬间百万并发打穿 DB）**：应用层 **`Singleflight`（同进程内并发请求合并为 1 次回源）** + Redis 分布式互斥锁（或 **逻辑过期异步刷新**：Value 里带 `logical_expire_ts`，过期后先立即返回旧值给用户零阻塞，同时仅由 1 个拿到锁的后台协程异步重建缓存！）。
  2. **防穿透（恶意查大量不存在 ID）**：前置 Bloom Filter + 空对象短缓存（`__NULL__` 缓存 60s）。
  3. **防雪崩（大批 Key 同一秒失效）**：所有 Redis TTL 统一加上随机抖动（如 `1800 + random.randint(0, 300)`）。
- **动态热点探测（Hot Key Detection）**：
  - 没必要把 1000 万个冷门商品都塞进 L1 本地内存（会疯狂淘汰命中率极低）；可以通过轻量 **Count-Min Sketch**（或滑动窗口 TopK 统计）在内存中实时统计每秒访问次数，**仅当某个 Key 成为突发热点（如单节点 QPS > 50）时才自动晋升写入 L1 本地缓存**，把宝贵内存留给真正的顶流热 Key！

**4. 高并发演进与边界兜底**
- **动静分离极致拆分**：把详情页拆分为“几乎不变的静态基础信息（标题、图文详情，长缓存 30 分钟）”与“高频变动的动态信息（实时库存、促销价，短缓存 3 秒或单独异步接口加载）”，防止库存每秒变动频繁令整个大商品详情缓存失效！
- **大 Value 压缩与序列化**：单条详情 JSON 若超过 10KB，存入 Redis 前做 `zstd`/`lz4` 轻量压缩，可省 70% Redis 内存与内网带宽。

**代码：**

```python
import asyncio
from cachetools import TTLCache


class MultiLevelCache:
    """L1 本地内存 + L2 Redis + Singleflight 防击穿多级缓存骨架"""

    def __init__(self, redis, l1_maxsize: int = 5000, l1_ttl: int = 30) -> None:
        self._l1: TTLCache = TTLCache(maxsize=l1_maxsize, ttl=l1_ttl)
        self._redis = redis
        self._inflight: dict[str, asyncio.Future] = {}  # Singleflight 请求合并表

    async def get_or_load(self, key: str, loader) -> object:
        # 1. 优先命中 L1 本地缓存（亚毫秒、零网络）
        if key in self._l1:
            return self._l1[key]

        # 2. Singleflight：同进程内并发查同一 Key 只放行 1 个协程回源，其余共享结果
        if fut := self._inflight.get(key):
            return await fut

        fut = asyncio.get_running_loop().create_future()
        self._inflight[key] = fut
        try:
            # 3. 查 L2 Redis -> Miss 则回源 DB 并逐级回填
            val = await self._redis.get(key)
            if val is None:
                val = await loader()
                await self._redis.set(key, val, ex=1800)
            self._l1[key] = val
            fut.set_result(val)
            return val
        except Exception as exc:
            fut.set_exception(exc)
            raise
        finally:
            self._inflight.pop(key, None)

    def evict_local(self, key: str) -> None:
        self._l1.pop(key, None)  # 收到 Pub/Sub 失效广播时立即清理 L1
```

**追问点：**
- 为什么更新数据时业界强烈推荐 **“先更新 DB，再删除 Redis（Cache-Aside）”**，而不是“更新 DB 后直接更新 Redis”？ → ① 并发写场景下“先写 DB 后写缓存”极易因协程/网络乱序导致旧值覆盖新值长期脏读；② 删缓存幂等且轻量，如果该冷门商品压根没人看，直接更新缓存反而浪费算力与内存；再结合 Binlog 异步删缓存（或延迟双删）可将极端读写并发不一致窗口压缩到近乎为零。
- 如果多级缓存加上了 Gunicorn 4 个 Worker，L1 本地缓存在 4 个 Worker 进程间是共享的吗？ → **不共享**（多进程内存隔离）！因此每个 Worker 都要订阅 Redis Pub/Sub 失效广播频道，才能保证所有 4 个 Worker 的 L1 缓存同时失效，不会出现刷新一次页面一会儿新值一会儿旧值的“灵异闪烁”。

---

### 15. 灰度发布、A/B 实验与 Feature Flag 服务端设计（用户分桶哈希 / 配置热更新 / 监控回滚）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：为产品与研发提供统一的 **Feature Flag（特性开关）与 A/B 实验分流平台**——支持新功能先对内部白名单放开 → 灰度 1% → 10% → 50% → 100% 放量 → 一旦指标异常 1 秒内一键关闭回滚，**无需重新发版代码**；同时支持多组互斥/正交 A/B 实验转化率对比。
- **核心非功能要求**：每次接口请求里可能评估 5~10 个开关，**单次评估耗时必须 < 0.1ms（纯内存本地计算，绝不能每次开关都查一次 DB 或 Redis！）**，且同一用户在实验周期内命中分组必须 **100% 稳定一致（粘性分桶）**。

**2. 架构设计与核心模型**

```text
[实验运营控制台] ──▶ 规则持久化 MySQL (flag_key, rules, salt, rollout_pct, status)
                         │ 发布版本(生成递增 config_version)
                         ▼
               Redis / 对象存储快照 + Redis Pub/Sub 广播版本变更
                         │ (全集群 FastAPI SDK 毫秒级热拉取更新内存快照)
                         ▼
[FastAPI 业务进程内 FeatureFlag SDK (纯内存评估, 耗时 ~0.01ms!)]
  evaluate(flag_key, user_ctx) 执行顺序：
   1. 全局总开关(kill_switch) 关闭? ──▶ 立即返回 default_variant (1秒熔断止损!)
   2. 命中白名单 / 黑名单(如内部员工 UID / VIP 租户)? ──▶ 返回指定分组
   3. 命中定向圈选规则(如 app_version >= 3.2 AND region == 'CN')?
   4. 确定性分桶哈希: MurmurHash3(f"{flag_key}:{salt}:{user_id}") % 10000 < rollout_bps
   5. 异步批量上报曝光埋点(Exposure Log: uid, flag_key, variant, ts) ──▶ Kafka ──▶ 数据分析平台
```

**3. 关键实现细节**
- **确定性一致性分桶算法（为何一定要加 `flag_key + salt`？）**：
  - 严禁使用 `random.random() < 0.1`（用户刷新一次页面一会在 A 组一会在 B 组，体验分裂且实验无效！）。
  - 严禁直接 `user_id % 100 < 10`（否则全公司所有 10% 灰度实验永远都只折磨尾号 `00~09` 的同一批倒霉用户，造成实验间严重相关性污染！）。
  - **正确公式**：`bucket = murmur3_32(f"{experiment_salt}:{user_id}") % 10000`（万分位精度，支持 0.01% 极小流量灰度）。每个实验独立 `salt` 保证不同正交实验之间流量分布**完全独立均匀打散**；放量时从 `10%` 扩到 `30%`（`< 1000` → `< 3000`），原本在 `0~999` 里的 10% 老用户**天然保留在新版本里不会回退**，完美单调递增！
- **多实验重叠与分层正交（Google Overlapping Experiment / 分层架构）**：
  - 互不干扰的模块（如“首页 UI 改版层”与“搜索排序算法层”）放在不同 **正交层（Layer）**，各层独立哈希互不影响，实现流量复用率翻倍；互斥冲突的改动（如两种不同计价策略）放进同一 **互斥域（Domain）** 切分不重叠桶区间。
- **配置热更新与断网自保**：SDK 启动时全量加载规则快照到内存，通过 Pub/Sub/SSE 增量订阅热更新 + 定时 30 秒兜底拉取；即便控制面宕机，业务进程仍靠内存旧快照稳定运行零故障。

**4. 高并发演进与边界兜底**
- **前后端全栈一致分流**：如果前端 UI 和后端逻辑依赖同一个 Flag，绝不要前后端各自算一遍哈希（防止算法差异导致画面和接口错位）；应由后端提供一个批量评估端点 `GET /api/v1/flags/bootstrap` 在首屏下发当前用户的最终开关字典给前端缓存使用。
- **监控联动自动熔断与技术债清理**：将核心护栏指标（5xx 错误率、支付转化率、P99 延迟）按 `variant` 维度拆解监控，实验组指标恶化超阈值自动触发 Kill Switch 切回对照组；全量稳定超过 30 天的老 Flag 必须建工单下线清理分支代码，防止代码库充斥僵尸 `if flag:` 分支。

**代码：**

```python
import hashlib
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FlagRule:
    key: str
    salt: str
    enabled: bool
    rollout_bps: int  # 万分比：1000 代表 10.00%
    whitelist_uids: frozenset[str] = frozenset()


def evaluate_flag(rule: FlagRule, user_id: str) -> bool:
    """纯内存 O(1) 确定性灰度分桶评估，单次耗时微秒级"""
    if not rule.enabled:
        return False  # Kill Switch 一键全局秒级回滚
    if user_id in rule.whitelist_uids:
        return True
    if rule.rollout_bps <= 0:
        return False
    if rule.rollout_bps >= 10_000:
        return True

    # 用独立 salt + user_id 做稳定均匀哈希分桶（生产可用高速 mmh3.hash）
    digest = hashlib.blake2b(f"{rule.salt}:{user_id}".encode(), digest_size=4).digest()
    bucket = int.from_bytes(digest, "big") % 10_000
    return bucket < rule.rollout_bps
```

**追问点：**
- 什么是 A/B 实验中的 **SRM（样本比例失衡，Sample Ratio Mismatch）**？为什么必须检测它？ → 比如配置了 50%/50% 分流，结果实测曝光数据是 52%/48%（卡方检验 p < 0.001），说明分流链路存在严重 Bug（如实验组崩溃导致前端没发曝光埋点、或缓存污染），此时得出的任何业务提升结论都是**完全不可信的废数据**，必须先修工程 Bug。
- 面向未登录匿名访客（如落地页转化实验）没有 `user_id` 怎么分桶？ → 首次访问时由服务端/网关生成全局唯一匿名设备 ID（`anon_id` 写入长期 Cookie/LocalStorage）作为分桶键；若同一用户登录前后涉及连续漏斗转化，则将实验归因绑定到该 `anon_id` 直至实验结束。

---

### 16. 通用操作审计日志与数据变更 Diff 追踪系统（中间件 + 事件异步落库 / 敏感字段脱敏 / 检索归档）

**答案要点：**

**1. 需求澄清与容量估算**
- **核心场景**：B2B SaaS、金融政企、医疗与中后台系统强合规需求（SOC2 / 等保三级）——完整记录 **“谁（Who）、在什么时候（When）、从哪来（IP/UA/TraceId）、对哪个资源（Target）、执行了什么操作（Action）、改前与改后的字段级精确差异（Before/After Diff）以及操作结果”**。
- **核心约束**：**绝不显著拖慢主业务接口**、**高危操作审计不可丢且防篡改**、**密码/密钥/身份证绝不以明文进审计库**、**日志体量按月暴涨，需自动冷热分层归档**。

**2. 架构设计与核心模型**

```text
[1. HTTP 中间件 / 依赖层]
  提取公共上下文存入 ContextVar: {actor_id, tenant_id, ip, ua, trace_id, request_path}
        │
        ▼
[2. Service 业务层 / SQLAlchemy 会话钩子]
  - 核心变更记录 Diff: 对比修改前快照 vs 修改后对象，仅保留变化字段 + 强制敏感字段脱敏
  - 两种可靠落库模式(按合规级别选):
    ├─ 强合规金融级: 同事务写业务表 + audit_outbox 表 ──▶ 异步搬运至审计库/ES(绝对不丢!)
    └─ 常规中台级: 业务成功后异步推 Kafka/Redis Stream ──▶ 批量消费者写 ClickHouse / ES / 分区表
        │
        ▼
[3. 审计检索与冷热归档层]
  - 热数据(近 90 天): PostgreSQL 按月分区表 / Elasticsearch (支持按租户/操作人/资源ID毫秒检索)
  - 冷数据(90 天~5 年): 定时导出 Parquet 压缩加密归档至 OSS Glacier (满足合规低成本存储)
```

- **核心表结构（PostgreSQL 按月 RANGE 分区表）**：
  `audit_logs (id BIGINT, tenant_id VARCHAR(36), actor_id VARCHAR(64), actor_name VARCHAR(64), action VARCHAR(64), resource_type VARCHAR(64), resource_id VARCHAR(64), changes JSONB, client_ip INET, trace_id VARCHAR(64), status SMALLINT, created_at TIMESTAMPTZ NOT NULL) PARTITION BY RANGE (created_at);`

**3. 关键实现细节**
- **为什么不能只靠 HTTP 中间件记审计日志，必须“中间件采上下文 + 领域/ORM 层采业务 Diff”结合？**
  - HTTP 中间件只看得到 URL 和原始请求体，既不知道操作前的数据库旧值（算不出 Before/After Diff），也看不清批量修改/异步任务里的具体业务语义！
  - **最佳实践**：纯 ASGI 中间件把 `actor_id/ip/ua/trace_id` 挂进 `ContextVar`；在 Service 层显式发射结构化审计事件（或利用 SQLAlchemy `inspect(obj).attrs` 自动提取 `history.deleted` 与 `history.added` 精确计算字段级 Diff），只存发生真实变更的字段，空间直省 80%！
- **敏感字段强制脱敏白名单/黑名单机制**：
  - 统一维护敏感字段集合（`password_hash`、`secret`、`id_card`、`bank_card`、`phone`）：密码/密钥类**只记录 `"***CHANGED***"`** 绝不存新旧值；手机号/身份证自动掩码（`138****5678`），确保管理员看审计日志也不会造成二次隐私泄露。
- **防篡改（Tamper-Evident）高合规加固**：
  - 审计库账号仅赋予 `INSERT` 与 `SELECT` 权限，**数据库层收回 `UPDATE` 与 `DELETE` 权限**；金融级还可给每条记录计算链式哈希 `hash = SHA256(prev_hash + current_record)` 实现区块链式不可篡改校验。

**4. 高并发演进与边界兜底**
- **批量写入与削峰**：高频后台写审计若逐条同步 `INSERT` 会增加主库压力，通过 Kafka / Redis Stream 异步批量攒批（每 500 条或每 2 秒 `COPY` / 批量 `INSERT` 一次）写入独立审计库或 ClickHouse，主业务增加延迟 < 1ms。
- **分区表自动运维**：使用 `pg_partman` 提前自动创建未来 3 个月分区；过期满 90 天分区先导出加密 Parquet 到 OSS 对象存储，再直接 `DROP TABLE audit_logs_2025_01`（毫秒级释放空间，彻底告别耗时数小时锁表且产生海量膨胀碎片的 `DELETE FROM audit_logs WHERE created_at < ...`！）。

**代码：**

```python
from typing import Any
from sqlalchemy import inspect

REDACT_FIELDS = {"password", "password_hash", "api_key", "secret", "access_token"}
MASK_FIELDS = {"phone", "mobile", "id_card"}


def _sanitize_value(field: str, val: Any) -> Any:
    if val is None:
        return None
    if field in REDACT_FIELDS:
        return "***REDACTED***"
    if field in MASK_FIELDS and isinstance(val, str) and len(val) >= 7:
        return f"{val[:3]}****{val[-4:]}"
    return val


def extract_orm_diff(instance: Any, ignore_fields: set[str] | None = None) -> dict[str, dict[str, Any]]:
    """基于 SQLAlchemy 2.0 inspect 自动提取 ORM 对象字段级 Before/After 精确变更 Diff"""
    ignored = (ignore_fields or set()) | {"updated_at"}
    state = inspect(instance)
    diff: dict[str, dict[str, Any]] = {}

    for attr in state.attrs:
        key = attr.key
        if key in ignored:
            continue
        hist = attr.history
        if not hist.has_changes():
            continue
        old_val = hist.deleted[0] if hist.deleted else None
        new_val = hist.added[0] if hist.added else None
        if old_val != new_val:
            diff[key] = {
                "before": _sanitize_value(key, old_val),
                "after": _sanitize_value(key, new_val),
            }
    return diff
```

**追问点：**
- 如果业务代码执行的是 SQLAlchemy 批量更新语句 `await db.execute(update(Order).where(...).values(status="PAID"))`，基于 ORM 实例的 `inspect()` 还能抓到 Diff 吗？ → **抓不到！** `update()` 语句直接发 SQL 给数据库，不会把每行对象加载进 ORM Identity Map。因此批量写操作必须显式记录摘要级审计事件（如 `action="ORDER_BATCH_PAY", affected_ids=[...], filter_criteria={...}`），或在 Postgres 使用 `RETURNING id, old_status` 配合显式审计记录。
- 审计日志系统自己挂了（比如 Kafka 集群不可用），主业务应该跟着报错失败还是放行？ → 取决于合规等级：**常规企业 SaaS 走降级保主业务**（异步投递失败时先降级落盘本地结构化故障日志文件，待恢复后补采）；**金融/支付/权限提权等强合规高危操作走强一致 Transactional Outbox**（和业务同库同事务落表，要么同成功要么同回滚，绝不允许出现无审计记录的资金或提权操作）。

---

## 本模块速记清单

1. **系统设计通用四步答题法**：先做「需求澄清与 QPS/存储估算」→ 再画「清晰架构与核心表/API」→ 聚焦「最硬核的 2~3 个实现细节（Lua/CAS/流式/状态机）」→ 最后补齐「高并发演进与边界兜底（容灾/降级/对账/安全）」。
2. **高并发写削峰三大法宝**：**秒杀防超卖**靠层层漏斗 + Redis Lua 原子预扣减 + MQ 异步建单 + DB 最终防线；**高并发计数/点赞**靠 Redis 写缓冲（Set/Bitmap/HyperLogLog/ZSet）+ 批量聚合刷库；**高并发读**靠 L1 本地缓存 + Singleflight + L2 Redis + Pub/Sub 广播失效。
3. **分布式状态防并发冲突**：**订单超时取消**靠延迟队列主链路 + 兜底扫表 + **DB 乐观 CAS 状态机** + 查关第三方支付单；绝不信任单一内存队列不丢消息。
4. **控制面与数据面分离**：**大文件上传**必须走 FastAPI 控制面鉴权/秒传/签名 + 前端并发直传 OSS/S3（记得配 `ExposeHeaders: ETag` 和僵尸分片生命周期清理）；**大数据导出**走专用 Celery 队列 + 只读从库主键游标流式写文件防 OOM。
5. **AI RAG 生产级关键护栏**：离线结构化分块入库 + 在线 **多租户 Pre-Filter 混合检索（向量+BM25+Rerank）** + 首帧推引用溯源 + SSE 路由严禁 `Depends(get_db)` 占连接池 + 实时感知 `request.is_disconnected()` 断连停流止损。
6. **企业多租户安全红线**：RBAC 经典 5 表 + 权限 Redis 缓存与版本秒级失效 + **SQLAlchemy 全局租户过滤器 + PostgreSQL RLS (`SET LOCAL`) 双保险**，彻底杜绝跨租户数据越权。
7. **全栈实时通信与鉴权安全**：**扫码登录**用短 TTL 状态机 + Pub/Sub 唤醒长轮询 + 防 QRLJacking 二次确认；**分布式 WS 集群**靠 Redis 路由定向推送 + **推拉结合（`after_seq` 离线补偿）** + 前端抖动退避防惊群重连。
8. **开放平台与治理底座**：**限流网关**用 Redis Lua 令牌桶 + Pub/Sub 规则热更新；**Webhook** 必做事务发件箱 + HMAC 签名防重放 + **防 SSRF 禁内网与重定向** + 慢商户隔离熔断；**Feature Flag** 靠 `salt + uid` 纯内存确定性分桶 + Kill Switch 秒回滚；**审计系统**靠上下文中间件 + ORM Diff 脱敏 + 按月分区表免 `DELETE` 归档。
