# SQLAlchemy 2.0 异步实战与高频手写 SQL

本模块聚焦 FastAPI 异步后端最核心的数据访问层实战：一方面深度覆盖 SQLAlchemy 2.0 原生异步架构、连接池调优、N+1 与 `MissingGreenlet` 避坑、事务锁与 Alembic 零停机迁移；另一方面系统拆解后端面试出现率最高的 8 道高频手写 SQL（含建表背景、MySQL 8 标准解法、原理解析与索引性能考量）。

## 目录

- **一、SQLAlchemy 2.0 异步核心与工程实践**
  - ★ 1. SQLAlchemy 2.0 相比 1.x 的核心变革（select()、Mapped 与 mapped_column）
  - 2. 异步驱动选型（asyncmy vs asyncpg）与 AsyncEngine / async_sessionmaker 生产配置
  - ★ 3. FastAPI 中每个请求的 AsyncSession 生命周期管理与 expire_on_commit=False 必知坑
  - ★ 4. 连接池核心参数（pool_size、max_overflow、pool_recycle、pool_pre_ping）与连接泄漏排查
  - ★ 5. SQLAlchemy 中的 N+1 查询问题与 selectinload / joinedload / subqueryload 选型策略
  - 6. 异步模式下触发隐式懒加载报 MissingGreenlet 错误的底层原理与彻底解法
- **二、事务控制、并发锁与数据库迁移**
  - ★ 7. SQLAlchemy 事务提交、回滚与嵌套事务 begin_nested()（Savepoint）实战
  - 8. SQLAlchemy 批量写入性能优化：insert().values() / Core 批量 vs 逐条 session.add()
  - ★ 9. 乐观锁（版本号 version）与悲观锁（with_for_update / skip_locked=True）并发控制实战
  - ★ 10. Alembic 数据库迁移规范与生产零停机加字段、删字段、改索引标准流程
  - 11. ORM 与原生 SQL 如何权衡？如何严格防范 SQL 注入（参数化绑定）？
  - 12. 软删除（is_deleted / deleted_at）与多租户（tenant_id）全局自动过滤架构设计
  - 13. SQLAlchemy 慢查询事件监听（before_cursor_execute / after_cursor_execute）与链路追踪集成
  - 14. SQLAlchemy 异步连接读写分离路由与单元测试事务回滚隔离实践
- **三、后端面试必考 8 道手写 SQL 实战**
  - ★ 15. 手写 SQL：部门 / 分组 Top N 薪资排名（ROW_NUMBER / RANK / DENSE_RANK 对比）
  - ★ 16. 手写 SQL：统计连续登录 N 天及以上的活跃用户（日期减行号经典解法）
  - ★ 17. 手写 SQL：计算次日留存率与 7 日用户留存率（LEFT JOIN + 条件聚合）
  - 18. 手写 SQL：查找并安全删除重复记录（保留最小 id，避开 MySQL 同表更新报错）
  - 19. 手写 SQL：行列转换动态统计各状态订单数与总金额（CASE WHEN 聚合）
  - 20. 手写 SQL：累计求和、7 日移动平均与月度同比 / 环比（SUM OVER + LAG）
  - ★ 21. 手写 SQL：订单关联最新一条状态 / 物流记录（避免 GROUP BY 错乱字段）
  - 22. 手写 SQL：多对多标签筛选——查询同时满足标签 A 和 B 的商品（GROUP BY + HAVING COUNT）
- **本模块速记清单**

---

## 一、SQLAlchemy 2.0 异步核心与工程实践

### ★ 1. SQLAlchemy 2.0 相比 1.x 的核心变革（select()、Mapped 与 mapped_column）

**答案要点：**

核心结论：**SQLAlchemy 2.0 是 Python ORM 走向“强静态类型提示（PEP 484）+ 统一 Core/ORM 查询风格 + 一等公民异步支持”的里程碑版本。2026 年面试写出老旧的 1.x `session.query(User)` 或无类型 `Column()` 写法会被视为知识停滞。**

四大核心变革对比：

| 对比维度 | SQLAlchemy 1.x（已过时风格） | SQLAlchemy 2.0（2026 生产标准） |
| --- | --- | --- |
| **模型定义** | `declarative_base()` + `id = Column(Integer)`（IDE/Mypy 推断为 `Column[int]` 而非 `int`） | 继承 **`DeclarativeBase`** + **`Mapped[int] = mapped_column(...)`**（静态类型检查 100% 精准，与 Pydantic v2 无缝衔接） |
| **查询 API** | `session.query(User).filter(User.id == 1).first()`（同步专属，与 Core 割裂） | 统一使用 **`select(User).where(User.id == 1)`** + `await session.scalar(stmt)` / `scalars()`（Core 与 ORM、同步与异步完全统一） |
| **事务提交语义** | 曾存在隐式 autocommit 混淆 | 彻底移除 autocommit 模式，严格采用 **显式事务边界（`begin` / `commit` / `rollback`）** |
| **异步支持** | 1.4 才实验性引入 | **2.0 全面稳定一等公民**（`AsyncEngine`、`async_sessionmaker`、原生 asyncio 集成） |

关键实战细节：
- `Mapped[str | None]` 会**自动推导出 `nullable=True`**，而 `Mapped[str]` 自动推导出 `nullable=False`，极大减少样板配置错误。
- `session.execute(stmt)` 返回的是 `Row` 元组对象，取单个标量对象记得用 **`session.scalar(stmt)`** 或 **`session.scalars(stmt).all()`**，避免每次手写 `[row[0] for row in result]`。
- 前端类比：SQLAlchemy 2.0 的 `Mapped` + `select()` 就像从老式无类型 Mongoose/Sequelize 升级到了 **Drizzle ORM / Prisma**，在写代码阶段就能靠类型系统消灭大量字段拼写和可空性 Bug。

**代码：**

```python
from datetime import datetime
from decimal import Decimal
from sqlalchemy import BigInteger, DateTime, ForeignKey, Numeric, String, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)  # 自动 NOT NULL
    nickname: Mapped[str | None] = mapped_column(String(50), default=None)   # 自动 NULLABLE
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    orders: Mapped[list["Order"]] = relationship(back_populates="user")

class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    user: Mapped["User"] = relationship(back_populates="orders")

# 2.0 标准异步查询写法
async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    return await session.scalar(stmt)  # 返回 User | None，类型检查完全精准
```

**追问点：**
- `default=datetime.utcnow` 和 `server_default=func.now()` 有什么本质区别？ → `default` 在 **Python 应用层**生成值（如果别人直接通过原生 SQL 或其他语言服务插入数据，该字段没有默认值）；`server_default` 会直接写进 **DDL 建表语句（`DEFAULT CURRENT_TIMESTAMP`）**，由数据库端保证默认值，生产强烈推荐 `server_default`！
- `session.scalar(stmt)`、`session.scalars(stmt).all()`、`session.execute(stmt).mappings().all()` 分别什么时候用？ → 查单个 ORM 对象或聚合单值（如 `COUNT(*)`）用 `scalar`；查 ORM 对象列表用 `scalars().all()`；查多列自定义投影并希望拿到类字典结果（`[{"id": 1, "total": 99}]`）用 `execute(stmt).mappings().all()`。

---

### 2. 异步驱动选型（asyncmy vs asyncpg）与 AsyncEngine / async_sessionmaker 生产配置

**答案要点：**

SQLAlchemy 2.0 本身不直接发 TCP 包，必须搭配底层**原生异步 DBAPI 驱动**才能真正释放 FastAPI 的非阻塞并发能力（绝不能在 `create_async_engine` 里误配同步驱动 `pymysql` / `psycopg2`）。

1. **主流数据库异步驱动选型（2026 标准）**：
   - **MySQL 8**：
     - **`asyncmy`（首选，Cython 编译）**：比纯 Python 的 `aiomysql` 快 **2~3 倍**，持续维护活跃，兼容 MySQL 8.0 默认 `caching_sha2_password` 认证。DSN：`mysql+asyncmy://user:pwd@host:3306/db?charset=utf8mb4`。
     - `aiomysql`：纯 Python 实现（基于 `pymysql` 改写），性能略低，可作为备选。
   - **PostgreSQL**：
     - **`asyncpg`（绝对首选，Cython 编写）**：Python 生态性能最恐怖的异步 DB 驱动，原生支持二进制协议与 Prepared Statements。DSN：`postgresql+asyncpg://...`。
     - `psycopg`（v3）：官方新一代驱动，同时支持同步与异步，需搭配 pgBouncer 事务池时极稳。
2. **Engine 与 SessionMaker 生产级单例配置规范**：
   - **`AsyncEngine` 必须全局单例（进程级）**：它在内部维护整个连接池，**严禁在每次请求里重新 `create_async_engine()`**（会导致 TCP 连接瞬间打爆数据库 `max_connections`）。
   - 在 FastAPI 的 **`lifespan` 上下文管理器**中（注意：替代已废弃的 `@app.on_event("shutdown")`）关闭连接池 `await engine.dispose()`，实现优雅停机。
   - 生产务必关闭 `echo=False`（避免海量 SQL 同步打印到 stdout 阻塞事件循环）。

**代码：**

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

DATABASE_URL = "mysql+asyncmy://app_user:secret@127.0.0.1:3306/shop_db?charset=utf8mb4"

# 1. 全局进程级单例 AsyncEngine
engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=False,               # 生产关闭 SQL stdout 打印
    pool_size=20,             # 常驻核心连接数
    max_overflow=10,          # 峰值临时溢出连接数（单 Worker 最多 30 连接）
    pool_timeout=10,          # 获取连接超时秒数（快速失败，避免请求雪崩排队）
    pool_recycle=1800,        # 30 分钟回收一次连接，避开 MySQL wait_timeout 断连
    pool_pre_ping=True,       # 借出连接前探活，防止拿到半死僵死连接
)

# 2. 全局 Session 工厂（必须配置 expire_on_commit=False）
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

# 3. FastAPI 现代 lifespan 优雅释放连接池
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()  # 停机时优雅关闭池内所有底层 TCP 连接

app = FastAPI(lifespan=lifespan)
```

**追问点：**
- 如果项目使用 `Gunicorn + 4 个 Uvicorn Worker` 部署，上面 `pool_size=20, max_overflow=10`，数据库最多会承受多少个并发连接？ → 每个 Worker 进程都拥有**独立的**连接池！因此单台机器峰值连接数 = `4 * (20 + 10) = 120`；如果 K8s 部署了 5 个 Pod，总峰值连接数 = `5 * 120 = 600`！线上容量规划必须按 `Pod数 × Worker数 × (pool_size + max_overflow)` 核算，并确保远小于 MySQL 的 `max_connections`（预留 20% 给 DBA 运维与监控）。
- 为什么说在多进程 `fork` 模型下不能在主进程提前建好连接再 fork 子进程？ → `fork` 后子进程会复制同一个已打开的 TCP Socket 文件描述符，多个进程往同一个 MySQL 连接并发发包会直接造成协议乱序报错（`Packet sequence number wrong`）；必须在每个子进程启动后独立建连（或调用 `engine.dispose()`）。

---

### ★ 3. FastAPI 中每个请求的 AsyncSession 生命周期管理与 expire_on_commit=False 必知坑

**答案要点：**

这是 FastAPI + SQLAlchemy 2.0 面试**最高频的工程实践题**，核心考察两点：**Per-Request Session 隔离与回收**，以及 **`expire_on_commit=False` 的底层原因**。

1. **Per-Request Session 生命周期黄金法则**：
   - **`AsyncSession` 不是协程安全的！** 严禁将同一个 `AsyncSession` 实例设为全局变量，也**严禁在同一个 `session` 上用 `asyncio.gather(session.execute(s1), session.execute(s2))` 并发执行两条 SQL**（单个底层 TCP 连接同一时刻只能跑一条语句，强行并发会直接抛 `InvalidRequestError: concurrent operations are not permitted`）。
   - **标准模式**：通过 FastAPI 的 `Depends(get_db)` 依赖注入生成器（`yield`），为**每个 HTTP 请求创建一个独立的 `AsyncSession`**，请求结束后自动关闭并把底层物理连接归还给连接池！
2. **为什么异步模式必须设置 `expire_on_commit=False`？（必考深坑）**：
   - SQLAlchemy 默认 `expire_on_commit=True`：在调用 `await session.commit()` 提交事务后，Session 会把内存中所有刚刚操作过的 ORM 实例属性**全部标记为“已过期（Expired）”**。
   - 在传统同步模式下，接下来 Pydantic 序列化或代码读取 `user.id` / `user.created_at` 时，SQLAlchemy 会偷偷发一条隐式 `SELECT` 重新加载数据。
   - **但在异步模式下，普通属性访问 `user.id` 不是 `await` 语法，无法发起异步 I/O**！于是 SQLAlchemy 会直接崩溃抛出 **`MissingGreenlet`** 或 **`DetachedInstanceError`**！
   - 设置 **`expire_on_commit=False`** 后，提交完成对象属性依然保留在内存中可直接返回给 FastAPI/Pydantic 序列化（若需要读取数据库端生成的触发器/更新时间戳，显式调用 `await session.refresh(user)` 即可）。
3. **关于 `get_db` 中是否自动 `commit` 的设计权衡**：
   - 推荐 **在 Service 层显式控制事务边界**（或 `async with session.begin():`），`get_db` 只负责兜底异常 `rollback()` 与 `close()`，避免只读请求产生无意义的空事务，也让多步写逻辑的提交时机一目了然。

**代码：**

```python
from collections.abc import AsyncGenerator
from typing import Annotated
from fastapi import Depends, FastAPI
from sqlalchemy.ext.asyncio import AsyncSession

