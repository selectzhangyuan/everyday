# Python 中高级后端 & 全栈面试题库（2026）

> **全库统计**：**17 个核心模块**，共 **390 题**（含 **200 道 `★` 高频必背题**，全库 23,463 行）。
> **技术栈主线**：现代全栈 / AI 应用全栈（**Python 3.11+ / FastAPI 异步生态 / Pydantic v2 / SQLAlchemy 2.0 / MySQL 8 / Redis 7 / MQ & Celery / AI RAG & Agent**），Django / Flask 覆盖高频原理与选型对比；**完全独立自包含**，既可单独冲刺 Python 后端岗，也可与 [`frontend-interview`](../frontend-interview/README.md) 联合备战中高级全栈岗。
> 每题均包含：**答案要点（口述版，30 秒~2 分钟，关键处附前端类比）+ 精简关键代码/SQL/模板 + 面试官追问点**，每个模块文末附**本模块速记清单**。

---

## 🧭 第一次面 Python 后端？先看这张考察全景图

如果你以前主要面前端、**还没有面试过 Python 后端**，先别直接埋头死背八股。先花 15 分钟读完 [17-interview-guide-softskills.md](./17-interview-guide-softskills.md) 第 1~4 题，建立面试官打分视角：

| 面试轮次 | 核心考察目标 | 对应重点模块 | 高频挂点（前端转全栈最易露怯） |
| :--- | :--- | :--- | :--- |
| **一面（基础与实战）** | 检验是否真写过生产级 Python 后端，而非停留在脚本/Demo | **01 Python 核心**、**02 并发与 asyncio**、**03 FastAPI**、**05 MySQL**、**06 SQLAlchemy + 手写 SQL**、**16 算法与后端手写题** | 分不清 `def` 与 `async def` 线程池陷阱、说不清 GIL 与多线程安全、ORM 触发 N+1、SQL 索引与窗口函数写不出 |
| **二面（架构与深度）** | 区分初级与中高级的核心轮次：高并发、一致性、排障与设计 | **07 Redis 与缓存**、**08 MQ/Celery**、**10 安全与权限**、**11 分布式高并发**、**12 AI 服务端**、**14 线上排障调优**、**15 系统设计** | 缓存双写一致性讲不清、没做过十万 QPS 就直接说“没经验”、OOM/慢接口/连接池打满无排查思路 |
| **三面（项目与定级）** | 架构权衡、技术选型、业务闭环交付与团队影响力 | **13 工程化与测试**、**15 系统设计**、**17 面试指南与 STAR 项目深挖** | 只会讲 CRUD 没指标量化、说不清“为什么转全栈”的独特优势、缺乏端到端架构权衡视角 |

> **分层刷题策略**：
> - **`★` 高频必背（200 题）**：过线基本盘，**必须先全部口述过关**。
> - **非 `★` 进阶深挖（190 题）**：涵盖高并发、数据库底层、线上深度调优与源码级追问，**学有余力再逐步吃透**，用来在二面/三面拉开定级差距。

---

## 📚 模块目录

| # | 模块 | 文件 | 总题数 | ★ 高频 | 优先级 |
|---|---|---|---:|---:|---|
| 1 | Python 语言核心与 CPython 底层原理 | [01-python-core.md](./01-python-core.md) | 30 | 15 | 🔥🔥🔥 |
| 2 | Python 并发编程与 asyncio 异步底层 | [02-concurrency-async.md](./02-concurrency-async.md) | 26 | 14 | 🔥🔥🔥 |
| 3 | FastAPI 核心架构与 ASGI 异步 Web | [03-fastapi-web.md](./03-fastapi-web.md) | 28 | 15 | 🔥🔥🔥 |
| 4 | Django / Flask 高频考点与 Web 框架选型 | [04-django-flask-compare.md](./04-django-flask-compare.md) | 20 | 9 | 🔥🔥 |
| 5 | MySQL 底层原理、索引、事务与 SQL 优化 | [05-mysql-database.md](./05-mysql-database.md) | 30 | 16 | 🔥🔥🔥 |
| 6 | SQLAlchemy 2.0 异步实战与高频手写 SQL | [06-orm-sql-practice.md](./06-orm-sql-practice.md) | 22 | 11 | 🔥🔥🔥 |
| 7 | Redis 数据结构、高并发缓存与分布式锁 | [07-redis-caching.md](./07-redis-caching.md) | 26 | 14 | 🔥🔥🔥 |
| 8 | 消息队列、Celery 异步任务与可靠性投递 | [08-mq-celery-async.md](./08-mq-celery-async.md) | 20 | 10 | 🔥🔥 |
| 9 | 计算机网络、HTTP/gRPC 与网关协议 | [09-network-protocol.md](./09-network-protocol.md) | 22 | 10 | 🔥🔥 |
| 10 | 后端认证鉴权、权限模型与 Web 安全 | [10-auth-security.md](./10-auth-security.md) | 22 | 11 | 🔥🔥🔥 |
| 11 | 分布式基础与高并发稳定性治理 | [11-distributed-high-concurrency.md](./11-distributed-high-concurrency.md) | 22 | 11 | 🔥🔥🔥 |
| 12 | AI 大模型后端工程、RAG 与 Agent 服务治理 | [12-ai-backend-engineering.md](./12-ai-backend-engineering.md) | 24 | 13 | 🔥🔥🔥 |
| 13 | Python 工程化、依赖管理与自动化测试 | [13-engineering-testing.md](./13-engineering-testing.md) | 18 | 8 | 🔥🔥 |
| 14 | 容器化部署、可观测性与线上故障排查调优 | [14-devops-observability-tuning.md](./14-devops-observability-tuning.md) | 24 | 13 | 🔥🔥🔥 |
| 15 | 后端与全栈高频系统设计（16 大场景） | [15-system-design.md](./15-system-design.md) | 16 | 9 | 🔥🔥🔥 |
| 16 | 算法与数据结构（Python 版 + 后端高频手写题） | [16-algorithm-python.md](./16-algorithm-python.md) | 25 | 12 | 🔥🔥 |
| 17 | Python 后端面试全景指南与前端转全栈破局 | [17-interview-guide-softskills.md](./17-interview-guide-softskills.md) | 15 | 9 | 🔥🔥🔥 |
| — | **合计** | **17 个模块** | **390** | **200** | — |

