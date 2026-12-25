# Django / Flask 高频考点与 Web 框架选型

本模块聚焦 Python 三大主流 Web 框架（FastAPI、Django、Flask）的架构对比、底层运行原理、工程避坑与技术选型决策，帮助以 FastAPI 为主线或从前端向全栈进阶的开发者从容应对中高级后端面试中的框架原理与架构对比拷问。

## 目录

- **一、三大框架全景对比与选型**
  - ★ 1. FastAPI vs Django vs Flask 核心架构、性能与生态全景对比
  - ★ 2. 不同业务场景下如何做 Python Web 框架选型？
  - 3. 为什么前端转全栈或 AI 大模型项目首选 FastAPI？
- **二、Flask 核心原理与高频面试题**
  - 4. Flask 微内核设计与 Werkzeug、Jinja2 底层协作原理
  - ★ 5. Flask 应用上下文与请求上下文原理（LocalProxy 与 ContextVar 隔离机制）
  - ★ 6. Flask Blueprint 蓝图与工厂模式 create_app 的工程实践
  - 7. Flask 请求生命周期钩子（before_request / after_request / teardown_request）执行顺序与异常处理
  - ★ 8. Flask 异步支持局限性与 WSGI 同步并发模型（Gunicorn Worker 选型）
  - 9. Flask 扩展生态与常见性能/内存泄漏避坑指南
- **三、Django 核心架构与 DRF 高频考点**
  - 10. Django MTV 架构与传统 MVC 架构的区别与演进
  - ★ 11. Django 请求处理全链路与中间件（Middleware）洋葱模型执行顺序
  - ★ 12. Django ORM 核心特性：QuerySet 惰性求值、缓存机制与 F / Q 对象
  - ★ 13. Django ORM 中 select_related 与 prefetch_related 如何彻底解决 N+1 查询？
  - 14. Django Signal 信号机制原理与生产环境隐式耦合避坑
  - 15. Django Admin 底层原理、定制性能优化与 Migrations 迁移机制
  - ★ 16. DRF（Django REST Framework）核心组件：Serializer、APIView、ViewSet 与认证权限限流
  - 17. DRF 序列化器性能瓶颈排查与高频优化技巧
  - 18. Django Channels 原理与 Django 5.x 异步视图（Async Views / Async ORM）现状
  - 19. Django 常见安全防护机制（CSRF、XSS、SQL 注入、Clickjacking）
  - 20. 从 Django / Flask 渐进迁移或混合挂载 FastAPI 的生产实践
- **本模块速记清单**

---

## 一、三大框架全景对比与选型

### ★ 1. FastAPI vs Django vs Flask 核心架构、性能与生态全景对比

**答案要点：**

核心结论：**Django 是“大而全”的企业级全栈重框架，Flask 是“微内核+自由拼装”的传统同步微框架，FastAPI 是“ASGI 异步原生 + 类型驱动 + 自动文档”的现代 API 框架。**

三者在协议层、编程范式、校验体系与性能上的核心对比：

| 维度 | FastAPI | Django (+ DRF) | Flask |
| --- | --- | --- | --- |
| **设计哲学** | 类型提示驱动、现代异步 API 优先 | Batteries-included（开箱即用、约定大于配置） | Microframework（微内核，按需拼装扩展） |
| **底层协议** | **ASGI 原生**（基于 Starlette + Uvicorn） | WSGI 为主，Django 4/5 逐步补齐 ASGI | WSGI 为主（Flask 2.0+ 支持有限异步） |
| **数据校验与序列化** | **Pydantic v2**（Rust 核心，极速校验+自动 OpenAPI） | Django Form / DRF Serializer（纯 Python，较重） | 无内置，需自行集成 Marshmallow / Pydantic |
| **内置 ORM / Admin** | 无（推荐 SQLAlchemy 2.0 异步 / Tortoise / SQLModel） | **内置强耦合 ORM + Admin 后台 + Auth + Migrations** | 无（常用 Flask-SQLAlchemy） |
| **依赖注入（DI）** | 原生声明式 `Depends()`，解耦极佳 | 无原生 DI，依赖中间件/类继承/Mixin | 无原生 DI，依赖全局代理 `g` / `current_app` |
| **I/O 密集并发吞吐** | **高**（单进程协程高并发，极适合 SSE / WebSocket / LLM） | 中等（ORM 异步生态仍在完善，DRF 基本为同步） | 偏低（受限于 WSGI 线程/进程模型，需靠 Gevent 补救） |
| **前端类比** | 类似 **NestJS / Hono + Zod + tRPC**（强类型、现代异步） | 类似 **Next.js 全家桶 + Prisma + Refine Admin** | 类似 **Express.js**（极简核心 + 中间件自由拼装） |

补充核心认知：
1. **性能差距来源**：FastAPI 快并非因为 Python 解释器变快了，而是两点叠加——底层 Starlette + `uvicorn`/`uvloop` 提供了非阻塞异步事件循环（在数据库、Redis、第三方 HTTP、大模型流式 I/O 等待时不阻塞工作线程），加上 Pydantic v2 底层由 Rust 编写，序列化/反序列化比 DRF Serializer 快一个数量级。
2. **生态成熟度**：Django 在传统中后台管理系统、内容管理、权限 RBAC 体系上沉淀最深；Flask 在老牌微服务、轻量脚本服务、传统企业遗留系统中存量极大；FastAPI 则是 2024~2026 年新建微服务、BFF 网关与 AI 工程服务层的绝对主流。

**代码：**

```python
# 同一个“创建用户并返回校验后数据”接口，对比 FastAPI 与 Flask 写法差异

# === FastAPI（类型即校验 + 自动生成 OpenAPI 文档 + 原生异步）===
from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field

app = FastAPI()

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=32)
    email: EmailStr

@app.post("/users", status_code=201)
async def create_user(payload: UserCreate) -> dict:
    # payload 已通过 Rust 编写的 pydantic-core 校验
    return {"id": 1001, "name": payload.name, "email": payload.email}


# === Flask（需手动解析 JSON 并引入第三方库做校验）===
from flask import Flask, jsonify, request
from pydantic import ValidationError

flask_app = Flask(__name__)

@flask_app.post("/users")
def flask_create_user():
    try:
        payload = UserCreate.model_validate(request.get_json(silent=True) or {})
    except ValidationError as exc:
        return jsonify({"detail": exc.errors()}), 422
    return jsonify({"id": 1001, "name": payload.name, "email": payload.email}), 201
```

**追问点：**
- CPU 密集型场景下 FastAPI 还比 Flask / Django 快吗？ → 不会。三者都运行在 CPython 下，受 GIL（全局解释器锁）限制，纯 CPU 计算无法靠 `async/await` 加速，反而协程调度会带来微小开销；CPU 密集任务应交给多进程池、Celery Worker 或 Rust/C++ 扩展。
- 既然 FastAPI 性能好、文档自动生成，为什么很多大厂内部中后台还是选 Django？ → 因为中后台的核心矛盾不是 QPS，而是**研发人效与规范统一**。Django 自带 Admin、标准化的 Migrations、成熟的 DRF 权限/分页/过滤体系，团队成员无需纠结目录结构和组件选型，一周即可交付完整 CRUD 后台。

---

### ★ 2. 不同业务场景下如何做 Python Web 框架选型？

**答案要点：**

面试中回答选型题切忌“无脑吹某一个框架”，正确的高分答题框架是：**先看业务特征（I/O 模型、交付周期、团队规模、历史包袱），再给出分层选型矩阵与边界条件。**

1. **首选 FastAPI 的场景**：
   - **高并发 I/O 密集型 API / BFF 聚合层**：需要同时请求多个下游微服务、Redis、对象存储或外部 API，利用 `asyncio.gather` 并行聚合。
   - **AI / LLM 服务端应用**：流式响应（SSE / WebSocket）、Agent 工具调用编排、长连接超时控制，FastAPI + `httpx` 异步天然契合。
   - **前后端严格契约协作**：需要自动输出 OpenAPI 3.1 Schema，配合前端 `openapi-typescript` 自动生成 TS 类型与请求 SDK。
2. **首选 Django (+ DRF) 的场景**：
   - **快速交付的运营中后台 / ERP / CMS / SaaS 核心业务**：自带 Admin 可直接给运营用，Django ORM + Migrations 对复杂关系型建模和团队协作极其友好。
   - **中大型多人协作团队**：强约束的目录规范与成熟插件（`django-allauth`、`django-filter`、`django-guardian`），避免每个开发者写出一套不同风格的代码。
3. **首选 Flask 的场景**：
   - **超轻量级内部工具、Webhook 转发器、算法推理薄包装层（单文件几十行代码）**。
   - **高度定制化的遗留系统维护或极简服务端渲染（Jinja2）**：不需要 ORM 和 Admin，且团队完全熟悉 WSGI 同步生态。
4. **混合架构实践（2026 常见生产形态）**：
   - 很多成熟公司采用 **“Django 管后台配置与核心数据模型 + FastAPI 扛高并发前台接口与 AI 推理网关”** 的双框架组合，两者共享同一份数据库/Redis 缓存契约。

**代码：**

```text
【Python Web 框架选型决策树】

业务需求输入
  ├── 是否需要快速交付运营后台 / 复杂权限 / 强规范团队协作？
  │     ├── 是 ──▶ 核心业务选 Django + DRF（若含高并发流式 AI 接口，独立拆 FastAPI 子服务）
  │     └── 否 ──▶ 继续评估
  ├── 是否涉及 AI 流式输出(SSE/WS)、高并发聚合 I/O、前后端 OpenAPI 契约驱动？
  │     ├── 是 ──▶ 首选 FastAPI + Pydantic v2 + SQLAlchemy 2.0 (Async)
  │     └── 否 ──▶ 继续评估
  └── 是否为极简内部脚本服务、传统 WSGI 同步存量改造？
        ├── 是 ──▶ 可选 Flask（或直接用 FastAPI 统一技术栈降低维护成本）
        └── 否 ──▶ 默认优先 FastAPI（2026 新项目综合心智与招聘成本最优）
```