# 1. 标准请求级 AsyncSession 依赖（支持异常自动回滚 + 自动归还连接到池）
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()  # 任何未捕获业务异常确保干净回滚
            raise
        # async with 退出时自动 await session.close()，物理连接归还给连接池

DBSession = Annotated[AsyncSession, Depends(get_db)]

# 2. 路由层使用示例
@app.post("/users")
async def create_user(email: str, db: DBSession):
    user = User(email=email)
    db.add(user)
    await db.commit()
    # 若未配置 expire_on_commit=False，下一行读取 user.id 就会直接报 MissingGreenlet！
    # 若需获取数据库 server_default 生成的 created_at，显式 refresh 即可：
    await db.refresh(user)
    return {"id": user.id, "email": user.email, "created_at": user.created_at}
```

**追问点：**
- 如果我想在一个接口里用 `asyncio.gather` 并行查两张互不依赖的慢表提速，既然不能共用同一个 `session`，正确做法是什么？ → 每个并发协程各自从 `AsyncSessionLocal()` 独立开启自己的 `AsyncSession`（使用各自的池连接并行查库），查完立刻归还连接！但注意不要滥用以免瞬间翻倍消耗连接池连接。
- 如果一个路由里调用了 `BackgroundTasks` 后台任务，能直接把依赖注入的 `db: AsyncSession` 传给后台任务吗？ → **绝对不行！**HTTP 响应返回后，`get_db` 的 `yield` 之后清理代码就会执行并关闭 `session`；后台任务再访问它必然报连接已关闭错误！后台任务必须自己调用 `async with AsyncSessionLocal() as bg_db:` 新建独立会话。

---

### ★ 4. 连接池核心参数（pool_size、max_overflow、pool_recycle、pool_pre_ping）与连接泄漏排查

**答案要点：**

连接池配置不当是线上服务报 **`QueuePool limit of size X overflow Y reached, connection timed out`** 或 **`MySQL server has gone away`** 的头号元凶！

1. **四大核心连接池参数深度解析**：
   - **`pool_size`（常驻连接数，默认 5）**：池中长期保持复用的底层 TCP 连接数量。高并发异步服务建议根据单 Worker 并发度设为 `10~20`。
   - **`max_overflow`（峰值溢出数，默认 10）**：当 `pool_size` 全部被占满时，允许临时额外创建的连接数；使用完毕后直接销毁不常驻。单 Worker 最大连接 = `pool_size + max_overflow`。
   - **`pool_timeout`（等待超时秒数，默认 30）**：池满且溢出也满时，新请求最多等待多少秒后抛 `TimeoutError`。生产建议调小至 **`5~10s`**，配合熔断快速失败，不要死等 30 秒把整个网关拖垮。
   - **`pool_recycle`（连接最大存活秒数，默认 -1 不回收）**：超过指定秒数后连接在归还/重建时自动换新。MySQL 默认 `wait_timeout = 28800s`（8小时），许多云数据库/防火墙或代理（如 SLB/NAT）会在 600~3600 秒主动掐断空闲连接；生产务必设为 **略小于数据库/网关空闲超时（如 `1800` 秒）**！
   - **`pool_pre_ping=True`（借出前探活）**：每次从池中借出连接前，发送轻量 `SELECT 1` / MySQL `ping` 检测连接是否仍存活；若已被服务端踢断则自动静默重连换新连接，彻底根治重启数据库或网络闪断后的 `MySQL server has gone away` 报错！（性能开销极微，生产强烈推荐开启）。
2. **线上连接池打爆 / 连接泄漏排查 4 步法**：
   1. **区分“真泄漏”还是“慢查询占坑”**：连上 MySQL 执行 `SHOW FULL PROCESSLIST`——如果大量连接处于 **`Sleep` 且 `Time` 持续飙升**，说明应用代码拿了连接没关或事务内夹杂了慢外部 HTTP 请求（如在 `Depends(get_db)` 路由里等了 30 秒 LLM 接口响应，全程死占一个 DB 连接！）；如果大量连接处于 `Sending data / Updating`，则是慢 SQL 或锁阻塞导致归还太慢。
   2. **代码审计最隐蔽的“伪泄漏”**：在 FastAPI 路由里声明了 `db: DBSession`，但路由逻辑大部分时间在跑 `await openai.chat()`（耗时 20 秒）甚至 **SSE 流式 `StreamingResponse`**！记住：依赖注入的 `yield` 直到响应彻底结束才释放，SSE 接口挂着 `Depends(get_db)` 等于**每个在线聊天用户白白锁死一条数据库连接 1 分钟**！
   3. **解法**：SSE/长耗时外部接口**严禁注入长生命周期 `Depends(get_db)`**，改为仅在真正读写库的那 5ms 内局部使用 `async with AsyncSessionLocal() as db:`，用完秒还！
   4. **监控告警**：通过 `engine.pool.status()` / SQLAlchemy `checkout`/`checkin` 事件向 Prometheus 暴露连接池使用率指标，超 80% 立即告警。

**代码：**

```python
# 正确处理长耗时 AI/SSE 接口：绝不在路由顶层挂 Depends(get_db) 长期霸占连接！
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

@app.post("/ai/stream")
async def ai_stream_chat(user_id: int, prompt: str):
    # Step 1: 短平快查库校验配额（连接仅占用 5ms 即归还给连接池！）
    async with AsyncSessionLocal() as db:
        user = await db.get(User, user_id)
        if not user:
            return {"error": "not found"}

    # Step 2: 漫长的 30 秒 LLM 流式生成期间，占用 0 条数据库连接！
    async def event_gen():
        full_reply = []
        for token in ["Hello", " ", "World"]:
            full_reply.append(token)
            yield f"data: {token}\n\n"
        # Step 3: 生成完毕，再短平快开 5ms 连接落库保存历史
        async with AsyncSessionLocal() as db:
            db.add(ChatMessage(user_id=user_id, content="".join(full_reply)))
            await db.commit()

    return StreamingResponse(event_gen(), media_type="text/event-stream")
```

**追问点：**
- 连接池是不是越大越好（比如单 Worker 配 `pool_size=200`）？ → **绝对不是！**数据库本身 CPU 核数是有限的（如 8 核/16 核），过多活跃并发连接会导致 MySQL 陷入严重的**线程上下文切换和内部缓冲池/锁竞争（Thrashing）**，吞吐量反而断崖式下跌！HikariCP/MySQL 官方经验公式表明，数据库有效并发连接数通常在 `CPU 核数 × 2 ~ 4` 左右最优，应用侧靠连接池排队复用远比开几千条直连高效。
- 使用 `NullPool` 什么时候合适？ → 1）Serverless / AWS Lambda 等短命函数环境；2）前置了专业外部连接池中间件（如 PostgreSQL + **PgBouncer** 事务模式池）且避免双重池化冲突；3）`pytest` 跨事件循环测试场景。

---

### ★ 5. SQLAlchemy 中的 N+1 查询问题与 selectinload / joinedload / subqueryload 选型策略

**答案要点：**

在 SQLAlchemy 2.0 异步模式下，不仅要防 N+1 拖垮数据库，更因为异步模式**禁止隐式懒加载**，所有需要访问的关联关系都必须显式采用 **预加载（Eager Loading）** 策略！

三大预加载策略核心对比（面试必考）：

| 预加载策略 | 底层 SQL 机制 | 适用关系 | 核心优缺点与避坑点 |
| --- | --- | --- | --- |
| **`joinedload()`** | **单条 SQL `LEFT OUTER JOIN`** | **多对一（`Order -> User`）**、**一对一** | 仅 1 次网络 RTT；用于一对多时会导致父表字段在结果集里产生**笛卡尔积重复冗余**，且**必须对结果调用 `.unique()` 去重**，否则 SQLAlchemy 2.0 直接报错！ |
| **`selectinload()`** | **两条 SQL**：先查主表拿 ID 列表，再发 `SELECT ... WHERE fk IN (...)` | **一对多（`User -> Orders`）**、**多对多**、多级嵌套 | **2026 集合关联首选！**无笛卡尔积膨胀、无需 `.unique()`、对 `LIMIT` 分页友好（不会因 JOIN 膨胀把主表 `LIMIT 20` 截断成 3 条！） |
| **`subqueryload()`** | 把原主查询作为子查询再 JOIN 关联表 | 极少使用（历史遗留） | 性能通常明显不如 `selectinload()`，且 MySQL 优化子查询能力弱，现代项目基本被 `selectinload` 全面取代 |
| **`raiseload('*')`** | 防御性策略：代码若误触未预加载关联直接抛异常 | 生产防 N+1 护栏 | 强力推荐放在开发/测试默认配置或模型 `lazy="raise"`，彻底消灭意外懒加载 |

选型一句话口诀：**单对象关联（N:1 / 1:1）用 `joinedload`，集合关联（1:N / M:N）一律首选 `selectinload`，分页主表绝不用 `joinedload` 拖一对多！**

**代码：**

```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

# 场景：分页查询最新 20 个用户 + 他们的所有订单(1:N) + 每笔订单对应的商品明细(1:N) + 所属门店(N:1)
async def list_users_with_orders(session: AsyncSession):
    stmt = (
        select(User)
        .options(
            # 1:N 集合用 selectinload -> 优雅拆成 IN 查询，不破坏主表 LIMIT 20！
            selectinload(User.orders).options(
                selectinload(Order.items),
                joinedload(Order.store),  # Order -> Store 是 N:1，单行 JOIN 效率最高
            )
        )
        .order_by(User.id.desc())
        .limit(20)
    )
    # 若顶层包含了 joinedload 集合关系，必须调用 .unique() 去重；此处顶层是 selectinload 直接 scalars().all()
    result = await session.scalars(stmt)
    return result.all()
```

**追问点：**
- 为什么用 `joinedload` 加载一对多（如 `User.orders`）并且加上 `.limit(20)` 会出现严重的分页 Bug？ → 因为 `LEFT JOIN` 会把 1 个有 15 笔订单的用户展开成 15 行结果，MySQL 的 `LIMIT 20` 作用在 JOIN 后的总行数上，导致查回来去重后可能只剩 2 个用户而不是 20 个！用 `selectinload` 先对 `User` 表精准 `LIMIT 20`，再用这 20 个 `user_id` 去 `IN (...)` 查 `orders` 就能完美解决！
- 如果主表查出来的只是用于统计每个用户的订单数（并不需要把几千条 Order 对象全拉进内存），该用 `selectinload` 吗？ → **绝不要！**把关联对象全拉进内存只为了 `len(user.orders)` 会造成巨大内存与网络浪费；应直接在 SQL 中用 `LEFT JOIN + GROUP BY + func.count(Order.id)` 或标量子查询聚合出数字！

---

### 6. 异步模式下触发隐式懒加载报 MissingGreenlet 错误的底层原理与彻底解法

**答案要点：**

用 FastAPI + SQLAlchemy 2.0 异步开发，几乎 100% 的人都会遇到经典报错：
`sqlalchemy.exc.MissingGreenlet: greenlet_spawn has not been called; can't call await_only() here.`