---

## 🗓️ 双模式备考计划

> **刷题铁律：先 `★` 后非 `★`；先口述后看答案。** 盖住答案先用自己的话讲 60 秒，再对照要点补漏；手写题（SQL / Python 后端编码）务必亲手敲一遍。

### 路线 A：7 天全栈联合冲刺计划（联合 `frontend-interview`）

适合即将密集面试全栈 / AI 全栈岗的突击节奏，每天 **上午攻 Python 后端 `★` + 下午复盘前端 `★` + 晚间手写实战与项目 STAR**：

| 天 | 上午（3h · Python 后端 `★`） | 下午（3h · 前端 `../frontend-interview/` `★`） | 晚上（2h · 手写 / 项目 / 闭环） |
|---|---|---|---|
| **Day 1** 语言与异步底座 | `01 Python 核心 ★`（对象/装饰器/GC/GIL）+ `02 并发与 asyncio ★`（事件循环/同步阻塞坑） | `01 JS ★`（事件循环/闭包/Promise）+ `02 TS ★`（对比 Python Type Hints & 异步模型） | 先读 `17 面试指南` 第 1~5 题，定稿 **1 分钟 / 3 分钟全栈自我介绍** |
| **Day 2** Web 框架双核 | `03 FastAPI ★`（ASGI/Pydantic v2/`Depends`/`def vs async def`/SSE）+ `04 Django/Flask ★` 选型对比 | `04 Vue 3 ★` + `05 React 18/19 ★`（按目标 JD 侧重主框架） | 亲手敲 `16 算法` 后端手写前 3 题（线程安全 LRU、令牌桶限流、异步并发池） |
| **Day 3** 数据库硬骨头 | `05 MySQL ★`（B+ 树/回表覆盖/最左前缀/MVCC/锁与死锁/`EXPLAIN`/深分页） | `06 前端工程化 ★` + `08 浏览器原理 ★`（缓存与渲染链路） | `06 SQLAlchemy 2.0 ★`（连接池/N+1/事务）+ 亲手写完 **4 道 `★` 高频 SQL** |
| **Day 4** 缓存与异步解耦 | `07 Redis ★`（数据结构/穿透击穿雪崩/双写一致性/分布式锁/大热 Key）+ `08 MQ & Celery ★` | `09 网络 ★`（对照后端 `09 网络/Nginx 502-504 ★`）+ `10 性能优化 ★` | 打磨 **2 个全栈核心项目 STAR 稿**（含后端指标量化 + 线上排障故事） |
| **Day 5** 安全、高并发与 AI | `10 安全与权限 ★`（JWT 双 Token/RBAC/行级权限/SQL 注入/SSRF）+ `11 分布式高并发 ★`（限流/熔断/幂等） | `07 前端安全 ★` + `14 前端 AI ★`（与后端 `12 AI 后端 ★` 贯通 SSE + RAG + Agent + MCP） | 串讲端到端 **全栈 AI 问答系统链路**（前端流式渲染 ↔ FastAPI SSE 断连 Cancel ↔ RAG 混合检索） |
| **Day 6** 工程部署与系统设计 | `13 工程化与 pytest ★` + `14 部署/可观测性/6 大排障剧本 ★`（顺手回顾 `../01-docker-cicd/`） | `17 前端系统设计 ★`（大文件上传/权限/请求封装）+ 后端 `15 系统设计 ★` 9 题 | 亲手敲 `16 算法` 高频题（滑窗/链表/合并 K 链表/拓扑排序/重试装饰器） |
| **Day 7** 全真模拟与收口 | **全真后端模拟面试**：计时口述自我介绍 + 项目拷打 + 随机抽 15 道后端 `★` + 2 道 SQL/手写 | **全真全栈模拟面试**：随机抽 10 道前端 `★` + 2 道端到端系统设计（如分片上传 / RAG 问答） | 只看各模块末尾「**本模块速记清单**」+ 准备 3 个反问问题，早睡保持状态 |

### 路线 B：14 天 Python 后端系统进阶计划（下班每日 45m / 10m 保底）

无缝对接 [`00_daily_checkin_sop.md`](../../00_daily_checkin_sop.md) 的晚间原子打卡节奏（**正常日 45 分钟推 1 节，加班极累日 10 分钟保底看 2 道 `★` 或 1 份速记清单**）：