**追问点：**
- 如果团队里全是传统同步代码经验的开发者，强上 FastAPI 会踩什么坑？ → 最大坑是**在 `async def` 路由中误用同步阻塞库**（如 `requests`、同步 `pymysql`、`time.sleep`），这会直接卡死整个事件循环，并发性能反而比 WSGI 多线程更差。应对方案是要么严格审查全链路异步化，要么将同步接口定义为普通 `def` 让 FastAPI 自动放入线程池执行。
- FastAPI 没有官方 Admin，如果要做运营后台怎么解决？ → 两种主流方案：一是前端用 Vue/React + Arco/AntD 配合 FastAPI 自动生成的 OpenAPI 快速出中后台（适合有前端能力的团队）；二是接入 `SQLAdmin` 或 `FastAPI-Admin` 生成轻量数据管理界面。

---

### 3. 为什么前端转全栈或 AI 大模型项目首选 FastAPI？

**答案要点：**

这道题既考察对 FastAPI 核心特性的理解，也考察候选人将前端工程化思维迁移到后端的认知深度。核心原因有 4 点：

1. **类型系统与契约驱动心智完全对齐 TypeScript**：
   - 前端习惯了 TypeScript + Zod 做编译期提示与运行时校验；FastAPI 基于 Python Type Hints + Pydantic v2，写法与 TS/Zod 高度一致，且能自动生成 `openapi.json`，前端可用 `openapi-typescript` / `orval` 一键生成强类型 API Client，彻底消灭手写接口文档与联调扯皮。
2. **原生 `async/await` 事件循环与 Node.js 心智同源**：
   - 前端开发者对单线程事件循环（Event Loop）、微任务/协程并发、`Promise.all`（对应 Python 的 `asyncio.gather`）有着天然直觉，上手 FastAPI 异步编程远比理解 WSGI 多进程/线程锁更容易。
3. **AI 大模型工程生态的事实标准**：
   - 2026 年几乎所有主流 AI 框架（OpenAI Python SDK、Anthropic SDK、LangGraph、LlamaIndex、vLLM Server、MCP Server）都以 **Python + Pydantic v2 + AsyncIO** 为一等公民。大模型响应动辄 5~60 秒且以 **SSE（Server-Sent Events）流式输出**为主，传统同步 WSGI Worker 很快会被长连接占满打死，而 FastAPI 的 `StreamingResponse` + ASGI 单进程可轻松维持数千个并发 SSE 流。
4. **声明式依赖注入与低样板代码**：
   - `Depends()` 可以像 React Hooks / Vue Composables 一样组合鉴权、数据库连接、分页参数与限流逻辑，复用清晰且极易编写单元测试（`app.dependency_overrides`）。

**代码：**

```python
# FastAPI 实现 AI 大模型 SSE 流式响应 + 依赖注入鉴权（前端最熟悉的现代写法）
import asyncio
from collections.abc import AsyncGenerator
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse

app = FastAPI()

async def verify_token(authorization: str = Header(...)) -> str:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token")
    return authorization.removeprefix("Bearer ")

async def llm_token_stream(prompt: str) -> AsyncGenerator[str, None]:
    # 模拟异步流式生成 Token（生产中替换为 AsyncOpenAI stream=True）
    chunks = ["FastAPI ", "天然适合 ", "AI ", "流式服务。"]
    for chunk in chunks:
        await asyncio.sleep(0.1)
        yield f"data: {chunk}\n\n"
    yield "data: [DONE]\n\n"

@app.post("/chat/stream")
async def chat_stream(prompt: str, user_token: str = Depends(verify_token)):
    return StreamingResponse(
        llm_token_stream(prompt),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
```

**追问点：**
- 为什么代码里 SSE 响应头专门加了 `X-Accel-Buffering: no`？ → 当 FastAPI 部署在 Nginx 反向代理之后，Nginx 默认会开启响应缓冲（`proxy_buffering on`），会把小块 SSE 数据攒满缓冲区才一起吐给前端，导致“打字机效果”变成卡顿后一次性刷出；加该响应头可通知 Nginx 关闭当前响应的缓冲，实现逐 Token 实时推送。
- 客户端在 SSE 生成中途断开连接，FastAPI 后端如何感知并及时终止大模型推理省钱？ → 在异步生成器中定期检查 `await request.is_disconnected()`，或捕获 ASGI 连接取消抛出的 `asyncio.CancelledError`（在 `try...finally` 中关闭上游 LLM HTTP 流），避免后端白白消耗 Token。

---

## 二、Flask 核心原理与高频面试题

### 4. Flask 微内核设计与 Werkzeug、Jinja2 底层协作原理

**答案要点：**

核心结论：**Flask 本身并不是从零造轮子，而是“胶水型微内核”——它把最核心的两大基础设施外包给了同作者（Armin Ronacher / Pallets 团队）的两个独立库：Werkzeug 负责 WSGI 路由与 HTTP 封装，Jinja2 负责模板渲染，Flask 核心源码仅聚焦于上下文管理、蓝图组织与扩展机制。**

1. **Werkzeug 的职责（底层引擎）**：
   - 实现 **WSGI（PEP 3333）协议适配**：把原生 `environ` 字典和 `start_response` 回调封装成易用的 `Request` 和 `Response` 对象。
   - **URL 路由匹配（`werkzeug.routing.Map` / `Rule`）**：把 `@app.route("/users/<int:uid>")` 编译成正则匹配树，路由解析完成后定位到 `endpoint` 字符串，再由 Flask 通过 `app.view_functions[endpoint]` 找到真正的视图函数。
   - **开发调试器与安全工具**：提供交互式报错堆栈、热重载、密码哈希工具与安全文件名处理。
2. **Jinja2 的职责（视图渲染）**：
   - 提供模板继承（`extends`/`block`）、宏（`macro`）以及默认开启的 HTML 自动转义（防 XSS）。
3. **Flask 核心层的职责**：
   - 实现 `Flask.__call__(self, environ, start_response)` 作为 WSGI 可调用入口，转发给 `self.wsgi_app()`。
   - 维护应用上下文（AppContext）与请求上下文（RequestContext），让视图函数无需显式传参就能直接使用 `request`、`session`、`current_app`、`g`。
   - 提供 Blueprint 蓝图与钩子机制，支撑项目模块化与第三方插件接入。

前端类比：就像 **Vite 的底层打包和转译外包给了 Rollup / esbuild，自身聚焦于插件体系与开发服务器编排**。

**代码：**

```python
# 简化版剖析：Flask 收到一个 WSGI 请求后的核心调用链
class MiniFlask:
    def __call__(self, environ, start_response):
        # 1. WSGI 服务器（如 Gunicorn）调用 app(environ, start_response)
        return self.wsgi_app(environ, start_response)

    def wsgi_app(self, environ, start_response):
        # 2. 创建并推入请求上下文（同时确保应用上下文已推入）
        ctx = self.request_context(environ)
        error = None
        try:
            ctx.push()
            # 3. 执行 before_request -> Werkzeug 匹配路由 -> 调用视图函数 -> after_request
            response = self.full_dispatch_request()
        except Exception as e:
            error = e
            response = self.handle_exception(e)
        finally:
            # 4. 执行 teardown_request 并弹出上下文，释放资源
            ctx.pop(error)
        # 5. Werkzeug Response 本身也是 WSGI 可调用对象，输出状态码、响应头和响应体
        return response(environ, start_response)
```

**追问点：**
- 为什么 Flask 要单独设计 `wsgi_app` 而不是把逻辑全写在 `__call__` 里？ → 为了方便接入 **WSGI 中间件**。第三方中间件只需包裹 `app.wsgi_app = ProxyFix(app.wsgi_app)`，而无需替换整个 `app` 实例，从而保证 `app` 上的路由、配置和扩展引用不被破坏。
- `@app.route('/users')` 装饰器在底层做了什么？ → 它把规则 `Rule('/users', endpoint='get_users')` 注册到 `app.url_map`，并在 `app.view_functions['get_users'] = get_users` 中建立映射；这也是为什么不同蓝图下不能随意重名视图函数，否则会触发 `AssertionError: View function mapping is overwriting an existing endpoint`。

---

### ★ 5. Flask 应用上下文与请求上下文原理（LocalProxy 与 ContextVar 隔离机制）

**答案要点：**

这是 Flask 面试**第一高频底层题**。核心问题是：**为什么 Flask 视图函数里可以直接 `from flask import request`，看似全局变量，高并发多线程/协程下却不会串数据？**

核心结论：**`request`、`current_app`、`g`、`session` 全都不是真正的对象本身，而是 `werkzeug.local.LocalProxy` 代理对象；底层在 Flask 2.2+ 已全面从线程局部存储（`threading.local` / 协程绿程 ID）升级为 Python 标准库的 `contextvars.ContextVar` 实现线程与协程双隔离。**

1. **两类上下文与四个核心代理对象**：
   - **应用上下文（AppContext）**：绑定 `current_app`（指向当前 Flask 应用实例）和 `g`（单次请求/应用上下文生命周期内的临时存储容器，常用于存当前登录用户或 DB 连接）。
   - **请求上下文（RequestContext）**：绑定 `request`（封装 HTTP 请求）和 `session`（基于签名 Cookie 的会话）。