1. **底层原理拆解（高分深度回答）**：
   - SQLAlchemy 为了在 **不重写两套底层核心引擎代码** 的前提下同时支持同步和异步，内部采用了 **`greenlet` 微协程桥接架构**：外部的 `await session.execute()` 会调用 `greenlet_spawn(...)` 切入一个受控的绿色线程上下文，内部遇到真正的异步网络 I/O 时调用 `await_only()` 挂起并交还给 `asyncio` 事件循环。
   - 当你在普通同步表达式里（例如 `print(user.orders)`、Pydantic `model_validate(user)` 遍历属性、或 `commit()` 之后访问过期属性）触发了 **隐式懒加载（Lazy Loading）** 时，SQLAlchemy 试图立刻发一条 SQL 查库，但此时**外层并不是通过 `await` 进入的，根本没有建立 `greenlet_spawn` 桥接上下文**，因此立刻抛出 `MissingGreenlet` 报错阻止阻塞事件循环！
2. **四大根治解法（覆盖所有触发源头）**：
   1. **查询阶段显式预加载**：所有后续要读取的关系在 `select()` 中用 `selectinload` / `joinedload` 一次性加载好。
   2. **关闭提交过期**：`async_sessionmaker(expire_on_commit=False)`，防止 `commit()` 后读普通属性触发隐式重载。
   3. **模型层设 `lazy="raise"` 防呆护栏**：把所有 `relationship(..., lazy="raise")` 设为禁止隐式懒加载，或者让 Base 继承 `AsyncAttrs`（必要时显式 `await user.awaitable_attrs.orders` 按需异步加载）。
   4. **Pydantic v2 序列化隔离**：返回给前端的 Pydantic Response Schema 只声明本接口已加载的字段，绝不把包含未加载关联属性的 ORM 对象直接全字段喂给 `model_validate`。

**代码：**

```python
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, relationship

# 方案：Base 混入 AsyncAttrs + relationship 默认 lazy="raise" 防意外触发隐式查询
class Base(AsyncAttrs, DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"
    # ... 其他字段
    # lazy="raise"：任何遗忘预加载的同步访问会立刻报错暴露问题，开发期秒抓 Bug
    orders: Mapped[list["Order"]] = relationship(back_populates="user", lazy="raise")

# 如果极少数场景确实需要事后动态异步加载单个关联，使用 awaitable_attrs：
async def load_orders_lazily_safely(user: User) -> list["Order"]:
    return await user.awaitable_attrs.orders  # 显式 await，走合法 greenlet_spawn 上下文
```

**追问点：**
- 为什么 SQLAlchemy 选择用 `greenlet` 做异步适配，而不是像 Tortoise ORM 那样纯 `async/await` 重写？ → SQLAlchemy 拥有二十年沉淀的极其庞大的 Core/Dialect/ORM 表达式系统，用 `greenlet` 桥接只需在最底层 DBAPI I/O 边界做极小适配层就能 100% 复用全部成熟的 SQL 编译器、身份映射（Identity Map）和工作单元（Unit of Work），同时性能开销极低（微秒级）。
- `server_default` 字段（如 `updated_at` 带 `onupdate=func.now()`）在 `await session.commit()` 之后，即便配了 `expire_on_commit=False`，为什么有时访问依然报 `MissingGreenlet`？ → 因为 `server_default` / `onupdate` 的值是由**数据库端**生成的，Python 内存里压根不知道数据库算出的新值，SQLAlchemy 会把该字段标记为未加载；只需在 `commit()` 之前用 `returning()`（PostgreSQL）或 `commit()` 后显式调用 `await session.refresh(obj, attribute_names=["updated_at"])` 即可。

---

## 二、事务控制、并发锁与数据库迁移

### ★ 7. SQLAlchemy 事务提交、回滚与嵌套事务 begin_nested()（Savepoint）实战

**答案要点：**

1. **SQLAlchemy 2.0 事务管理两种规范姿势**：
   - **显式上下文管理器（推荐）**：`async with session.begin():`，代码块正常结束自动 `COMMIT`，抛异常自动 `ROLLBACK`，无需手写繁琐的 `try/except`。
   - **手动控制**：在 `session` 中执行多步操作，中间可用 **`await session.flush()`**（把 SQL 发送到数据库生成自增 `id` 供外键使用，但**不提交事务**，出错仍可完整回滚），最后统一 `await session.commit()`。
2. **嵌套事务 `session.begin_nested()`（底层对应 MySQL `SAVEPOINT`）**：
   - **核心使用场景**：在一个大事务里，主流程必须原子提交，但其中某个**非核心子步骤（例如：插入唯一键可能冲突的埋点记录、或尝试发放优惠券失败降级）**如果报数据库错误，不能把整个外层大事务炸掉回滚！
   - **原理**：`async with session.begin_nested():` 会在 MySQL 发出 `SAVEPOINT sp_1`；子块成功则 `RELEASE SAVEPOINT sp_1`，子块抛异常（如 `IntegrityError`）则仅 `ROLLBACK TO SAVEPOINT sp_1`，**外层事务保持健康完整，可继续执行并提交！**
3. **常见踩坑：`flush()` vs `commit()` 混淆**：
   - `flush()` 只是把内存中的变更同步到当前事务的数据库缓冲区（拿到自增主键 ID，同事务可见，其他连接不可见，可回滚）。
   - `commit()` 内部会先自动 `flush()`，再真正提交事务持久化并释放行锁。

**代码：**

```python
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

async def create_order_with_optional_coupon(
    session: AsyncSession, user_id: int, amount: Decimal, coupon_code: str | None
) -> Order:
    # 外层主事务：保证订单与扣款原子成功或整体回滚
    async with session.begin():
        order = Order(user_id=user_id, amount=amount)
        session.add(order)
        # flush 发送 INSERT 拿到数据库生成的 order.id，但尚未提交事务！
        await session.flush()

        if coupon_code:
            try:
                # 开启 Savepoint 嵌套事务：核销优惠券冲突仅回滚子块，不影响主订单创建！
                async with session.begin_nested():
                    session.add(CouponUsage(order_id=order.id, code=coupon_code))
                    await session.flush()
            except IntegrityError:
                # Savepoint 已自动回滚，此处记录日志降级处理，外层主事务依然正常提交
                print(f"Coupon {coupon_code} already used, fallback to original price")

    return order
```

**追问点：**
- 如果在一个已经隐式开启了事务的 `session`（例如前面已经跑过一条 `await session.scalar(...)`）上，再调用 `async with session.begin():` 会怎样？ → 会直接报错 **`InvalidRequestError: A transaction is already begun on this Session`**！这是 SQLAlchemy 2.0 极常见的坑（叫 autobegin 机制）。解法：要么在整个路由刚开始还没查库前就进 `async with session.begin():`，要么检测 `if session.in_transaction():` 或在最后统一 `await session.commit()`。
- Savepoint 嵌套事务在性能上有什么代价，能不能在循环 10 万次里每条都开一个 `begin_nested()`？ → 绝对不能！每次 `SAVEPOINT` 和 `RELEASE SAVEPOINT` 都需要额外的网络往返和 InnoDB 内部结构开销；批量幂等导入应使用数据库原生 `INSERT IGNORE` 或 `ON DUPLICATE KEY UPDATE`，不要拿 Savepoint 抗高循环冲突。

---

### 8. SQLAlchemy 批量写入性能优化：insert().values() / Core 批量 vs 逐条 session.add()

**答案要点：**

面试常问：“如果要用 SQLAlchemy 一次性导入 10 万条数据，直接 `for` 循环 `session.add()` 为什么极慢？怎么优化到秒级完成？”

1. **逐条 `session.add()` / 逐条 `commit()` 慢的 4 大原因**：
   - **ORM 实例构造与 Identity Map 追踪开销**：为 10 万行创建 10 万个 Python ORM 对象、维护状态机和脏检查，纯 Python CPU 和内存消耗巨大。
   - **网络往返（RTT）与逐条提交刷盘**：若每条都 `commit()`，10 万次网络往返 + 10 万次 Redo Log `fsync`，直接耗时数十分钟！
2. **SQLAlchemy 2.0 三级批量写入提速方案（性能由低到高）**：
   - **级别 1（ORM 批量 `session.add_all()` + 分批 `commit`）**：2.0 对 `add_all` 做了优化（底层自动使用 `insertmanyvalues` 合并多值 INSERT），适合几百~几千条且需要 ORM 行为的场景。
   - **级别 2（Core `insert(Model).values(list_of_dicts)` 分批提交，生产最推荐！）**：跳过 ORM 对象实例化，直接传入字典列表，按每批 **`1000~5000` 条**分片执行单条多值 SQL `INSERT INTO t (...) VALUES (...), (...), ...`，配合 `mysql.insert(...).on_duplicate_key_update(...)` 实现**高性能幂等批量 Upsert**！速度比逐条 `add()` 快 **10~50 倍**！
   - **级别 3（超大规模百万级导入）**：直接绕过 ORM，走 MySQL 原生 `LOAD DATA LOCAL INFILE` 或 PostgreSQL `asyncpg.copy_records_to_table()`，百万行几秒入库。
3. **为什么批量写一定要分块（Chunking，如每批 1000~2000 条），而不能一次性塞 10 万条？**
   - 防止单条 SQL 体积超过 MySQL `max_allowed_packet` 报错；
   - 防止大事务撑爆 Undo Log / Redo Log 并导致严重主从复制延迟；
   - 防止占用过多 Python 进程内存触发 OOM。

**代码：**

```python
from sqlalchemy.dialects.mysql import insert as mysql_insert
from sqlalchemy.ext.asyncio import AsyncSession

async def bulk_upsert_products(
    session: AsyncSession, rows: list[dict], batch_size: int = 1000
) -> int:
    """高性能分批幂等 Upsert：每批 1000 条单条 SQL 写入，兼顾吞吐与主从延迟"""
    total = 0
    for i in range(0, len(rows), batch_size):
        chunk = rows[i : i + batch_size]
        stmt = mysql_insert(Product).values(chunk)
        # 遇到唯一键冲突时仅更新价格与库存，实现幂等导入
        upsert_stmt = stmt.on_duplicate_key_update(
            price=stmt.inserted.price,
            stock=stmt.inserted.stock,
        )
        await session.execute(upsert_stmt)
        await session.commit()  # 每批独立提交，避免超长事务与锁积压
        total += len(chunk)
    return total
```

**追问点：**
- 批量更新 1 万条不同记录的不同字段值，SQLAlchemy 2.0 怎么写最快？ → 使用 **`await session.execute(update(Product), list_of_dicts)`**（字典里包含主键 `id` 和要改的列），SQLAlchemy 2.0 会自动打包成底层 DBAPI 的 `executemany` 批量执行，避免发出 1 万次单独 ORM 查改循环！
- 为什么 1.x 时代的 `session.bulk_insert_mappings()` 在 2.0 不再推荐？ → 因为 SQLAlchemy 2.0 已经把 `session.execute(insert(Model), dicts)` 和 `session.execute(update(Model), dicts)` 统一升级成了**底层同样高速的现代接口**，且原生完美兼容 `AsyncSession` 和 `RETURNING`！

---

### ★ 9. 乐观锁（版本号 version）与悲观锁（with_for_update / skip_locked=True）并发控制实战

**答案要点：**

高并发扣减库存、账户余额变更、定时任务多 Worker 防重复抢占，是后端面试必考的并发安全场景。

1. **悲观锁（Pessimistic Locking）**：
   - **思想**：先加排他锁再改，假设并发冲突一定发生。
   - **SQLAlchemy 2.0 写法**：`select(Account).where(Account.id == uid).with_for_update()`。
   - **高级参数（高分考点）**：
     - `with_for_update(nowait=True)`：锁已被占用时立刻抛异常，不傻等超时。
     - **`with_for_update(skip_locked=True)`**：直接跳过已被其他 Worker 锁定的行，多 Worker 并发拉取任务队列神器，零锁冲突！
   - **适用场景**：写冲突激烈（如账户资金转账）、需要跨多行复杂校验后再修改；注意必须处在事务内且 `WHERE` 必须走索引，多行加锁前必须按主键 `order_by(Model.id)` 排序防死锁！
