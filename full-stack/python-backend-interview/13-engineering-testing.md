# Python 工程化、依赖管理与自动化测试

本模块聚焦 2026 年生产级 Python 后端工程体系（FastAPI + Pydantic v2 + SQLAlchemy 2.0 + `uv` + `ruff` + `pytest`），帮助从脚本写法或前端背景进阶到中高级全栈/后端的开发者，建立清晰的分层架构、可复现依赖构建、强类型约束与高可信自动化测试防线。

## 目录

- **一、项目分层架构与现代工程规范**
  - ★ 1. 中大型 FastAPI 项目如何做分层架构设计（Router / Service / Repository / Schema / Model）？如何预防循环依赖？
  - ★ 2. 生产级配置管理怎么做？`pydantic-settings` 多环境隔离与密钥安全最佳实践是什么？
  - ★ 3. 现代 Python 包管理：`uv` vs `poetry` vs `pip` 如何选型？`pyproject.toml` 与锁文件如何实现确定性构建？
  - 4. Python 类型系统工程实践：`Protocol`、`TypeVar`、`Generic`、`Annotated` 如何落地？`mypy` 与 `pyright` 如何选型？
  - ★ 5. 代码质量门禁体系：`ruff` 一站式 Lint + Format、`pre-commit` 与 CI 卡点如何落地？
  - 6. 前后端契约协作：如何利用 FastAPI OpenAPI Schema 自动生成前端 TypeScript 类型与请求 SDK？
  - 7. 异常体系与全局错误处理：业务异常与系统异常如何分层？如何统一返回结构并保留排查上下文？
  - 8. 依赖注入（DI）工程化：FastAPI `Depends` 与 Service/Repository 组装的最佳实践，以及何时需要专用 DI 容器？
  - 9. 代码重构与演进策略：单体 FastAPI 项目如何在不盲目拆微服务的前提下保持模块化（Modular Monolith）？
- **二、自动化测试与 `pytest` 深度实战**
  - 10. 后端测试金字塔：单元测试、集成测试、契约测试与端到端测试（E2E）如何分配投入比例？
  - ★ 11. `pytest` 核心机制：`fixture` 作用域（`function`/`class`/`module`/`session`）、`yield` 清理、`parametrize` 与 `conftest.py` 加载顺序？
  - ★ 12. FastAPI 异步接口测试实战：`pytest-asyncio` + `httpx.AsyncClient(ASGITransport)` 与 `dependency_overrides` 如何正确组合？
  - ★ 13. 数据库集成测试隔离方案：每个用例事务回滚（Savepoint）vs Testcontainers 临时库如何选择与实现？
  - ★ 14. Mock 与 Monkeypatch 实战：如何优雅屏蔽外部 HTTP、LLM API 与 Redis 依赖，避免“测了一堆 Mock 没测真逻辑”？
  - 15. `pytest` 异步测试避坑：`event_loop` 作用域冲突与 SQLAlchemy `AsyncEngine` 跨 Loop 报错如何彻底解决？
  - 16. 契约测试与 OpenAPI Schema 回归防护：如何防止后端改字段悄悄破坏前端页面？
  - 17. 工厂模式造测试数据：`factory_boy` / `polyfactory` 与 Faker 如何替代臃肿的静态 JSON Fixture？
  - 18. 测试覆盖率指标怎么看？行覆盖率、分支覆盖率与变异测试如何指导写高价值测试？
- **本模块速记清单**

---

## 一、项目分层架构与现代工程规范

### ★ 1. 中大型 FastAPI 项目如何做分层架构设计（Router / Service / Repository / Schema / Model）？如何预防循环依赖？

**答案要点：**

核心结论：中大型 FastAPI 项目应采用 **“按业务域竖切 + 域内单向分层”** 的架构，严格遵守 `Router → Service → Repository → Model` 的单向依赖流，用 `Schema` 作为边界 DTO（数据传输对象）隔离外部契约与内部存储模型。

1. **五层职责边界（严禁越级调用）**

| 层级 | 核心职责 | 严禁做的事 | 前端类比 |
| :--- | :--- | :--- | :--- |
| **Router (API)** | 路由映射、HTTP 状态码、参数反序列化、权限依赖声明、调用 Service | 写 SQL、写复杂业务分支、直接操作 `AsyncSession` | React 页面容器 / Next.js Route Handler |
| **Service (Domain/UseCase)** | 业务编排、跨表事务边界控制（`commit`/`rollback`）、幂等与领域规则校验 | 依赖 `fastapi.Request`/`HTTPException` 等 Web 对象 | 业务 Store / UseCase Hook |
| **Repository (DAO)** | 封装 SQLAlchemy 2.0 查询语句、分页/条件拼装、仅做 `flush` 不轻易 `commit` | 混入业务规则判断、跨领域硬编排 | API Client / GraphQL Query 层 |
| **Schema (Pydantic v2)** | 接口入参校验（`Create/Update`）与出参序列化（`Response`） | 绑定数据库表结构、包含数据库连接逻辑 | TypeScript Request/Response DTO + Zod |
| **Model (SQLAlchemy 2.0)** | ORM 表映射、索引、约束、关联关系 | 直接作为 API 返回值暴露内部字段（如 `password_hash`） | 底层持久化 Entity |

2. **事务边界放哪里？**
   - 推荐放在 **Service 层或 Unit of Work（工作单元）**，Repository 只负责 `session.add()` 和 `await session.flush()`（拿到自增 ID 或触发约束检查），由 Service 决定一次业务用例中多个 Repository 写入何时原子性 `commit`。
3. **如何根治 Python 循环依赖（Circular Import）？**
   - **单向依赖树**：底层（`core/config`、`db/base`、`models`）绝不导入上层（`services`、`routers`）。
   - **延迟类型标注**：仅用于类型提示的互相引用（如 ORM 双向关系 `User` ↔ `Order`）使用 `from __future__ import annotations` + `if TYPE_CHECKING:`，并在 SQLAlchemy 关系中用字符串类名 `Mapped[list["Order"]]`。
   - **跨领域解耦**：领域 A Service 需要领域 B 能力时，通过调用 B 的 Service 公开接口、定义 `Protocol` 抽象或通过领域事件（Event Bus）解耦，禁止 A 直接导入 B 的 Model 乱改表。
   - **按业务域组织目录**：超过 10 个模块后，从“按技术类型分目录（`routers/`、`services/`）”升级为“按领域分包（`domains/orders/{router,service,repo,schema,model}.py`）”，大幅降低跨目录跳转成本。

**代码：**

```python
# src/app/domains/orders/repository.py
from __future__ import annotations
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.orders.model import Order


class OrderRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, order_id: int) -> Order | None:
        stmt = select(Order).where(Order.id == order_id)
        return await self._session.scalar(stmt)

    async def create(self, order: Order) -> Order:
        self._session.add(order)
        # 仅 flush 获取主键 ID，将事务提交权留给 Service 层
        await self._session.flush()
        return order


# src/app/domains/orders/service.py
from app.core.exceptions import BusinessError
from app.domains.orders.model import Order
from app.domains.orders.repository import OrderRepository
from app.domains.orders.schema import OrderCreate


class OrderService:
    def __init__(self, session: AsyncSession, repo: OrderRepository) -> None:
        self._session = session
        self._repo = repo

    async def create_order(self, user_id: int, payload: OrderCreate) -> Order:
        if payload.amount <= 0:
            raise BusinessError(code="INVALID_AMOUNT", message="订单金额必须大于 0")
        order = Order(user_id=user_id, amount=payload.amount, status="PENDING")
        await self._repo.create(order)
        await self._session.commit()
        await self._session.refresh(order)
        return order
```

**追问点：**
- Service 层抛出的是业务异常还是直接抛 `HTTPException`？ → 必须抛领域自定义异常（如 `BusinessError`），再由 FastAPI 全局异常处理器统一映射为 HTTP 状态码；否则同一个 Service 被 Celery Worker 或 CLI 脚本调用时会强耦合 HTTP 协议。
- 简单的 CRUD 接口也要硬写五层吗？ → 遵循务实原则：后台管理类简单查询允许轻量 Service 透传或采用 CQRS 读路径直查 Repository，但所有写操作与核心业务必须经过 Service 管控事务与不变量。
- 如何在 CI 中自动防止出现反向依赖（如 Repository 导入 Router）？ → 引入 `import-linter` 在 CI 阶段配置分层契约规则（`layers` contract），一旦出现违规导入直接阻断合并。

---

### ★ 2. 生产级配置管理怎么做？`pydantic-settings` 多环境隔离与密钥安全最佳实践是什么？

**答案要点：**

核心结论：遵循 **12-Factor App** 原则，代码与配置彻底分离；使用 **`pydantic-settings`（Pydantic v2 生态）** 实现启动期强类型校验（Fail-Fast），敏感凭据使用 `SecretStr` 防日志泄露，生产密钥严禁进 Git，统一由 KMS / Vault / K8s Secret 注入环境变量。

1. **配置加载优先级（从高到低）**
   - 进程环境变量（容器 `env` / K8s `Secret` & `ConfigMap`） > `.env.{APP_ENV}` 本地覆盖文件 > 代码中非敏感默认值。
   - **Fail-Fast 机制**：若生产环境漏配 `DATABASE_URL` 或把 `REDIS_PORT` 配成非法字符串，应用在启动第一秒即抛 `ValidationError` 退出，绝不带病上线到半夜调用时才报错。
2. **多环境隔离策略**
   - 通过单一开关 `APP_ENV=dev|staging|prod` 控制差异化行为（如 `prod` 强制关闭 `/docs` Swagger UI、关闭 SQL echo、开启安全 Cookie）。
   - 使用 `env_nested_delimiter="__"` 将配置按子模块分组（`DatabaseSettings`、`RedisSettings`、`AISettings`），避免一个 `Settings` 类塞进 80 个扁平字段。