2. **上下文栈（Context Stack）机制**：
   - 当请求到达 `wsgi_app()` 时，Flask 会把 `RequestContext` 推入当前上下文变量 `_cv_request`；如果此时 `_cv_app` 为空，会自动创建一个 `AppContext` 一并推入。
   - 为什么需要设计成“栈”而不是单个变量？为了支持**多应用嵌套调用**、**单元测试（`with app.test_request_context()`）**以及**离线脚本（`with app.app_context()`）**。请求结束后 `finally` 块自动 `pop()` 销毁，彻底杜绝内存泄漏和脏数据串扰。
3. **动态代理 `LocalProxy`**：
   - 访问 `request.args` 时，`LocalProxy.__getattr__` 会动态去当前线程/协程的 `ContextVar` 栈顶取出真正的 `Request` 实例再读 `.args`。
   - 前端类比：非常类似 **Node.js 的 `AsyncLocalStorage`**，在调用链任意深层都能拿到当前请求的上下文，而不必一层层透传 `req` 参数。

**代码：**

```python
# 演示 ContextVar 底层隔离原理 + Flask 离线任务手动激活上下文
from contextvars import ContextVar
from flask import Flask, current_app, g
from werkzeug.local import LocalProxy

# === 1. 简化模拟 Flask 2.2+ 的 ContextVar + LocalProxy 原理 ===
_cv_req: ContextVar[dict] = ContextVar("demo_req")
current_req = LocalProxy(_cv_req)  # 访问 current_req["user"] 会动态读取当前上下文

token = _cv_req.set({"user": "alice", "trace_id": "req-001"})
print(current_req["user"])  # 输出: alice
_cv_req.reset(token)        # 请求结束清理上下文，防止脏数据


# === 2. 离线脚本 / Celery 任务中访问 Flask 配置的正确方式 ===
app = Flask(__name__)
app.config["ENV_TAG"] = "prod"

def run_offline_job():
    # 不推入 app_context 直接访问 current_app 会报 RuntimeError: Working outside of application context
    with app.app_context():
        g.job_id = "job-42"
        print(current_app.config["ENV_TAG"], g.job_id)
```

**追问点：**
- 如果你在视图函数里开了个子线程 `threading.Thread` 并把 `request` 传进去，会发生什么？ → 子线程会直接报 `RuntimeError: Working outside of request context`。因为传进去的是 `LocalProxy` 代理而非真实对象，子线程里并没有该请求上下文！解决办法是传 `request._get_current_object()`（或仅提取需要的纯数据 dict 传入子线程），或者使用 `flask.copy_current_request_context` 装饰器。
- `g` 对象是跨请求共享的吗？ → **不是**！尽管 `g` 绑定在 `AppContext` 上，但每次 HTTP 请求都会创建并销毁一个新的 `AppContext`，因此 `g` 的生命周期仅限于**单次请求**（类似于 FastAPI 单次请求的 `request.state`），绝不能当全局缓存用。

---

### ★ 6. Flask Blueprint 蓝图与工厂模式 create_app 的工程实践

**答案要点：**

在单文件 Demo 里直接写 `app = Flask(__name__)` 很简单，但进入中大型项目后会立刻遇到**循环导入（Circular Import）**、**多环境配置切换困难**和**单元测试污染**三大痛点。Flask 工程化的标准解法就是 **工厂模式（Application Factory）+ 蓝图（Blueprint）**。

1. **工厂模式 `create_app(config_name)` 核心价值**：
   - **延迟初始化扩展（Two-phase Initialization）**：在 `extensions.py` 中先实例化空壳扩展对象（如 `db = SQLAlchemy()`），在 `create_app()` 内部再调用 `db.init_app(app)`，彻底打破 `app -> blueprint -> models -> db -> app` 的循环导入闭环。
   - **多环境与并行测试**：同一个进程中可根据不同配置创建多个独立 `app` 实例（开发/测试/生产配置完全隔离）。
2. **Blueprint（蓝图）本质与核心作用**：
   - 蓝图**不是**独立的 Flask 应用，而是一组“延迟注册的操作记录器”（保存路由规则、静态目录、模板路径和局部钩子）。
   - 只有调用 `app.register_blueprint(bp, url_prefix="/api/v1/orders")` 时，蓝图里记录的路由才会被真正挂载到 `app.url_map` 上。
   - 支持**蓝图级钩子**（如 `bp.before_request` 只拦截 `/admin` 下的接口做权限校验）和**嵌套蓝图**（Flask 2.0+ 支持蓝图下注册子蓝图）。
   - 前端类比：蓝图对应 **Express 的 `express.Router()`** 或 **FastAPI 的 `APIRouter`**。

**代码：**

```python
# extensions.py —— 集中声明扩展实例，不绑定具体 app，避免循环导入
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# blueprints/orders.py —— 订单业务蓝图
from flask import Blueprint, jsonify

orders_bp = Blueprint("orders", __name__, url_prefix="/api/v1/orders")

@orders_bp.before_request
def check_order_scope():
    # 仅对 /api/v1/orders/* 生效的局部钩子
    pass

@orders_bp.get("/<int:order_id>")
def get_order(order_id: int):
    return jsonify({"order_id": order_id, "status": "paid"})

# app_factory.py —— 应用工厂模式
from flask import Flask

def create_app(config_obj: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(SQLALCHEMY_DATABASE_URI="sqlite:///:memory:")
    if config_obj:
        app.config.from_mapping(config_obj)

    # 1. 延迟绑定扩展
    db.init_app(app)

    # 2. 注册业务蓝图
    app.register_blueprint(orders_bp)
    return app
```

**追问点：**
- 如果多个应用共享同一个 `db = SQLAlchemy()` 实例，`db.init_app(app)` 怎么知道当前要连哪个数据库？ → `Flask-SQLAlchemy` 并没有把 `app` 直接写死在 `db` 上，而是在执行查询时通过 `current_app` 从当前激活的应用上下文中获取对应 `app` 的数据库连接池。
- 蓝图里用 `url_for()` 生成链接有什么注意点？ → 必须带上蓝图名称前缀，例如 `url_for("orders.get_order", order_id=1)`；在同一个蓝图内部简写可以用点号开头 `url_for(".get_order", order_id=1)`。

---

### 7. Flask 请求生命周期钩子（before_request / after_request / teardown_request）执行顺序与异常处理

**答案要点：**

Flask 提供了细粒度的请求生命周期钩子，用于统一实现鉴权、耗时打点、响应头注入、数据库连接关闭等横切关注点（AOP）。面试常考**正常流程与异常流程下的执行顺序差异**。

1. **核心钩子及执行顺序（正常流程）**：
   - `before_request`：每个请求在进入视图函数前执行，按注册顺序**正序**执行。**短路特性**：若某个 `before_request` 返回了非 `None` 值（如 401 响应），后续 `before_request` 和视图函数都会被跳过，直接进入 `after_request`。
   - **视图函数（View Function）**：执行核心业务并返回 `Response`。
   - `after_request(response)`：视图函数正常返回后执行，按注册顺序**倒序（洋葱模型）**执行，**必须接收并返回 `response` 对象**。常用于注入 CORS 头、记录 TraceID、计算请求耗时。
   - `teardown_request(exc)`：请求销毁前**无论视图是否抛出未捕获异常都会执行**（倒序执行），接收异常对象 `exc`（无异常时为 `None`），不能修改响应。专用于释放数据库连接、关闭文件句柄等清理工作。
2. **废弃变更提醒（2026 必知）**：
   - Flask 2.3+ 已**彻底移除 `@app.before_first_request`**！替代方案是在 `create_app()` 应用工厂初始化阶段（`with app.app_context():`）直接执行初始化逻辑。
3. **异常时的关键陷阱**：
   - 如果视图函数抛出异常且**没有被 `@app.errorhandler` 捕获**，`after_request` **不会执行**，但 `teardown_request` **一定会执行**；如果异常被 `errorhandler` 转成了正常 HTTP 响应（如 500 JSON），`after_request` 会照常执行。

**代码：**

```python
import time
from flask import Flask, g, jsonify, request

app = Flask(__name__)

@app.before_request
def start_timer():
    g.start_ts = time.perf_counter()
    # 示例短路拦截：缺少内部校验头直接返回 403，不进入视图函数
    if request.path.startswith("/internal") and not request.headers.get("X-Secret"):
        return jsonify({"error": "forbidden"}), 403

@app.after_request
def inject_trace_and_timing(response):
    # 必须返回 response 对象
    cost_ms = (time.perf_counter() - getattr(g, "start_ts", time.perf_counter())) * 1000
    response.headers["X-Cost-Ms"] = f"{cost_ms:.2f}"
    return response

@app.teardown_request
def cleanup_resources(exc: BaseException | None):
    # 即使视图抛未捕获异常也会执行，适合释放连接资源
    conn = g.pop("raw_conn", None)
    if conn is not None:
        conn.close()
    if exc is not None:
        app.logger.error("Request failed with exception: %s", exc)
```

**追问点：**
- 如果应用级 `app.before_request` 和蓝图级 `bp.before_request` 都定义了，执行顺序是什么？ → `before_request` 先执行应用级，再执行蓝图级；`after_request` 和 `teardown_request` 则正好相反，先执行蓝图级，再执行应用级（标准洋葱进出顺序）。
- 既然有了 `teardown_request`，为什么还有 `teardown_appcontext`？ → 离线脚本或 CLI 命令只会推入 `AppContext` 不会推入 `RequestContext`，把数据库连接关闭放在 `teardown_appcontext` 中，可以确保 HTTP 请求和后台脚本都能统一回收连接。

---

### ★ 8. Flask 异步支持局限性与 WSGI 同步并发模型（Gunicorn Worker 选型）

**答案要点：**

核心结论：**Flask 从根子上是一个 WSGI 同步框架。尽管 Flask 2.0+ 允许写 `async def` 视图，但底层仍运行在同步 WSGI 协议之上，无法像 FastAPI（ASGI 原生）那样维持高并发单进程事件循环。**