| 周期 | 目标阶段 | 主攻模块 | 验收动作 |
|---|---|---|---|
| **Day 1–2** | 建立后端面试心智 + 语言底座 | `17 面试指南`（1~4 题）→ `01 Python 核心 ★` | 能一口气讲清 GC 三机制、GIL、装饰器与 `dict` 哈希表 |
| **Day 3–4** | 吃透异步并发与 FastAPI 主栈 | `02 并发与 asyncio ★` → `03 FastAPI ★` | 能说清 `def` vs `async def`、纯 ASGI 中间件、SSE 断连取消 |
| **Day 5–6** | 攻克 MySQL 底层与 SQL 实战 | `05 MySQL ★` → `06 SQLAlchemy & SQL ★` | 能画 B+ 树/MVCC 链路，独立写出分组 TopN 与连续登录 SQL |
| **Day 7–8** | 吃透 Redis 缓存与 MQ/Celery | `07 Redis ★` → `08 MQ & Celery ★` | 能讲透双写一致性、分布式锁、消息不丢失与幂等、Celery 6 大坑 |
| **Day 9–10** | 补齐网络/安全/高并发治理 | `09 网络/Nginx ★` → `10 安全/RBAC ★` → `11 分布式高并发 ★` | 能讲清 Nginx 502/504、双 Token 吊销、行级权限、令牌桶与幂等 |
| **Day 11–12** | 打通 AI 后端与部署排障王牌 | `12 AI 后端 ★` → `13 测试 ★` → `14 排障调优 ★` | 能讲透 RAG 混合检索/Rerank、TraceId 透传与 CPU/OOM/连接池排障 |
| **Day 13–14** | 系统设计、手写与全栈 STAR 封箱 | `15 系统设计 ★` → `16 后端手写题 ★` → `17 STAR 与反问 ★` | 跑通 2 场 45 分钟模拟面试，把卡壳题沉淀为错题清单 |

### 面试前一晚 1 小时速览
1. 快速通读 17 个模块文末的 **「本模块速记清单」**（约 30 分钟，覆盖全库核心关键词）。
2. 默讲一遍 **1 分钟 / 3 分钟全栈自我介绍** + **2 个核心项目 STAR 稿** + **1 个线上排障故事**（约 20 分钟）。
3. 默写 3 个最常考手写骨架：**线程安全 LRU**、**分组 TopN / 连续登录 SQL**、**Redis Lua 限流或分布式锁**（约 10 分钟）。
4. 从 [17-interview-guide-softskills.md](./17-interview-guide-softskills.md) 第 15 题挑好 **3 个高质量反问问题**。

---

## ⭐ 全部 200 道 `★` 高频必背速查清单（可打卡自测）

<details>
<summary><strong>1. Python 语言核心与 CPython 底层原理（★ 15 题）</strong></summary>

- [ ] 1. Python 一切皆对象：PyObject 底层内存结构与变量引用模型
- [ ] 2. 可变 vs 不可变类型、函数参数传递机制与可变默认参数陷阱
- [ ] 3. 浅拷贝（copy）与深拷贝（deepcopy）的原理与边界坑
- [ ] 5. dict 的底层哈希表实现：开放寻址、紧凑布局与有序性原理
- [ ] 9. 闭包底层原理（Cell 对象）与循环中延迟绑定陷阱
- [ ] 10. 装饰器底层机制、functools.wraps、带参装饰器与类装饰器
- [ ] 11. 迭代器协议与生成器（yield / yield from）的惰性求值原理
- [ ] 14. __new__ 与 __init__ 的分工及单例模式实现
- [ ] 16. 多继承 MRO、C3 线性化算法与 super() 的真正含义
- [ ] 17. 描述符协议（__get__/__set__）与 @property/@classmethod/@staticmethod 底层实现
- [ ] 19. __slots__ 节省内存与加速属性访问的原理及限制
- [ ] 23. CPython 垃圾回收三大机制：引用计数、标记-清除与分代回收
- [ ] 25. GIL（全局解释器锁）底层原理、释放时机与多线程影响
- [ ] 26. Python 3.13+ Free-Threaded（PEP 703 去 GIL）进展与工程现状
- [ ] 28. import 模块导入机制、sys.modules 缓存与循环导入排查解法

👉 [查看完整答案](./01-python-core.md)
</details>
<details>
<summary><strong>2. Python 并发编程与 asyncio 异步底层（★ 14 题）</strong></summary>

- [ ] 1. 并发 vs 并行：进程、线程、协程核心对比与内存切换开销
- [ ] 2. IO 密集型 vs CPU 密集型：Python 并发架构选型铁律
- [ ] 4. 为什么有 GIL 保护，Python 多线程依然不是线程安全的？
- [ ] 6. 多线程同步原语：Lock、RLock、Semaphore、Event 与 Condition 实战对比
- [ ] 8. concurrent.futures：ThreadPoolExecutor 与 ProcessPoolExecutor 底层与选型
- [ ] 9. multiprocessing 进程启动方式：fork vs spawn vs forkserver 深度踩坑
- [ ] 13. asyncio 事件循环（Event Loop）底层原理与 JS/Node Event Loop 对比
- [ ] 14. Coroutine、Task、Future 与 Awaitable 的四者关系
- [ ] 15. async / await 状态机底层原理：协程如何挂起与恢复执行？
- [ ] 17. asyncio.gather vs asyncio.wait vs Python 3.11+ TaskGroup（结构化并发）
- [ ] 20. 线上第一大坑：同步阻塞代码卡死事件循环与 asyncio.to_thread 解法
- [ ] 21. 忘记保留 asyncio.create_task() 强引用导致 GC 静默丢任务陷阱
- [ ] 22. 异步任务取消（CancelledError）传播机制与超时控制（asyncio.timeout）
- [ ] 25. ContextVar 上下文变量：实现协程隔离的 TraceId / 用户态全链路透传