3. **密钥安全红线**
   - 仓库中只提交 `.env.example`（占位符模板），`.env` 及 `.env.*` 全部写入 `.gitignore` 和 `.dockerignore`。
   - 密钥字段声明为 `SecretStr` / `PostgresDsn`，即使误打 `logger.info(settings)` 也只会输出 `**********`。
   - 生产环境开启 `gitleaks` / `trufflehog` 作为 `pre-commit` 与 CI 扫描，阻断硬编码 API Key 提交。
   - 前端类比：类似前端区分 `NEXT_PUBLIC_*`（可暴露）与服务端私密环境变量，并用 `t3-env` / Zod 在构建与启动时强校验。

**代码：**

```python
from functools import lru_cache
from typing import Literal
from pydantic import BaseModel, Field, PostgresDsn, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseModel):
    url: PostgresDsn
    pool_size: int = Field(default=20, ge=5, le=100)
    max_overflow: int = Field(default=10, ge=0, le=50)
    echo: bool = False


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",  # 支持 DB__URL=... 注入嵌套配置
        extra="ignore",
    )

    app_env: Literal["dev", "staging", "prod"] = "dev"
    debug: bool = False
    jwt_secret: SecretStr
    openai_api_key: SecretStr
    db: DatabaseSettings

    @model_validator(mode="after")
    def validate_prod_guardrails(self) -> "Settings":
        # 生产环境安全护栏：禁止开启 debug 或使用弱密钥
        if self.app_env == "prod":
            if self.debug:
                raise ValueError("生产环境禁止开启 DEBUG=True")
            if len(self.jwt_secret.get_secret_value()) < 32:
                raise ValueError("生产环境 JWT_SECRET 长度不得少于 32 位")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
```

**追问点：**
- 用 `@lru_cache` 缓存 `get_settings()` 后，单元测试里想改环境变量测不同配置怎么办？ → 测试中调用 `get_settings.cache_clear()`，或通过 FastAPI `app.dependency_overrides[get_settings]` 注入测试专用的 `Settings` 实例，避免污染全局状态。
- 生产环境需要支持不重启服务热更新配置（如限流阈值、功能开关）怎么做？ → 区分“静态启动配置”（DB 连接串、密钥，走环境变量+滚动重启）与“动态运营配置”（限流/灰度/白名单，存 Redis / Nacos / Apollo 并通过 Pub/Sub 或定时轮询刷新内存缓存）。
- `SecretStr` 真的绝对安全吗？ → 仅防止 `repr()`/`str()` 和普通 JSON 序列化时意外打印，但调用 `.get_secret_value()` 后仍是普通明文字符串，且内存中依然可读；敏感日志仍需在日志处理器层面做正则脱敏兜底。

---

### ★ 3. 现代 Python 包管理：`uv` vs `poetry` vs `pip` 如何选型？`pyproject.toml` 与锁文件如何实现确定性构建？

**答案要点：**

核心结论：2026 年新建 Python 后端项目**首选 `uv`**（Astral 团队用 Rust 编写，集 Python 版本管理、虚拟环境、依赖解析、锁文件与构建于一体，速度比 `pip`/`poetry` 快 10~100 倍）；存量大型项目可平滑保留或迁移自 `poetry`；纯 `pip + requirements.txt` 已不适合作为现代团队主力方案。

1. **主流包管理工具全景对比**

| 维度 | `pip` + `requirements.txt` | `poetry` | `uv`（2026 主流推荐） |
| :--- | :--- | :--- | :--- |
| **底层实现与速度** | Python，解析慢 | Python，依赖解析较慢 | Rust + 全局硬链接缓存，冷/热装快 10~100x |
| **标准兼容性** | 无统一项目元数据 | 早期自定义 `[tool.poetry]`，2.x 已靠拢 PEP 621 | 100% 遵循 PEP 621 / PEP 735（`dependency-groups`） |
| **确定性锁文件** | 原生无跨平台锁（需配合 `pip-tools`） | `poetry.lock`（含 Hash） | `uv.lock`（跨平台通用锁 + SHA256 Hash） |
| **Python 版本管理** | 不支持（需 `pyenv`） | 不支持（需 `pyenv`） | 原生 `uv python install 3.12` 一站式管理 |
| **Docker 构建体验** | 缓存命中差、安装慢 | 需额外安装 poetry 镜像层 | 单二进制复制 + `--frozen --no-dev` 秒级构建 |

   - 前端类比：`pip` 像早年无 lock 文件的 `npm v3`，`poetry` 像 `yarn`，`uv` 则是 Python 界的 **`pnpm` + `nvm` + `volta` 三合一终极版**。

2. **确定性构建（Deterministic Build）三大要素**
   - **声明与锁定分离**：`pyproject.toml` 声明宽松语义化版本范围（如 `fastapi>=0.115,<1.0`），`uv.lock` 锁定整个依赖树（含传递依赖）的精确版本号与文件 SHA256 哈希值。
   - **CI 与生产严格冻结安装**：执行 `uv sync --frozen --no-dev`（严禁重新解析版本），确保本地、CI、Staging、Prod 安装的字节级完全一致，杜绝“本地好好的，上线后某个间接依赖发了小版本把服务搞挂”的惨案。
   - **Python 解释器版本锁定**：配合 `.python-version` 文件（如 `3.12.8`）与 Docker 镜像精确 Tag（`python:3.12.8-slim`）。

**代码：**

```toml
# pyproject.toml（遵循 PEP 621 与 PEP 735 标准）
[project]
name = "order-service"
version = "0.1.0"
requires-python = ">=3.12,<3.13"
dependencies = [
    "fastapi>=0.115.0,<1.0.0",
    "uvicorn[standard]>=0.32.0",
    "pydantic-settings>=2.6.0",
    "sqlalchemy[asyncio]>=2.0.36",
    "asyncpg>=0.30.0",
    "redis>=5.2.0",
]

[dependency-groups]
dev = [
    "pytest>=8.3.0",
    "pytest-asyncio>=0.24.0",
    "httpx>=0.28.0",
    "ruff>=0.8.0",
    "pyright>=1.1.390",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

```bash
# 常用工程化工作流
uv init && uv python pin 3.12           # 初始化并锁定 Python 版本
uv add fastapi sqlalchemy               # 添加生产依赖并自动更新 uv.lock
uv add --dev pytest ruff                # 添加开发依赖到 [dependency-groups].dev
uv sync --frozen --no-dev               # 生产/Docker 严格按锁文件安装（无 dev 包）
uv export --frozen --no-dev -o req.txt  # 兼容旧平台时导出带 Hash 的 requirements
```

**追问点：**
- 为什么锁文件（`uv.lock` / `poetry.lock`）在应用型项目中必须提交到 Git，而开源库（Library）项目通常不提交？ → 应用项目需要保证所有部署实例环境 100% 一致；开源库会被下游不同版本组合安装，必须跟随上游生态做范围兼容性测试，锁定死版本会掩盖兼容性问题。
- 企业内网断网环境如何用 `uv`？ → 在 `pyproject.toml` 中配置 `[[tool.uv.index]]` 指向内部 Nexus/Artifactory PyPI 镜像源，或使用 `UV_OFFLINE=1` 配合预先构建好的离线 wheelhouse 缓存目录。
- `uv.lock` 跨平台（开发机 macOS arm64，生产机 Linux x86_64）会冲突吗？ → 不会。`uv.lock` 是通用解析器（Universal Resolution），会在同一个锁文件中记录各平台对应的 wheel 哈希与环境标记（markers），安装时按目标机器自动挑选对应二进制包。

---

### 4. Python 类型系统工程实践：`Protocol`、`TypeVar`、`Generic`、`Annotated` 如何落地？`mypy` 与 `pyright` 如何选型？

**答案要点：**

核心结论：Python 是运行时动态类型语言，中大型后端必须通过 **现代类型标注（PEP 695 泛型语法 + `Protocol` 结构化子类型 + `Annotated` 元数据）+ 静态类型检查器** 把低级 Bug 拦截在编码和 CI 阶段。

1. **四大高阶类型工具的实战场景**
   - **`Protocol`（结构化子类型 / 静态鸭子类型）**：像 TypeScript 的 `interface`，不需要显式继承 `ABC`，只要类实现了对应方法签名即满足契约，极适合在 Service 层定义外部客户端（如支付网关、LLM 客户端、Repository）接口，彻底解耦实现与测试 Mock。
   - **`TypeVar` / `Generic`（Python 3.12+ 推荐 PEP 695 新语法 `class Page[T]`）**：用于封装通用分页响应 `PageResponse[T]`、通用 `BaseRepository[ModelT]`、统一结果包装 `ApiResponse[T]`，消除重复模板代码并保留端到端字段补全。
   - **`Annotated`**：将“类型”与“框架元数据”合二为一，是 FastAPI 依赖注入与 Pydantic v2 字段校验的黄金搭档（如 `CurrentUser = Annotated[User, Depends(get_current_user)]`、`PositiveInt = Annotated[int, Field(gt=0)]`），极大减少路由签名冗余。
   - **`Literal` / `TypedDict` / `NewType`**：用 `NewType("UserId", int)` 防止把 `order_id` 误传给 `user_id`；用 `Literal` 收窄枚举状态。

2. **`mypy` vs `pyright`（含 `basedpyright`）选型对比**

| 维度 | `mypy` | `pyright` / `basedpyright` |
| :--- | :--- | :--- |
| **实现语言与速度** | Python（mypyc 编译），大项目增量较慢 | TypeScript/Node，速度极快，IDE 响应毫秒级 |
| **IDE 生态协同** | 需单独跑 CLI 或插件 | 与 VS Code Pylance 同源，编辑器红线与 CI 100% 一致 |
| **类型推断能力** | 严谨但需更多显式标注，支持自定义插件（如 `pydantic.mypy`） | 窄化（Type Narrowing）与泛型推断极强，原生兼容 Pydantic v2 / SQLAlchemy 2.0 |
| **2026 选型建议** | 依赖 Django stubs 插件的老项目继续用 | **FastAPI 新项目首选 `pyright`/`basedpyright`**（全栈前端同学手感最接近 `tsc`） |

**代码：**

```python
from typing import Annotated, Protocol
from fastapi import Depends
from pydantic import BaseModel, Field