2. **乐观锁（Optimistic Locking / CAS）**：
   - **思想**：读时不加锁，更新时带条件 `WHERE id = :id AND version = :old_version`，并将 `version = version + 1`。检查受影响行数 `result.rowcount == 1`，若为 `0` 说明被别人抢先改过了，业务抛出并发冲突或短暂重试。
   - **SQLAlchemy 内置支持**：可在模型 `__mapper_args__ = {"version_id_col": version}` 开启自动版本校验，或**更推荐显式手写原子 `UPDATE ... WHERE`（清晰可控、无额外 SELECT 往返）**！
   - **适用场景**：读多写少、长链路表单编辑防覆盖（如工单审批、文章协同保存）；若是简单库存扣减，直接原子条件更新 `WHERE id = :id AND stock >= :qty` 甚至比版本号更高效（无 ABA 问题，不依赖读旧值）。

**代码：**

```python
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

# === 1. 悲观锁：高并发任务队列多 Worker 零阻塞抢单（SKIP LOCKED）===
async def claim_pending_jobs(session: AsyncSession, limit: int = 10) -> list[Job]:
    async with session.begin():
        stmt = (
            select(Job)
            .where(Job.status == "PENDING")
            .order_by(Job.id.asc())
            .limit(limit)
            .with_for_update(skip_locked=True)  # 跳过别的 Worker 正在锁的行！
        )
        jobs = list((await session.scalars(stmt)).all())
        for job in jobs:
            job.status = "RUNNING"
        return jobs

# === 2. 乐观锁：CAS 版本号防并发覆盖 ===
async def update_doc_with_optimistic_lock(
    session: AsyncSession, doc_id: int, expected_version: int, new_content: str
) -> bool:
    stmt = (
        update(Document)
        .where(Document.id == doc_id, Document.version == expected_version)
        .values(content=new_content, version=expected_version + 1)
    )
    res = await session.execute(stmt)
    await session.commit()
    return res.rowcount == 1  # False 表示已被他人修改，前端提示刷新重试
```

**追问点：**
- 扣减库存时，直接用 `UPDATE products SET stock = stock - :qty WHERE id = :id AND stock >= :qty` 相比 `version` 乐观锁有什么优势？ → 如果有 100 个用户同时来买一件库存 500 的商品，用 `version` 乐观锁会导致 1 个成功、99 个因为版本号变了全部失败重试（严重的活锁/重试风暴）；而用 **`stock >= :qty` 条件原子更新**，只要库存充足 100 个请求会排队**100% 全部一次成功**，且彻底杜绝超卖！
- 悲观锁 `with_for_update()` 在 MySQL 中如果不小心在一个没有开启事务或立刻自动提交的语句里执行会怎样？ → 锁在语句结束瞬间就会被释放，根本起不到保护后续逻辑的作用；必须保证 `SELECT ... FOR UPDATE` 和后续 `UPDATE` 在**同一个未提交的事务**中！

---

### ★ 10. Alembic 数据库迁移规范与生产零停机加字段、删字段、改索引标准流程

**答案要点：**

Alembic 是 SQLAlchemy 官方迁移工具。面试官问 Alembic 绝不是考 `alembic upgrade head` 怎么敲，而是考 **生产灰度发布（新旧代码并存期间）如何做到零停机、不报错、可回滚的 Expand & Contract（扩展-收缩）规范**！

1. **Alembic 工程规范 4 要素**：
   - 使用异步模板初始化（`alembic init -t async migrations`），在 `env.py` 中导入所有 Model 以便 `target_metadata = Base.metadata` 自动检测变更。
   - **永远不要盲信 `--autogenerate`！** 每次生成迁移脚本后必须人工 Review：Alembic 无法区分“字段重命名”和“删旧列+加新列”（误用会直接删光线上列数据！），也常漏检部分索引参数或自定义默认值。
   - 迁移脚本必须同时写好 `upgrade()` 和 `downgrade()`，并且保证幂等/可追踪。
   - **生产部署中严禁在每个 FastAPI Pod 启动入口里自动跑 `alembic upgrade head`**！多副本同时启动会并发抢跑 DDL 报错甚至锁表；应放在 CI/CD 独立预发布 Job（如 K8s `InitContainer` / `Pre-Upgrade Hook Job`）单实例串行执行！
2. **生产零停机变更三步法（Expand and Contract 模式）**：
   - **场景 A：新增字段**
     - 必须设为 **`NULLABLE` 或带 `server_default`**，且优先走 MySQL 8 `ALGORITHM=INSTANT`；先跑 DDL，再发布引用新字段的新代码（旧代码不知情但不报错）。
   - **场景 B：删除/重命名字段（最易导致灰度发布崩盘！）**
     - **严禁直接一步 `DROP COLUMN`！** 否则在 K8s 滚动更新期间，还没下线的旧版 Pod 依然在 `SELECT old_col`，立刻大面积报 `Unknown column` 500 错误！
     - **标准三步零停机删除流程**：
       1. **版本 1（代码解耦）**：从 SQLAlchemy Model 中移除该字段（或不再读写它），全量上线。
       2. **观察期确认无任何服务引用该列**。
       3. **版本 2（数据库清理）**：执行 `alembic upgrade` 真正 `DROP COLUMN`。
     - **重命名字段**：先加新列 -> 代码双写新旧列 + 离线回填历史数据 -> 切读新列 -> 停写旧列 -> 最终删旧列。
   - **场景 C：大表加索引**
     - 显式指定 `mysql_algorithm="INPLACE", mysql_lock="NONE"`（PostgreSQL 用 `postgresql_concurrently=True`，且需置于 `with op.get_context().autocommit_block():` 外）。

**代码：**

```python
# migrations/versions/20260501_add_channel_index.py —— 规范的生产安全迁移脚本示例
from alembic import op
import sqlalchemy as sa

revision = "20260501_01"
down_revision = "20260415_02"

def upgrade() -> None:
    # 1. 设置当前会话 MDL 锁等待超时 5 秒，防止长事务阻塞引发全站雪崩
    op.execute("SET SESSION lock_wait_timeout = 5")

    # 2. 新增带默认值的列（MySQL 8 走 INSTANT 毫秒级无锁完成）
    op.add_column(
        "orders",
        sa.Column("channel", sa.String(32), nullable=False, server_default="web"),
    )

    # 3. 在线无锁加二级索引（强制 INPLACE + LOCK=NONE）
    op.create_index(
        "idx_orders_channel_created",
        "orders",
        ["channel", "created_at"],
        mysql_algorithm="INPLACE",
        mysql_lock="NONE",
    )

def downgrade() -> None:
    op.drop_index("idx_orders_channel_created", table_name="orders")
    op.drop_column("orders", "channel")
```

**追问点：**
- 团队多人并行开发，A 和 B 都基于同一个 `down_revision` 生成了迁移文件，合并分支时出现“Multiple head revisions”冲突怎么办？ → 两种规范解法：1）代码尚未合入主干前，后合入者把自己的迁移文件里的 `down_revision` 改成先合入者的 `revision` 保持线性历史（最干净推荐）；2）若两边分支已无法改写，执行 `alembic merge heads -m "merge heads"` 生成一个合并节点。
- 上线发版前怎么把 Alembic 将要执行的真实 SQL 导出给 DBA 审核？ → 执行 **`alembic upgrade head --sql > release.sql`**（离线模式，只输出纯 SQL 不连库执行），交给 DBA 评审大表锁风险后再正式上线。

---

### 11. ORM 与原生 SQL 如何权衡？如何严格防范 SQL 注入（参数化绑定）？

**答案要点：**

1. **ORM vs 原生 SQL 的务实权衡原则（不走极端）**：
   - **80% 常规业务用 SQLAlchemy 2.0 ORM**：标准 CRUD、动态筛选条件拼接、跨服务类型校验、事务与关联模型复用，ORM 开发效率高、可维护性强、重构改列名有静态类型检查兜底。
   - **20% 复杂场景果断用 Core 或原生 SQL（`text()`）**：
     - 复杂多表聚合报表、多层 CTE + 窗口函数（`ROW_NUMBER`/`LAG`）、复杂统计看板；
     - 极致性能调优需要精准控制执行计划、Hint 或数据库特有方言语法（如 MySQL JSON 函数、PostgreSQL PGVector 向量检索）。
   - **核心红线**：无论用 ORM 还是原生 SQL，工程师都必须**清楚底层最终发出去的 SQL 长什么样**，不要把 ORM 当黑盒。
2. **严格防范 SQL 注入（SQL Injection）**：
   - **本质**：攻击者输入包含 SQL 语法字符（如 `' OR '1'='1`），若代码用字符串拼接（`f"SELECT ... WHERE name = '{user_input}'"`）将其拼进指令文本，数据库无法区分“指令”和“数据”，导致任意越权查询甚至删库。
   - **绝对防御铁律**：
     1. **所有值参数 100% 走参数化绑定**：SQLAlchemy 中使用 **`text("SELECT * FROM users WHERE email = :email")`** 并通过 `params={"email": user_input}` 传参（驱动将其作为独立绑定参数传输，彻底隔离指令与数据）。
     2. **动态标识符（表名、排序列名 `sort_by`、排序方向 `asc/desc`）无法用参数绑定怎么办？** → **必须使用严格白名单字典映射（Allowlist）！** 绝不能把前端传来的 `sort_by` 直接 f-string 拼进 `ORDER BY {sort_by}`！

**代码：**

```python
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

# 允许前端传入的排序字段白名单（彻底杜绝 ORDER BY 注入）
ALLOWED_SORT_COLUMNS = {
    "created_at": "created_at",
    "amount": "amount",
    "id": "id",
}

async def search_orders_safe(
    session: AsyncSession,
    keyword: str,
    sort_by: str = "created_at",
    sort_dir: str = "desc",
) -> list[dict]:
    # 1. 动态列名/排序方向走严格白名单校验
    safe_col = ALLOWED_SORT_COLUMNS.get(sort_by, "created_at")
    safe_dir = "DESC" if sort_dir.lower() == "desc" else "ASC"

    # 2. 动态值（含 LIKE 通配符）全部走 :param 参数化绑定，绝不拼接用户输入！
    stmt = text(f"""
        SELECT id, order_no, amount, created_at
        FROM orders
        WHERE order_no LIKE :kw
        ORDER BY {safe_col} {safe_dir}
        LIMIT :limit
    """)
    result = await session.execute(stmt, {"kw": f"{keyword}%", "limit": 50})
    return [dict(row) for row in result.mappings().all()]
```

**追问点：**
- 为什么 `LIKE` 模糊查询里，即便用了参数化绑定，也建议对用户输入中的 `%` 和 `_` 做转义？ → 虽然不会触发 SQL 注入，但如果用户故意搜索 `%`，会退化为匹配全表的慢查询（ReDoS / 业务型慢查 DoS 攻击）；应对用户输入转义 `\`、`%`、`_` 并配合 `ESCAPE '\\'`。
- 在原生 `text()` 中需要绑定 `IN (:ids)` 列表参数时，直接传 Python `list` 有什么坑？ → 原生 `text()` 默认不支持直接把列表展开为多个占位符，必须配合 **`stmt.bindparams(bindparam("ids", expanding=True))`**，SQLAlchemy 会自动安全展开为 `IN (:ids_1, :ids_2, ...)`！

---

### 12. 软删除（is_deleted / deleted_at）与多租户（tenant_id）全局自动过滤架构设计

**答案要点：**

在 SaaS 企业级后端中，“删数据不真删（软删除留痕审计）”和“多租户数据严格隔离（绝不能跨租户泄密）”是最常见的横切需求。如果指望每个开发在每条 SQL 里手动写 `WHERE is_deleted = 0 AND tenant_id = ?`，迟早会漏写引发灾难性越权事故！

1. **软删除设计的两个关键坑与正确字段选型**：
   - **坑 1：软删除与唯一索引冲突！** 如果用户 `alice@example.com` 软删除后想重新注册，建了 `UNIQUE KEY (email)` 会报冲突；改成 `UNIQUE KEY (email, is_deleted)`，删第二次又冲突！
   - **正确字段选型**：使用 **`deleted_at: BIGINT NOT NULL DEFAULT 0`**（未删除存 `0`，删除时存**毫秒级删除时间戳**），唯一索引建为 **`UNIQUE KEY uk_tenant_email (tenant_id, email, deleted_at)`**——未删除时 `(tenant, email, 0)` 保证全局唯一，多次删除因时间戳不同永不冲突！
2. **SQLAlchemy 2.0 全局自动过滤实现方案（`do_orm_execute` 事件钩子）**：
   - 监听 `Session` 的 **`do_orm_execute`** 事件，拦截所有 `is_select` 查询，自动注入 **`with_loader_criteria(...)`**！
   - **核心优势**：不仅自动过滤主查询，**连 `JOIN` 关联表、`selectinload` 预加载子表、嵌套子查询全部自动生效**，并且支持通过 `execution_options(include_deleted=True)` 为管理员/审计接口显式开逃生口！
   - 租户 ID 则可从 FastAPI 中间件写入的 `contextvars.ContextVar` 动态读取，零侵入业务查询代码。

**代码：**

```python
from contextvars import ContextVar
from sqlalchemy import BigInteger, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, with_loader_criteria