1. **Flask 写 `async def` 到底是怎么执行的？**
   - 当 WSGI 服务器收到请求，Flask 检测到视图是协程函数时，会借助 `asgiref.sync.async_to_sync` **为当前请求临时驱动一个事件循环执行完毕后再同步返回**。
   - **致命局限**：无法原生地处理长连接 WebSocket / 高并发 SSE 流式推送；每个并发请求依然独占一个 WSGI Worker 进程或线程，事件循环不能跨请求复用（在高并发下反而因为反复桥接同步/异步而比纯同步更慢）。
2. **WSGI 生产部署并发模型（Gunicorn Worker 选型）**：
   - 严禁生产使用 `app.run()`（Werkzeug 单线程开发服务器，无并发能力且存在安全风险）。
   - 生产必须搭配 **Gunicorn**（Linux）或 **uWSGI**，常见 3 种 Worker 类型对比：

| Gunicorn Worker 类型 | 并发模型 | 适用场景 | 核心注意事项 |
| --- | --- | --- | --- |
| **`sync`（默认）** | 多进程，单进程串行处理 | CPU 偏重、响应极快的内网接口 | 并发数 = Worker 数，遇到慢 I/O 立刻排队阻塞 |
| **`gthread`** | 多进程 + 多线程 | 一般 I/O 密集型业务（查库、调 API） | 受 GIL 限制，但 I/O 等待会释放 GIL；推荐 `workers = 2*CPU+1, threads = 4` |
| **`gevent` / `eventlet`** | 多进程 + 协程（Monkey Patch） | 高并发短连接 I/O 场景 | **需打猴子补丁替换标准库 socket**，对 C 扩展驱动（部分 MySQL 驱动）兼容性易出坑 |

3. **如果要真正用异步 Flask 怎么办？**
   - 官方 Pallets 团队推出了与 Flask API 几乎 100% 兼容的原生 ASGI 姐妹框架 **Quart**；或者对于新建异步 API 服务，直接选用 **FastAPI + Uvicorn**。

**代码：**

```bash
# 生产环境启动 Flask 的经典 Gunicorn 配置（gthread 平衡并发与稳定性）
# 4 核机器常用估算：workers = 4~9，threads = 4，总并发槽位 = workers * threads
gunicorn "app_factory:create_app()" \
  --bind 0.0.0.0:8000 \
  --workers 4 \
  --worker-class gthread \
  --threads 4 \
  --timeout 30 \
  --max-requests 2000 \
  --max-requests-jitter 200 \
  --access-logfile -

# 若采用 Gevent 协程模型（需提前安装 gevent，且确保数据库驱动支持协程切换）
gunicorn "app_factory:create_app()" \
  --workers 4 \
  --worker-class gevent \
  --worker-connections 1000
```

**追问点：**
- 命令里 `--max-requests 2000 --max-requests-jitter 200` 是干嘛的？ → 防止 Python 进程长期运行产生的**内存缓慢泄漏或内存碎片**：单个 Worker 处理满 2000 次请求后优雅重启释放内存；`jitter` 加入随机抖动，防止所有 Worker 在同一秒集体重启导致短暂雪崩。
- 为什么 WSGI 协议本身不支持 WebSocket？ → WSGI 定义的接口签名是同步的 `app(environ, start_response) -> iterable`，一次请求只对应一次响应发送，没有双向全双工消息通道和长连接生命周期事件；而 **ASGI** 定义为 `async def app(scope, receive, send)`，通过异步的 `receive`/`send` 队列天然支持 HTTP、WebSocket 和 Lifespan 事件。

---

### 9. Flask 扩展生态与常见性能/内存泄漏避坑指南

**答案要点：**

Flask 的自由度是一把双刃剑，面试中常考察中高级候选人在真实线上维护 Flask 项目的踩坑经验：

1. **主流扩展组合选型**：
   - ORM & 迁移：`Flask-SQLAlchemy` + `Flask-Migrate`（底层 Alembic）
   - 认证鉴权：`Flask-Login`（传统 Session Cookie） / `Flask-JWT-Extended`（前后端分离 JWT）
   - API 校验与文档：`APIFlask`（基于 Flask 封装，自带 Marshmallow + OpenAPI）或直接结合 Pydantic v2
   - 跨域与限流：`Flask-CORS`、`Flask-Limiter`（务必配置 Redis 存储后端，否则多 Worker 内存限流不准）
2. **线上高频 4 大坑与避坑方案**：
   - **坑 1：视图中误用模块级可变全局状态（如 `CACHE = {}`）** → 在多 Worker 进程间数据不同步，且无限增长导致 OOM 内存泄漏。应使用 Redis 或带容量/TTL 上限的 `cachetools.TTLCache`。
   - **坑 2：忘记关闭自定义数据库连接 / Session 未回滚** → 若异常中断导致 `db.session` 处于 `InvalidRequestError` 脏状态，后续复用会持续报错；应依赖 `Flask-SQLAlchemy` 的自动 `teardown_appcontext` 清理，或显式 `try...except: db.session.rollback()`。
   - **坑 3：把 `Flask-Limiter` / `Flask-Caching` 配成 `memory://`** → 线上 Gunicorn 启动 4 个 Worker 时，限流阈值直接变成 4 倍且缓存彼此割裂，生产必须指向 `redis://`。
   - **坑 4：`SECRET_KEY` 硬编码或每次重启随机生成** → 一旦多副本部署使用随机 `os.urandom(24)`，不同容器签发的 Session Cookie 无法互认，导致用户刷新页面频繁掉登录。

**代码：**

```python
import os
from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# 生产规范：配置从环境变量注入，限流存储使用 Redis 跨 Worker 共享
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=os.getenv("REDIS_URL", "redis://localhost:6379/1"),
    default_limits=["200 per minute"],
)

def create_app() -> Flask:
    app = Flask(__name__)
    # 必须从环境变量读取固定密钥，严禁多副本下使用随机密钥
    secret_key = os.environ.get("FLASK_SECRET_KEY")
    if not secret_key:
        raise RuntimeError("Missing FLASK_SECRET_KEY environment variable")
    app.config["SECRET_KEY"] = secret_key

    limiter.init_app(app)
    return app
```

**追问点：**
- Gunicorn 启用 `--preload` 参数预加载应用有什么利弊？ → 利：利用 Linux 的 Copy-on-Write（写时复制）机制让多个 Worker 共享只读代码内存，大幅降低启动内存占用。弊：**严禁在导入阶段创建数据库连接池或 Redis 连接**，否则 fork 后多个子进程共享同一个底层 socket 文件描述符，会导致严重的协议错乱和随机断连（必须在 `post_fork` 钩子或首次请求时延迟建连）。
- 如何在 Flask 中安全获取 Nginx 反向代理后的真实客户端 IP？ → 不能直接信任 `request.remote_addr`（拿到的是 Nginx 内网 IP），也不能盲信 `X-Forwarded-For`（客户端可伪造）；应使用 `werkzeug.middleware.proxy_fix.ProxyFix(app.wsgi_app, x_for=1, x_proto=1)` 并按实际代理层数配置 `x_for`。

---

## 三、Django 核心架构与 DRF 高频考点

### 10. Django MTV 架构与传统 MVC 架构的区别与演进

**答案要点：**

核心结论：**MTV（Model-Template-View）本质上是 MVC（Model-View-Controller）在 Web 框架中的一种命名映射，核心目标同样是“数据、展示与业务逻辑解耦”，只是 Django 把传统 Controller 的路由分发部分收归框架自身处理。**

1. **概念逐一映射**：
   - **M（Model，模型层）** = MVC 中的 **Model**：负责数据库表结构定义、ORM 查询封装与核心数据校验。
   - **T（Template，模板层）** = MVC 中的 **View**：负责 HTML 渲染与页面展示（前后端分离时代已演变为 **DRF Serializer 输出 JSON**）。
   - **V（View，视图层）** = MVC 中的 **Controller**：负责接收 HTTP 请求、调用 Model/Service 处理业务逻辑，再把数据交给 Template 或 Serializer 返回响应。
   - **URLconf（`urls.py`）**：承担传统 MVC 中路由分发器（Front Controller）的角色。
2. **现代前后端分离演进（MVT -> MVS / 经典分层）**：
   - 2026 年的 Django 项目极少再用 Template 渲染复杂页面，而是演变为 **Django + DRF**：Template 退出舞台，前端由 React/Vue 接管。
   - 工程实践上，中大型 Django 项目忌讳把所有业务逻辑堆进 `views.py`（胖视图）或 `models.py`（胖模型），通常会引入 **`services.py`（写业务编排）+ `selectors.py`（复杂读查询封装）** 的分层架构（即业界著名的 HackSoftware Django Styleguide）。

**代码：**

```python
# 现代 Django 分层实践：View 保持极薄，业务下沉到 Service，查询封装到 Selector

# selectors.py —— 专注高效读查询
from django.db.models import QuerySet
from .models import Order

def get_user_paid_orders(*, user_id: int) -> QuerySet[Order]:
    return (
        Order.objects.select_related("user")
        .filter(user_id=user_id, status=Order.Status.PAID)
        .order_by("-created_at")
    )

# services.py —— 专注带事务边界的写逻辑
from django.db import transaction

@transaction.atomic
def cancel_order(*, order: Order, reason: str) -> Order:
    if order.status != Order.Status.PENDING:
        raise ValueError("仅待支付订单允许取消")
    order.status = Order.Status.CANCELLED
    order.cancel_reason = reason
    order.save(update_fields=["status", "cancel_reason", "updated_at"])
    return order
```