# 1. PEP 695 泛型语法（Python 3.12+）：统一分页响应模型
class PageResponse[T](BaseModel):
    items: list[T]
    total: int
    page: int
    page_size: int


# 2. Protocol 结构化契约：Service 只依赖抽象能力，不关心具体是 OpenAI 还是 Mock
class EmbeddingClient(Protocol):
    async def embed(self, text: str) -> list[float]: ...


# 3. Annotated 复用依赖与参数校验规则
PageParam = Annotated[int, Field(default=1, ge=1, description="页码")]
PageSizeParam = Annotated[int, Field(default=20, ge=1, le=100, description="每页条数")]


async def get_embedding_client() -> EmbeddingClient:
    ...  # 返回真实客户端实例


EmbeddingDep = Annotated[EmbeddingClient, Depends(get_embedding_client)]
```

**追问点：**
- 为什么说 TypeScript 开发者用 `Protocol` 会非常顺手？ → Python 的 `ABC` 是名义类型（Nominal Typing，类似 Java `implements`），而 `Protocol` 是结构化类型（Structural Typing，和 TS `interface` 一致），任何具备相同方法签名的对象（包括第三方库对象或测试 Stub）无需修改源码继承就能通过类型检查。
- 存量无类型标注的老项目如何渐进式引入静态检查？ → 先在 `pyrightconfig.json` 中设为 `basic` 模式，仅对新增目录开启 `strict`，CI 中借助 `diff-quality` 或只检查本次 PR 修改的文件，逐步还清类型债，切忌一上来全局 `strict` 报 3000 个错导致团队放弃。

---

### ★ 5. 代码质量门禁体系：`ruff` 一站式 Lint + Format、`pre-commit` 与 CI 卡点如何落地？

**答案要点：**

核心结论：现代 Python 团队已全面淘汰过去“Black + isort + Flake8 + Bandit + pyupgrade”五六个工具拼凑且配置打架的时代，统一使用 **`ruff`（Rust 实现，毫秒级全仓扫描）** 覆盖格式化 + Lint + Import 排序 + 安全规则，再配合 **`pyright` 类型检查 + `pre-commit` 本地拦截 + Git CI 强制卡点** 形成三层质量门禁。

1. **三层质量门禁防线**
   - **第一层（IDE 实时反馈）**：安装 Ruff + Pylance/Pyright 插件，保存文件自动 `format` 与修复可安全自动修正的 Lint 问题（如未用导入、过时语法）。
   - **第二层（本地 `pre-commit` 钩子）**：提交前自动运行 `ruff check`、`ruff format --check`、`gitleaks`（防密钥泄露）、YAML/TOML 语法校验，3 秒内完成，不拖慢开发节奏。
   - **第三层（CI/CD 不可绕过卡点）**：因为本地可以用 `--no-verify` 跳过钩子，必须在 GitLab CI / GitHub Actions 强制执行 `ruff check` + `ruff format --check` + `pyright` + `pytest`，任一失败禁止 Merge。
2. **Ruff 必开高价值规则集**
   - `E`/`F`/`W`：基础语法错误与 Pyflakes（未定义变量、未使用导入）。
   - `I`：Import 自动分组排序（替代 `isort`）。
   - `B`（flake8-bugbear）：捕获 Python 经典陷阱（如可变默认参数 `def f(x=[])`、裸 `except:`）。
   - `ASYNC`（flake8-async）：**FastAPI 异步项目必开**，自动抓出 `async def` 里误用 `time.sleep()`、`open()` 等阻塞事件循环的低级 bug！
   - `S`（flake8-bandit）：安全规则，检查 SQL 字符串拼接注入、硬编码密码、`eval`/`pickle` 风险。
   - `UP`（pyupgrade）：强制升级为 Python 3.12+ 现代语法（如 `int | None` 替代 `Optional[int]`）。
   - 前端类比：`ruff` 在 Python 中的定位完全等价于前端的 **Biome**（或 ESLint + Prettier 一体化替代）。

**代码：**

```toml
# pyproject.toml 中的 Ruff 生产级配置
[tool.ruff]
target-version = "py312"
line-length = 100
src = ["src", "tests"]

[tool.ruff.lint]
select = ["E", "F", "W", "I", "B", "UP", "ASYNC", "S", "SIM", "RET"]
ignore = ["E501"]  # 交由 formatter 处理行宽