current_tenant_id: ContextVar[int | None] = ContextVar("current_tenant_id", default=None)

class TenantSoftDeleteMixin:
    tenant_id: Mapped[int] = mapped_column(BigInteger, index=True)
    deleted_at: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")

# 全局拦截所有 ORM SELECT 查询，自动注入未删除与租户隔离过滤条件
@event.listens_for(Session, "do_orm_execute")
def _apply_tenant_and_soft_delete_filter(execute_state):
    if not execute_state.is_select:
        return

    # 1. 自动注入软删除过滤（除非显式 execution_options(include_deleted=True)）
    if not execute_state.execution_options.get("include_deleted", False):
        execute_state.statement = execute_state.statement.options(
            with_loader_criteria(
                TenantSoftDeleteMixin,
                lambda cls: cls.deleted_at == 0,
                include_aliases=True,
            )
        )

    # 2. 自动注入多租户隔离过滤（除非显式系统后台跳过）
    tenant_id = current_tenant_id.get()
    if tenant_id is not None and not execute_state.execution_options.get("bypass_tenant", False):
        execute_state.statement = execute_state.statement.options(
            with_loader_criteria(
                TenantSoftDeleteMixin,
                lambda cls: cls.tenant_id == tenant_id,
                include_aliases=True,
            )
        )
```

**追问点：**
- 使用全局 `do_orm_execute` 过滤方案有什么盲区需要特别注意？ → `with_loader_criteria` 仅对 **ORM 查询（`select(Model)`）** 生效，对绕过 ORM 的 **原生 `text()` SQL** 和 Core `Table` 查询不生效！因此涉及多租户核心数据隔离时，原生 SQL 必须通过 Code Review 强制检查 `tenant_id`，如果用 PostgreSQL 甚至可叠加数据库原生的 **RLS（Row-Level Security，行级安全策略）** 做底层兜底！
- 软删除导致表里历史垃圾数据越积越多影响查询性能怎么办？ → 联合索引把 `deleted_at` 或 `tenant_id` 放前导列保持活跃数据紧凑；同时定期将超过 180 天的软删除记录异步归档到冷表/对象存储再做物理清理。

---

### 13. SQLAlchemy 慢查询事件监听（before_cursor_execute / after_cursor_execute）与链路追踪集成

**答案要点：**

除了数据库侧的 `slow_query_log`，在应用侧（FastAPI + SQLAlchemy）做实时慢 SQL 拦截、单请求 SQL 次数监控（抓 N+1）与 OpenTelemetry 链路追踪同样至关重要——因为数据库慢日志里看不到是**哪个 HTTP 接口、哪个 `trace_id`、哪行代码**发出的这条慢 SQL！

1. **核心原理**：
   - 在 `AsyncEngine.sync_engine` 上挂载 **`before_cursor_execute`** 和 **`after_cursor_execute`** 事件钩子。
   - 执行前在 `conn.info` 栈中压入高精度时间戳 `time.perf_counter()`；执行后弹出计算耗时 `cost_ms`：
     - 超过阈值（如 `200ms`）立即打印结构化告警日志（含 `trace_id`、SQL 模板、脱敏后参数和耗时）。
     - 同时把单次请求内的 SQL 总次数与总耗时累加到 `ContextVar`，接口结束时若发现某接口发出超过 20 条 SQL，直接发出 **疑似 N+1 告警**！
2. **OpenTelemetry 生产级可观测性**：
   - 2026 生产微服务通常接入 **`opentelemetry-instrumentation-sqlalchemy`**（只需一行 `SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine)`），即可在 Jaeger / Tempo / 阿里云 ARMS 火焰图中直观看到每一次 HTTP 请求下所有 SQL 与 Redis 调用的精确耗时瀑布图！

**代码：**

```python
import logging
import time
from contextvars import ContextVar
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncEngine

logger = logging.getLogger("sql.monitor")
req_trace_id: ContextVar[str] = ContextVar("req_trace_id", default="-")
SLOW_SQL_THRESHOLD_MS = 200.0

def register_sql_monitor(async_engine: AsyncEngine) -> None:
    # 注意：异步引擎的事件钩子必须注册在 sync_engine 上！
    sync_engine = async_engine.sync_engine

    @event.listens_for(sync_engine, "before_cursor_execute")
    def _before_execute(conn, cursor, statement, parameters, context, executemany):
        conn.info.setdefault("sql_start_times", []).append(time.perf_counter())

    @event.listens_for(sync_engine, "after_cursor_execute")
    def _after_execute(conn, cursor, statement, parameters, context, executemany):
        start_ts = conn.info["sql_start_times"].pop()
        cost_ms = (time.perf_counter() - start_ts) * 1000
        if cost_ms >= SLOW_SQL_THRESHOLD_MS:
            # 生产注意对 parameters 中的敏感字段（密码/手机号）脱敏，且截断超长 SQL
            logger.warning(
                "SLOW SQL detected | trace_id=%s | cost=%.2fms | sql=%s",
                req_trace_id.get(),
                cost_ms,
                " ".join(statement.split())[:500],
            )
```

**追问点：**
- 为什么上面给 `AsyncEngine` 注册事件监听时，必须写 `async_engine.sync_engine`？ → 因为 SQLAlchemy 的事件派发系统是同步的，`AsyncEngine` 本身只是包裹在核心 `Engine` 外层的异步代理壳，直接监听 `AsyncEngine` 会抛 `NotImplementedError`，所有底层引擎事件统一绑定到其 `.sync_engine` 属性上。
- 如果想在数据库侧的慢查询日志里也能直接反查到这条 SQL 是哪个 FastAPI 接口、哪个 `trace_id` 发的，有什么低成本技巧？ → 可以在 `before_cursor_execute` 中给 SQL 头部拼接标准注释（Google 开源的 **SQLCommenter** 规范），如 `/* route='/api/v1/orders', trace_id='abc123' */ SELECT ...`（注意避免破坏数据库执行计划缓存时仅附带路由标签或采样附加）。

---

### 14. SQLAlchemy 异步连接读写分离路由与单元测试事务回滚隔离实践

**答案要点：**

1. **应用层轻量级读写分离路由（FastAPI + SQLAlchemy 2.0）**：
   - 当基础设施未使用 ProxySQL 而需在应用层拆分读写库时，维护 `write_engine`（主库）和 `read_engine`（从库）两套单例引擎与两套 `async_sessionmaker`。
   - 通过 FastAPI 依赖注入提供 **`get_write_db`**（用于写操作和强一致读操作）和 **`get_read_db`**（用于报表、列表、商品详情等允许毫秒级延迟的读接口），显式清晰、零黑魔法。
   - 若需要同一个 Session 自动按读写路由，也可自定义继承 `Session` 重写 `get_bind()`，检测 `self._flushing` 或语句是否为 `Insert/Update/Delete` 切主库，其余切从库（但在事务开启后一旦发生写操作，该事务后续所有读必须粘滞在主库！）。
2. **后端自动化测试核心：如何让 `pytest` 异步接口测试既快又 100% 不污染数据库？**
   - **反面做法**：每跑一个测试用例就 `DROP ALL TABLES + CREATE ALL TABLES`（100 个用例要跑几分钟）。
   - **黄金最佳实践（外层事务 + Savepoint 回滚隔离）**：
     1. 整个测试会话开始建表一次；
     2. 每个测试用例执行前，在独立 `AsyncConnection` 上开启一个**外层事务（`await conn.begin()`）**，并把测试 `AsyncSession` 绑定到该连接，设置 **`join_transaction_mode="create_savepoint"`**（SQLAlchemy 2.0 原生神器参数！）；
     3. 业务代码里正常执行无数次 `await db.commit()`，其实提交的只是内部 Savepoint；
     4. 测试用例结束，直接 **`await outer_tx.rollback()`**，毫秒级把数据库恢复得干干净净，测试速度极快且完全隔离！

**代码：**

```python
# pytest + FastAPI + SQLAlchemy 2.0 极速事务回滚测试 Fixture（生产级标准模板）
import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