**追问点：**
- 上面代码里 `order.save(update_fields=[...])` 相比直接 `order.save()` 有什么好处？ → 直接 `order.save()` 会生成 `UPDATE` 所有字段的 SQL，在高并发下容易把别人刚修改的其他字段（如库存、备注）覆盖掉（丢更新）；指定 `update_fields` 只更新变更列，减少锁竞争、Binlog 体积与并发覆盖风险。
- Django 的“App（应用）”概念和微服务有什么区别？ → Django App 是单体代码库内部的**高内聚业务模块划分**（如 `users`、`orders`、`billing`），共享进程和数据库；合理划分 App 边界能让未来确实需要拆分微服务时迁移成本最低。

---

### ★ 11. Django 请求处理全链路与中间件（Middleware）洋葱模型执行顺序

**答案要点：**

这是 Django 面试最核心的架构主线题，面试官通过它判断你是否真正理解框架的运转机制。

1. **HTTP 请求进入 Django 的完整 8 步链路**：
   1. **WSGI/ASGI 服务器**（Gunicorn/Uvicorn）接收网络字节流，构建请求并交给 `WSGIHandler` / `ASGIHandler`。
   2. **中间件入栈（Request 阶段）**：按 `settings.MIDDLEWARE` 列表**从上到下**依次执行各中间件的前置逻辑（如安全头检查、Session 加载、认证注入 `request.user`）。若某个中间件直接返回 `HttpResponse`，立即短路返回，进入出栈阶段。
   3. **URL 路由解析（URLResolver）**：遍历 `ROOT_URLCONF` 匹配路径，找到对应的视图函数（FBV/CBV）与路径参数。
   4. **中间件 `process_view`（可选钩子）**：在真正调用视图前，按从上到下顺序执行（如 `CsrfViewMiddleware` 在此校验 CSRF Token）。
   5. **视图函数执行**：调用 Service / ORM 读写数据库、校验参数并构造响应。
   6. **异常处理 `process_exception`**：若视图抛未捕获异常，按中间件**从下到上**执行异常钩子（或交由框架生成 404/500 响应）。
   7. **模板响应 `process_template_response`**：若返回的是延迟渲染的 `TemplateResponse`，从下到上触发。
   8. **中间件出栈（Response 阶段）**：按 `settings.MIDDLEWARE` **从下到上（逆序洋葱模型）**执行后置逻辑（如压缩 GZip、写回 Set-Cookie Session），最终输出给客户端。
2. **中间件顺序敏感陷阱**：
   - `SecurityMiddleware` 必须放最顶层；`SessionMiddleware` 必须在 `AuthenticationMiddleware` 之前（因为认证依赖 Session）；`CommonMiddleware` 和缓存中间件顺序也严格受限。
   - 前端类比：与 **Koa.js 中间件洋葱模型**完全一致（`before -> next() -> after`）。

**代码：**

```python
# Django 5.x 现代中间件写法（支持同步 & 异步双模式）
import time
import logging
from collections.abc import Callable
from django.http import HttpRequest, HttpResponse

logger = logging.getLogger(__name__)

class RequestTimingMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]):
        # 启动时仅执行一次，get_response 指向下一层中间件或最终视图
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        # === 入栈阶段（从上到下）===
        start = time.perf_counter()

        # 调用下一层（洋葱向内穿透）
        response = self.get_response(request)

        # === 出栈阶段（从下到上）===
        cost_ms = (time.perf_counter() - start) * 1000
        response["X-Request-Time-Ms"] = f"{cost_ms:.2f}"
        if cost_ms > 500:
            logger.warning("Slow request %s %.2fms", request.path, cost_ms)
        return response
```

**追问点：**
- 如果第 2 个中间件在入栈阶段直接返回了 401 `HttpResponse`，第 1 个和第 3 个中间件的后置逻辑会执行吗？ → **第 3 个不会执行**（压根没进去），**第 1 个的后置逻辑一定会执行**（因为第 1 个调用的 `self.get_response(request)` 正常拿到了第 2 个返回的 `response`）。
- 如何在 Django 5.x 中编写同时兼容 ASGI 和 WSGI 的异步中间件？ → 在中间件类上标记 `sync_capable = True` 和 `async_capable = True`，并在 `__init__` 中用 `asgiref.sync.iscoroutinefunction(get_response)` 判断下一层是否是异步的，动态返回异步或同步包装器。

---

### ★ 12. Django ORM 核心特性：QuerySet 惰性求值、缓存机制与 F / Q 对象

**答案要点：**

Django ORM 的核心设计围绕 **`QuerySet`** 展开，理解它的求值时机、内存缓存与表达式对象，是写出高性能 Django 代码的关键。

1. **惰性求值（Lazy Evaluation）**：
   - 创建、链式拼接 `filter()`、`exclude()`、`order_by()`、切片前 **完全不会访问数据库**，只是在内存中不断克隆并组装抽象查询树（SQL AST）。
   - **真正触发 SQL 执行的 6 种操作**：遍历（`for`）、切片带步长、序列化（`list()`/`len()`）、布尔判断（`if qs:`）、取单条（`first()`/`get()`/`exists()`/`count()`）。
2. **QuerySet 缓存机制与陷阱**：
   - 同一个 `QuerySet` 实例首次**完整求值**后，结果会被缓存在 `_result_cache` 中，再次遍历直接读内存不查库。
   - **经典性能陷阱**：
     - 判断是否有数据时，写 `if qs:` 会把全表/全量记录拉进内存！应使用 `if qs.exists():`（生成 `SELECT 1 ... LIMIT 1`）。
     - 统计条数时，写 `len(qs)` 会查出所有行再数长度！应使用 `qs.count()`（生成 `SELECT COUNT(*)`）。
     - 遍历百万级大表时，缓存反而撑爆内存！应使用 `qs.iterator(chunk_size=2000)` 流式拉取并关闭缓存。
3. **`F` 对象与 `Q` 对象**：
   - **`F()` 表达式**：直接引用数据库列，在数据库端完成原子计算（如库存扣减 `stock=F("stock") - 1`），**避免“先查到 Python 内存再加减写回”造成的并发竞态条件（Race Condition）**；也可用于同表两列比较（如 `filter(sold_count__gt=F("stock"))`）。
   - **`Q()` 对象**：封装复杂逻辑条件，支持 `&`（AND）、`|`（OR）、`~`（NOT）自由组合，解决 `filter()` 默认只能做 AND 连接的限制。

**代码：**

```python
from django.db.models import F, Q
from .models import Product

# 1. 原子扣减库存（SQL: UPDATE product SET stock = stock - 1 WHERE id = 1 AND stock >= 1）
updated_rows = Product.objects.filter(id=1, stock__gte=1).update(stock=F("stock") - 1)
if updated_rows == 0:
    raise ValueError("库存不足，扣减失败")

# 2. Q 对象实现复杂条件：(分类为电子 或 价格<100) 且 非下架商品
qs = Product.objects.filter(
    (Q(category="electronics") | Q(price__lt=100)) & ~Q(status="archived")
)

# 3. 正确判空与大表流式遍历（避免 OOM）
if qs.exists():  # 仅执行 SELECT 1 ... LIMIT 1
    for item in qs.only("id", "name", "price").iterator(chunk_size=1000):
        process_item(item)
```

**追问点：**
- 使用 `obj.stock = F("stock") - 1; obj.save()` 之后，马上读取 `obj.stock` 会得到数字吗？ → **不会！**会得到一个 `CombinedExpression` 对象，且如果再次 `obj.save()` 会重复扣减一次！正确做法是调用 `obj.refresh_from_db()` 重新加载最新值，或者直接用 `QuerySet.update()`。
- `only()` 和 `defer()` 有什么区别，误用会有什么坑？ → `only("id", "name")` 只查指定字段，`defer("content")` 排除大字段（如富文本）；**最大坑**是如果在循环里访问了被延迟加载的字段，每条记录都会额外发一条 SQL，瞬间制造新的 N+1 查询！

---

### ★ 13. Django ORM 中 select_related 与 prefetch_related 如何彻底解决 N+1 查询？

**答案要点：**

**N+1 查询问题是 ORM 面试必考题**。例如查出 100 条订单（1 条 SQL），再在循环里访问 `order.user.name` 或 `order.items.all()`，每条订单触发 1 次额外查询（100 条 SQL），总计 101 次数据库往返，接口响应直接从 10ms 飙升到数秒。

Django 提供了两个核心预加载方法，**底层 SQL 策略与适用关系截然不同**：

| 对比维度 | `select_related` | `prefetch_related` |
| --- | --- | --- |
| **适用关系类型** | **一对一（OneToOne）**、**多对一正向外键（ForeignKey）** | **一对多反向外键**、**多对多（ManyToMany）**、GenericForeignKey |
| **底层 SQL 机制** | **单条 SQL `INNER/LEFT OUTER JOIN`**，把关联表字段一次查出 | **分两条（或多条）独立 SQL**：先查主表拿到 IDs，再 `WHERE fk_id IN (...)` 查关联表，最后在 **Python 内存中拼接组装** |
| **SQL 数量** | 恒定 **1 条** | 恒定 **1 + 关联层级数**（如 2 条） |
| **高级定制能力** | 支持多级嵌套 `select_related("order__user")` | 支持配合 `Prefetch(lookup, queryset=...)` 过滤/排序子集合 |

选型实战原则：
- **单值关联优先 `select_related`**（一次 JOIN 搞定，网络 RTT 最少）；但如果 JOIN 太多大表导致笛卡尔积膨胀或索引失效，也可以改用 `prefetch_related`。
- **集合关联必须用 `prefetch_related`**，且用 `Prefetch` 对象把过滤条件提前写进去；**切忌**在预加载后又对子集调用 `.filter()`，因为 `.filter()` 会创建一个新 QuerySet，**使预加载缓存失效并重新触发 N+1**！