👉 [查看完整答案](./02-concurrency-async.md)
</details>
<details>
<summary><strong>3. FastAPI 核心架构与 ASGI 异步 Web（★ 15 题）</strong></summary>

- [ ] 1. WSGI vs ASGI 核心差异：为什么 FastAPI 能原生支持高并发异步与 WebSocket？
- [ ] 2. FastAPI + Starlette + Pydantic + Uvicorn 四层架构与职责边界
- [ ] 3. Uvicorn + Gunicorn 多 Worker 生产部署模型与 uvloop/httptools 加速
- [ ] 6. FastAPI 如何基于 Type Hints 自动实现参数校验、序列化与 OpenAPI 文档生成？
- [ ] 7. Pydantic v2 架构演进（Rust pydantic-core）与高频现代写法全览
- [ ] 9. response_model 响应模型过滤、防敏感字段泄露与序列化性能优化
- [ ] 12. Depends 依赖注入系统底层原理与依赖图（DAG）解析机制
- [ ] 13. 子依赖缓存（use_cache）与 yield 依赖管理 DB Session 资源清理
- [ ] 14. def vs async def 路由核心区别与 AnyIO 线程池默认 40 线程上限陷阱
- [ ] 15. Starlette 中间件洋葱模型：为什么生产应避开 BaseHTTPMiddleware 改写纯 ASGI 中间件？
- [ ] 16. 全局异常处理器（HTTPException / RequestValidationError）与统一业务错误码规范
- [ ] 19. BackgroundTasks 底层原理、执行时机与 Celery/MQ 的选型红线
- [ ] 21. SSE（StreamingResponse）实现 AI 大模型流式输出与客户端断开检测
- [ ] 22. WebSocket 连接管理器、心跳保活与多 Worker 进程间广播（Redis Pub/Sub）
- [ ] 28. FastAPI 生产环境性能调优与线上压测排障完整清单

👉 [查看完整答案](./03-fastapi-web.md)
</details>
<details>
<summary><strong>4. Django / Flask 高频考点与 Web 框架选型（★ 9 题）</strong></summary>

- [ ] 1. FastAPI vs Django vs Flask 核心架构、性能与生态全景对比
- [ ] 2. 不同业务场景下如何做 Python Web 框架选型？
- [ ] 5. Flask 应用上下文与请求上下文原理（LocalProxy 与 ContextVar 隔离机制）
- [ ] 6. Flask Blueprint 蓝图与工厂模式 create_app 的工程实践
- [ ] 8. Flask 异步支持局限性与 WSGI 同步并发模型（Gunicorn Worker 选型）
- [ ] 11. Django 请求处理全链路与中间件（Middleware）洋葱模型执行顺序
- [ ] 12. Django ORM 核心特性：QuerySet 惰性求值、缓存机制与 F / Q 对象
- [ ] 13. Django ORM 中 select_related 与 prefetch_related 如何彻底解决 N+1 查询？
- [ ] 16. DRF（Django REST Framework）核心组件：Serializer、APIView、ViewSet 与认证权限限流

👉 [查看完整答案](./04-django-flask-compare.md)
</details>
<details>
<summary><strong>5. MySQL 底层原理、索引、事务与 SQL 优化（★ 16 题）</strong></summary>

- [ ] 1. MySQL Server 层与引擎层执行一条 SELECT 与 UPDATE 的完整链路
- [ ] 4. 为什么 MySQL 索引选择 B+ 树而不是二叉树、红黑树、B 树或 Hash？
- [ ] 5. 聚簇索引与二级索引（非聚簇索引）的结构差异与查询路径
- [ ] 6. 什么是回表查询？如何利用覆盖索引彻底消除回表？
- [ ] 7. 联合索引与最左前缀原则底层原理及范围查询截断机制
- [ ] 10. MySQL 索引失效的 10 大经典场景与改写方案
- [ ] 12. 事务 ACID 四大特性分别由 MySQL 哪些底层机制保证？
- [ ] 13. 脏读、不可重复读、幻读的区别与 4 种事务隔离级别对比
- [ ] 14. MVCC 底层原理深度解析：隐藏字段、Undo Log 版本链与 ReadView
- [ ] 16. InnoDB 在 RR 隔离级别下是否完全解决了幻读？（快照读 vs 当前读）
- [ ] 17. Redo Log、Undo Log 与 Binlog 核心区别及两阶段提交（2PC）原理
- [ ] 20. InnoDB 行锁核心：记录锁、间隙锁（Gap Lock）与临键锁（Next-Key Lock）加锁规则
- [ ] 22. 经典 MySQL 死锁场景复现与 SHOW ENGINE INNODB STATUS 排查实战
- [ ] 24. EXPLAIN 执行计划核心字段深度解读（type、key、rows、filtered、Extra）
- [ ] 26. 深分页（LIMIT 1000000, 20）为什么慢？游标分页与延迟关联优化方案
- [ ] 29. MySQL 主从复制原理（三线程与 GTID）及主从延迟的 6 大治理方案

👉 [查看完整答案](./05-mysql-database.md)
</details>
<details>
<summary><strong>6. SQLAlchemy 2.0 异步实战与高频手写 SQL（★ 11 题）</strong></summary>