@pytest.fixture
async def db_session(test_engine):
    async with test_engine.connect() as conn:
        # 1. 开启外层事务（永不真正提交到磁盘）
        outer_tx = await conn.begin()
        # 2. 绑定到该连接，业务代码调用 commit() 会自动降级为 Savepoint 提交！
        session = AsyncSession(
            bind=conn,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        try:
            yield session
        finally:
            await session.close()
            # 3. 测试结束一键回滚，毫秒级还原数据库，零数据污染！
            await outer_tx.rollback()

@pytest.fixture
async def client(db_session):
    # 覆盖 FastAPI 的 get_db 依赖指向隔离测试 Session
    app.dependency_overrides[get_db] = lambda: db_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
```

**追问点：**
- 为什么单元测试通常建议用真实容器化 MySQL/PostgreSQL（如 `testcontainers`）而不是用内存 SQLite 替代？ → SQLite 与 MySQL/PG 存在大量方言和行为差异（如 `ON DUPLICATE KEY UPDATE`、`JSON` 函数、窗口函数细节、行锁 `FOR UPDATE`、字符集排序规则与严格数据类型校验）；用 SQLite 跑绿的测试上线 MySQL 经常直接崩掉，用 Docker MySQL + 外层事务回滚既保证 100% 仿真又兼顾极速！
- `join_transaction_mode="create_savepoint"` 相比 SQLAlchemy 1.4 时代手写 `after_transaction_end` 重建嵌套事务有什么优势？ → 2.0 内置的 `join_transaction_mode="create_savepoint"` 一行参数原生自动处理业务代码里的 `commit()` 和 `rollback()` 与外层测试事务的嵌套关系，彻底告别冗长易错的事件监听器代码。

---

## 三、后端面试必考 8 道手写 SQL 实战

### ★ 15. 手写 SQL：部门 / 分组 Top N 薪资排名（ROW_NUMBER / RANK / DENSE_RANK 对比）

**答案要点：**

**题目背景**：给定员工表 `employees(id, name, dept_id, salary)` 和部门表 `departments(id, dept_name)`，查询**每个部门薪资排名前 3 的员工**（输出部门名、员工名、薪资、排名）。

1. **核心解题思路**：
   - 使用 **MySQL 8.0 窗口函数 + CTE（公用表表达式）**：按 `dept_id` 分区（`PARTITION BY dept_id`），按 `salary DESC` 降序排名，外层再过滤 `rn <= 3`。
   - **面试官必问：三个排名窗口函数的精确区别**（假设某部门薪资为 `100, 100, 90, 80`）：

| 窗口函数 | 排名结果（`100, 100, 90, 80`） | 语义与业务场景 |
| --- | --- | --- |
| **`ROW_NUMBER()`** | `1, 2, 3, 4` | **强制严格递增不并列**（每部门最多严格取 3 人，并列时建议补 `id ASC` 保证结果确定性） |
| **`RANK()`** | `1, 1, 3, 4` | **并列跳号**（如体育比赛：两个第 1 名后直接第 3 名） |
| **`DENSE_RANK()`** | `1, 1, 2, 3` | **并列不跳号**（LeetCode 185 经典要求：“取薪资排名前 3 高的所有员工”，第 3 档薪资全保留！） |

2. **性能与索引考量**：
   - 建立联合索引 **`KEY idx_dept_salary (dept_id, salary DESC)`**，可以让 MySQL 8.0 在窗口函数分区排序时直接利用索引顺序扫描，大幅降低甚至消除昂贵的磁盘 `filesort`！
   - 相比传统 MySQL 5.7 的关联子查询写法（$O(N^2)$ 复杂度），窗口函数只需单次顺序扫描（$O(N \log N)$），百万级数据性能提升百倍。

**代码：**

```sql
-- 建表背景
CREATE TABLE departments (
    id INT PRIMARY KEY,
    dept_name VARCHAR(64) NOT NULL
);

CREATE TABLE employees (
    id BIGINT PRIMARY KEY,
    name VARCHAR(64) NOT NULL,
    dept_id INT NOT NULL,
    salary DECIMAL(10, 2) NOT NULL,
    KEY idx_dept_salary (dept_id, salary DESC)
);

-- MySQL 8.0 标准解法（以“薪资前 3 档并列保留”用 DENSE_RANK 为例；若严格取 3 人换 ROW_NUMBER）
WITH ranked_emp AS (
    SELECT
        dept_id,
        name,
        salary,
        DENSE_RANK() OVER (
            PARTITION BY dept_id
            ORDER BY salary DESC
        ) AS rnk
    FROM employees
)
SELECT
    d.dept_name,
    r.name AS emp_name,
    r.salary,
    r.rnk
FROM ranked_emp r
INNER JOIN departments d ON d.id = r.dept_id
WHERE r.rnk <= 3
ORDER BY d.id ASC, r.rnk ASC, r.salary DESC;
```

**追问点：**
- 为什么不能直接在 `SELECT ... DENSE_RANK() OVER (...) AS rnk FROM employees WHERE rnk <= 3` 里过滤，非要包一层 CTE 或子查询？ → 因为 SQL 逻辑执行顺序是 **`FROM -> WHERE -> GROUP BY -> HAVING -> SELECT(含窗口函数) -> ORDER BY -> LIMIT`**！执行 `WHERE` 时窗口函数 `rnk` 压根还没算出来，所以必须放外层过滤（ClickHouse/Snowflake 等数仓提供 `QUALIFY` 语法糖，但 MySQL 8.0 暂不支持 `QUALIFY`）。
- 如果部门表有 500 个部门、员工表有 5000 万行，只查其中某 5 个指定部门的 Top 3，怎么优化？ → 务必把 `WHERE dept_id IN (1, 2, 3, 4, 5)` **下推到 CTE 内部**，先通过 `idx_dept_salary` 砍掉 99% 无关数据再跑窗口函数！

---

### ★ 16. 手写 SQL：统计连续登录 N 天及以上的活跃用户（日期减行号经典解法）

**答案要点：**

**题目背景**：给定用户登录流水表 `user_logins(id, user_id, login_time)`（注意：**同一用户一天可能登录多次！**），找出**连续登录 3 天及以上**的用户 ID 及其最大连续天数（与起止日期）。

1. **核心解题神技：“去重日期 - 递增行号 = 恒定基准日期”**
   - **第一步（极其关键！易漏坑）**：先按 `(user_id, DATE(login_time))` **去重**！如果不去重，用户一天登录 3 次会导致行号跳变，连续天数的差值直接算错！
   - **第二步（生成连续分组锚点）**：按 `user_id` 分区、按登录日期 `login_date ASC` 排序生成 `ROW_NUMBER() AS rn`。
   - **第三步（数学魔法）**：计算 `DATE_SUB(login_date, INTERVAL rn DAY) AS grp_date`。
     - 举例：若用户连续登录 `5月1日(rn=1)`、`5月2日(rn=2)`、`5月3日(rn=3)`，日期减去行号统统等于 **`4月30日`**！
     - 一旦 5月4日断签、5月5日再登(`rn=4`)，`5月5日 - 4天 = 5月1日`，锚点立刻跳变，天然把连续区间切分成了独立分组！
   - **第四步（聚合过滤）**：按 `(user_id, grp_date)` 分组，`COUNT(*) >= 3` 即为连续登录 3 天及以上的区间，再外层取 `DISTINCT user_id` 或 `MAX(consec_days)`。
2. **性能与索引考量**：
   - 在原表增加冗余日期列 `login_date DATE` 并建覆盖索引 **`KEY idx_user_date (user_id, login_date)`**，第一步去重直接走松散/紧凑索引扫描（零回表、不需对 `login_time` 跑 `DATE()` 函数！）；如果只统计近 30 天连续登录，务必在第一层 CTE 加上时间范围过滤缩小数据集。

**代码：**

```sql
-- 建表背景
CREATE TABLE user_logins (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    login_time DATETIME NOT NULL,
    KEY idx_user_time (user_id, login_time)
);

-- MySQL 8.0 经典解法：去重 -> 日期减行号构造连续分组键 -> 分组计数
WITH daily_logins AS (
    -- Step 1: 按用户+自然日去重，避免一天登录多次破坏连续性
    SELECT DISTINCT
        user_id,
        DATE(login_time) AS login_date
    FROM user_logins
    WHERE login_time >= '2026-01-01 00:00:00'
),
grouped_logins AS (
    -- Step 2: 同一连续登录段内，login_date 每次 +1 且 rn 每次 +1，差值 grp_date 恒定不变！
    SELECT
        user_id,
        login_date,
        DATE_SUB(
            login_date,
            INTERVAL ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) DAY
        ) AS grp_date
    FROM daily_logins
),
streaks AS (
    -- Step 3: 统计每段连续登录的天数与起止日期
    SELECT
        user_id,
        MIN(login_date) AS start_date,
        MAX(login_date) AS end_date,
        COUNT(*) AS consec_days
    FROM grouped_logins
    GROUP BY user_id, grp_date
    HAVING COUNT(*) >= 3
)
-- Step 4: 同一用户可能有多段 >=3 天的连续记录，按 user_id 汇总最大连续天数
SELECT
    user_id,
    MAX(consec_days) AS max_consec_days
FROM streaks
GROUP BY user_id;
```

**追问点：**
- 如果需求升级为“允许中间**断签最多 1 天**仍算连续（即相邻两次登录间隔 $\le 2$ 天）”，日期减行号还能直接用吗？ → 不能直接用！应改用 **`LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date)`** 取出上一次登录日期，计算间隔 `DATEDIFF(login_date, prev_date)`：当间隔 `> 2`（或为 `NULL`）时标记 `is_new_group = 1` 否则 `0`，再对 `is_new_group` 做累计求和 **`SUM(is_new_group) OVER (...)`** 生成新的分组 ID！这是“岛屿与间隙（Gaps and Islands）”问题的通用终极模板！
- 如果只需要返回“是否至少连续登录 3 天”的 `user_id`，还有更简短的写法吗？ → 有！去重后用 **`LEAD(login_date, 2) OVER (PARTITION BY user_id ORDER BY login_date)`** 直接看往后第 2 条记录的日期：只要 `DATEDIFF(lead_2_date, login_date) = 2`，就必然连续登录了 3 天，代码极简！

---

### ★ 17. 手写 SQL：计算次日留存率与 7 日用户留存率（LEFT JOIN + 条件聚合）

**答案要点：**

**题目背景**：给定用户活跃/登录表 `user_activity(user_id, active_date)`（每天每用户一条记录，或需先去重），按**新增首登日期（Cohort 日期）**统计每日新增用户数、**次日留存率**和 **7 日留存率**（保留两位小数）。

1. **核心解题思路（面试高频易错点全避开）**：
   - **明确留存口径（面试先和面试官确认！）**：
     - 基准人群（分母）：某一天 **首次注册/首次活跃的新增用户集合**（用 `MIN(active_date)` 算出每个用户的首登日 `first_date`，若已有 `users.register_date` 则直接用注册表）。
     - 次日留存分子：在 `first_date + 1 DAY` 当天有活跃记录的新增用户数。
     - 7 日留存分子：在 `first_date + 7 DAY` 当天（注意确认口径是“第 7 日当天”还是“第 2~7 日内任意一天”，此处以业界最标准的第 N 日当日留存 `+1` / `+7` 为例）有活跃记录的用户数。
   - **一次 `LEFT JOIN` + 条件聚合同时算出次日与 7 日留存**：
     - 将新增用户表 `first_visit` 作为左表，`LEFT JOIN` 活跃明细表（限定 `active_date` 在 `first_date` 之后 1~7 天内），用 **`COUNT(DISTINCT CASE WHEN DATEDIFF(a.active_date, f.first_date) = 1 THEN f.user_id END)`** 一次扫描搞定多日留存！
     - **严禁忘记 `COUNT(DISTINCT ...)`**：因为 `LEFT JOIN` 一个用户如果同时满足次日和 7 日留存，会被展开成 2 行，分母 `COUNT(DISTINCT f.user_id)` 必须去重才不会被放大！
2. **性能与索引考量**：
   - 给 `user_activity` 建联合唯一索引 **`UNIQUE KEY uk_user_date (user_id, active_date)`**；JOIN 时在 `ON` 条件中限定 `a.active_date IN (DATE_ADD(f.first_date, INTERVAL 1 DAY), DATE_ADD(f.first_date, INTERVAL 7 DAY))`，利用索引精准点查，大幅缩小 JOIN 膨胀体积！

**代码：**

```sql
-- 建表背景
CREATE TABLE user_activity (
    user_id BIGINT NOT NULL,
    active_date DATE NOT NULL,
    PRIMARY KEY (user_id, active_date)
);

-- MySQL 8.0 标准解法：一次关联同时计算每日新增数、次日留存率、7日留存率
WITH first_visit AS (
    -- 1. 求出每个用户的首次活跃日期（若已有注册表可直接读 users 表）
    SELECT
        user_id,
        MIN(active_date) AS first_date
    FROM user_activity
    GROUP BY user_id
)
SELECT
    f.first_date AS cohort_date,
    COUNT(DISTINCT f.user_id) AS new_users,
    -- 次日留存率 (%)
    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.active_date = DATE_ADD(f.first_date, INTERVAL 1 DAY) THEN f.user_id
        END) / COUNT(DISTINCT f.user_id),
        2
    ) AS d1_retention_pct,
    -- 7日留存率 (%)
    ROUND(
        100.0 * COUNT(DISTINCT CASE
            WHEN a.active_date = DATE_ADD(f.first_date, INTERVAL 7 DAY) THEN f.user_id
        END) / COUNT(DISTINCT f.user_id),
        2
    ) AS d7_retention_pct
FROM first_visit f
LEFT JOIN user_activity a
    ON a.user_id = f.user_id
   AND a.active_date IN (
       DATE_ADD(f.first_date, INTERVAL 1 DAY),
       DATE_ADD(f.first_date, INTERVAL 7 DAY)
   )
GROUP BY f.first_date
ORDER BY f.first_date ASC;
```

**追问点：**
- 为什么上面 `LEFT JOIN` 的日期过滤条件 `a.active_date IN (...)` 必须写在 **`ON` 子句里**，而绝不能写在 **`WHERE` 子句里**？ → 如果把右表字段 `a.active_date` 的非空过滤条件写进 `WHERE`，所有次日和 7 日都没留存的用户（右表拼出 `NULL`）会被 `WHERE` 全部过滤掉，**`LEFT JOIN` 瞬间退化为 `INNER JOIN`**，算出来的留存率直接飙成错误的 100%！
- 如果要求计算最近 30 天新增用户的次日留存，把 `WHERE active_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)` 加在 `first_visit` CTE 里面对吗？ → **不对！**如果在求 `MIN(active_date)` 前就把 30 天前的数据截断了，一个去年注册的老用户最近 30 天首次活跃会被误判成“新用户”！必须先算全量首登日（或直接读 `users.created_at`），再在 `HAVING first_date >= ...` 过滤！

---

### 18. 手写 SQL：查找并安全删除重复记录（保留最小 id，避开 MySQL 同表更新报错）

**答案要点：**

**题目背景**：用户表 `users(id, email, name)` 因历史未加唯一索引导致出现重复 `email` 记录。请完成两件事：1）找出所有重复的 `email` 及重复次数；2）**原地安全删除重复行，仅保留每组重复 `email` 中 `id` 最小的那一条**。

1. **MySQL 经典报错陷阱（面试官专考这个！）**：
   - 很多同学随手写：
     `DELETE FROM users WHERE id NOT IN (SELECT MIN(id) FROM users GROUP BY email);`
   - 在 MySQL 中会**直接报错 `Error 1093: You can't specify target table 'users' for update in FROM clause`**！因为 MySQL 不允许在 `DELETE`/`UPDATE` 的子查询中直接读取正在被修改的同一张表。
2. **两种标准生产级安全解法**：
   - **解法一（最优雅高性能：自连接 `DELETE u1 FROM users u1 JOIN users u2`）**：
     - 直接 `DELETE u1 FROM users u1 INNER JOIN users u2 ON u1.email = u2.email AND u1.id > u2.id;` —— 只要存在同邮箱且 `id` 更小的 `u2`，当前 `u1` 就被精准删掉，天然保留最小 `id`！
   - **解法二（派生表 / 临时表嵌套绕过 1093，或 MySQL 8 窗口函数 + JOIN）**：
     - 先用子查询包一层派生表 `SELECT id FROM (SELECT MIN(id) AS id FROM users GROUP BY email) t`，或者用 `ROW_NUMBER()` 标记 `rn > 1` 再 `DELETE JOIN`。