**代码：**

```python
from django.db.models import Prefetch
from .models import Order, OrderItem

# 场景：查出最新 20 条订单 + 下单用户信息(FK) + 仅状态为正常的订单明细(1:N)
active_items_qs = OrderItem.objects.filter(is_refunded=False).select_related("sku")

orders = (
    Order.objects.select_related("user")  # 1条 SQL JOIN user 表
    .prefetch_related(
        Prefetch("items", queryset=active_items_qs, to_attr="active_items")
    )  # 另1条 SQL: WHERE order_id IN (...) JOIN sku
    .order_by("-id")[:20]
)

# 遍历时总计仅发出 2 条 SQL，彻底消灭 N+1！
for order in orders:
    print(order.user.username)
    for item in order.active_items:  # 使用 to_attr 直接读列表，避免误调 .filter() 破缓存
        print(item.sku.title, item.quantity)
```

**追问点：**
- 如何在开发/测试阶段自动化拦截团队成员不小心写出的 N+1 查询？ → 可以在单元测试中用 Django 内置的 `self.assertNumQueries(2)` 断言接口 SQL 次数；开发期可挂载 `django-debug-toolbar` 或 `django-silk` 查看每次请求的重复 SQL；还可用 `django-auto-prefetch` / 监控告警超过阈值（如单接口 > 20 条 SQL）。
- `prefetch_related` 如果主表一次查 5000 条记录，`IN (...)` 会不会有问题？ → 会！MySQL 对超大 `IN` 列表解析和内存组装开销大，且可能超过 `max_allowed_packet`；生产接口必须分页限制每页条数（如 20~100 条），批处理任务则分批切片查询。

---

### 14. Django Signal 信号机制原理与生产环境隐式耦合避坑

**答案要点：**

核心结论：**Django Signal 是经典的同步观察者模式（发布-订阅），底层在发送方调用 `signal.send()` 时同步遍历执行所有已注册的接收器函数；它并非异步事件队列，在生产业务中极易引发隐式耦合和事务一致性问题，应克制使用。**

1. **常见内置信号与原理**：
   - 模型生命周期信号：`pre_save` / `post_save`、`pre_delete` / `post_delete`、`m2m_changed`。
   - 底层机制：信号对象内部维护一个弱引用列表 `receivers`，调用 `.send(sender, **kwargs)` 时在**当前线程同步顺序执行**所有匹配的回调函数，任何回调耗时或抛异常都会直接拖慢/中断主请求。
2. **生产中 Signal 的 4 大典型坑**：
   - **坑 1：批量操作根本不触发信号！** `QuerySet.update()`、`bulk_create()`、`bulk_update()` 直接拼 SQL 走数据库，**不会触发** `pre_save`/`post_save`，导致依赖信号做缓存失效或审计日志的逻辑静默丢失。
   - **坑 2：隐式“幽灵代码”难以追踪**：保存一个 User 模型时，不知道触发了 5 个隐藏在不同 App 里的 `post_save`，阅读和重构代码极其痛苦，还容易形成死循环（A 的 `post_save` 改 B，B 的 `post_save` 又改 A）。
   - **坑 3：事务未提交就发外部副作用**：在 `post_save` 中发 Celery 任务或发短信，此时外层 `transaction.atomic()` 尚未提交，Worker 立即查库会读不到数据，甚至主事务回滚后短信已经发了出去！
   - **坑 4：重复注册导致信号执行两次**：若把 `@receiver` 放在被多次导入的模块且未指定 `dispatch_uid`，同一逻辑会被触发多次。
3. **高分最佳实践**：
   - **核心业务联动（如创建订单后扣积分、发通知）严禁用 Signal**，应显式写在 `services.py` 中一目了然。
   - 仅在跨 App 低耦合通知（如第三方插件扩展点）时使用 Signal，且凡是触发 Celery / MQ / 外部请求，必须包裹在 **`transaction.on_commit(lambda: ...)`** 中确保数据库已提交。

**代码：**

```python
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order
from .tasks import send_order_paid_email

@receiver(post_save, sender=Order, dispatch_uid="order_created_notify_v1")
def on_order_created(sender, instance: Order, created: bool, **kwargs):
    if not created:
        return
    # 关键：必须使用 transaction.on_commit，确保事务真正 COMMIT 后再投递异步任务
    # 且传主键 ID 而非整个 ORM 对象，避免序列化与数据陈旧问题
    transaction.on_commit(lambda: send_order_paid_email.delay(instance.id))
```

**追问点：**
- `signal.send()` 和 `signal.send_robust()` 有什么区别？ → `send()` 遇到某个 receiver 抛异常会立刻中断后续 receiver 并向上抛出；`send_robust()` 会捕获每个 receiver 的异常并作为 `(receiver, err)` 列表返回，确保所有订阅者都能执行完。
- 既然 `post_save` 在 `bulk_create` 时不触发，那需要批量写且保证联动逻辑怎么办？ → 统一收口到 Service 层方法（如 `OrderService.bulk_create_orders()`），在同一个 Service 方法内显式完成批量写库、清缓存与发送事件，从架构上消灭对 ORM 隐式信号的依赖。

---

### 15. Django Admin 底层原理、定制性能优化与 Migrations 迁移机制

**答案要点：**

1. **Django Admin 底层原理与性能优化**：
   - **原理**：利用 Python **元类（Metaclass）+ 内省机制（Introspection）**，在启动时读取 `Model._meta` 中定义的字段类型、外键关系和校验规则，动态映射到对应的 `ModelAdmin` 类，自动生成增删改查路由、表单和权限矩阵（`add/change/delete/view`）。
   - **生产 Admin 常见卡死原因与优化**：
     - 列表页展示外键字段引发 N+1 → 配置 `list_select_related = ("user",)` 或重写 `get_queryset()` 预加载。
     - 外键下拉框加载百万级用户表直接把页面渲染崩 → 改用 `raw_id_fields` 或 `autocomplete_fields`（异步搜索补全）。
     - 千万级大表列表页翻页慢 → Admin 默认每页执行全表 `COUNT(*)`，可通过 `show_full_result_count = False` 关闭精确总数统计。
2. **Django Migrations（迁移系统）底层原理**：
   - `makemigrations`：通过 `MigrationAutodetector` 对比两棵 **内存态项目状态树（`ProjectState`）**——一棵由历史迁移文件顺序推演出来的旧状态，另一棵是当前 `models.py` 的新状态，生成增量操作列表（`AddField`、`AlterField` 等）写入迁移文件。
   - `migrate`：按依赖有向无环图（DAG，`dependencies` 字段）拓扑排序，对比数据库表 `django_migrations` 中已应用的记录，将未执行的迁移通过 `SchemaEditor` 翻译为目标数据库的 DDL 执行并落表。
3. **团队协作迁移冲突与生产避坑**：
   - 多人并行改同一个 App 模型会导致两个迁移文件依赖同一个父节点（多叶子节点冲突），需通过 `python manage.py makemigrations --merge` 或重新生成线性迁移解决。
   - 严禁在生产环境盲目跑含大表加索引/改字段类型的 `migrate`，务必先 `sqlmigrate app 0005` 审查生成的真实 DDL 语句，评估锁表风险。

**代码：**

```python
from django.contrib import admin
from .models import Order

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "order_no", "user", "amount", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("order_no",)
    # 1. 解决列表页外键 N+1 查询
    list_select_related = ("user",)
    # 2. 外键表数据量大时用异步搜索替代全量 <select> 下拉框
    autocomplete_fields = ("user",)
    # 3. 千万级大表关闭 COUNT(*) 防止后台列表页超时
    show_full_result_count = False
    list_per_page = 50
```

**追问点：**
- 线上如果有人手动在数据库执行了 DDL 加了字段，导致 `migrate` 报错“字段已存在”怎么处理？ → 在确认表结构与迁移文件完全一致后，使用 `python manage.py migrate app_name 000X --fake`，它只往 `django_migrations` 表补写一条已执行记录，不重复执行 DDL。
- 数据迁移（Data Migration）应该写在哪里？ → 使用 `python manage.py makemigrations --empty app_name` 创建空迁移，利用 `migrations.RunPython(forward_func, reverse_func)` 编写，且函数内部**必须用 `apps.get_model("app", "Model")` 获取历史快照模型**，严禁直接 `import` 最新模型（否则未来删字段会导致旧迁移重放崩溃）。

---

### ★ 16. DRF（Django REST Framework）核心组件：Serializer、APIView、ViewSet 与认证权限限流

**答案要点：**

DRF 是 Django 构建 RESTful API 的事实标准，面试常要求串联讲清其核心组件与请求在 `APIView.dispatch()` 中的流转顺序。

1. **核心 4 大组件职责**：
   - **`Serializer` / `ModelSerializer`**：双向转换器——**反序列化**（JSON -> 校验 `is_valid()` -> `validated_data` -> `create()/update()` 落库）与**序列化**（ORM 实例/QuerySet -> dict -> JSON）。支持字段级 `validate_<field>` 和对象级 `validate(attrs)` 校验。
   - **`APIView` -> `GenericAPIView` -> `Mixins` -> `ViewSet`**：逐层抽象减少样板代码。`APIView` 封装了 DRF 专属的 `Request`/`Response` 和认证权限体系；`ModelViewSet` 配合 `DefaultRouter` 五行代码即可生成完整 CRUD 路由，但在复杂非标业务中建议回退到 `APIView` 或自定义 `GenericViewSet` 保持清晰可控。
   - **过滤、搜索与分页**：`DjangoFilterBackend`、`SearchFilter`、`OrderingFilter`；分页推荐生产对大表使用 `CursorPagination`（游标分页）而非 `PageNumberPagination`（避免深分页慢查询）。