[tool.ruff.lint.per-file-ignores]
# 测试文件中允许使用 assert (S101) 与模拟密钥 (S105)
"tests/**/*.py" = ["S101", "S105", "S106"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.4
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.21.2
    hooks:
      - id: gitleaks
```

**追问点：**
- 为什么团队经常把 `pytest` 放在 CI 而不是 `pre-commit` 里？ → `pre-commit` 必须控制在 2~5 秒内否则开发者会频繁用 `--no-verify` 绕过；集成测试往往需要启动数据库耗时数十秒，适合放到 CI 流水线或 `pre-push` 阶段。
- Ruff 的 `ASYNC` 规则能捕获所有事件循环阻塞吗？ → 只能做静态语法级别识别（如直接调用 `time.sleep`、`requests.get`），无法跨多层封装识别某同步第三方 SDK 内部是否做了阻塞 IO，因此线上仍需结合事件循环慢回调监控和 `py-spy` 兜底。

---

### 6. 前后端契约协作：如何利用 FastAPI OpenAPI Schema 自动生成前端 TypeScript 类型与请求 SDK？

**答案要点：**

核心结论：FastAPI 基于 Pydantic v2 自动输出标准 **OpenAPI 3.1 JSON Schema**，这是全栈团队实现 **“Single Source of Truth（单一数据源）”** 的核心红利——后端改完 Pydantic Schema 后，通过 CI 或一条 npm 命令即可自动生成前端 TypeScript 类型定义与强类型请求 SDK（如 `openapi-typescript` + `openapi-fetch` 或 `hey-api/openapi-ts`），彻底消灭手写接口文档和前后端字段拼写扯皮。

1. **端到端契约自动化链路**
   - **步骤 1（后端导出规范 Schema）**：不需启动真实数据库，编写一个轻量脚本直接从 `app.openapi()` 导出 `openapi.json`，并规范每个路由的 `operation_id`（避免默认生成超长丑陋的函数名）和明确的 `response_model`、`responses`（含 4xx/5xx 错误模型）。
   - **步骤 2（前端自动生成类型/SDK）**：
     - 轻量方案：`openapi-typescript` 生成 `schema.d.ts` + `openapi-fetch`（极小零依赖 fetch 封装，自动获得路径、参数、返回值全链路类型提示）。
     - 完整 SDK 方案：`@hey-api/openapi-ts`（原 `openapi-typescript-codegen` 继任者），可直接产出带 TanStack Query Hooks 或 Axios 封装的客户端函数。
   - **步骤 3（CI 契约校验闭环）**：后端 PR 变更接口时，CI 检测 `openapi.json` 是否发生 Breaking Change（用 `oasdiff` 检测删字段、改类型、加必填项），并在 Monorepo 中直接跑前端 `tsc --noEmit` 验证是否破坏前端编译。

2. **FastAPI 导出高质量 OpenAPI 的 4 个细节**
   - 自定义 `generate_unique_id_function`，将 `operationId` 简化为 `f"{route.tags[0]}_{route.name}"`，让前端生成的函数名简洁如 `ordersCreateOrder`。
   - 避免直接返回 `dict[str, Any]`，所有入参/出参必须有明确 Pydantic 模型。
   - 区分 `Input` 与 `Output` 模型，防止 `default` 字段在 OpenAPI 中被误判为非必填导致前端类型全是 `undefined`。
   - 对枚举使用 `StrEnum`（Python 3.11+），生成的 TS 类型是清晰的联合类型 `"PENDING" | "PAID"` 而非晦涩数字。

**代码：**

```python
# scripts/export_openapi.py（离线导出，无需连接 DB）
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.routing import APIRoute
from app.main import app


def custom_generate_unique_id(route: APIRoute) -> str:
    tag = route.tags[0] if route.tags else "default"
    return f"{tag}_{route.name}"


def export_schema(fastapi_app: FastAPI, output: Path) -> None:
    fastapi_app.router.generate_unique_id_function = custom_generate_unique_id
    schema = fastapi_app.openapi()
    output.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    export_schema(app, Path("../frontend/openapi.json"))
```

```typescript
// 前端：package.json 执行 npx openapi-typescript openapi.json -o src/api/schema.d.ts
import createClient from "openapi-fetch";
import type { paths } from "./api/schema";

const client = createClient<paths>({ baseUrl: "/api/v1" });

// 路径、请求体、响应体全部享受 100% 编译期类型检查与自动补全
const { data, error } = await client.POST("/orders", {
  body: { amount: 9900, sku_id: "SKU_001" },
});
```

**追问点：**
- 前后端不在同一个 Monorepo 里怎么同步 `openapi.json`？ → 后端在 CI 流水线把 `openapi.json` 发布为内部 npm 类型包（如 `@company/api-schema`）或上传到静态制品库/Git 子模块，前端通过更新包版本拉取最新契约。
- `Decimal` 或 `datetime` 字段在 FastAPI OpenAPI 3.1 中生成到 TS 会有什么坑？ → Pydantic v2 默认把 `Decimal` 序列化为 `number | string`（OpenAPI 3.1 `anyOf`），金额类字段建议在 Pydantic 中用整数分（`int`）或通过 `PlainSerializer` 明确规定返回 `string`，避免 JS 浮点数精度丢失。

---

### 7. 异常体系与全局错误处理：业务异常与系统异常如何分层？如何统一返回结构并保留排查上下文？

**答案要点：**

核心结论：把异常严格划分为 **可预期业务异常（Domain/Business Exception）**、**请求校验异常（Validation Exception）** 和 **不可预期系统异常（System/Unhandled Exception）** 三类；统一对外错误响应协议（推荐对齐 **RFC 9457 Problem Details** 或标准 `{code, message, detail, trace_id}`），做到 **对用户友好安全（绝不泄露堆栈和 SQL）、对开发定位精准（日志带完整堆栈与 `trace_id`）**。

1. **三类异常的差异化处理策略**

| 异常类型 | 典型例子 | HTTP 状态码 | 日志级别 | 返回给前端的内容 |
| :--- | :--- | :--- | :--- | :--- |
| **业务异常 (`AppError`)** | 余额不足、库存售罄、无权访问 | 400 / 403 / 404 / 409 / 422 | `INFO` / `WARNING`（不触发告警） | 明确业务错误码 + 可展示文案 + `trace_id` |
| **参数校验 (`RequestValidationError`)** | 缺必填字段、邮箱格式错 | 422 | `INFO` | 结构化字段级错误列表（供表单高亮） |
| **系统异常 (`Exception`)** | DB 连接断开、`ZeroDivisionError`、第三方 500 | 500 | `ERROR` + 完整 `exc_info` + 上报 Sentry | 通用脱敏文案“服务繁忙，请稍后重试” + `trace_id` |

2. **工程避坑要点**
   - **永远不要在路由或 Service 里写空 `except Exception: pass` 或吞掉异常返回 `None`**，否则上层无法区分“查无数据”和“数据库崩了”。
   - **保留异常链**：重新包装底层异常时必须用 `raise ExternalServiceError(...) from exc`，保留原始 `__cause__` 堆栈便于排查。
   - **区分 HTTP 状态码与业务码**：不要所有接口永远返回 HTTP 200 再靠 `body.code != 0` 判断——现代 RESTful + OpenAPI 生态（以及监控 Prometheus / Nginx 4xx/5xx 统计、前端 Retry 拦截器）严重依赖准确的 HTTP 状态码；可用 `HTTP 4xx/5xx` 表示错误大类，用语义化字符串 `code`（如 `"ORDER_ALREADY_PAID"`）表示细粒度业务分支。

**代码：**

```python
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import structlog

logger = structlog.get_logger()


class AppError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400, detail: dict | None = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.detail = detail or {}
        super().__init__(message)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        trace_id = getattr(request.state, "trace_id", "")
        logger.warning("business_error", code=exc.code, detail=exc.detail, trace_id=trace_id)
        return JSONResponse(
            status_code=exc.status_code,
            content={"code": exc.code, "message": exc.message, "detail": exc.detail, "trace_id": trace_id},
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        trace_id = getattr(request.state, "trace_id", "")
        errors = [{"field": ".".join(map(str, e["loc"])), "msg": e["msg"]} for e in exc.errors()]
        return JSONResponse(
            status_code=422,
            content={"code": "VALIDATION_ERROR", "message": "请求参数校验失败", "detail": errors, "trace_id": trace_id},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        trace_id = getattr(request.state, "trace_id", "")
        logger.exception("unhandled_exception", path=request.url.path, trace_id=trace_id)
        return JSONResponse(
            status_code=500,
            content={"code": "INTERNAL_ERROR", "message": "系统繁忙，请稍后再试", "trace_id": trace_id},
        )
```

**追问点：**
- 为什么 FastAPI 中自定义 `@app.exception_handler(Exception)` 有时候还是会被 Starlette 的 `ServerErrorMiddleware` 截胡导致不返回自定义 JSON 或丢失 CORS 头？ → Starlette 的 `ServerErrorMiddleware` 位于最外层（比 `CORSMiddleware` 更外层），若未捕获异常冲到最外层，响应会跳过 `CORSMiddleware`，前端浏览器就会看到误导性的 CORS 报错而不是 500。因此在 `Exception` 处理器中务必兜底返回 `JSONResponse`，并确保中间件注册顺序正确。
- 国际化（i18n）场景下错误文案由后端返回还是前端映射？ → 后端返回稳定的语义化 `code` + 模板参数 `detail`（如 `{"code": "MIN_AMOUNT", "detail": {"min": 100}}`）+ 兜底 `message`，前端优先按 `code` 做多语言映射，未知 `code` 降级展示 `message`。

---

### 8. 依赖注入（DI）工程化：FastAPI `Depends` 与 Service/Repository 组装的最佳实践，以及何时需要专用 DI 容器？

**答案要点：**

核心结论：对于 90% 的 FastAPI Web 服务，原生 **`Depends` + `Annotated` + `lifespan`（`app.state`）** 已经足够强大且内置请求级缓存（`use_cache=True`）和 `yield` 资源回收；只有当项目出现大量 **非 HTTP 入口**（如 Celery Worker、Kafka 消费者、定时任务、CLI）需要与 FastAPI 共享同一套复杂对象图组装时，才考虑引入轻量级专用 DI 容器（如 `dishka`、`punq` 或 `dependency-injector`）。

1. **FastAPI 原生 DI 的生命周期分层**
   - **应用级单例（Singleton）**：数据库连接池 `AsyncEngine`、Redis 连接池、共享 `httpx.AsyncClient`、ML 模型权重——在 `lifespan` 启动时创建并挂载到 `app.state`，停机时统一 `close`/`dispose`。
   - **请求级实例（Request-Scoped）**：`AsyncSession`、当前登录用户 `CurrentUser`、`Repository`、`Service`——通过 `Depends` 按请求组装；同一个请求内多次依赖同一个 `get_db`，FastAPI 默认开启 `use_cache=True`，保证整个请求链路共享同一个事务 Session。
2. **DI 组装链条设计技巧**
   - 用类型别名封装复杂依赖（如 `OrderServiceDep = Annotated[OrderService, Depends(get_order_service)]`），路由函数参数清爽到一眼看懂。
   - **绝对不要**在依赖函数内部每次新建 `httpx.AsyncClient()` 或 `create_async_engine()`，否则高并发下会瞬间打爆端口与文件描述符。
3. **何时引入专用 DI 容器（如 `dishka`）？**
   - FastAPI 的 `Depends` 只在 HTTP 请求路由上自动生效，在 Celery Task 或后台协程里无法自动解析嵌套 `Depends` 树；若核心 Service 既被 API 调、又被 MQ 消费者调，手工一层层 `new` 会非常繁琐，此时 `dishka`（2025~2026 Python 异步生态很火的现代 DI 库）能统一支持 FastAPI + Celery + Taskiq 的 `APP`/`REQUEST` 作用域管理。

**代码：**

```python
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated
import httpx
from fastapi import Depends, FastAPI, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # 应用级单例：启动创建，停机释放
    engine = create_async_engine("postgresql+asyncpg://user:pwd@db/app", pool_size=20)
    app.state.session_factory = async_sessionmaker(engine, expire_on_commit=False)
    app.state.http_client = httpx.AsyncClient(timeout=httpx.Timeout(5.0))
    try:
        yield
    finally:
        await app.state.http_client.aclose()
        await engine.dispose()


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    # 请求级作用域：自动回收 Session
    async with request.app.state.session_factory() as session:
        yield session


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


DBSessionDep = Annotated[AsyncSession, Depends(get_db)]
HttpClientDep = Annotated[httpx.AsyncClient, Depends(get_http_client)]
```

**追问点：**
- FastAPI 的 `yield` 依赖如果路由函数抛出了异常，清理代码（`yield` 之后）什么时候执行？ → FastAPI 0.106+ 起，若路由抛出异常，`yield` 之后的代码会在**异常处理与响应发送前**把异常 `throw` 进生成器；因此清理逻辑必须包在 `try ... finally` 中，如果需要在异常时回滚事务，应写 `except Exception: await session.rollback(); raise`。
- 如果一个路由里有两个依赖，都需要独立的事务（比如主业务失败了但审计日志必须落库）怎么办？ → 审计日志依赖使用 `Depends(get_audit_db, use_cache=False)`，显式关闭请求级缓存以获取独立的新 `AsyncSession`。

---

### 9. 代码重构与演进策略：单体 FastAPI 项目如何在不盲目拆微服务的前提下保持模块化（Modular Monolith）？

**答案要点：**

核心结论：对于 5~50 人研发团队，**模块化单体（Modular Monolith）** 的性价比远高于过早拆分微服务——既享有单体零网络延迟、本地强事务、简单部署与调试的红利，又通过强边界约束避免腐化成“大泥球（Big Ball of Mud）”，未来业务真正需要独立扩缩容时（如 AI 推理或高并发秒杀），可无痛“连根拔起”拆成独立服务。

1. **模块化单体的四大硬约束**
   - **独立业务模块目录**：每个领域（`billing/`、`orders/`、`users/`、`rag/`）是一个高内聚包，拥有自己的 `router.py`、`service.py`、`models.py`、`schemas.py`、`public.py`。
   - **严格封装（Public Facade）**：模块对外只暴露 `public.py`（公开契约函数 + DTO），严禁 `orders` 直接 `from app.domains.users.models import User` 或写 SQL 跨模块 `JOIN` 对方内部表。
   - **数据库逻辑隔离**：虽共享同一个 PostgreSQL/MySQL 实例，但按模块划分 Schema（或表前缀）且禁止跨模块外键强耦合，改表结构时影响面被严格锁死在模块内。
   - **异步模块间通信**：对于非强一致副作用（如“订单支付成功 → 发放积分 + 发站内信 + 更新搜索索引”），使用进程内事件总线或事务发件箱（Transactional Outbox）解耦，消灭模块间网状互相调用。
2. **何时真的该拆出独立微服务？**
   - 必须具备明确驱动力之一：**资源特征迥异**（如 GPU/高内存 AI 文档解析 vs 轻量 API 网关）、**并发量级差 100 倍**需要独立弹性伸缩、**技术栈异构**（如 Go 写高频网关 + Python 写 AI 编排）、或 **康威定律团队规模超过 50 人**并行发布冲突严重。

**代码：**

```text
# 模块化单体（Modular Monolith）推荐目录结构
src/app/
├── main.py                     # 仅装配 lifespan、中间件、各模块 Router
├── core/                       # 横切基础设施（config, logging, security, db, events）
├── domains/
│   ├── users/
│   │   ├── public.py           # 【唯一允许被其他模块导入的入口】get_user_brief(user_id)
│   │   ├── router.py
│   │   ├── service.py
│   │   ├── repository.py
│   │   ├── models.py
│   │   └── schemas.py
│   └── orders/
│       ├── public.py
│       ├── router.py
│       ├── service.py          # 只导入 users.public，不碰 users.models
│       └── ...
```

```ini
# .importlinter（在 CI 中机械强制模块边界，防止腐化）
[importlinter]
root_package = app

[importlinter:contract:modular-isolation]
name = Modules may only import other modules via public facade
type = independence
modules =
    app.domains.users.service
    app.domains.orders.service
    app.domains.billing.service
```

**追问点：**
- 禁止跨模块 `JOIN` 表后，列表页需要同时展示订单信息和下单人昵称怎么办？ → 有三种常见方案：① 查询订单后收集 `user_ids`，批量调用 `users.public.get_users_by_ids(ids)` 在内存中拼装（最常用，1+1 次查询无 N+1）；② 在订单表中适度冗余快照字段（如 `buyer_name_snapshot`）；③ 复杂报表走专用 CQRS 读视图或 ES 宽表。
- 模块化单体怎么平滑演进成微服务？ → 因为模块间本就通过 `public.py` 的异步接口 + DTO 通信，拆服务时只需把 `users/public.py` 的实现从“本地调用 Service”替换为“调用 `httpx` HTTP/gRPC 客户端”，调用方 `orders` 一行代码都不用改。

---

## 二、自动化测试与 `pytest` 深度实战

### 10. 后端测试金字塔：单元测试、集成测试、契约测试与端到端测试（E2E）如何分配投入比例？

**答案要点：**

核心结论：传统测试金字塔强调“70% 单测 + 20% 集成 + 10% E2E”，但在以 IO、SQL 查询、权限校验为主的 **FastAPI 业务后端**中，更推荐 **测试蜂巢（Testing Honeycomb）或务实金字塔**——把核心兵力放在 **纯逻辑单元测试（40%）+ 真实数据库 API 集成测试（45%）+ 契约测试（10%）+ 关键主链路 E2E（5%）**。

1. **四层测试定位与选型对比**

| 测试层级 | 验证对象 | 速度与成本 | 典型工具 | 核心价值 |
| :--- | :--- | :--- | :--- | :--- |
| **单元测试 (Unit)** | 纯算法、金额计算、状态机流转、权限规则、Pydantic 校验器 | 毫秒级 / 极低 | `pytest` | 穷举边界条件（`parametrize`），重构零恐惧 |
| **集成测试 (Integration)** | FastAPI 路由 → Service → 真实 SQL/Redis 交互（Mock 外部第三方） | 百毫秒级 / 中等 | `pytest-asyncio` + `httpx` + Testcontainers | 捕获 80% 线上真实故障（SQL 语法、索引唯一约束、事务、序列化） |
| **契约测试 (Contract)** | OpenAPI Schema、Webhook/MQ 消息体格式兼容性 | 毫秒级 / 低 | `oasdiff` / `schemathesis` / Pact | 防止前后端联调破坏性变更、发现边界输入 500 |
| **端到端测试 (E2E)** | 完整部署环境（前端 + 后端 + 沙箱支付）核心主流程 | 分钟级 / 极高且易脆弱 | Playwright + 冒烟脚本 | 上线前验收“登录 → 下单 → 支付”黄金路径 |

2. **为什么纯 CRUD 后端不能迷信“全部 Mock Repository 写单测”？**
   - 如果一个接口的核心逻辑就是“联合查询三张表并按状态聚合”，Mock 掉 Repository 只测了 Python 代码调用了 `mock_repo.list()`，结果线上 SQL 漏了一个 `WHERE deleted_at IS NULL` 直接全站事故。
   - **黄金法则**：**重算法/复杂状态机写高频单测，重数据库/HTTP 编排写高保真集成测试，外部不可控第三方（LLM/短信/支付）才做 Mock**。
   - 前端类比：等价于 Kent C. Dodds 提出的 **Testing Trophy（测试奖杯）**，核心精力投向 Testing Library 集成测试而非碎裂的浅渲染单测。

**代码：**

```ini
# pytest.ini / pyproject.toml：用自定义 marker 分层执行测试
# 开发时秒跑单测：pytest -m "unit"
# CI 合并前跑全量：pytest -m "unit or integration"
# 发布前跑冒烟：pytest -m "e2e"
```

```toml
# pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
markers = [
    "unit: 纯内存逻辑单元测试（无 DB/网络依赖）",
    "integration: 真实数据库/Redis 集成测试",
    "contract: OpenAPI 与外部协议契约测试",
    "e2e: 端到端冒烟测试",
]
```

**追问点：**
- 什么是 `Schemathesis` 基于属性的契约测试？它有什么奇效？ → 它直接读取 FastAPI 的 `openapi.json`，用 Hypothesis 自动生成几百组极端合法/非法边界输入（超长字符串、负数、空数组、特殊 Unicode）轰炸所有路由，能瞬间抓出大量未处理的 500 异常和响应不符合 `response_model` 的隐藏 Bug。
- 集成测试变慢（超过 5 分钟）拖累 CI 效率怎么优化？ → ① 使用 `pytest-xdist`（`pytest -n auto`）多进程并行执行，每个 worker 分配独立 schema/db；② 数据库建表用 `session` 级 Fixture，用例间用 Savepoint 回滚而非每次删库重建；③ PR 阶段只跑受影响模块+核心回归，夜间跑全量。

---

### ★ 11. `pytest` 核心机制：`fixture` 作用域（`function`/`class`/`module`/`session`）、`yield` 清理、`parametrize` 与 `conftest.py` 加载顺序？

**答案要点：**

核心结论：`pytest` 之所以统治 Python 测试生态，核心在于 **基于依赖注入的 `fixture` 生命周期管理** 与 **声明式参数化 `parametrize`**，彻底淘汰了 `unittest` 冗长的 `setUp`/`tearDown` 继承树。

1. **`fixture` 四大作用域与依赖约束**
   - `function`（默认）：每个测试函数执行一次，适合 `db_session`、测试用户、干净数据状态。
   - `class`：同一个测试类共享一次。
   - `module`：同一个 `.py` 测试文件共享一次。
   - `session`：整个 `pytest` 进程仅执行一次，适合启动 Testcontainers 容器、创建 `AsyncEngine` 与建表、加载大模型 Tokenizer。
   - **硬性规则**：高作用域（长生命周期）Fixture **不能** 依赖低作用域（短生命周期）Fixture（如 `session` fixture 不能请求 `function` fixture），否则直接报 `ScopeMismatch`。
2. **`yield` 资源清理机制（LIFO 栈顺序）**
   - `yield` 之前是 setup，返回的值注入给测试用例；`yield` 之后是 teardown，无论测试通过、失败还是抛异常都会保证执行（类似上下文管理器 `finally`）。
   - 多个 Fixture 组合时，按**后进先出（LIFO）**顺序清理；但注意：**如果 `yield` 之前的 setup 阶段自己就抛异常了，该 Fixture 的 `yield` 之后不会执行**，因此在复杂 setup 中需要显式 `try...finally` 保护已分配资源。
3. **`conftest.py` 层级查找与加载顺序**
   - 无需手动 `import`，`pytest` 会从根目录向下逐级加载 `conftest.py`（`tests/conftest.py` → `tests/api/conftest.py` → 当前测试文件）。
   - **就近覆盖原则**：子目录 `conftest.py` 或测试文件内定义的同名 Fixture 会覆盖父目录的同名 Fixture，且允许用 `autouse=True` 对该目录下所有用例自动生效（如自动重置 Redis 或清空缓存）。
4. **`@pytest.mark.parametrize` 最佳实践**
   - 将等价类与边界值（正常值、0、负数、超限、None）合并为数据驱动表格，配合 `pytest.param(..., id="readable_case_name")` 让失败报告一目了然。

**代码：**

```python
# tests/conftest.py
from collections.abc import AsyncIterator
import pytest
from app.core.pricing import calc_discount


@pytest.fixture(scope="session")
def app_config() -> dict[str, str]:
    # 整个测试会话仅初始化一次
    return {"env": "test"}


@pytest.fixture(scope="function")
def temp_order_context(app_config: dict[str, str]):
    # setup：构建测试上下文
    ctx = {"env": app_config["env"], "locks": ["lock_1"]}
    yield ctx
    # teardown：测试结束后无论成败必执行清理
    ctx["locks"].clear()


# tests/unit/test_pricing.py
@pytest.mark.parametrize(
    ("amount", "vip_level", "expected"),
    [
        pytest.param(100, 0, 100, id="normal_user_no_discount"),
        pytest.param(100, 1, 90, id="vip1_10_percent_off"),
        pytest.param(0, 2, 0, id="zero_amount_boundary"),
    ],
)
def test_calc_discount(amount: int, vip_level: int, expected: int) -> None:
    assert calc_discount(amount, vip_level) == expected
```

**追问点：**
- 什么时候需要用“工厂 Fixture（Fixture returning a factory function）”？ → 当单个测试用例需要创建多个不同属性的对象（例如一次创建 1 个管理员 + 2 个普通用户）时，普通 Fixture 只能返回一个对象，此时让 Fixture 返回一个内部创建函数 `make_user(role="admin")`，并把创建的对象登记到列表里在 `yield` 后统一清理。
- `pytest` 中同时叠加两个 `@pytest.mark.parametrize` 会发生什么？ → 会生成**笛卡尔积**组合（例如 3 种用户角色 × 4 种订单状态 = 自动运行 12 个用例），非常适合测试权限矩阵和状态机转换。

---

### ★ 12. FastAPI 异步接口测试实战：`pytest-asyncio` + `httpx.AsyncClient(ASGITransport)` 与 `dependency_overrides` 如何正确组合？

**答案要点：**

核心结论：2026 年测试异步 FastAPI 接口的黄金标准是 **`pytest-asyncio` + `httpx.AsyncClient(transport=ASGITransport(app=app))`**，而非官方早期教程里同步阻塞的 `TestClient`（`TestClient` 内部会另起子线程和新事件循环，容易与异步 SQLAlchemy `AsyncEngine` 冲突导致 `Future attached to a different loop` 报错）。

1. **为什么必须用 `ASGITransport`（`httpx >= 0.27` 规范）？**
   - 旧写法 `AsyncClient(app=app)` 在 `httpx 0.28` 已被彻底移除，必须显式传入 `transport=ASGITransport(app=app)`。
   - 它直接在当前测试的事件循环内以内存 ASGI 协议调用 FastAPI，**无真实网络 Socket 开销、极快、且与异步 DB Session 共享同一个 Event Loop**。
2. **注意：`ASGITransport` 默认不触发 `lifespan`！**
   - 这是一个极高频面试坑！直接用 `ASGITransport(app=app)` 不会自动执行 FastAPI 的 `lifespan` 启动/关闭钩子，导致依赖 `app.state.http_client` 的接口报 `AttributeError`。
   - 解决方案：要么使用 `asgi-lifespan` 库的 `LifespanManager(app)` 包裹，要么在测试 Fixture 中显式给 `app.state` 赋值并使用 `dependency_overrides` 注入测试依赖。
3. **`app.dependency_overrides` 精准替换依赖**
   - 无需侵入业务代码、无需脆弱的 `unittest.mock.patch` 路径字符串，直接把 `get_db`、`get_current_user`、`get_llm_client` 替换为测试版本。
   - **黄金防污染法则**：`yield` 后必须清理 `app.dependency_overrides.clear()`（或精确 `pop` 自己改动的键），否则一个用例的覆盖会泄漏并导致后续测试全部诡异通过或失败。

**代码：**

```python
# tests/conftest.py
from collections.abc import AsyncIterator
import httpx
import pytest
from httpx import ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user
from app.core.db import get_db
from app.main import app


@pytest.fixture
async def async_client(db_session: AsyncSession) -> AsyncIterator[httpx.AsyncClient]:
    # 1. 覆盖数据库会话与鉴权依赖（绕过真实 JWT 解析，直接注入测试用户）
    async def _override_get_db() -> AsyncIterator[AsyncSession]:
        yield db_session

    async def _override_user() -> CurrentUser:
        return CurrentUser(id=1001, tenant_id="t_demo", role="admin")

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_current_user] = _override_user

    # 2. 使用 ASGITransport 在同一事件循环中发起异步请求
    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client

    # 3. 务必清理覆盖，防止污染其他测试用例
    app.dependency_overrides.clear()


# tests/integration/test_orders_api.py
async def test_create_order_success(async_client: httpx.AsyncClient) -> None:
    resp = await async_client.post("/api/v1/orders", json={"sku_id": "SKU_1", "amount": 5000})
    assert resp.status_code == 201
    body = resp.json()
    assert body["amount"] == 5000
    assert body["status"] == "PENDING"
```

**追问点：**
- 什么时候仍然需要写“不覆盖 `get_current_user`”的测试？ → 鉴权中间件、JWT 过期、签名篡改、RBAC 权限拦截本身是核心安全逻辑，必须单独写一组端到端带上真实/伪造 `Authorization: Bearer <token>` 请求头的集成测试来验证 401/403 行为；只有测纯业务接口时才 override 鉴权提速。
- 测试 SSE（Server-Sent Events）流式接口时 `httpx.AsyncClient` 怎么写？ → 使用 `async with async_client.stream("POST", "/api/v1/chat/stream", json=...) as resp:`，通过 `async for line in resp.aiter_lines():` 逐行收集并断言每个 `data:` chunk 和结束标记 `[DONE]`。

---

### ★ 13. 数据库集成测试隔离方案：每个用例事务回滚（Savepoint）vs Testcontainers 临时库如何选择与实现？

**答案要点：**

核心结论：两者并非互斥，而是**互补的黄金组合**——用 **Testcontainers（或 Docker Compose 测试库）提供与生产 100% 同版本的真实数据库引擎**（严禁用 SQLite 替代 PostgreSQL/MySQL！），用 **嵌套事务 Savepoint 回滚** 实现每个用例毫秒级数据隔离。

1. **为什么绝对不要用内存 SQLite 替代生产 PostgreSQL/MySQL 做测试？**
   - 语法与行为差异巨大：SQLite 不支持 `JSONB`、`ARRAY`、`pgvector`、`SELECT ... FOR UPDATE` 行锁、部分唯一索引、MySQL 严格模式截断与 `ON DUPLICATE KEY UPDATE`，在 SQLite 上全绿的 SQL 上线照样崩。
2. **两种隔离方案深度对比**

| 维度 | 方案 A：外层事务 + Savepoint 回滚（推荐主力） | 方案 B：每个用例/模块 TRUNCATE 或独立库 |
| :--- | :--- | :--- |
| **执行速度** | 极快（单用例 5~20ms） | 较慢（DDL / TRUNCATE 锁开销大） |
| **隔离原理** | `connection.begin()` 开启外层大事务，业务里的 `session.commit()` 通过 `join_transaction_mode="create_savepoint"` 转为释放保存点；用例结束外层统一 `rollback()` | 用例结束后执行 `TRUNCATE TABLE ... RESTART IDENTITY CASCADE` |
| **局限性** | 业务代码如果另起独立连接（如 Celery 后台任务）看不到未提交外层事务的数据 | 无事务可见性限制，支持多连接并发测试（如测死锁、乐观锁冲突） |
| **最佳实践** | **95% 常规 API 集成测试默认使用** | **5% 涉及多连接并发锁/后台异步任务的用例单独标记使用 `TRUNCATE`** |

3. **SQLAlchemy 2.0 现代 Savepoint 写法亮点**
   - SQLAlchemy 2.0 新增了原生参数 `join_transaction_mode="create_savepoint"`，彻底替代了 1.x 时代晦涩繁琐的 `after_transaction_end` 事件监听器手写 `begin_nested()` 样板代码！

**代码：**

```python
# tests/conftest.py（SQLAlchemy 2.0 + Testcontainers 最佳实践）
from collections.abc import AsyncIterator, Iterator
import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from testcontainers.postgres import PostgresContainer
from app.core.db import Base


@pytest.fixture(scope="session")
def postgres_url() -> Iterator[str]:
    # 启动与生产一致版本的临时 PostgreSQL 容器，会话结束自动销毁
    with PostgresContainer("postgres:16-alpine") as pg:
        yield pg.get_connection_url().replace("psycopg2", "asyncpg")


@pytest.fixture(scope="session")
async def async_engine(postgres_url: str) -> AsyncIterator[AsyncEngine]:
    engine = create_async_engine(postgres_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture(scope="function")
async def db_session(async_engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    # 1. 打开单条连接并开启外层事务（永不真正提交）
    async with async_engine.connect() as conn:
        outer_tx = await conn.begin()
        # 2. SQLAlchemy 2.0 原生特性：业务代码调用 session.commit() 仅提交 Savepoint
        session = AsyncSession(
            bind=conn,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        try:
            yield session
        finally:
            await session.close()
            # 3. 测试结束一键回滚外层事务，毫秒级还原干净数据库
            await outer_tx.rollback()
```

**追问点：**
- 如果被测业务在接口中触发了 `BackgroundTasks` 或创建了第二条并发数据库连接去验证 `SELECT FOR UPDATE` 行锁，Savepoint 方案会有什么问题？ → 因为外层事务始终未真正 `COMMIT`，第二条连接在 `READ COMMITTED` 隔离级别下读不到第一条连接写入的测试数据；这类并发/多连接测试必须使用独立提交 + teardown `TRUNCATE` 清理。
- 用 `Base.metadata.create_all` 建表和跑真实 `alembic upgrade head` 有什么区别？ → `create_all` 快，但测不到 Alembic 迁移脚本里的错误（如约束命名、数据迁移脚本、PG 扩展创建）；建议日常用 `create_all` 提速，同时在 CI 里单独留一条用例验证 `alembic upgrade head` 和 `downgrade` 的完整性。

---

### ★ 14. Mock 与 Monkeypatch 实战：如何优雅屏蔽外部 HTTP、LLM API 与 Redis 依赖，避免“测了一堆 Mock 没测真逻辑”？

**答案要点：**

核心结论：Mock 的第一原则是 **“只在系统边界（进程外不可控依赖）Mock，绝不 Mock 自己内部层的私有方法”**。Mock 内部实现细节会导致测试极度脆弱（一重构就全红）且产生“Mock 测 Mock”的虚假安全感。

1. **不同外部依赖的 2026 最佳实践工具箱**

| 外部依赖类型 | 推荐替身策略 | 代表工具 / 写法 | 避坑提醒 |
| :--- | :--- | :--- | :--- |
| **外部 HTTP / REST API** | 网络协议层拦截（保留真实 `httpx` 序列化、超时、重试逻辑） | **`respx`**（专治 `httpx`） | 别直接 `patch` 业务方法，否则测不到超时/502 重试与 JSON 解析 Bug |
| **LLM / 大模型 API** | 自定义轻量 **Fake/Stub 实现 `Protocol`**，或 `respx` 回放录制的 SSE 流 | `Protocol` Fake + 录制 JSON/SSE | 必测流式中断、Token 超限、结构化输出解析失败回退 |
| **Redis** | 集成测试用真实 Redis 容器；单测用内存高仿真替换 | Testcontainers Redis / `fakeredis` | `fakeredis` 不完全支持复杂 Lua 脚本或 RediSearch，涉及 Lua 必跑真 Redis |
| **当前时间 / 环境变量 / 随机值** | 精准时间冻结与属性替换 | `freezegun` / `time-machine` / `pytest.monkeypatch` | 测订单超时、JWT 过期、限流窗口时严禁 `asyncio.sleep(5)`，用时间冻结毫秒完成 |

2. **`unittest.mock` (`AsyncMock`) vs `pytest.monkeypatch`**
   - **`monkeypatch`**：`pytest` 原生内置，适合临时改环境变量（`setenv`）、改模块属性（`setattr`）、改字典项（`setitem`），测试结束自动还原，比手写 `with patch(...)` 更简洁安全。
   - **`AsyncMock` + `autospec=True`**：当必须用 Mock 验证“是否以正确参数调用了一次外部推送”时，**务必加上 `spec=` 或 `autospec=True`**，否则目标函数改名或改参数签名后，普通 Mock 依然静默通过，制造假绿灯！

**代码：**

```python
import httpx
import pytest
import respx
from app.clients.payment import PaymentClient


@respx.mock
async def test_payment_client_retries_on_502() -> None:
    # 协议层拦截 httpx 请求：模拟第 1 次 502 网关错误，第 2 次成功
    route = respx.post("https://pay.example.com/v1/charge").mock(
        side_effect=[
            httpx.Response(502, json={"error": "bad gateway"}),
            httpx.Response(200, json={"tx_id": "tx_999", "status": "PAID"}),
        ]
    )

    async with httpx.AsyncClient() as http:
        client = PaymentClient(http=http, base_url="https://pay.example.com")
        result = await client.charge(order_id=101, amount=500)

    assert result.tx_id == "tx_999"
    assert route.call_count == 2  # 验证重试逻辑真实触发，且真实走了 JSON 反序列化


def test_env_override_with_monkeypatch(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FEATURE_RAG_V2", "true")
    # 测试结束 monkeypatch 自动恢复原环境变量，零泄漏
    ...
```

**追问点：**
- 为什么 `patch("module_a.func")` 经常失效，改了很多次才生效？ → 因为 Python `mock.patch` 必须遵循 **“Patch where it is looked up, not where it is defined”**（在**被导入使用的地方**打补丁，而不是在定义处）；如果 `service.py` 写了 `from utils import send_sms`，就必须 `patch("service.send_sms")` 而不是 `patch("utils.send_sms")`。优先使用依赖注入（DI）可彻底消灭这类路径补丁痛点。
- Mock、Stub、Fake、Spy 四种测试替身有什么区别？ → **Stub** 返回固定预设值；**Fake** 是轻量可工作实现（如内存版 `InMemoryOrderRepo`、`fakeredis`）；**Spy** 记录调用次数与参数同时可保留真实行为；**Mock** 预设调用期望并在最后校验行为交互（过度使用 Mock 易与实现紧耦合，推荐优先用 Fake + 协议拦截）。

---

### 15. `pytest` 异步测试避坑：`event_loop` 作用域冲突与 SQLAlchemy `AsyncEngine` 跨 Loop 报错如何彻底解决？

**答案要点：**

核心结论：Python 异步测试里排名第一的经典惨案就是 `RuntimeError: Task ... got Future ... attached to a different loop`。根因是 **`session` 级 Fixture（如 SQLAlchemy `AsyncEngine` 或 `redis.asyncio` 连接池）在 Loop A 创建了底层 Socket 连接，而后续每个 `async def test_xxx` 函数默认运行在全新销毁重建的 Loop B 中**，借用旧连接池里的连接立刻炸裂。

1. **`pytest-asyncio >= 0.23/0.24` 的现代根治方案（2026 标准写法）**
   - 废弃了早期手写 `event_loop` Fixture 的老套路（新版本已移除覆盖 `event_loop` Fixture），改为通过配置 **`asyncio_default_fixture_loop_scope`** 与 **`asyncio_default_test_loop_scope`** 统一对齐事件循环作用域！
   - 只要把两者都设为 `"session"`，整个测试会话中的所有 `async` Fixture 和 `async def test_*` 用例共享同一个事件循环，`AsyncEngine`、`redis.asyncio`、`httpx.AsyncClient` 彻底告别跨 Loop 报错。
2. **备选防御手段（当必须用 `NullPool` 时）**
   - 如果项目受历史插件限制无法统一为 `session` loop，可在测试专用引擎配置 `create_async_engine(url, poolclass=NullPool)`，每次操作完立即关闭物理连接不复用连接池，以略微增加建连开销为代价避免跨 Loop 复用连接。
3. **另一个高频异步测试坑：混用 `TestClient` 与 `async def test_*`**
   - Starlette 的同步 `TestClient` 内部使用 `anyio.BlockingPortal` 在后台线程开启独立事件循环，如果测试里既有 `async def` 查异步 DB、又用 `TestClient` 调接口，必然触发跨 Loop 冲突；**全异步 FastAPI 测试应统一使用 `httpx.AsyncClient(transport=ASGITransport(app=app))`**。

**代码：**

```toml
# pyproject.toml（pytest-asyncio >= 0.24 推荐配置）
[tool.pytest.ini_options]
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "session"
asyncio_default_test_loop_scope = "session"
```

```python
# 若某个特定测试模块需要隔离 loop，也可通过装饰器显式指定
import pytest


@pytest.mark.asyncio(loop_scope="session")
async def test_shared_session_loop(db_session) -> None:
    # 与 session 级 async_engine 处于同一事件循环，零跨 Loop 冲突
    result = await db_session.execute("SELECT 1")
    assert result.scalar_one() == 1
```

**追问点：**
- 全程共享一个 `session` 级 Event Loop 会导致测试用例之间互相污染吗？ → 不会直接污染业务数据（数据隔离由 Savepoint 回滚和 `dependency_overrides.clear()` 保证），但要注意清理自己在测试中手动 `asyncio.create_task()` 派生的野后台任务，否则可能延迟到下一个用例才抛异常。
- 为什么有时候单跑一个测试文件通过，全量跑 `pytest` 却报 `ConnectionDoesNotExistError` 或跨 Loop 错误？ → 典型原因是测试 A 的模块用了默认 `function` loop，而测试 B 引入了 `session` 级异步连接池 Fixture，执行顺序不同导致连接池绑定在了已经被关闭的旧 Loop 上；在 `pyproject.toml` 全局统一 `loop_scope = "session"` 即可根除。

---

### 16. 契约测试与 OpenAPI Schema 回归防护：如何防止后端改字段悄悄破坏前端页面？

**答案要点：**

核心结论：前后端联调中最痛苦的事故是“后端顺手把 `user_name` 改成 `username` 或把可选字段改成必填，后端自己单测全绿，前端上线后白屏”。解法是在 CI 中把 **OpenAPI Schema 快照对比（`oasdiff`）+ 消费者驱动契约（Schema Breaking Check）+ 自动化模糊测试（`Schemathesis`）** 纳入必过卡点。

1. **三道防破坏性变更防线**
   - **防线 1：快照比对 + Breaking Change 自动门禁**
     - 仓库中维护一份基线 `openapi.baseline.json`（或直接从 `main` 分支实时导出）。
     - 每次 PR 运行 `oasdiff breaking base.json head.json`，自动识别所有**破坏性变更**：删除接口路径、删除响应字段、修改字段类型、将请求可选参数改为必填、收紧枚举值范围。发现破坏性变更直接标红阻断，除非显式打上 `breaking-change-approved` 标签或升级 `/api/v2/`。
   - **防线 2：响应模型严格验证（防止接口“文档说一套，返回另一套”）**
     - FastAPI 路由显式声明 `response_model=OrderOut`，并在测试中校验返回的 JSON 与 OpenAPI Schema 一致，避免路由里直接返回 `JSONResponse(content={...})` 绕过 Pydantic 响应校验。
   - **防线 3：基于 OpenAPI 的属性模糊测试（`Schemathesis`）**
     - 自动遍历所有端点构造边界请求，验证三个核心不变量：① 永不返回未捕获 500；② 响应状态码与 Body 结构 100% 符合 OpenAPI 定义；③ 不接受非法畸形类型通过校验。

**代码：**

```python
# tests/contract/test_openapi_contract.py
import json
from pathlib import Path
from app.main import app


def test_openapi_schema_has_no_unintended_drift() -> None:
    """确保接口契约变更必须同步更新受控快照文件，经过 Code Review"""
    current_schema = app.openapi()
    baseline_path = Path("docs/openapi.snapshot.json")
    baseline_schema = json.loads(baseline_path.read_text(encoding="utf-8"))
    assert current_schema == baseline_schema, (
        "检测到 OpenAPI 契约发生变化！若为预期变更，请运行 `uv run python scripts/export_openapi.py` "
        "更新快照并通知前端同步生成 TypeScript 类型。"
    )
```

```bash
# CI 流水线中使用 oasdiff 检测破坏性接口变更（退出码非 0 即拦截 PR）
oasdiff breaking origin_main_openapi.json current_pr_openapi.json --fail-on ERR
```

**追问点：**
- 如果业务确实需要重命名一个高频字段（如 `price` → `amount_cents`），如何实现零停机平滑迁移？ → 采用 **Expand-and-Contract（先扩后缩）模式**：第 1 阶段同时返回 `price` 与 `amount_cents`（标注 `deprecated=True`）；第 2 阶段通知前端和移动端升级到新字段并通过埋点/日志确认旧字段调用量降为 0；第 3 阶段再安全下线旧字段。
- 除了 HTTP OpenAPI，后端的 Kafka/RabbitMQ/Celery 消息体怎么防契约破坏？ → 用共享的 Pydantic v2 模型定义事件 Schema（带 `schema_version` 字段），导出 JSON Schema 纳入版本化契约测试，消费者遵循“宽容读取原则”（`extra="ignore"` 忽略新增未知字段），确保先发生产者还是先发消费者都不会反序列化崩溃。

---

### 17. 工厂模式造测试数据：`factory_boy` / `polyfactory` 与 Faker 如何替代臃肿的静态 JSON Fixture？

**答案要点：**

核心结论：随着业务表膨胀到几十个字段，手写静态 SQL/JSON Fixture 会迅速变成维护噩梦（加一个非空字段就要改 50 个测试文件）。引入 **测试数据工厂（`polyfactory` 专攻 Pydantic/Dataclass，`factory_boy` 专攻 ORM + `Faker`）**，做到 **“默认字段自动合法生成，每个用例只显式声明自己关心的 1~2 个关键属性”**，大幅提升测试可读性与抗变更能力。

1. **为什么工厂模式完胜静态 Fixture / 硬编码 Dict？**
   - **意图极度清晰**：`user = await make_user(status="BANNED")` 一眼看出这个测试只关心“被封禁用户”，而不会被无关的 `email`、`phone`、`created_at` 噪音淹没。
   - **抗模型演进**：`User` 表新增一个 `country_code` 非空字段，只需在工厂类里加一行默认值，全部 200 个老测试无需修改。
   - **唯一性天然安全**：借助 `Faker` 和 `Sequence` 自动生成不冲突的邮箱、订单号、手机号，多线程/并发跑测试绝不会撞唯一索引。
2. **2026 Python 生态选型推荐**
   - **Pydantic v2 Schema / DTO 造数**：首选 **`polyfactory`**（Litestar 团队出品，原生深度支持 Pydantic v2 字段约束如 `ge=1`、`EmailStr`、`Literal`）。
   - **SQLAlchemy 2.0 异步 ORM 造数**：用轻量异步 `pytest` 工厂 Fixture（结合 `Faker`）或 `factory_boy` 构建模型实例后统一 `session.add` + `flush`，简洁直观且无同步/异步桥接心智负担。

**代码：**

```python
# tests/factories.py
from faker import Faker
from polyfactory.factories.pydantic_factory import ModelFactory
from sqlalchemy.ext.asyncio import AsyncSession
from app.domains.orders.model import Order
from app.domains.orders.schema import OrderCreate

fake = Faker("zh_CN")


# 1. Pydantic v2 请求体自动工厂（严格遵守 Field 校验约束）
class OrderCreateFactory(ModelFactory[OrderCreate]):
    __model__ = OrderCreate


# 2. SQLAlchemy 2.0 异步 ORM 轻量工厂 Fixture
def build_order_factory(session: AsyncSession):
    async def _create_order(**overrides) -> Order:
        defaults = {
            "order_no": fake.unique.bothify("ORD########"),
            "user_id": 1001,
            "amount": 9900,
            "status": "PENDING",
        }
        defaults.update(overrides)
        order = Order(**defaults)
        session.add(order)
        await session.flush()
        return order

    return _create_order


# 用例中只需聚焦核心差异字段，干净利落
async def test_cancel_paid_order_forbidden(order_factory, order_service) -> None:
    paid_order = await order_factory(status="PAID")
    with pytest.raises(BusinessError, match="已支付订单不可直接取消"):
        await order_service.cancel(paid_order.id)
```

**追问点：**
- 使用 `Faker` 生成随机数据时，万一某次 CI 因为随机生成的特殊字符偶现失败，怎么复现？ → 在 CI 启动测试前固定随机种子（`Faker.seed(seed)`）并在日志打印本次 seed，或配合 `pytest-randomly` 记录随机顺序种子，本地传 `--randomly-seed=xxx` 100% 稳定复现。
- 如果 `Order` 强外键依赖 `User`，`User` 又依赖 `Tenant`，造一个订单要写三层工厂调用太啰嗦怎么办？ → 在 `order_factory` 中支持“缺省自动级联创建依赖对象”：若调用方未传 `user_id`，工厂内部自动调用 `await user_factory()` 拿到合法 `user.id` 并填入，保持用例一行造数。

---

### 18. 测试覆盖率指标怎么看？行覆盖率、分支覆盖率与变异测试如何指导写高价值测试？

**答案要点：**

核心结论：测试覆盖率是 **“发现未测试盲区的体检仪，而不是拿来考核 KPI 的终点线”**。盲目追求 100% 行覆盖率只会催生大量“只跑代码不做断言”的垃圾测试；高成熟度团队关注 **分支覆盖率（Branch Coverage）+ 核心域高覆盖（85%+）+ 增量 Diff 覆盖率 + 变异测试（Mutation Testing）**。

1. **三层覆盖率指标深度对比**

| 指标维度 | 衡量内容 | 盲区与局限 | 实战建议 |
| :--- | :--- | :--- | :--- |
| **行覆盖率 (Line)** | 这行代码是否至少被执行过一次 | 无法发现 `if cond:` 只测了 True 没测 False；甚至没写 `assert` 也能刷到 100% | 基础底线指标，不可单独迷信 |
| **分支覆盖率 (Branch)** | 每个条件分支的 True / False 路径是否都走到 | 仍无法验证断言是否足够严格 | **`pytest --cov-branch` 必开**，核心 Service 建议 ≥ 80% |
| **变异测试 (Mutation)** | 工具故意篡改源码（把 `>` 改成 `>=`、`and` 改成 `or`），看测试能否抓出“变异体” | 运行耗时较长 | 用 `mutmut` 定期跑在计费/风控/权限等最核心模块，检验断言含金量 |

2. **高价值测试的 4 条黄金准则**
   - **关注增量覆盖率（Diff Coverage）**：老项目全仓覆盖率只有 35% 没关系，CI 用 `diff-cover` 卡死“本次 PR 新增与修改代码分支覆盖率 ≥ 85%”，让代码库持续向好。
   - **排除无意义噪音文件**：在 `pyproject.toml` 排除 `alembic/versions/*`、`if TYPE_CHECKING:`、`pragma: no cover` 防御性不可达分支。
   - **按业务风险分层设定目标**：资金/权限/状态机核心域 90%+，普通后台 CRUD 70%+，纯胶水启动文件不强求。
   - **每发现一个线上 Bug，必须先补一条能稳定复现该 Bug 的回归测试，再改代码让它变绿**（防止同类事故反复回归）。

**代码：**

```toml
# pyproject.toml：启用分支覆盖率并过滤噪音代码
[tool.coverage.run]
branch = true
source = ["src/app"]
omit = ["*/migrations/*", "*/__main__.py"]

[tool.coverage.report]
fail_under = 80
show_missing = true
exclude_also = [
    "if TYPE_CHECKING:",
    "raise NotImplementedError",
    "@overload",
    "\\.\\.\\.",
]
```

```bash
# 本地/CI 运行带分支覆盖率的测试并检查 PR 增量覆盖率
uv run pytest --cov --cov-report=xml --cov-report=term-missing
uv run diff-cover coverage.xml --compare-branch=origin/main --fail-under=85
```

**追问点：**
- 为什么有时候覆盖率高达 95%，上线还是出了严重逻辑 Bug？ → 常见三大原因：① **弱断言**（只断言 `status_code == 200`，没校验数据库实际落库状态和返回金额）；② **过度 Mock**（Mock 掉了真正会出错的 SQL/外部协议）；③ **需求遗漏分支**（代码里压根没写处理并发重入或空列表的分支，覆盖率工具测不到“没写出来的代码”）。
- 面试被问“你们团队单测覆盖率要求多少？”怎么回答显专业？ → 避免机械报数字，回答“我们分风险等级并结合 Diff 覆盖率治理：不盲目要求全仓 100% 写无意义 getter 测试，而是开启分支覆盖率，要求核心交易/权限模块 ≥ 85%、PR 新增代码增量覆盖率 ≥ 85%，并配合 OpenAPI 契约测试与线上 Bug 回归用例机制，把投入放在防回归 ROI 最高的地方”。

---

## 本模块速记清单

1. **单向五层架构**：`Router → Service → Repository → Model` 严格单向依赖，事务边界放在 Service/UoW，跨领域用 `Protocol` 或模块 `public.py` 门面解耦，杜绝循环导入。
2. **配置 Fail-Fast**：用 `pydantic-settings` + `env_nested_delimiter="__"` 分组加载环境配置，`SecretStr` 防日志泄密，生产缺失关键配置在启动第 1 秒即报错退出。
3. **包管理选 `uv`**：Rust 驱动快 10~100x，严格遵守 PEP 621/735，`pyproject.toml` 声明范围 + `uv.lock` 锁哈希，生产统一 `uv sync --frozen --no-dev` 实现确定性构建。
4. **静态类型与门禁**：`Protocol` + PEP 695 泛型 + `Annotated` 提升可读性；`ruff`（必开 `ASYNC`/`B`/`S` 规则）+ `pyright` + `pre-commit` + CI 组成三层代码质量门禁。
5. **前后端契约单一数据源**：从 FastAPI 离线导出 `openapi.json`，用 `openapi-typescript` / `openapi-fetch` 自动生成前端强类型 SDK，CI 用 `oasdiff` 阻断破坏性字段变更。
6. **异步接口测试黄金组合**：`pytest-asyncio` + `httpx.AsyncClient(transport=ASGITransport(app=app))` + `app.dependency_overrides`（`yield` 后必 `clear()`），全量对齐 `loop_scope = "session"` 根治跨 Loop 报错。
7. **数据库测试隔离**：绝不用 SQLite 代替 PG/MySQL；用 **Testcontainers 真库 + SQLAlchemy 2.0 `join_transaction_mode="create_savepoint"`** 实现高保真且毫秒级的用例级事务回滚隔离。
8. **Mock 边界原则**：只在进程外边界 Mock（`respx` 拦截 `httpx` 保留真实协议层、Fake 实现 LLM `Protocol`、`freezegun` 冻结时间），绝不 Mock 自身内部私有方法导致“Mock 测 Mock”。
9. **高价值覆盖率治理**：开启 `--cov-branch` 分支覆盖率 + `diff-cover` 卡死增量覆盖率 ≥ 85%，核心模块辅以变异测试，线上每修一个 Bug 先补回归测试。