3. **生产大表清理性能与安全考量**：
   - 千万级大表绝不能一条 `DELETE` 删几百万行（会锁死全表、撑爆 Undo Log 并造成严重主从延迟）！生产应先把待删 `id` 导出或按主键区间分批每次 `DELETE ... LIMIT 2000` 循环清理，清理完毕后立刻补上 **`ALTER TABLE users ADD UNIQUE KEY uk_email (email)`** 彻底堵死源头！

**代码：**

```sql
-- 1. 查找所有重复 email 及其重复条数
SELECT email, COUNT(*) AS dup_cnt, MIN(id) AS keep_id
FROM users
GROUP BY email
HAVING COUNT(*) > 1;

-- 2. 解法一（最简推荐）：自连接删除，避开 MySQL Error 1093，天然保留最小 id
-- 需确保 email 上有索引，否则自连接会走全表笛卡尔积！
DELETE u1
FROM users u1
INNER JOIN users u2
    ON u1.email = u2.email
   AND u1.id > u2.id;

-- 3. 解法二（MySQL 8 窗口函数版，逻辑极其清晰，支持任意复合去重与复杂保留规则）
DELETE u
FROM users u
INNER JOIN (
    SELECT
        id,
        ROW_NUMBER() OVER (PARTITION BY email ORDER BY id ASC) AS rn
    FROM users
) AS dup ON u.id = dup.id
WHERE dup.rn > 1;
```

**追问点：**
- 如果 `email` 列允许为 `NULL`，解法一和解法二对多条 `email IS NULL` 的记录表现一样吗？ → **完全不一样！**在 SQL 中 `NULL = NULL` 的结果是 `UNKNOWN`（不为真），所以解法一的自连接 `ON u1.email = u2.email` **不会删除** `email IS NULL` 的行；而解法二 `PARTITION BY email` 会把所有 `NULL` 分到同一组，**只保留 1 条 `NULL` 行并删掉其余 `NULL` 行**！真实场景务必先明确 `NULL` 算不算重复！
- 如果保留规则改成“保留 `updated_at` 最新的一条，时间相同时保留 `id` 更大的一条”，该怎么改？ → 解法二优势瞬间显现：只需把窗口函数改成 `ROW_NUMBER() OVER (PARTITION BY email ORDER BY updated_at DESC, id DESC) AS rn` 即可，改动一行全搞定！

---

### 19. 手写 SQL：行列转换动态统计各状态订单数与总金额（CASE WHEN 聚合）

**答案要点：**

**题目背景**：给定订单表 `orders(id, shop_id, status, amount, created_at)`，其中 `status` 枚举为 `'PENDING'`（待支付）、`'PAID'`（已支付）、`'CANCELLED'`（已取消）。请按 `shop_id` 汇总，**一行输出每个店铺的总订单数、各状态订单数以及已支付总金额**（经典的“纵表转横表 / 透视表 Pivot”需求）。

1. **核心解题思路**：
   - MySQL 没有 SQL Server / Oracle 的 `PIVOT` 关键字，标准写法是 **`GROUP BY` + 聚合函数内嵌 `CASE WHEN` 条件表达式**。
   - **极易踩的两个细节坑**：
     - **坑 1（`COUNT` 必须把 `ELSE` 置为 `NULL` 而非 `0`！）**：因为 `COUNT(0)` 会被计为 1，`COUNT(NULL)` 才不计数！因此条件计数推荐直接写 **`SUM(CASE WHEN status = 'PAID' THEN 1 ELSE 0 END)`**（语义最安全，不会出现 `NULL` 返回值），或者 `COUNT(CASE WHEN status = 'PAID' THEN 1 END)`（省略 `ELSE` 默认就是 `NULL`）。
     - **坑 2（`SUM` 金额防 `NULL`）**：某店铺没有已支付订单时，`SUM` 可能返回 `NULL`，务必写 `ELSE 0`（或外包 `COALESCE(..., 0)`），避免前端/Python 拿到 `None` 做加法抛 `TypeError`！
2. **性能与索引考量**：
   - 建立覆盖索引 **`KEY idx_created_shop_status_amt (created_at, shop_id, status, amount)`**（按查询时间过滤优先，或无时间过滤则 `KEY idx_shop_status_amt (shop_id, status, amount)`），整条统计 SQL 走 `Using index` 零回表且按 `shop_id` 有序分组消除临时表！

**代码：**

```sql
-- 建表背景
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    shop_id INT NOT NULL,
    status VARCHAR(20) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    created_at DATETIME NOT NULL,
    KEY idx_shop_status_amt (shop_id, status, amount)
);

-- MySQL 8.0 行列转换（Pivot）标准写法：一次扫描输出多维度汇总指标
SELECT
    shop_id,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'PENDING'   THEN 1 ELSE 0 END) AS pending_cnt,
    SUM(CASE WHEN status = 'PAID'      THEN 1 ELSE 0 END) AS paid_cnt,
    SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_cnt,
    SUM(CASE WHEN status = 'PAID'      THEN amount ELSE 0 END) AS paid_gmv,
    -- 额外计算支付转化率(%)，NULLIF 防除零报错
    ROUND(
        100.0 * SUM(CASE WHEN status = 'PAID' THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
        2
    ) AS pay_rate_pct
FROM orders
GROUP BY shop_id
ORDER BY paid_gmv DESC;
```

**追问点：**
- 相反的方向——“列转行（Unpivot）”，比如表有 `(user_id, q1_sales, q2_sales, q3_sales)` 要转成 `(user_id, quarter, sales)`，MySQL 怎么写？ → 使用多个 `SELECT` 配合 **`UNION ALL`**（例如 `SELECT user_id, 'Q1' AS quarter, q1_sales AS sales FROM t UNION ALL SELECT user_id, 'Q2', q2_sales FROM t ...`），务必用 `UNION ALL` 而非 `UNION` 避免无意义的去重开销。
- 在 PostgreSQL 中写条件聚合有什么比 `CASE WHEN` 更简洁的语法？ → PostgreSQL 支持 SQL 标准的 **`FILTER (WHERE ...)`** 语法，如 `COUNT(*) FILTER (WHERE status = 'PAID')`，可读性更强，但 MySQL 8.0 暂不支持。

---

### 20. 手写 SQL：累计求和、7 日移动平均与月度同比 / 环比（SUM OVER + LAG）

**答案要点：**

**题目背景**：给定每日营收汇总表 `daily_sales(sale_date DATE PRIMARY KEY, gmv DECIMAL(12, 2))`，请写出一条 SQL 计算每天的：**1）年初至今累计 GMV**；**2）近 7 天移动平均 GMV**；**3）相比前一日的日环比增长率（MoM/DoD）**。

1. **核心解题思路（窗口帧 Frame + 偏移函数 `LAG`）**：
   - **累计求和**：`SUM(gmv) OVER (PARTITION BY YEAR(sale_date) ORDER BY sale_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`。
   - **7 日移动平均**：`AVG(gmv) OVER (ORDER BY sale_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`（或若存在日期断档缺失，用 **`RANGE BETWEEN INTERVAL 6 DAY PRECEDING AND CURRENT ROW`**！这是极其惊艳面试官的细节区分！）。
   - **环比 / 同比（`LAG` 函数）**：
     - 日环比：`LAG(gmv, 1) OVER (ORDER BY sale_date)` 取前 1 天 GMV；
     - 周同比（相比上周同一天）：`LAG(gmv, 7) OVER (ORDER BY sale_date)`；
     - 月度同比（相比去年同月）：在按月聚合后用 `LAG(month_gmv, 12) OVER (ORDER BY ym)`（或自连接 `DATE_SUB(ym_date, INTERVAL 1 YEAR)` 防止断月错位）。
   - **防除零保护**：计算增长率分母务必用 **`NULLIF(prev_gmv, 0)`**，防止昨天营收为 `0` 时触发除零异常或产生脏数据。
2. **关键细节辨析：`ROWS BETWEEN` vs `RANGE BETWEEN`**：
   - `ROWS` 按**物理行数**往前数 6 行（适合日期连续无缺失的场景）；
   - `RANGE` 按**逻辑值区间**往前推 6 天（如 `RANGE BETWEEN INTERVAL 6 DAY PRECEDING AND CURRENT ROW`），即使某天歇业表里缺了一天记录，依然严格按真实 7 个自然日窗口计算！

**代码：**

```sql
-- 建表背景
CREATE TABLE daily_sales (
    sale_date DATE PRIMARY KEY,
    gmv DECIMAL(12, 2) NOT NULL
);

-- MySQL 8.0 一次扫描计算累计求和、7日移动平均与日环比增长率
WITH metrics AS (
    SELECT
        sale_date,
        gmv,
        -- 1. 当年累计 GMV（按年分区累加）
        SUM(gmv) OVER (
            PARTITION BY YEAR(sale_date)
            ORDER BY sale_date
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS ytd_gmv,
        -- 2. 近 7 个自然日移动平均 GMV（RANGE 写法能正确应对日期断档！）
        ROUND(
            AVG(gmv) OVER (
                ORDER BY sale_date
                RANGE BETWEEN INTERVAL 6 DAY PRECEDING AND CURRENT ROW
            ),
            2
        ) AS ma7_gmv,
        -- 3. 取前一日 GMV 用于计算日环比
        LAG(gmv, 1) OVER (ORDER BY sale_date) AS prev_day_gmv
    FROM daily_sales
)
SELECT
    sale_date,
    gmv,
    ytd_gmv,
    ma7_gmv,
    -- 日环比增长率(%)，NULLIF 防止前日为 0 除零
    ROUND(
        100.0 * (gmv - prev_day_gmv) / NULLIF(prev_day_gmv, 0),
        2
    ) AS dod_growth_pct
FROM metrics
ORDER BY sale_date ASC;
```

**追问点：**
- 如果 `daily_sales` 中间缺失了某几天（比如 5月2日 没营业无记录），此时用 `LAG(gmv, 1)` 算 5月3日 的“日环比”会出什么问题？ → `LAG(gmv, 1)` 会把 **5月1日** 误当成 5月3日 的“前一天”！如果业务要求严格自然日环比，有两种做法：1）用递归 CTE 生成连续日历维表 `LEFT JOIN daily_sales` 把缺失日期补 `0` 再用 `LAG`；2）直接与自身 `LEFT JOIN daily_sales prev ON prev.sale_date = DATE_SUB(cur.sale_date, INTERVAL 1 DAY)` 精确匹配自然前一日。
- `SUM(gmv) OVER (ORDER BY sale_date)` 如果不写 `ROWS BETWEEN ...`，默认窗口帧是什么？ → 默认是 **`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`**！当 `sale_date` 有重复值时，所有相同日期的行会被合并一起累加，而不是逐行累加；需要严格逐行累加时必须显式写 `ROWS BETWEEN`。

---

### ★ 21. 手写 SQL：订单关联最新一条状态 / 物流记录（避免 GROUP BY 错乱字段）

**答案要点：**

**题目背景**：给定订单表 `orders(id, order_no, user_id)` 和物流轨迹表 `shipment_logs(id, order_id, status, location, created_at)`（一个订单有数十条物流流转记录）。请查询**每个订单的最新一条物流状态及当前位置**。

1. **面试高频踩坑反例（90% 初级选手中招！）**：
   - ❌ 错误写法：`SELECT order_id, status, location, MAX(created_at) FROM shipment_logs GROUP BY order_id;`
   - **为什么错？** 在 MySQL 8.0 默认开启 `ONLY_FULL_GROUP_BY` 下直接报语法错误；即便关掉它，**`MAX(created_at)` 是最新的时间，但 `status` 和 `location` 往往取的是该分组扫描到的第一条旧记录，字段完全张冠李戴错乱！**