2. **`APIView.initial()` 中的核心校验链路顺序（高频考点）**：
   - 请求进入 `APIView.dispatch()` 后，在执行具体 `get()`/`post()` 前，严格按以下 **3 步顺序**执行 `initial()`：
     1. **认证（Authentication）**：识别“你是谁”，解析 JWT / Session / Token，设置 `request.user` 和 `request.auth`（如 `SimpleJWT`）。
     2. **权限（Permission）**：判断“你能不能访问”，依赖认证后的 `request.user` 做 RBAC 或对象级权限校验（`has_permission` / `has_object_permission`）。
     3. **限流（Throttling）**：控制“你能访问多快”，基于用户 ID 或 IP 检查速率（如 `UserRateThrottle` / `AnonRateThrottle`），超限直接返回 `429 Too Many Requests`。

**代码：**

```python
from rest_framework import permissions, serializers, viewsets
from rest_framework.throttling import UserRateThrottle
from .models import Article

class ArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Article
        fields = ["id", "title", "content", "author_name", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_title(self, value: str) -> str:
        if len(value.strip()) < 5:
            raise serializers.ValidationError("标题至少 5 个字符")
        return value.strip()

class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author_id == request.user.id

class ArticleViewSet(viewsets.ModelViewSet):
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    throttle_classes = [UserRateThrottle]

    def get_queryset(self):
        # 始终配合 select_related 避免 author_name 触发 N+1
        return Article.objects.select_related("author").order_by("-id")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
```

**追问点：**
- `has_object_permission` 在列表接口（`GET /articles/`）中会被自动调用吗？ → **不会！**DRF 只在调用 `self.get_object()`（详情、更新、删除单个资源）时才触发 `check_object_permissions`；列表接口的数据隔离必须在 `get_queryset()` 中按 `request.user` 过滤。
- 为什么 DRF 里的 `request.data` 比原生 Django 的 `request.POST` 更好用？ → `request.POST` 只能解析表单编码且只支持 POST 方法；`request.data` 经由 DRF Parser（如 `JSONParser`）统一解析 JSON / Form / Multipart，并支持 POST / PUT / PATCH 所有带 Body 的请求。

---

### 17. DRF 序列化器性能瓶颈排查与高频优化技巧

**答案要点：**

很多团队在线上发现“SQL 执行只要 5ms，但 DRF 接口响应却要 300ms”，**90% 的锅都在 DRF Serializer 序列化开销和隐蔽的 N+1 上**。

1. **为什么 DRF Serializer 慢？**
   - 纯 Python 反射与字段递归实例化：序列化 500 条嵌套对象时，DRF 会对每一行的每一个字段执行 `get_attribute`、`to_representation`、校验器绑定等大量纯 Python 函数调用，耗时远超 Rust 实现的 Pydantic v2。
2. **五大实战优化手段（收益从高到低）**：
   - **消除 `SerializerMethodField` 中的隐蔽查询**：开发常在 `get_xxx(self, obj)` 里随手写 `obj.comments.count()`，立刻导致 N+1；应把聚合计算前置到 `QuerySet.annotate(comment_count=Count("comments"))`。
   - **列表页专用精简序列化器 + `values()` / `only()`**：只查前端列表真正展示的字段，避免拉取大文本字段和深层嵌套对象。
   - **只读高并发列表跳过 DRF Serializer**：对于 QPS 极高的纯读接口，可直接用 `QuerySet.values("id", "title", ...)` 返回字典列表，或将字典交由 **Pydantic v2 / `orjson`** 直接序列化，CPU 耗时可下降 **5~10 倍**。
   - **启用 `orjson` 替换标准库 `json` 渲染器**：自定义 `ORJSONRenderer`，大幅缩短 JSON 编码时间。
   - **合理分页与缓存**：强制限制最大 `max_page_size`（如 100），热点只读列表加 Redis 缓存。

**代码：**

```python
import orjson
from django.db.models import Count
from rest_framework.renderers import BaseRenderer
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Article

# 1. 自定义高性能 ORJSONRenderer（替代慢速标准库 json）
class ORJSONRenderer(BaseRenderer):
    media_type = "application/json"
    format = "json"
    charset = None

    def render(self, data, accepted_media_type=None, renderer_context=None) -> bytes:
        if data is None:
            return b""
        return orjson.dumps(data)

# 2. 高并发只读列表：annotate 预聚合 + values() 跳过 ORM 对象实例化与 DRF 字段反射
class FastArticleListView(APIView):
    renderer_classes = [ORJSONRenderer]

    def get(self, request):
        rows = list(
            Article.objects.annotate(comment_count=Count("comments"))
            .values("id", "title", "author__username", "comment_count")
            .order_by("-id")[:50]
        )
        return Response({"items": rows})
```

**追问点：**
- 什么时候不该用 `values()` 跳过模型实例化？ → 当你需要调用 Model 上的自定义业务方法、Property 属性或写回更新数据时；`values()` 返回的是普通字典，适合纯读聚合接口。
- 除了 DRF，Django 生态里还有像 FastAPI 那样用 Pydantic 的现代 API 框架吗？ → 有，**Django Ninja**（借鉴 FastAPI 设计理念，直接在 Django 上用 Type Hints + Pydantic v2 + 自动 OpenAPI，性能远超 DRF，且支持异步视图）。

---

### 18. Django Channels 原理与 Django 5.x 异步视图（Async Views / Async ORM）现状

**答案要点：**

1. **Django 5.x 原生异步能力现状（2026 真实评估）**：
   - **已支持**：ASGI 入口（`asgi.py`）、原生 `async def` 视图函数与类视图、异步中间件、以及 Django 4.1~5.x 新增的 **Async ORM API**（如 `aget()`、`acreate()`、`acount()`、`aexists()`、`async for obj in qs:`）。
   - **核心局限（为何高并发异步项目仍倾向 FastAPI）**：
     - **底层数据库驱动仍是同步阻塞的！** 截至目前，Django ORM 的 `aget()` / `acreate()` 底层依然是通过 `sync_to_async` 把同步数据库调用扔到线程池中执行，**并非真正的非阻塞异步驱动**（不像 SQLAlchemy 2.0 + `asyncpg`/`asyncmy` 全链路异步）。
     - **DRF 生态仍以同步为主**：DRF 核心 `APIView` 尚未原生全面异步化，在 DRF 里写 `async def` 需要借助第三方补丁（如 `adrf`）。
2. **Django Channels 原理（解决 WebSocket 与实时推送）**：
   - Django 本体原生不带 WebSocket 消费抽象和跨进程广播；**Django Channels** 扩展了 ASGI 路由（`ProtocolTypeRouter`），把 HTTP 请求交给常规 Django，把 WebSocket 请求路由到 `AsyncWebsocketConsumer`。
   - **Channel Layer（通道层，通常基于 Redis）**：多实例部署时，用户 A 连在容器 1，用户 B 连在容器 2，通过 Redis 的 Channel Layer（Groups 订阅发布）实现跨容器实时消息广播（如聊天室、实时通知）。

**代码：**

```python
# 1. Django 5.x 异步视图（适合聚合多个外部异步 HTTP 调用）
import httpx
from django.http import JsonResponse
from .models import User

async def user_profile_view(request, user_id: int):
    # Async ORM：内部通过线程池安全执行，不阻塞当前事件循环
    user = await User.objects.aget(pk=user_id)
    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.get(f"https://api.example.com/scores/{user.id}")
    return JsonResponse({"username": user.username, "score": resp.json()})


# 2. Django Channels WebSocket 消费者示例（支持跨实例房间广播）
from channels.generic.websocket import AsyncJsonWebsocketConsumer

class ChatRoomConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.room_group = f"chat_{self.scope['url_route']['kwargs']['room_id']}"
        await self.channel_layer.group_add(self.room_group, self.channel_name)
        await self.accept()

    async def receive_json(self, content: dict):
        # 广播到 Redis Channel Layer，所有订阅该房间的实例都会收到
        await self.channel_layer.group_send(
            self.room_group, {"type": "chat.message", "text": content["text"]}
        )

    async def chat_message(self, event: dict):
        await self.send_json({"text": event["text"]})
```

**追问点：**
- 在 Django 的 `async def` 视图中直接调用同步 ORM（如 `User.objects.get(id=1)`）会发生什么？ → Django 会主动拦截并抛出 **`SynchronousOnlyOperation`** 异常，防止开发者无意间阻塞事件循环；必须改用 `await User.objects.aget(id=1)` 或 `await sync_to_async(...)` 包装。
- 为什么 Django ORM 迟迟没把底层换成真正的异步驱动？ → 因为 Django ORM 深度绑定了 `threading.local` 连接管理、事务状态和二十年积累的海量同步插件生态，全面重写为真异步需要破坏性重构且工作量极大。

---

### 19. Django 常见安全防护机制（CSRF、XSS、SQL 注入、Clickjacking）

**答案要点：**

Django 以“默认安全（Secure by Default）”闻名，面试中经常用来考察候选人的 Web 安全功底：

1. **CSRF（跨站请求伪造）防护**：
   - **原理**：`CsrfViewMiddleware` 对非安全方法（POST/PUT/DELETE）强制校验随机 Token（对比 Cookie 中的 `csrftoken` 与表单隐藏字段或请求头 `X-CSRFToken`，并使用加密掩码防御 BREACH 攻击）。
   - **前后端分离补充**：如果采用 **JWT 放在 `Authorization: Bearer` 请求头**，浏览器不会自动携带该头，天然免疫 CSRF；若采用 **HttpOnly Cookie** 存凭证，则必须配合 `SameSite=Lax/Strict` + CSRF Token 双重防护。