- [ ] 1. SQLAlchemy 2.0 相比 1.x 的核心变革（select()、Mapped 与 mapped_column）
- [ ] 3. FastAPI 中每个请求的 AsyncSession 生命周期管理与 expire_on_commit=False 必知坑
- [ ] 4. 连接池核心参数（pool_size、max_overflow、pool_recycle、pool_pre_ping）与连接泄漏排查
- [ ] 5. SQLAlchemy 中的 N+1 查询问题与 selectinload / joinedload / subqueryload 选型策略
- [ ] 7. SQLAlchemy 事务提交、回滚与嵌套事务 begin_nested()（Savepoint）实战
- [ ] 9. 乐观锁（版本号 version）与悲观锁（with_for_update / skip_locked=True）并发控制实战
- [ ] 10. Alembic 数据库迁移规范与生产零停机加字段、删字段、改索引标准流程
- [ ] 15. 手写 SQL：部门 / 分组 Top N 薪资排名（ROW_NUMBER / RANK / DENSE_RANK 对比）
- [ ] 16. 手写 SQL：统计连续登录 N 天及以上的活跃用户（日期减行号经典解法）
- [ ] 17. 手写 SQL：计算次日留存率与 7 日用户留存率（LEFT JOIN + 条件聚合）
- [ ] 21. 手写 SQL：订单关联最新一条状态 / 物流记录（避免 GROUP BY 错乱字段）

👉 [查看完整答案](./06-orm-sql-practice.md)
</details>
<details>
<summary><strong>7. Redis 数据结构、高并发缓存与分布式锁（★ 14 题）</strong></summary>

- [ ] 1. Redis 5 种基础数据结构与 3 种进阶结构的典型实战场景
- [ ] 2. Redis 核心底层数据结构演进：SDS、listpack、quicklist 与压缩列表的淘汰
- [ ] 3. ZSet 底层跳表（SkipList）的原理是什么？为什么 Redis 用跳表而不用红黑树或 B+ 树？
- [ ] 4. Redis 为什么是单线程还能达到 10 万+ QPS？Redis 6.0+ 引入多线程改变了什么？
- [ ] 7. RDB、AOF 与混合持久化的区别是什么？`fork` 写时复制（COW）会带来哪些线上风险？
- [ ] 8. Redis 过期 Key 的删除策略（惰性删除 + 定期删除）及 8 种内存淘汰策略怎么选？
- [ ] 10. Redis 哨兵（Sentinel）如何实现主节点故障检测（主观/客观下线）与自动故障转移？
- [ ] 13. 什么是缓存穿透？如何用空值缓存与布隆过滤器（Bloom Filter）彻底解决？
- [ ] 14. 什么是缓存击穿？互斥锁（Mutex）与逻辑过期（Logical Expiration）两种方案如何权衡？
- [ ] 15. 什么是缓存雪崩？从随机 TTL、多级缓存到限流降级的全链路防护体系
- [ ] 16. 缓存与 MySQL 双写一致性全解析：Cache-Aside 为什么「先更新 DB 再删缓存」优于「先删缓存」？
- [ ] 19. 如何用 Redis 实现一个生产级分布式锁？（`SET NX EX` + 唯一标识 + Lua 原子释放 + 看门狗续期）
- [ ] 23. 什么是 Redis 大 Key（BigKey）？如何在线上安全发现、拆分与异步删除（UNLINK）？
- [ ] 24. 什么是 Redis 热 Key（HotKey）？如何实时发现并做多级本地缓存/打散治理？

👉 [查看完整答案](./07-redis-caching.md)
</details>
<details>
<summary><strong>8. 消息队列、Celery 异步任务与可靠性投递（★ 10 题）</strong></summary>

- [ ] 1. 后端架构中为什么要引入消息队列（MQ）？异步解耦、流量削峰与最终一致性实战
- [ ] 2. RabbitMQ vs Kafka vs Redis Streams 核心架构、性能指标与业务选型对比
- [ ] 5. 如何保证消息 100% 不丢失？生产者 Confirm、Broker 持久化与消费端手动 ACK 全链路保障
- [ ] 6. 如何保证消费端幂等，彻底防止重复消费？（唯一业务 ID + 唯一索引、Redis 去重、状态机）
- [ ] 9. 线上 MQ 突然积压几百万条消息，如何紧急排查、临时扩容与快速消费？
- [ ] 10. 分布式事务场景下，如何防止「DB 写入成功但发 MQ 失败」？（事务消息 vs 本地消息表 + 定时补偿）
- [ ] 13. Celery 核心架构详解：Producer、Broker、Worker、Result Backend 与 Beat 协同流程及选型组合
- [ ] 14. Celery Worker 四种并发模式（`prefork`、`gevent`、`threads`、`solo`）原理与适用场景选型
- [ ] 15. Celery 生产环境 6 大深坑与最佳配置（`acks_late`、`prefetch_multiplier`、超时、重试、内存泄漏、Result 膨胀）
- [ ] 18. Python 异步任务选型：FastAPI `BackgroundTasks` vs Celery vs ARQ / Dramatiq / Taskiq 怎么选？

👉 [查看完整答案](./08-mq-celery-async.md)
</details>
<details>
<summary><strong>9. 计算机网络、HTTP/gRPC 与网关协议（★ 10 题）</strong></summary>