2. **两大生产级正确解法（按场景选型）**：
   - **解法一（MySQL 8.0 窗口函数 `ROW_NUMBER()`，最清晰通用）**：
     - 对 `shipment_logs` 按 `order_id` 分区、按 `created_at DESC, id DESC` 排序取 `rn = 1`，再与 `orders` 做 `LEFT JOIN`（用 `LEFT JOIN` 确保尚无物流的新订单也能展示）。
     - **注意**：`ORDER BY created_at DESC, id DESC` 加上 `id DESC` 兜底，防止同一秒写入两条物流日志时结果不确定！
   - **解法二（超高并发分页列表专用：关联子查询 / 覆盖索引点查，性能远超全表窗口函数！）**：
     - 当页面只查“某用户的最新 20 笔订单”的各自最新物流时，解法一如果没把 `order_id IN (...)` 下推，会扫整张千万级 `shipment_logs` 表！
     - 建联合索引 **`KEY idx_order_time_id (order_id, created_at DESC, id DESC)`**，先查出 20 笔订单，再用 **MySQL 8.0.14+ `LATERAL JOIN`**（或先定位 20 个最新 `log.id` 再回表），仅需 **20 次极速索引点查**，耗时不到 1ms！

**代码：**

```sql
-- 建表背景
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    order_no VARCHAR(32) NOT NULL,
    user_id BIGINT NOT NULL,
    KEY idx_user (user_id)
);

CREATE TABLE shipment_logs (
    id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL,
    status VARCHAR(32) NOT NULL,
    location VARCHAR(128) NOT NULL,
    created_at DATETIME NOT NULL,
    KEY idx_order_time_id (order_id, created_at DESC, id DESC)
);

-- 解法一：全量/批量分析最清晰 —— ROW_NUMBER() 取每组最新一条
WITH latest_log AS (
    SELECT
        order_id,
        status,
        location,
        created_at,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY created_at DESC, id DESC
        ) AS rn
    FROM shipment_logs
)
SELECT
    o.id AS order_id,
    o.order_no,
    l.status AS latest_status,
    l.location AS latest_location,
    l.created_at AS latest_time
FROM orders o
LEFT JOIN latest_log l
    ON l.order_id = o.id AND l.rn = 1
WHERE o.user_id = 1001;

-- 解法二：在线高并发分页接口极速版 —— MySQL 8.0.14+ LEFT JOIN LATERAL (只对命中的 20 单查索引顶行！)
SELECT
    o.id AS order_id,
    o.order_no,
    l.status AS latest_status,
    l.location AS latest_location,
    l.created_at AS latest_time
FROM (
    SELECT id, order_no FROM orders WHERE user_id = 1001 ORDER BY id DESC LIMIT 20
) o
LEFT JOIN LATERAL (
    SELECT status, location, created_at
    FROM shipment_logs s
    WHERE s.order_id = o.id
    ORDER BY s.created_at DESC, s.id DESC
    LIMIT 1
) l ON TRUE;
```

**追问点：**
- 架构设计层面，如果“订单列表展示最新物流状态”是全站 QPS 最高的接口，每次都 JOIN 亿级 `shipment_logs` 表合理吗？ → **不合理！**高并发写多读多架构下，应做**适度反范式冗余**：在 `orders` 主表上直接冗余 `latest_shipment_status` 和 `latest_shipment_time` 字段（在插入新物流轨迹的同一个事务中顺手更新主表），读订单列表时彻底告别关联查询，单表 1ms 出结果！
- 解法二里的 `LEFT JOIN LATERAL` 在低版本 MySQL 5.7/8.0.13 不支持怎么平替？ → 在应用层（如 FastAPI）先查出 20 条订单拿 `order_ids`，或者先用 `SELECT MAX(id) FROM shipment_logs WHERE order_id IN (...) GROUP BY order_id`（前提是自增 `id` 与时间单调一致）拿到 20 条最新日志主键，再按主键 `IN` 一次回表查出详情！

---

### 22. 手写 SQL：多对多标签筛选——查询同时满足标签 A 和 B 的商品（GROUP BY + HAVING COUNT）

**答案要点：**

**题目背景**：电商商品表 `products(id, title)`、标签表 `tags(id, name)` 和多对多关联表 `product_tags(product_id, tag_id)`（联合主键 `(product_id, tag_id)`）。请查询**同时拥有 `'热销'`、`'自营'`、`'次日达'` 这 3 个标签的所有商品**（AND 逻辑交集筛选，而非 OR 并集）。

1. **常见误区**：
   - ❌ `WHERE t.name IN ('热销', '自营', '次日达')` 查出来的是满足**任意一个**标签（OR 逻辑）的商品！
   - ❌ 写 3 次 `INNER JOIN product_tags` 虽然可行，但如果用户动态勾选 8 个标签，8 重自连接写法僵硬且优化器极易选错计划。
2. **标准优雅解法（`WHERE IN` + `GROUP BY` + `HAVING COUNT(DISTINCT)`）**：
   - 先用 `WHERE tag_id IN (1, 2, 3)` 筛出命中目标标签集合的关联行；
   - 按 `product_id` 分组，再用 **`HAVING COUNT(DISTINCT tag_id) = 3`**（等于目标标签总数 `N`）确保这 3 个标签**一个不少全部命中**！
   - 若 `product_tags` 已有联合主键 `(product_id, tag_id)` 保证无重复映射，可省略 `DISTINCT` 直接写 `HAVING COUNT(*) = 3` 进一步减少去重开销（但加上 `DISTINCT` 防御性更好，面试必提！）。
3. **扩展变体与性能考量**：
   - **变体：同时满足 A 和 B，但“不包含”标签 C** → 在 `HAVING` 中用条件聚合：`HAVING SUM(tag_id IN (1, 2)) = 2 AND SUM(tag_id = 3) = 0`（注意此时 `WHERE` 要放开或涵盖 1, 2, 3）。
   - **索引设计**：关联表建联合主键 `PRIMARY KEY (product_id, tag_id)` + 反向覆盖索引 **`KEY idx_tag_product (tag_id, product_id)`**！按标签筛商品时，先走 `idx_tag_product` 极速捞出目标标签下的 `product_id`（覆盖索引零回表！），聚合并过滤出目标 `product_id` 后再回 `products` 主表取商品信息！
   - **超大数据量架构升级**：若商品超千万且支持几十个标签任意 AND/OR/NOT 组合筛选并分页排序，直接交给 **Elasticsearch（倒排索引天然秒杀多标签交集检索）** 或 **Redis Set `SINTER` / RoaringBitmap**。

**代码：**

```sql
-- 建表背景
CREATE TABLE products (
    id BIGINT PRIMARY KEY,
    title VARCHAR(128) NOT NULL
);

CREATE TABLE tags (
    id INT PRIMARY KEY,
    name VARCHAR(32) NOT NULL UNIQUE
);

CREATE TABLE product_tags (
    product_id BIGINT NOT NULL,
    tag_id INT NOT NULL,
    PRIMARY KEY (product_id, tag_id),
    KEY idx_tag_product (tag_id, product_id) -- 支撑按标签反查商品的覆盖索引！
);

-- 解法一：同时拥有“热销”、“自营”、“次日达”全部 3 个标签的商品（优雅支持任意 N 个动态标签）
SELECT p.id, p.title
FROM products p
INNER JOIN (
    SELECT pt.product_id
    FROM product_tags pt
    INNER JOIN tags t ON t.id = pt.tag_id
    WHERE t.name IN ('热销', '自营', '次日达')
    GROUP BY pt.product_id
    HAVING COUNT(DISTINCT pt.tag_id) = 3
) AS matched ON p.id = matched.product_id;

-- 解法二：变体——同时拥有标签 1 和 2，且绝对不包含标签 3（AND + NOT 组合）
SELECT p.id, p.title
FROM products p
INNER JOIN (
    SELECT product_id
    FROM product_tags
    WHERE tag_id IN (1, 2, 3)
    GROUP BY product_id
    HAVING SUM(CASE WHEN tag_id IN (1, 2) THEN 1 ELSE 0 END) = 2
       AND SUM(CASE WHEN tag_id = 3       THEN 1 ELSE 0 END) = 0
) AS matched ON p.id = matched.product_id;
```

**追问点：**
- 如果需求改成“查询**恰好只有**这 3 个标签（不多也不少，不能有第 4 个标签）”的商品，SQL 怎么改？ → 去掉 `WHERE tag_id IN (1, 2, 3)` 扫描该商品所有标签（或先用 `HAVING` 过滤出候选集再校验总标签数），在 `HAVING` 中写 **`HAVING COUNT(DISTINCT tag_id) = 3 AND SUM(CASE WHEN tag_id IN (1, 2, 3) THEN 1 ELSE 0 END) = 3`**！
- 如果目标标签中有一个是“冷门标签（只有 50 件商品）”，两个是“热门标签（各有 500 万件商品）”，`WHERE tag_id IN (冷, 热1, 热2)` 扫 1000 万行会不会很慢？ → **会！这是资深调优加分点！** 生产中如果知道某个标签基数极小，应优先把最小基数标签当驱动表做 `EXISTS` 交集（`SELECT product_id FROM product_tags WHERE tag_id = 冷 AND EXISTS (SELECT 1 FROM product_tags WHERE product_id = ... AND tag_id = 热1)`），瞬间把扫描行数从 1000 万压到 50 次主键点查！

---

## 本模块速记清单

1. **SQLAlchemy 2.0 核心语法**：告别 1.x `session.query()`，全面采用 `DeclarativeBase` + `Mapped` + `mapped_column()` + `select()` + `await session.scalar()/scalars()`；MySQL 8 异步驱动首选 `asyncmy`，PostgreSQL 首选 `asyncpg`。
2. **AsyncSession 两大红线**：严禁跨协程共用同一 `AsyncSession`（禁止同 Session 上 `asyncio.gather`）；`async_sessionmaker` 必须设 **`expire_on_commit=False`**，否则提交后读属性触发 `MissingGreenlet`。
3. **连接池调优与伪泄漏避坑**：必配 `pool_pre_ping=True` 与 `pool_recycle=1800` 防僵死连接；总连接数按 `Pod × Worker × (pool_size + max_overflow)` 核算；**SSE / 长耗时 LLM 接口严禁在路由顶层挂 `Depends(get_db)`**，应局部短平快取用归还。
4. **预加载选型与防 MissingGreenlet**：单值关联（N:1 / 1:1）用 `joinedload`，集合关联（1:N / M:N）一律用 **`selectinload`**（不破坏分页 `LIMIT`）；模型加 `lazy="raise"` 在开发期秒杀隐式懒加载。
5. **事务、锁与批量写提速**：多步写用 `flush()` 拿自增 ID，非核心子步骤用 `begin_nested()`（Savepoint）隔离回滚；任务队列抢单用 **`with_for_update(skip_locked=True)`**，库存扣减首选原子条件更新 `stock >= qty`；大批量写入用 Core `insert().values()` 按 1000 条分批提交。
6. **Alembic 零停机迁移铁律**：CI/CD 独立单实例执行迁移，严禁多 Pod 启动并发跑；删/改字段严格遵守 **Expand & Contract**（先上线不读旧列的代码，再跑 DDL 删列），DDL 必须加 `lock_wait_timeout` 与 `INSTANT/INPLACE`。
7. **全局过滤与安全底线**：软删除用 `deleted_at BIGINT DEFAULT 0` 解决唯一索引冲突，借 `do_orm_execute` + `with_loader_criteria` 实现多租户与软删除自动过滤；原生 `text()` 值全走 `:param` 绑定，动态排序列名走白名单。
8. **窗口函数手写 SQL 三板斧**：分组 Top N 用 `ROW_NUMBER/DENSE_RANK`（并列不跳号）；**连续登录 N 天**必先按 `(user_id, date)` 去重再用 `DATE_SUB(date, INTERVAL rn DAY)` 锚点分组；**累计与移动平均**用 `SUM/AVG OVER (ROWS/RANGE BETWEEN ...)` + `LAG()`（防除零用 `NULLIF`）。
9. **关联与去重高频套路**：留存率用 `LEFT JOIN` 把右表过滤放 **`ON` 中**避免退化为 `INNER JOIN`；删重复行保留最小 id 用自连接 `DELETE u1 FROM t u1 JOIN t u2 ON ... AND u1.id > u2.id` 绕开 Error 1093；取最新一条状态避开 `GROUP BY` 错乱，在线分页首选 **`LEFT JOIN LATERAL`**。
10. **多对多交集筛选**：同时满足 N 个标签用 `WHERE tag_id IN (...) GROUP BY product_id HAVING COUNT(DISTINCT tag_id) = N`，并建反向覆盖索引 `(tag_id, product_id)`；极端冷热倾斜标签优先从最小基数标签切入做 `EXISTS` 点查。