2. **XSS（跨站脚本攻击）防护**：
   - Django 模板默认开启全局 HTML 自动转义（把 `<`, `>`, `&`, `"`, `'` 转义为实体）；严禁对不可信用户输入滥用 `|safe` 过滤器或 `mark_safe()`，富文本场景必须用 `nh3` / `bleach` 做白名单清洗。
3. **SQL 注入防护**：
   - Django ORM 所有查询条件均自动使用**参数化查询（Prepared Statements / 参数占位符）**，将数据与 SQL 指令彻底分离。
   - 唯一风险点在于开发者使用 `raw()`、`extra()` 或原生 `cursor.execute()` 时用 f-string 手动拼接用户输入，**必须通过 params 参数传值**。
4. **Clickjacking（点击劫持）与主机头攻击**：
   - `XFrameOptionsMiddleware` 默认注入 `X-Frame-Options: DENY`，阻止网页被恶意嵌套在 `<iframe>` 中。
   - `ALLOWED_HOSTS` 白名单严格校验请求 `Host` 头，防止 Host Header Injection 伪造重置密码链接。
   - 密码存储默认采用 **PBKDF2-SHA256 / Argon2** 加随机盐（Salt）慢哈希，彻底防彩虹表破解。

**代码：**

```python
from django.db import connection

# 正确：原生 SQL 必须使用参数化绑定，严禁 f-string 拼接！
def find_user_by_email_safe(email: str) -> list[tuple]:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, username FROM auth_user WHERE email = %s",
            [email],  # 参数由数据库驱动安全转义/绑定
        )
        return cursor.fetchall()

# 生产核心安全配置清单（settings.py）
DEBUG = False
ALLOWED_HOSTS = ["api.example.com"]
SECURE_SSL_REDIRECT = True            # 强制跳转 HTTPS
SESSION_COOKIE_HTTPONLY = True        # 禁止 JS 读取 Session Cookie 防 XSS 窃取
SESSION_COOKIE_SECURE = True          # 仅 HTTPS 传输 Cookie
SESSION_COOKIE_SAMESITE = "Lax"       # 防范跨站携带 Cookie
X_FRAME_OPTIONS = "DENY"              # 防点击劫持
```

**追问点：**
- 为什么密码哈希要用 PBKDF2 / Argon2 / bcrypt 这类“慢哈希”，而不是 SHA-256 加盐？ → SHA-256 设计目标是极快，现代 GPU 每秒可暴力计算数十亿次哈希；Argon2/bcrypt/PBKDF2 刻意引入高计算/内存成本（可调迭代次数），单次校验耗时几十毫秒（用户无感），却能让黑客脱库后的离线暴力破解成本提高几个数量级。
- 如果 `DEBUG = True` 忘了关就上线了会有什么严重后果？ → 除泄露详细报错堆栈、源代码片段和环境变量密钥外，Django 在 `DEBUG=True` 下还会把**每一条执行过的 SQL 永久缓存在 `connection.queries` 内存中**，导致服务器内存持续暴涨直至 OOM 崩溃！

---

### 20. 从 Django / Flask 渐进迁移或混合挂载 FastAPI 的生产实践

**答案要点：**

真实企业中很少推倒重写存量系统，面试官非常看重候选人**平滑演进的架构落地能力**。将老 Django/Flask 项目渐进迁移到 FastAPI，业界有 3 种成熟策略：

1. **策略一：网关层绞杀者模式（Strangler Fig Pattern，生产最推荐）**：
   - 在前置 **Nginx / Envoy / APISIX** 网关按 URL 前缀分流：老路径 `/api/v1/*` 和 `/admin/*` 继续走 Django/Flask，新业务或高并发/AI 路径 `/api/v2/*`、`/ai/*` 路由到独立的 FastAPI 服务。
   - **鉴权与数据共享**：两个服务共享同一套 JWT 公钥（或同一份 Redis Session 结构）和数据库；数据库 Schema 变更仍由单一责任方（如 Django Migrations 或独立 Alembic）统一维护，避免两边同时改表打架。
2. **策略二：进程内 ASGI/WSGI 混合挂载（适合单体小团队平滑过渡）**：
   - 利用 FastAPI 底层的 `WSGIMiddleware`，把旧 Flask 或 Django 应用直接挂载到 FastAPI 的子路径下（如 `fastapi_app.mount("/legacy", WSGIMiddleware(flask_app))`），单端口对外提供服务，逐步把接口从 `/legacy` 搬迁到 FastAPI 原生路由。
   - 注意事项：WSGI 请求会被放入线程池运行，高并发核心路由应尽早迁出。
3. **策略三：双向兼容迁移的 4 个核心红线**：
   - **响应格式与错误码严格兼容**：老前端依赖的 `{code, message, data}` 包装与状态码不能破坏。
   - **时间格式与时区一致**：Django 默认带时区（`USE_TZ=True`），FastAPI + SQLAlchemy 必须对齐 UTC 存储与 ISO-8601 序列化格式。
   - **灰度引流与影子流量对比（Traffic Mirroring）**：关键接口上线前，通过 Nginx `mirror` 把线上读请求复制一份打给 FastAPI，比对两边返回结果一致性后再切全量。

**代码：**

```python
# 策略二示例：在 FastAPI 中通过 WSGIMiddleware 挂载存量 Flask/Django 应用实现平滑过渡
from fastapi import FastAPI
from fastapi.middleware.wsgi import WSGIMiddleware
from legacy_flask_app import create_flask_app

app = FastAPI(title="Unified Gateway")

# 1. 新接口 / AI 接口使用 FastAPI 原生异步实现
@app.get("/api/v2/health")
async def health_v2():
    return {"status": "ok", "engine": "fastapi"}

# 2. 存量 Flask 接口挂载到 /legacy 路径（在线程池中兼容运行）
legacy_flask = create_flask_app()
app.mount("/legacy", WSGIMiddleware(legacy_flask))
```

```nginx
# 策略一示例：生产更推荐的 Nginx 绞杀者模式分流（进程完全隔离，互不影响稳定性）
upstream django_backend  { server 127.0.0.1:8001; }
upstream fastapi_backend { server 127.0.0.1:8002; }

server {
    listen 80;

    # AI 流式与新业务路由至 FastAPI
    location /api/v2/ {
        proxy_pass http://fastapi_backend;
        proxy_http_version 1.1;
        proxy_buffering off;              # 支持 SSE 实时流式推送
    }

    # 存量业务与 Admin 后台继续走 Django
    location / {
        proxy_pass http://django_backend;
    }
}
```

**追问点：**
- 策略二（进程内挂载）相比策略一（网关拆服务）有什么隐患？ → 进程内挂载共享同一个 Python 进程内存与依赖树，一旦老框架依赖旧版库（如旧版 Pydantic / SQLAlchemy）就会产生严重的**包版本冲突**，且老服务 OOM 会拖垮新服务；因此仅适合极小体量过渡，中大型项目应优先网关分流。
- 如果 FastAPI 和 Django 共用一个数据库，FastAPI 可以直接复用 Django ORM 吗？ → 理论上可以在 FastAPI 中初始化 `django.setup()` 并用异步 ORM，但**不推荐**——这会把整个 Django 同步包袱拖进 FastAPI；更清晰的做法是数据库表结构归属一方管理，FastAPI 使用独立的 SQLAlchemy 2.0 异步模型映射只读/所属表，或通过内部 RPC/HTTP 解耦数据归属。

---

## 本模块速记清单

1. **三大框架定位**：FastAPI 是 ASGI 异步 + Pydantic v2 类型驱动的现代 API/AI 首选；Django 是全栈开箱即用的中后台王者；Flask 是基于 Werkzeug + Jinja2 的同步微内核。
2. **FastAPI 快的本质**：ASGI 非阻塞事件循环解决 I/O 并发瓶颈 + Rust 编写的 Pydantic v2 加速校验序列化；纯 CPU 密集型任务三者同样受 GIL 限制。
3. **Flask 上下文隔离**：`request`/`current_app`/`g`/`session` 都是 `LocalProxy` 代理对象，Flask 2.2+ 底层用 `ContextVar` 实现线程与协程双隔离，`g` 生命周期仅限单次请求。
4. **Flask 工程化标配**：工厂模式 `create_app` + 延迟初始化 `ext.init_app(app)` + Blueprint 蓝图彻底解决循环导入；`before_first_request` 已废弃，请求结束清理放 `teardown_request/appcontext`。
5. **WSGI vs ASGI**：Flask 2.0+ 的 `async def` 仍跑在 WSGI 之上，无法原生撑高并发长连接；WSGI 生产需用 Gunicorn（`gthread`/`gevent`）+ `--max-requests` 防内存泄漏。
6. **Django 请求与中间件**：中间件遵循“入栈正序、出栈逆序”的洋葱模型；中间件顺序强敏感（Session 必须在 Auth 之前）。
7. **Django ORM 三板斧**：QuerySet 惰性求值，判空用 `exists()`、计数用 `count()`、大表遍历用 `iterator()`；并发更新用 `F()` 原子表达式防竞态；N+1 问题单值关联用 `select_related`（SQL JOIN），集合关联用 `prefetch_related`（两次查询 + 内存组装）。
8. **Django Signal 避坑**：Signal 是同步执行且批量更新不触发；严禁用来编排核心业务，发 Celery/MQ 副作用必须套在 `transaction.on_commit()` 中。
9. **DRF 请求链路与提速**：`APIView.initial()` 严格按 **认证 -> 权限 -> 限流** 顺序执行；序列化慢优先排查 `SerializerMethodField` 隐蔽 N+1，热点读接口可用 `values()` + `orjson` 提速 5~10 倍。
10. **渐进迁移最佳实践**：生产首选 Nginx 绞杀者模式按路径分流（共享 JWT 契约、单一责任方管 DDL），小体量过渡可用 `WSGIMiddleware` 挂载，避免盲目推倒重写。