- [ ] 2. TCP 三次握手与四次挥手详解：为什么握手要三次、挥手要四次？为什么客户端要等待 2MSL？
- [ ] 3. 服务端出现大量 `TIME_WAIT` 或 `CLOSE_WAIT` 是什么原因？如何通过 Linux 内核参数与代码定位修复？
- [ ] 4. TCP 可靠传输核心机制：序列号确认、超时重传、滑动窗口（流量控制）与拥塞控制（慢启动/拥塞避免/快重传）
- [ ] 7. HTTP/1.0、HTTP/1.1、HTTP/2（多路复用与 TCP 队头阻塞）到 HTTP/3（QUIC）核心演进对比
- [ ] 8. HTTPS 加密原理与 TLS 1.2 / TLS 1.3 握手过程：非对称加密、对称加密与 CA 证书链如何配合？
- [ ] 9. HTTP 常见状态码深度区分：301/302/307/308、401/403、409/422/429、500/502/503/504
- [ ] 10. 中高级 RESTful API 设计规范：资源命名、HTTP 幂等语义、统一响应体与错误码、游标分页 vs 偏移分页、版本管理
- [ ] 15. gRPC + Protobuf 核心原理是什么？与 RESTful HTTP/JSON 对比及微服务间通信选型
- [ ] 18. Nginx 反向代理、事件驱动（Epoll）高并发原理与核心负载均衡策略（轮询、加权、IP Hash、最少连接）
- [ ] 19. Nginx 核心超时参数配置与线上 `502 Bad Gateway` / `504 Gateway Timeout` 排查全链路

👉 [查看完整答案](./09-network-protocol.md)
</details>
<details>
<summary><strong>10. 后端认证鉴权、权限模型与 Web 安全（★ 11 题）</strong></summary>

- [ ] 2. Session/Cookie 与 JWT 深度对比及生产架构选型
- [ ] 3. JWT 三段结构、签名算法（HS256 vs RS256）与 `alg: none` / 密钥轮换安全陷阱
- [ ] 4. Access Token + Refresh Token 双 Token 机制与服务端主动吊销/踢人下线方案
- [ ] 7. RBAC 权限模型核心 5 表设计与 FastAPI 细粒度权限依赖实现
- [ ] 9. 行级数据权限与多租户数据隔离：`tenant_id` 自动注入与防越权泄露实践
- [ ] 10. 角色/按钮/接口权限变更后如何实时生效？缓存一致性与性能如何权衡？
- [ ] 12. 密码安全存储：为什么绝不能用 MD5/SHA256，而必须使用 Argon2id/bcrypt + 随机盐？
- [ ] 13. SQL 注入底层原理与防御体系：参数化查询、ORM 误用坑与动态排序白名单
- [ ] 14. 水平越权与垂直越权（IDOR）成因与后端系统化防御清单
- [ ] 15. XSS 与 CSRF 的服务端纵深防御：HttpOnly、SameSite 与 CSRF Token 机制
- [ ] 16. SSRF（服务端请求伪造）成因、云元数据泄露危害与内网 IP 拦截防护

👉 [查看完整答案](./10-auth-security.md)
</details>
<details>
<summary><strong>11. 分布式基础与高并发稳定性治理（★ 11 题）</strong></summary>

- [ ] 1. CAP 定理与 BASE 理论深度解析：为什么分布式工程中只能选 CP 或 AP？
- [ ] 2. 分布式事务四大方案对比与选型：2PC/XA、TCC、本地消息表+定时补偿、Saga 模式
- [ ] 4. 分布式全局唯一 ID 方案对比：数据库号段、雪花算法（Snowflake）时钟回拨解法、UUIDv7、Redis INCR
- [ ] 6. 限流四大经典算法（固定窗口、滑动窗口、漏桶、令牌桶）原理对比与 Redis Lua 分布式限流实现
- [ ] 8. 熔断器三态流转（Closed / Open / Half-Open）原理、错误率窗口判定与自动恢复实现
- [ ] 9. 服务降级策略与柔性兜底：核心链路与非核心链路分级、有损服务与静态降级开关
- [ ] 11. 全链路超时控制（Deadline 透传）与指数退避重试 + 随机抖动（Jitter）防重试风暴
- [ ] 13. 接口幂等性设计全方案：唯一幂等键 Token、数据库唯一索引、乐观锁状态机与分布式锁
- [ ] 14. 读多写少场景的多级缓存架构：本地内存 LRU + Redis + DB 与缓存一致性同步策略
- [ ] 15. 一致性哈希原理与虚拟节点：如何解决节点扩缩容缓存大面积失效与数据倾斜？
- [ ] 16. 读写分离架构下主从复制延迟怎么解决？强制走主库与读写路由策略设计

👉 [查看完整答案](./11-distributed-high-concurrency.md)
</details>
<details>
<summary><strong>12. AI 大模型后端工程、RAG 与 Agent 服务治理（★ 13 题）</strong></summary>

- [ ] 1. LLM API 后端网关设计：为什么生产级 AI 应用必须后端代理而非前端直连大模型？
- [ ] 2. FastAPI SSE 流式转发大模型响应完整实现与 `request.is_disconnected()` 断连及时取消上游算力
- [ ] 3. 异步高并发编排多个 LLM 调用：`httpx.AsyncClient` + `asyncio.Semaphore` + 超时 + 多模型 Fallback 降级
- [ ] 6. 企业级 RAG 完整后端流水线设计：文档解析（OCR/PDF 表格）→ 语义切分与 Overlap → Embedding → 检索 → 生成
- [ ] 7. 混合检索（Hybrid Search：BM25 关键词 + 向量语义检索 + RRF 融合）与 Cross-Encoder Rerank 精排原理及实现
- [ ] 8. 向量数据库选型对比：`pgvector` vs Milvus vs Qdrant vs Elasticsearch 分别适用于什么规模与架构？
- [ ] 9. RAG 知识库增量更新、删除一致性与企业级文档权限过滤（ACL Pre-filtering）设计
- [ ] 12. Function Calling / Tool Use 服务端执行循环、并发工具调用与参数安全校验机制
- [ ] 13. Agent 核心架构与状态机编排：ReAct / Plan-and-Execute / LangGraph 有状态图与 Human-in-the-loop 人工审批
- [ ] 14. MCP（Model Context Protocol）服务端开发原理、传输机制与对比传统 Function Calling
- [ ] 18. Prompt Caching（前缀 KV 缓存）与语义缓存（Semantic Cache）大幅降低推理延迟与 API 成本
- [ ] 20. AI 推理接口高延迟优化：TTFT（首字延迟）与 TPOT（生成吞吐）核心指标拆分与调优实践
- [ ] 21. 私有化大模型推理引擎（vLLM / SGLang）与 Python 业务后端的解耦架构设计

👉 [查看完整答案](./12-ai-backend-engineering.md)
</details>
<details>
<summary><strong>13. Python 工程化、依赖管理与自动化测试（★ 8 题）</strong></summary>

- [ ] 1. 中大型 FastAPI 项目如何做分层架构设计（Router / Service / Repository / Schema / Model）？如何预防循环依赖？
- [ ] 2. 生产级配置管理怎么做？`pydantic-settings` 多环境隔离与密钥安全最佳实践是什么？
- [ ] 3. 现代 Python 包管理：`uv` vs `poetry` vs `pip` 如何选型？`pyproject.toml` 与锁文件如何实现确定性构建？
- [ ] 5. 代码质量门禁体系：`ruff` 一站式 Lint + Format、`pre-commit` 与 CI 卡点如何落地？
- [ ] 11. `pytest` 核心机制：`fixture` 作用域（`function`/`class`/`module`/`session`）、`yield` 清理、`parametrize` 与 `conftest.py` 加载顺序？
- [ ] 12. FastAPI 异步接口测试实战：`pytest-asyncio` + `httpx.AsyncClient(ASGITransport)` 与 `dependency_overrides` 如何正确组合？
- [ ] 13. 数据库集成测试隔离方案：每个用例事务回滚（Savepoint）vs Testcontainers 临时库如何选择与实现？
- [ ] 14. Mock 与 Monkeypatch 实战：如何优雅屏蔽外部 HTTP、LLM API 与 Redis 依赖，避免“测了一堆 Mock 没测真逻辑”？

👉 [查看完整答案](./13-engineering-testing.md)
</details>
<details>
<summary><strong>14. 容器化部署、可观测性与线上故障排查调优（★ 13 题）</strong></summary>

- [ ] 1. Python 生产级多阶段构建 Dockerfile 怎么写？如何用 `python:3.12-slim` + `uv` 优化缓存层并以非 root 用户运行？
- [ ] 4. Uvicorn + Gunicorn 进程数与并发数如何科学配置？纯异步 IO 与混杂 CPU/同步代码场景有何差异？
- [ ] 5. 优雅停机（Graceful Shutdown）：容器收到 `SIGTERM` 后如何完成在途请求并安全关闭数据库/Redis 连接池？
- [ ] 6. 蓝绿发布、金丝雀（灰度）发布与滚动发布有何区别？FastAPI + 数据库变更如何实现零停机部署？
- [ ] 10. 结构化 JSON 日志选型（`structlog` / `loguru` / `logging`）与高并发下异步写日志不阻塞事件循环如何配置？
- [ ] 11. 全链路 `TraceId` 透传如何实现：从前端请求头 → Nginx → FastAPI `ContextVar` → SQL/Redis/下游 HTTP/Celery？
- [ ] 12. 可观测性核心指标：四黄金信号、RED 与 USE 方法论是什么？如何在 FastAPI 中接入 Prometheus 暴露指标？
- [ ] 15. Python 线上性能分析工具链：`py-spy`、`cProfile`、`tracemalloc`、`objgraph`、`memray` 分别适用什么场景？
- [ ] 17. 剧本 1：线上 Python 服务 CPU 飙升 100% 排查全流程怎么做？
- [ ] 18. 剧本 2：容器内存持续上涨与 OOM Killed（Exit Code 137）排查全流程怎么做？
- [ ] 19. 剧本 3：接口响应时间 RT 突然毛刺或超时（慢 SQL / 锁等待 / 事件循环同步阻塞 / 下游超时）如何排查？
- [ ] 20. 剧本 4：数据库连接池打满报错 `QueuePool limit reached` 如何快速止血与根治？
- [ ] 21. 剧本 5：容器网络不通与端口绑定 `127.0.0.1` vs `0.0.0.0` 五跳排查法怎么走？

👉 [查看完整答案](./14-devops-observability-tuning.md)
</details>
<details>
<summary><strong>15. 后端与全栈高频系统设计（16 大场景）（★ 9 题）</strong></summary>

- [ ] 1. 短链生成与高并发跳转系统（发号器 / Base62 / 缓存防穿透 / 302 vs 301 / 统计异步化）
- [ ] 2. 高并发秒杀与防超卖系统（页面静态化 / 网关限流 / Redis Lua 预扣减 / MQ 异步落库 / 对账补偿）
- [ ] 3. 企业级多租户 RBAC 权限中台与行级数据权限（5 表模型 / 权限缓存失效 / Tenant 隔离）
- [ ] 4. 分布式 API 限流网关设计（多维度限流规则 / Redis Lua 令牌桶 / 动态配置下发）
- [ ] 5. 大文件分片上传、断点续传、秒传与 OSS 直传服务端架构（与前端分片上传端到端闭环）
- [ ] 6. 企业级 AI RAG 知识库流式问答系统设计（文档异步解析入库 / 混合检索 / SSE 断连 Cancel / 多租户隔离 / 引用溯源）
- [ ] 7. 大数据量异步导出与任务中心设计（Celery / 流式写 CSV / 进度查询 / OSS 临时链接 / 防 OOM）
- [ ] 8. 电商/业务订单超时自动取消系统（延迟队列 / Redis ZSet / 时间轮 / 兜底扫表 / 防并发状态冲突）
- [ ] 9. 高并发点赞、浏览量与热榜计数系统（Redis 写缓冲 / 批量落库 / ZSet 榜单 / 防刷）

👉 [查看完整答案](./15-system-design.md)
</details>
<details>
<summary><strong>16. 算法与数据结构（Python 版 + 后端高频手写题）（★ 12 题）</strong></summary>

- [ ] 1. Python 刷题与后端编码核心标准库（deque / Counter / defaultdict / heapq / bisect / lru_cache）复杂度与避坑
- [ ] 2. 两数之和与三数之和（哈希表 O(n) vs 排序双指针去重）
- [ ] 3. 无重复字符的最长子串（滑动窗口通用模板）
- [ ] 4. 合并区间（排序 + 贪心区间融合）
- [ ] 7. 反转链表（迭代与递归实现）
- [ ] 9. 合并 K 个升序链表（heapq 优先队列与平局避坑）
- [ ] 13. 课程表与拓扑排序（Kahn 算法 DAG 环检测）
- [ ] 18. 手写线程安全 LRU 缓存（OrderedDict + RLock 与双向链表手写版）
- [ ] 19. 手写带过期时间的 TTL 缓存（惰性清理 + 定期/容量淘汰）
- [ ] 20. 手写令牌桶（Token Bucket）限流器（线程安全版 + 异步版）
- [ ] 21. 手写异步并发控制池（asyncio.Semaphore + 指数退避重试 + 结果保序）
- [ ] 22. 手写通用重试装饰器（同时兼容同步函数与 async def 协程函数）

👉 [查看完整答案](./16-algorithm-python.md)
</details>
<details>
<summary><strong>17. Python 后端面试全景指南与前端转全栈破局（★ 9 题）</strong></summary>

- [ ] 1. Python 中高级后端 / 全栈面试一般有几轮？每轮考什么、怎么评分？
- [ ] 2. 前端转全栈面试时，面试官最爱拷打的 6 大短板及破局话术
- [ ] 3. 没做过十万 QPS 大流量，面试官问高并发 / 分库分表 / 分布式怎么回答不露怯且拿高分？
- [ ] 4. 简历怎么写才像“真全栈 / 合格后端”而不是“写过两天脚本的前端”？
- [ ] 5. 全栈 / Python 后端自我介绍模板（1 分钟初面版 & 3 分钟二面版）
- [ ] 6. 后端项目 STAR 法则深挖模板（FastAPI + AI 知识库 / 业务服务 + Docker/CI-CD 完整示范）
- [ ] 8. 「你做过最有难度的后端 / 全栈需求是什么？」3 个通用高分方向与答题剧本
- [ ] 9. 「你排查过最棘手的线上后端故障是什么？」结构化排障讲法与 2 个真实示范
- [ ] 15. 面试反问环节高分问题清单（技术一面 / 主管二面 / HR 面 + 避坑指南）

👉 [查看完整答案](./17-interview-guide-softskills.md)
</details>

---

## 🔗 全栈资料库联动入口

- **前端面试题库（18 模块 · 459 题）**：[`../frontend-interview/README.md`](../frontend-interview/README.md)（若当前分支尚未同步，执行 `git pull` 后即可直接跳转）
- **Docker / Python 镜像 / GitLab CI/CD 实战沙箱**：[`../01-docker-cicd/README.md`](../01-docker-cicd/README.md)（配合 `14-devops-observability-tuning.md` 动手演练）
- **Full-Stack 总览看板**：[`../README.md`](../README.md)

---

## 💡 Python 后端 & 全栈面试高分答题技巧

- **总-分-总结构**：先给 1 句直击本质的结论，再分 2~4 层讲底层机制（存储/内存/并发/边界），最后补 1 句生产实战权衡。
- **前端转全栈别自卑，主动打“端到端闭环”王牌**：纯后端往往只看接口返回，你可以主动结合前端视角聊 **OpenAPI 自动契约、SSE 流式断连取消省算力、大文件分片上传前后端状态机、跨域/502/TraceId 全链路排障**，这就是全栈最稀缺的价值。
- **没做过十万 QPS 绝不硬编，用“原理 + 演进路径”反杀**：坦诚说明当前项目真实流量规模，同时清晰讲出“在百级 QPS 下我怎么做到了稳定和低成本；如果流量涨到 10 倍/100 倍，瓶颈会依次出现在哪里、每一步怎么演进（索引 → 读写分离 → Redis 缓存 → MQ 削峰 → 分库分表）”。
- **项目带指标，排障讲证据链**：尽量给具体数字（如接口 P99 从 1.8s 降到 180ms、N+1 消除后单请求 SQL 从 43 条降到 2 条、TTFT 首字延迟优化 40%、Docker 镜像从 1.6GB 瘦身到 240MB、通过 `EXPLAIN` / `py-spy` / `SHOW ENGINE INNODB STATUS` 定位根因）。
