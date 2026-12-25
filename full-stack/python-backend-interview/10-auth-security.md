# 后端认证鉴权、权限模型与 Web 安全

本模块聚焦企业级 Python 后端（FastAPI + SQLAlchemy 2.0 + Redis）的**身份认证、细粒度权限治理与服务端纵深安全防御**，覆盖中高级后端与全栈面试中最高频的 Token 体系、RBAC/多租户隔离及 OWASP Top 10 服务端攻防考点，帮助有前端背景的开发者打通全链路安全设计直觉。

## 目录

- **一、认证机制与 Token 体系**
  - 1. 认证（Authentication）与授权（Authorization）的区别与服务端完整鉴权链路
  - ★ 2. Session/Cookie 与 JWT 深度对比及生产架构选型
  - ★ 3. JWT 三段结构、签名算法（HS256 vs RS256）与 `alg: none` / 密钥轮换安全陷阱
  - ★ 4. Access Token + Refresh Token 双 Token 机制与服务端主动吊销/踢人下线方案
  - 5. OAuth 2.0 授权码模式 + PKCE 与 OIDC 单点登录（SSO）服务端实现
  - 6. 微信/第三方扫码登录与微信小程序登录后端完整流程
- **二、企业级权限模型设计**
  - ★ 7. RBAC 权限模型核心 5 表设计与 FastAPI 细粒度权限依赖实现
  - 8. 权限模型选型对比：RBAC vs ABAC vs ReBAC 分别适用于什么业务场景？
  - ★ 9. 行级数据权限与多租户数据隔离：`tenant_id` 自动注入与防越权泄露实践
  - ★ 10. 角色/按钮/接口权限变更后如何实时生效？缓存一致性与性能如何权衡？
  - 11. 开放平台鉴权设计：API Key 与 AK/SK 请求签名机制
- **三、服务端安全纵深防御**
  - ★ 12. 密码安全存储：为什么绝不能用 MD5/SHA256，而必须使用 Argon2id/bcrypt + 随机盐？
  - ★ 13. SQL 注入底层原理与防御体系：参数化查询、ORM 误用坑与动态排序白名单
  - ★ 14. 水平越权与垂直越权（IDOR）成因与后端系统化防御清单
  - ★ 15. XSS 与 CSRF 的服务端纵深防御：HttpOnly、SameSite 与 CSRF Token 机制
  - ★ 16. SSRF（服务端请求伪造）成因、云元数据泄露危害与内网 IP 拦截防护
  - 17. CORS 跨域服务端安全配置陷阱：为什么不能同时配置 `*` 与 `Allow-Credentials: true`？
  - 18. 接口签名防篡改与 Timestamp + Nonce 防重放攻击机制设计
  - 19. 文件上传全链路安全校验：MIME 欺骗、文件头魔数检测与对象存储隔离
  - 20. 登录接口防暴力破解、撞库与高频接口防刷限流策略
  - 21. 敏感数据加密存储、响应/日志脱敏与企业级操作审计合规设计
  - 22. Python/FastAPI 生产级 HTTP 安全响应头与依赖供应链安全加固
- **本模块速记清单**

---

## 一、认证机制与 Token 体系

### 1. 认证（Authentication）与授权（Authorization）的区别与服务端完整鉴权链路

**答案要点：**
核心结论：**认证（AuthN）解决“你是谁”，授权（AuthZ）解决“你能干什么”**；两者在 HTTP 状态码、执行顺序和架构层次上严格分离，认证永远在授权之前。

1. **核心差异对比**：

| 维度 | 认证（Authentication / AuthN） | 授权（Authorization / AuthZ） |
| :--- | :--- | :--- |
| 核心问题 | 你是谁？（身份核验） | 你能访问哪个接口/哪条数据？（权限判定） |
| 常见凭据 | 账密、短信验证码、JWT、Session ID、Passkey | 角色（Role）、权限码（Permission）、ACL 策略 |
| 失败 HTTP 状态码 | `401 Unauthorized`（未认证/凭据失效，应引导重新登录） | `403 Forbidden`（已识别身份但权限不足，重登也没用） |
| 执行阶段 | 网关层 / 认证依赖（解析用户身份上下文） | 路由权限依赖（功能权限）+ Service/DAO 层（数据权限） |

2. **服务端标准请求鉴权 5 步链路**：
   - **Step 1（网关/中间件层）**：HTTPS 终结、IP 限流、签名/防重放校验。
   - **Step 2（身份认证 AuthN）**：从 `Authorization: Bearer <token>` 或 `Cookie` 提取凭据，验签、检查过期时间及吊销状态，构建 `CurrentUser` 上下文对象。
   - **Step 3（功能授权 AuthZ - 接口级）**：校验 `CurrentUser` 是否具备目标接口所需权限码（如 `order:refund`），不通过直接抛 `403`。
   - **Step 4（数据授权 AuthZ - 行级/租户级）**：在查询与修改 SQL 中强制拼接 `tenant_id` 或 `owner_id` 过滤条件，防止水平越权。
   - **Step 5（审计日志）**：异步记录敏感操作者、目标资源 ID、IP 及结果。

3. **前端类比**：前端路由守卫 `router.beforeEach` 检查本地有没有登录态相当于 **AuthN**，页面内 `v-permission="'order:delete'"` 控制按钮显隐相当于 **AuthZ**；但前端控制仅做体验优化，**真正决定安全边界的永远是后端两层校验**。

**代码：**
```python
from dataclasses import dataclass
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

app = FastAPI()
bearer_scheme = HTTPBearer(auto_error=False)

@dataclass(frozen=True)
class CurrentUser:
    user_id: int
    tenant_id: int
    permissions: frozenset[str]

# 1. AuthN：解析身份，失败返回 401
async def get_current_user(
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> CurrentUser:
    if creds is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # 生产中此处校验 JWT 签名、exp 与 Redis 吊销态
    if creds.credentials != "valid-demo-token":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return CurrentUser(user_id=1001, tenant_id=10, permissions=frozenset({"order:read"}))

# 2. AuthZ：校验功能权限，失败返回 403
def require_permission(perm: str):
    async def checker(user: Annotated[CurrentUser, Depends(get_current_user)]) -> CurrentUser:
        if perm not in user.permissions:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Missing permission: {perm}")
        return user
    return checker

@app.delete("/api/v1/orders/{order_id}")
async def delete_order(
    order_id: int,
    user: Annotated[CurrentUser, Depends(require_permission("order:delete"))],
):
    # 3. 数据级 AuthZ：后续在 DAO 层强制带上 user.tenant_id / user.user_id
    return {"deleted": order_id, "operator": user.user_id}
```

**追问点：**
- 为什么 HTTP 401 英文叫 `Unauthorized` 却表示“未认证”？ → 这是早期 RFC 历史命名遗留，规范中明确 401 代表身份凭证缺失或无效（需附带 `WWW-Authenticate` 响应头），403 `Forbidden` 才表示“已认证但无权访问”；前后端联调时前端通常只对 401 触发静默刷新 Token 或跳登录页，对 403 弹出“无权限”提示。
- 认证逻辑应该放在 FastAPI Middleware 还是 `Depends` 依赖注入里？ → 优先放在 `Depends` 中。因为 Middleware 对所有路由全局生效（需维护繁琐的白名单如 `/health`、`/docs`、`/login`），且无法自动融入 OpenAPI 文档和强类型注入；仅在需要全局透传 `request_id` 或日志上下文时使用轻量中间件。

---

### ★ 2. Session/Cookie 与 JWT 深度对比及生产架构选型

**答案要点：**
核心结论：**Session/Cookie 是“服务端有状态凭据”，JWT 是“客户端自包含无状态凭据”**；二者没有绝对优劣，生产中往往结合业务形态选择，或采用“**短效 JWT + Redis 轻状态控制**”的混合方案。

1. **深度维度对比**：

| 对比维度 | Session + Cookie（Redis 集中存储） | JWT（JSON Web Token） |
| :--- | :--- | :--- |
| 状态存储位置 | 服务端（Redis），浏览器只存随机 `session_id` | 客户端（Payload 自包含 `uid/role/exp`） |
| 主动失效/踢人 | **极易**：直接 `DEL session:{id}` 秒级生效 | **困难**：签发后到期前天然有效，需引入黑名单/版本号 |
| 横向扩展与微服务 | 需共享 Redis 集群，每次请求有 1 次内网 RTT | 网关或各服务用公钥本地验签，适合跨服务透传 |
| 移动端 / 跨端 / 跨域 | Cookie 在 App、小程序、第三方 API 场景适配繁琐 | 放 `Authorization: Bearer` 天然跨端、跨域无阻碍 |
| 带宽与信息泄露风险 | `session_id` 仅 32B，不含业务信息 | 体积较大（几百字节），Payload 仅 Base64Url 编码**非加密** |
| CSRF 风险 | 浏览器自动携带 Cookie，**天然受 CSRF 威胁** | 若放内存/Header 手动携带可免 CSRF；若放 localStorage 怕 XSS |

2. **2026 生产架构选型建议**：
   - **纯 Web 后台管理系统（高安全/强可控）**：优先 **Redis Session + HttpOnly/Secure/SameSite=Lax Cookie**，踢人、改权限、续期滑动过期（Sliding Expiration）都最顺滑。
   - **多端统一（Web + H5 + 小程序 + App）或微服务架构**：采用 **短效 Access JWT（10~15 分钟） + 有状态 Refresh Token（存 Redis + HttpOnly Cookie 或安全存储）**。
   - **BFF 架构（前后端同域）**：浏览器只拿 HttpOnly Cookie 里的 Session ID，BFF 层将 Session 换取内网短效 JWT 透传给下游 Python/Go 微服务，兼得浏览器端安全与微服务无状态。

3. **前端类比**：Session 就像商场的**寄存牌**（牌子上只有编号，东西全在服务端柜子里，随时可作废）；JWT 就像带防伪钢印的**登机牌**（姓名、舱位、有效期都印在票面上，检票员验钢印即可放行，但印出后很难临时收回）。

**代码：**
```python
import secrets
from fastapi import FastAPI, HTTPException, Request, Response
from redis.asyncio import Redis

app = FastAPI()
redis_client = Redis.from_url("redis://localhost:6379/0", decode_responses=True)
SESSION_TTL = 3600 * 2  # 2小时滑动过期

@app.post("/auth/session/login")
async def session_login(response: Response):
    # 1. 使用密码学安全随机数生成高熵 Session ID（至少 256 bit）
    sid = secrets.token_urlsafe(32)
    await redis_client.hset(f"sess:{sid}", mapping={"uid": "1001", "tenant_id": "10"})
    await redis_client.expire(f"sess:{sid}", SESSION_TTL)

    # 2. 安全 Cookie 三件套：HttpOnly 防 XSS 窃取，Secure 仅 HTTPS，SameSite 防 CSRF
    response.set_cookie(
        key="sid",
        value=sid,
        max_age=SESSION_TTL,
        httponly=True,
        secure=True,
        samesite="lax",
    )
    return {"ok": True}

@app.get("/auth/session/me")
async def session_me(request: Request):
    sid = request.cookies.get("sid")
    if not sid:
        raise HTTPException(status_code=401, detail="Not logged in")
    data = await redis_client.hgetall(f"sess:{sid}")
    if not data:
        raise HTTPException(status_code=401, detail="Session expired")
    # 3. 滑动续期（可优化为剩余时间不足一半时再 EXPIRE，减少写放大）
    await redis_client.expire(f"sess:{sid}", SESSION_TTL)
    return data
```

**追问点：**
- JWT 存放在前端 `localStorage` 还是 `HttpOnly Cookie` 更安全？ → 二者对应不同攻击面：`localStorage` 可被任意 XSS 脚本直接 `localStorage.getItem` 盗走，无法防御第三方依赖投毒；`HttpOnly Cookie` 无法被 JS 读取，配合 `SameSite=Lax/Strict` + CSRF Token 安全性显著高于 `localStorage`。最佳实践是 Refresh Token 放 `HttpOnly Cookie`，短效 Access Token 仅存前端内存变量。
- 如果采用 Redis Session，Redis 挂了会导致全站掉登录吗？ → 会，因此生产必须部署 Redis Sentinel 或 Cluster 主从高可用 + AOF 持久化；但即便如此，Session 仍比直接查 MySQL 快两个数量级，单机 Redis 即可轻松扛住 5~10 万 QPS 的读鉴权。

---

### ★ 3. JWT 三段结构、签名算法（HS256 vs RS256）与 `alg: none` / 密钥轮换安全陷阱

**答案要点：**
核心结论：JWT 由 **`Header.Payload.Signature`** 三段 Base64Url 拼接而成，**签名只防篡改不防偷看**；服务端验签时必须**显式限定算法白名单**，并在分布式场景优先采用 **RS256/EdDSA 非对称签名 + `kid` 密钥轮换**。

1. **三段结构拆解**：
   - **Header**：声明令牌类型与算法，如 `{"alg": "RS256", "typ": "JWT", "kid": "key-2026-01"}`。
   - **Payload**：标准注册声明（`sub` 用户 ID、`iss` 签发者、`aud` 受众、`exp` 过期、`iat` 签发时间、`jti` 唯一 ID）+ 少量非敏感业务字段（绝不能放密码、手机号、身份证）。
   - **Signature**：对 `base64url(Header) + "." + base64url(Payload)` 做 HMAC 或非对称私钥签名。

2. **HS256 vs RS256 / EdDSA 选型对比**：

| 维度 | HS256（对称 HMAC-SHA256） | RS256 / EdDSA（非对称 RSA / Ed25519） |
| :--- | :--- | :--- |
| 密钥机制 | 签发与验签共用**同一把 Secret** | 认证中心持有**私钥签发**，各业务服务持**公钥验签** |
| 安全边界 | 任意微服务泄露 Secret 即可伪造全站任意用户 Token | 业务服务仅有公钥，无法伪造 Token，符合最小权限原则 |
| 性能与体积 | 签名/验签极快 | RS256 略慢；**EdDSA (Ed25519)** 兼顾非对称安全与高性能 |
| 适用场景 | 单体应用或信任边界完全一致的内部小系统 | 微服务集群、API 网关、对外 OIDC/JWKS 公钥分发 |

3. **经典 JWT 安全陷阱与防护**：
   - **`alg: none` 漏洞**：攻击者把 Header 改为 `{"alg": "none"}` 并删掉签名段；若后端库未限制算法可能直接放行。**解法**：PyJWT `jwt.decode` 必须显式传入 `algorithms=["RS256"]` 白名单。
   - **算法混淆攻击（RS256 -> HS256）**：攻击者拿到服务端公开的 RSA 公钥，把 Header 的 `alg` 改成 `HS256`，并用该公钥当成 HMAC 密钥签出伪造 Token。**解法**：严格绑定算法列表，绝不信任 Token Header 里的 `alg` 字段决定验签逻辑。
   - **弱密钥离线爆破**：HS256 使用 `"secret123"` 这类短密钥，攻击者拿到 Token 即可本地用 `hashcat` 毫秒级爆破。**解法**：HS256 密钥至少 256 bit 高熵随机串。
   - **无感密钥轮换（Key Rotation）**：Header 中携带 `kid`（Key ID），认证中心发布 `/.well-known/jwks.json` 公钥集，新旧密钥在过渡期（至少覆盖最大 Token TTL）并存：新签发用新私钥，验签根据 `kid` 查表同时兼容新旧公钥，过渡期后下线旧密钥。

**代码：**
```python
from datetime import datetime, timedelta, timezone
import jwt  # PyJWT >= 2.8 + cryptography

# 模拟 JWKS 多版本密钥库，支持平滑轮换
PRIVATE_KEYS: dict[str, str] = {
    "key-2026-04": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----",
}
PUBLIC_KEYS: dict[str, str] = {
    "key-2026-01": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----",  # 过渡期旧公钥
    "key-2026-04": "-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----",  # 当前新公钥
}
ACTIVE_KID = "key-2026-04"

def issue_access_token(user_id: int, tenant_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "tid": tenant_id,
        "iss": "auth.example.com",
        "aud": "api.example.com",
        "iat": now,
        "exp": now + timedelta(minutes=15),
    }
    return jwt.encode(
        payload,
        PRIVATE_KEYS[ACTIVE_KID],
        algorithm="RS256",
        headers={"kid": ACTIVE_KID},
    )

def verify_access_token(token: str) -> dict:
    # 1. 先仅读取未验签 Header 中的 kid（绝不信任其中的 alg）
    unverified_header = jwt.get_unverified_header(token)
    kid = unverified_header.get("kid")
    pub_key = PUBLIC_KEYS.get(kid)
    if not pub_key:
        raise jwt.InvalidTokenError("Unknown kid")

    # 2. 强指定 algorithms 白名单 + 强制校验 iss/aud/exp/sub
    return jwt.decode(
        token,
        pub_key,
        algorithms=["RS256"],
        audience="api.example.com",
        issuer="auth.example.com",
        options={"require": ["exp", "sub", "iat"]},
    )
```

**追问点：**
- 如果业务上真的需要在 Token 里传递敏感信息怎么办？ → 不要把敏感字段放进 JWS（普通 JWT），要么只在 Token 里存用户 ID 让后端查缓存，要么采用 **JWE（JSON Web Encryption）** 对 Payload 加密，但绝大多数场景直接存最小标识（`sub` + `tid`）更轻便安全。
- `jwt.decode` 校验 `exp` 时，多台服务器时钟略有偏差怎么处理？ → PyJWT 支持传 `leeway=timedelta(seconds=30)` 容忍小范围时钟偏移，同时生产环境服务器必须配置 NTP/Chrony 时钟同步。

---

### ★ 4. Access Token + Refresh Token 双 Token 机制与服务端主动吊销/踢人下线方案

**答案要点：**
核心结论：**短效 Access Token（10~15 分钟）负责高频鉴权，长效 Refresh Token（7~30 天，服务端落 Redis）负责静默续期**；同时结合 **Redis 黑名单（`jti`）+ 用户令牌版本号（`token_version`）**，即可彻底解决 JWT 无法主动踢人下线的痛点。

1. **双 Token 协作流程与 Refresh Token Rotation（轮换防盗用）**：
   - 登录成功签发：短效 Access Token（AT，15 min）+ 长效 Refresh Token（RT，14 天，存入 Redis `rt:{jti} -> {uid, family_id, used: 0}`）。
   - 前端请求遇到 `401` 时，携带 RT 调用 `/auth/refresh`：
     1. 服务端校验 RT 合法性及 Redis 中是否存在。
     2. **RT 轮换（Rotation）**：将旧 RT 标记失效并签发一对全新 AT + 新 RT。
     3. **重放复用检测（Reuse Detection）**：若一个**已被使用过**的旧 RT 再次发起刷新，说明 RT 已泄露被黑客抢先使用，服务端立即吊销该 `family_id` 下所有 RT，强制用户重新登录。

2. **服务端主动吊销 / 踢人下线的 3 种主流方案**：

| 方案 | 实现原理 | 适用场景 | 优点与代价 |
| :--- | :--- | :--- | :--- |
| **`jti` 黑名单** | 登出时将 AT 的 `jti` 写入 Redis，TTL = AT 剩余有效期 | 单设备主动登出 | Redis 只存登出后未过期的少量 Key，内存占用极低 |
| **`token_version` 版本号** | 用户改密/封禁时 `INCR user:ver:{uid}`；验签比对 `payload.ver >= redis_ver` | 改密码全端下线、管理员封号 | 一个整数键即可让该用户所有历史 AT/RT 瞬间作废 |
| **短效 AT + 只管 RT** | AT 仅设 5 分钟不查 Redis，踢人只删 Redis 中的 RT | 极致高并发、可容忍 5 分钟延迟失效 | 零 Redis 读开销，但不适合金融/风控秒级封禁场景 |

3. **前端并发刷新防竞态**：页面同时发出 5 个接口都返回 401 时，前端需用 **Promise 单例锁**合并为 1 次 `/auth/refresh` 请求，其余 4 个请求挂起排队等待新 AT 后重放；同时后端可对刚轮换的旧 RT 给予 3~5 秒宽限期（Grace Period）防止弱网重传误判。

**代码：**
```python
import uuid
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import HTTPException
from redis.asyncio import Redis

SECRET_KEY = "replace-with-256bit-secret-in-env"

async def verify_and_check_revocation(token: str, redis: Redis) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired token") from exc

    uid = payload["sub"]
    jti = payload["jti"]
    token_ver = int(payload.get("ver", 0))

    # 使用 Pipeline 合并 2 次 Redis 查询为 1 次 RTT
    async with redis.pipeline(transaction=False) as pipe:
        pipe.exists(f"jwt:bl:{jti}")
        pipe.get(f"user:ver:{uid}")
        is_blacklisted, current_ver = await pipe.execute()

    if is_blacklisted:
        raise HTTPException(status_code=401, detail="Token has been revoked")
    if current_ver is not None and token_ver < int(current_ver):
        raise HTTPException(status_code=401, detail="Credentials invalidated, please re-login")
    return payload

async def logout_current_device(payload: dict, redis: Redis) -> None:
    """单端登出：将当前 AT 加入黑名单，TTL 设为剩余过期时间"""
    remain_sec = max(1, int(payload["exp"] - datetime.now(timezone.utc).timestamp()))
    await redis.setex(f"jwt:bl:{payload['jti']}", remain_sec, "1")

async def kick_all_devices(user_id: int, redis: Redis) -> None:
    """改密 / 封号：自增用户版本号，使所有历史设备 AT/RT 秒级失效"""
    await redis.incr(f"user:ver:{user_id}")
    # 同时清理该用户所有 Refresh Token 集合
    rt_keys = await redis.smembers(f"user:rts:{user_id}")
    if rt_keys:
        await redis.delete(*[f"rt:{k}" for k in rt_keys], f"user:rts:{user_id}")
```

**追问点：**
- 既然每次验签都要查一次 Redis 的 `jwt:bl` 和 `user:ver`，那和直接用 Redis Session 还有什么区别？ → 本质上这就是“轻状态 JWT”：一方面 JWT 自带基础 Claims 且可跨网关/微服务透传，另一方面对低敏感读接口甚至可跳过黑名单只做本地验签，仅在高敏感接口或网关层统一查 Redis；如果全站所有接口都强依赖 Redis 校验且只在同域浏览器跑，直接用 Redis Session 反而更简单。
- 如何实现“单点登录踢掉前一个登录设备（互踢）”？ → 维护 `user:active_jti:{uid} = current_jti`，新设备登录时覆盖该值；验签时判断 `payload.jti == active_jti`，不等则返回特定错误码（如 `40102`）提示“您的账号已在另一台设备登录”。

---

### 5. OAuth 2.0 授权码模式 + PKCE 与 OIDC 单点登录（SSO）服务端实现

**答案要点：**
核心结论：**OAuth 2.0 解决的是“第三方授权”（我是微信，我允许你访问用户头像），OIDC（OpenID Connect）是在 OAuth 2.0 之上补齐 `ID Token` 标准的“身份认证与单点登录协议”**；现代规范（OAuth 2.1 草案）要求所有公开客户端与 Web 应用都采用 **Authorization Code + PKCE**，全面废弃隐式模式（Implicit）和密码模式（ROPC）。

1. **Authorization Code + PKCE 完整服务端流程**：
   - **Step 1（发起授权）**：客户端生成随机高熵串 `code_verifier`，计算 `code_challenge = BASE64URL(SHA256(code_verifier))` 和防 CSRF 的随机 `state`（存服务端 Session/Redis），重定向到 IdP `/authorize?response_type=code&client_id=...&redirect_uri=...&state=...&code_challenge=...&code_challenge_method=S256&scope=openid profile`。
   - **Step 2（用户同意并回调）**：IdP 认证用户后，通过浏览器 302 回调 `redirect_uri?code=xxx&state=yyy`。
   - **Step 3（服务端后端换票）**：
     1. 校验 `state` 与本地一致且一次性消费（防登录态 CSRF 绑定攻击）。
     2. 后端通过内网/HTTPS `POST /token` 提交 `code` + `client_secret`（机密客户端）+ `code_verifier` 换取 `access_token` 和 `id_token`。
     3. IdP 校验 `SHA256(code_verifier) == code_challenge` 且 `code` 仅允许使用一次（通常有效期 60 秒）。
   - **Step 4（OIDC 验签建会话）**：服务端用 IdP 的 JWKS 公钥验签 `id_token`（JWT），校验 `nonce`、`iss`、`aud`、`exp`，提取 `sub` 完成本地用户绑定与会话创建。

2. **PKCE 的核心价值**：即便授权码 `code` 在浏览器重定向、移动端 Custom URL Scheme 劫持中被截获，攻击者没有原始 `code_verifier`，也无法向 `/token` 端点换取 Token。

3. **多系统 OIDC SSO（单点登录）机制**：
   - 系统 A、B 均接入统一认证中心（IdP，如 Keycloak / Authing / 自研 OIDC Server）。
   - 用户在系统 A 登录时，已在 IdP 域下种下登录态 Cookie；随后访问系统 B 跳到 IdP 时，IdP 发现已有全局会话，无需用户输入密码直接签发 `code` 跳回系统 B，实现全公司系统“一处登录，处处通行”。

**代码：**
```python
import base64
import hashlib
import secrets
from urllib.parse import urlencode
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from redis.asyncio import Redis

app = FastAPI()
redis = Redis.from_url("redis://localhost:6379/0", decode_responses=True)

OIDC_AUTH_URL = "https://idp.example.com/oauth2/authorize"
OIDC_TOKEN_URL = "https://idp.example.com/oauth2/token"
CLIENT_ID = "my-web-client"
CLIENT_SECRET = "my-client-secret"
REDIRECT_URI = "https://app.example.com/auth/oidc/callback"

@app.get("/auth/oidc/login")
async def oidc_login():
    state = secrets.token_urlsafe(24)
    code_verifier = secrets.token_urlsafe(48)
    digest = hashlib.sha256(code_verifier.encode()).digest()
    code_challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()

    # 将 state 与 code_verifier 绑定存入 Redis，有效期 5 分钟
    await redis.setex(f"oidc:state:{state}", 300, code_verifier)
    params = {
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": "openid profile email",
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    return RedirectResponse(f"{OIDC_AUTH_URL}?{urlencode(params)}")

@app.get("/auth/oidc/callback")
async def oidc_callback(code: str, state: str):
    # 原子读取并删除 state，防重放与登录 CSRF
    code_verifier = await redis.getdel(f"oidc:state:{state}")
    if not code_verifier:
        raise HTTPException(status_code=400, detail="Invalid or expired state")

    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.post(
            OIDC_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": REDIRECT_URI,
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "code_verifier": code_verifier,
            },
        )
        resp.raise_for_status()
        tokens = resp.json()

    # 生产中此处需用 IdP JWKS 公钥验签 tokens["id_token"] 并创建本地会话
    return {"status": "authenticated", "has_id_token": "id_token" in tokens}
```

**追问点：**
- 为什么 OAuth 2.0 必须先拿 `code` 再由后端换 `access_token`，而不是像隐式模式那样直接把 `access_token` 放在重定向 URL 里？ → URL（包含 query 和 fragment）极易通过浏览器历史记录、代理日志、Referer 或恶意脚本泄露；授权码是一次性短效凭据，必须经由服务端背靠背（Back-channel）配合 `client_secret` 和 `code_verifier` 换票，保证最终 Token 永不暴露在 URL 中。
- 多系统 SSO 如何实现“单点登出（Single Logout）”？ → IdP 在用户退出时，通过 Back-Channel Logout（服务端异步 HTTP POST 携带 `logout_token` JWT 通知各接入子系统）或 Front-Channel（隐藏 iframe 逐一触发子系统登出接口），各子系统收到后清理本地 Session 或自增本地 `token_version`。

---

### 6. 微信/第三方扫码登录与微信小程序登录后端完整流程

**答案要点：**
核心结论：无论是微信开放平台 PC 扫码、自研 App 扫 PC 二维码，还是微信小程序登录，本质都是**用临时一次性凭证（`code` / `qr_ticket`）在后端完成可信身份换取，再与本系统账号体系通过 `unionid` / `openid` 建立绑定**。

1. **微信小程序登录完整后端流程**：
   - **Step 1**：小程序前端调用 `wx.login()` 获取临时登录凭证 `code`（5 分钟有效，只能用一次），发给业务后端 `POST /auth/wechat/miniapp`。
   - **Step 2**：后端携带 `appid` + `appsecret`（绝不放前端）+ `js_code` 请求微信服务端 `jscode2session` 接口。
   - **Step 3**：微信返回 `openid`（当前小程序下用户唯一标识）、`unionid`（同一微信开放平台下多应用统一标识）和 `session_key`。
   - **Step 4**：后端以 `unionid`（优先）或 `openid` 查本地 `user_oauth` 表：已存在则直接签发本系统 Token；不存在则创建新用户或返回临时绑定票据引导绑定手机号。**注意：`session_key` 严禁下发给前端**，仅存后端用于后续解密手机号或数据验签。

2. **自研 PC 网页扫码登录（App 扫 PC 二维码）状态机**：
   - **状态流转**：`WAITING`（待扫码） → `SCANNED`（已扫码待手机确认） → `CONFIRMED`（已确认，携带一次性登录 ticket） / `EXPIRED`（2 分钟过期） / `CANCELLED`。
   - **交互机制**：
     1. PC 端请求后端生成 `qr_id`（高熵随机串），存入 Redis `qr:{qr_id} = {"status": "WAITING"}`（TTL 120s），前端渲染二维码并开启 SSE/WebSocket 或短轮询查询状态。
     2. 已登录的手机 App 扫描二维码拿到 `qr_id`，携带 App 自身的登录 Token 调用后端 `/qr/scan` 将状态改为 `SCANNED`，同时展示确认页。
     3. 用户在 App 点击“确认登录”，调用 `/qr/confirm` 将 `uid` 写入 Redis 并将状态改为 `CONFIRMED`、生成一次性 `exchange_ticket`。
     4. PC 端收到 `CONFIRMED` 与 `exchange_ticket` 后换取 PC 端独立会话 Cookie/Token，并立即销毁 `qr:{qr_id}`。

**代码：**
```python
import json
import secrets
from fastapi import APIRouter, Depends, HTTPException
from redis.asyncio import Redis

router = APIRouter(prefix="/auth/qr")

async def get_redis() -> Redis:
    return Redis.from_url("redis://localhost:6379/0", decode_responses=True)

@router.post("/create")
async def create_qr(redis: Redis = Depends(get_redis)):
    qr_id = secrets.token_urlsafe(24)
    await redis.setex(f"qr:{qr_id}", 120, json.dumps({"status": "WAITING"}))
    return {"qr_id": qr_id, "expire_in": 120}

@router.post("/confirm")
async def confirm_qr(qr_id: str, current_uid: int, redis: Redis = Depends(get_redis)):
    # 此接口需 App 端已认证用户调用（current_uid 来自 App Token）
    key = f"qr:{qr_id}"
    raw = await redis.get(key)
    if not raw:
        raise HTTPException(status_code=400, detail="QR code expired")
    state = json.loads(raw)
    if state["status"] not in ("WAITING", "SCANNED"):
        raise HTTPException(status_code=409, detail="Invalid QR state")

    ticket = secrets.token_urlsafe(32)
    # 原子更新为已确认，30 秒内供 PC 端一次性换票
    await redis.setex(key, 30, json.dumps({"status": "CONFIRMED", "uid": current_uid, "ticket": ticket}))
    return {"ok": True}

@router.get("/poll/{qr_id}")
async def poll_qr(qr_id: str, redis: Redis = Depends(get_redis)):
    raw = await redis.get(f"qr:{qr_id}")
    if not raw:
        return {"status": "EXPIRED"}
    data = json.loads(raw)
    if data["status"] == "CONFIRMED":
        # 一次性消费，防止同一二维码被多人重复换取会话
        await redis.delete(f"qr:{qr_id}")
        return {"status": "CONFIRMED", "ticket": data["ticket"]}
    return {"status": data["status"]}
```

**追问点：**
- 微信的 `openid` 和 `unionid` 有什么区别？多端业务为什么必须设计独立的 `user_oauth` 关联表？ → 同一微信用户在小程序、公众号、App 下的 `openid` 各不相同，只有绑定到同一开放平台后 `unionid` 才一致；将第三方身份独立成 `user_oauth(user_id, provider, openid, unionid)` 表，可以支持一个主账号同时绑定微信、手机号、邮箱、企业微信，不会因换端产生重复脏账号。
- PC 扫码登录如何防止“钓鱼二维码（跨站诱导扫码）”？ → 二维码页面需标注登录域名与地区，App 确认页明确展示“正在登录 XX 网站（IP 属地：上海）”并要求用户二次点击确认，同时缩短二维码有效期（60~120 秒）且扫描后立即失效不可复用。

---

## 二、企业级权限模型设计

### ★ 7. RBAC 权限模型核心 5 表设计与 FastAPI 细粒度权限依赖实现

**答案要点：**
核心结论：**RBAC（基于角色的访问控制）通过“用户 ↔ 角色 ↔ 权限”两层多对多解耦**，标准企业级落地至少包含 **5 张核心表**（用户、角色、权限、用户角色关联、角色权限关联），在 FastAPI 中结合 `Depends` 依赖注入与 Redis 权限集缓存即可优雅落地。

1. **核心 5 表 ER 设计**：
   - `sys_user`：用户基础表（`id`, `tenant_id`, `username`, `password_hash`, `status`）。
   - `sys_role`：角色表（`id`, `tenant_id`, `code`, `name`, `data_scope`）。
   - `sys_permission`：权限资源表（`id`, `code` 如 `order:export`, `type` 菜单/按钮/API, `http_method`, `api_path`）。
   - `sys_user_role`：用户-角色多对多关联表（联合唯一索引 `(user_id, role_id)`）。
   - `sys_role_permission`：角色-权限多对多关联表（联合唯一索引 `(role_id, permission_id)`）。

2. **RBAC 演进层级（面试加分项）**：
   - **RBAC0**：基础 5 表模型。
   - **RBAC1（角色继承）**：如“大区经理”继承“门店店长”的全部权限（`parent_role_id`）。
   - **RBAC2（职责分离 SoD）**：互斥角色约束，如财务系统中“制单人”与“审批人”不能同时授予同一用户。
   - **RBAC3**：RBAC1 + RBAC2 的组合，大型 ERP/金融系统常用。

3. **鉴权最佳实践**：
   - 接口权限校验推荐基于**语义化权限码**（如 `order:refund`）而非硬编码 URL 路径（URL 重构或路径参数变更极易漏配）。
   - 超级管理员角色可设通配符 `*:*`，但建议仍经过显式审计日志，避免“隐式绕过”埋下安全隐患。

**代码：**
```python
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import ForeignKey, String, UniqueConstraint, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class SysRole(Base):
    __tablename__ = "sys_role"
    id: Mapped[int] = mapped_column(primary_key=True)
    tenant_id: Mapped[int] = mapped_column(index=True)
    code: Mapped[str] = mapped_column(String(64))

class SysPermission(Base):
    __tablename__ = "sys_permission"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(128), unique=True)  # 如 "order:refund"
    perm_type: Mapped[str] = mapped_column(String(16))           # MENU / BUTTON / API

class SysUserRole(Base):
    __tablename__ = "sys_user_role"
    __table_args__ = (UniqueConstraint("user_id", "role_id", name="uq_user_role"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("sys_role.id", ondelete="CASCADE"))

class SysRolePermission(Base):
    __tablename__ = "sys_role_permission"
    __table_args__ = (UniqueConstraint("role_id", "permission_id", name="uq_role_perm"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    role_id: Mapped[int] = mapped_column(ForeignKey("sys_role.id", ondelete="CASCADE"))
    permission_id: Mapped[int] = mapped_column(ForeignKey("sys_permission.id", ondelete="CASCADE"))

# 查询用户全部权限码（SQLAlchemy 2.0 异步写法，生产中配合 Redis 缓存）
async def load_user_permissions(db: AsyncSession, user_id: int) -> set[str]:
    stmt = (
        select(SysPermission.code)
        .join(SysRolePermission, SysRolePermission.permission_id == SysPermission.id)
        .join(SysUserRole, SysUserRole.role_id == SysRolePermission.role_id)
        .where(SysUserRole.user_id == user_id)
        .distinct()
    )
    result = await db.scalars(stmt)
    return set(result.all())

# FastAPI 细粒度权限依赖工厂（支持 AND / OR 组合）
def require_perms(*required: str, mode: str = "all"):
    async def dependency(user_perms: Annotated[set[str], Depends(lambda: {"order:read", "order:refund"})]):
        if "*:*" in user_perms:
            return True
        ok = all(p in user_perms for p in required) if mode == "all" else any(p in user_perms for p in required)
        if not ok:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        return True
    return dependency
```

**追问点：**
- 为什么不把用户的权限列表直接全部写进 JWT Payload 里？ → 第一，企业中一个管理员可能拥有上百个权限码，会导致 JWT 体积膨胀到数 KB，每次 HTTP 请求都浪费大量 Header 带宽甚至触发 Nginx `400 Request Header Too Large`；第二，权限变更后 JWT 无法立即更新。因此 JWT 里只放 `uid/tid`，权限集合放 Redis 缓存。
- 菜单、按钮和后端接口的权限如何保持一致，不出现“隐藏了按钮但接口没鉴权”的漏洞？ → 将前端路由/按钮与后端接口绑定到同一套 `permission.code`（例如 `order:export`），前端根据 `/me/permissions` 返回的权限码渲染按钮，后端对应接口同样声明 `Depends(require_perms("order:export"))`，实现“前后端同码同源”。

---

### 8. 权限模型选型对比：RBAC vs ABAC vs ReBAC 分别适用于什么业务场景？

**答案要点：**
核心结论：**90% 的中后台系统用 RBAC 即可搞定；涉及动态环境/复杂业务属性规则时引入 ABAC；涉及飞书文档、GitHub 仓库、网盘等“资源-人复杂协作关系”时必须使用 ReBAC**。

1. **三大权限模型深度对比**：

| 模型 | 核心思想 | 判定公式示例 | 典型适用场景 | 优缺点 |
| :--- | :--- | :--- | :--- | :--- |
| **RBAC**（基于角色） | 人 → 角色 → 权限 | `user.roles` 包含 `finance_admin` | OA、CRM、ERP、电商运营后台 | 简单直观、易审计；缺点是粒度一细就出现**角色爆炸**（如“北京区 VIP 订单只读员”） |
| **ABAC**（基于属性） | 主体/资源/环境/动作四维属性动态求值 | `user.dept == doc.dept AND doc.level <= 2 AND time in 9..18` | 政务保密、云厂商 IAM（AWS IAM）、金融风控审批 | 表达力极强、零角色爆炸；缺点是策略排查难（难回答“某用户到底能看哪些数据”） |
| **ReBAC**（基于关系） | 把权限建模成“主体-关系-对象”有向图（Google Zanzibar 思想） | `user:alice` 是 `folder:1` 的 `editor`，`doc:9` 属于 `folder:1` ⇒ 可编辑 `doc:9` | 飞书/Notion 协同文档、GitHub 组织仓库、企业网盘 | 天然支持任意层级文件夹继承与精准单文件分享；缺点是需要图遍历引擎（如 OpenFGA / SpiceDB） |

2. **真实工程中的混合落地（RBAC + ABAC / ReBAC）**：
   - 大多数成熟 SaaS 不会纯粹只用一种模型，而是**接口功能层用 RBAC**（粗粒度拦截），**资源行级层叠加轻量 ABAC**（如 `status == 'DRAFT' and creator_id == user.id`）或**接入 OpenFGA（ReBAC）**管理文档/知识库 ACL。
   - Python 生态常用工具：简单策略手写策略引擎或 `Casbin (pycasbin)`；复杂图关系权限用 `OpenFGA`（官方提供异步 Python SDK）。

**代码：**
```python
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Subject:
    user_id: int
    dept_id: int
    role_codes: frozenset[str]
    clearance_level: int

@dataclass(frozen=True)
class DocumentResource:
    doc_id: int
    owner_id: int
    dept_id: int
    confidential_level: int
    status: str  # DRAFT / PUBLISHED

class PolicyRule(Protocol):
    def evaluate(self, sub: Subject, res: DocumentResource, action: str) -> bool: ...

class AbacDocumentPolicy:
    """结合 RBAC 角色与 ABAC 属性的轻量策略引擎"""
    def evaluate(self, sub: Subject, res: DocumentResource, action: str) -> bool:
        if "super_admin" in sub.role_codes:
            return True
        # 规则 1：保密等级硬性约束
        if res.confidential_level > sub.clearance_level:
            return False
        # 规则 2：草稿仅本人可读写
        if res.status == "DRAFT":
            return res.owner_id == sub.user_id
        # 规则 3：已发布文档，同部门可读写，编辑需具备 editor 角色
        if action == "read":
            return res.dept_id == sub.dept_id
        if action == "write":
            return res.dept_id == sub.dept_id and "doc:editor" in sub.role_codes
        return False
```

**追问点：**
- 什么时候说明 RBAC 已经撑不住了，该升级到 ABAC 或 ReBAC？ → 当业务中开始出现大量“按部门/按地区/按单个项目拆分出来的角色”（角色数逼近甚至超过用户数），或者频繁出现“把这个单独文件只分享给外部某 3 个协作者”需求时，就说明超出了 RBAC 表达边界。
- 使用 ReBAC（如 OpenFGA）时，列表分页查询如何与 MySQL 数据库查询结合？ → 这是 ReBAC 的经典难点：若用户有权限的文档数较少，先调 OpenFGA `ListObjects` 拿到允许的 `doc_id` 集合再拼 `WHERE id IN (...)`；若数据量极大，则采用“业务表预过滤 + 批量 `BatchCheck`”或在关系变更时异步同步授权索引到 Elasticsearch/向量库。

---

### ★ 9. 行级数据权限与多租户数据隔离：`tenant_id` 自动注入与防越权泄露实践

**答案要点：**
核心结论：**多租户 SaaS 一旦跨租户串数据就是 P0 级事故**；绝不能依赖开发者在每个 SQL 里靠自觉手写 `WHERE tenant_id = ?`，必须在 **ContextVar 上下文 + ORM 全局事件拦截（或 PostgreSQL RLS）** 层面实现**自动注入与强制兜底**。

1. **多租户隔离 3 种物理方案对比**：

| 方案 | 原理 | 隔离强度 | 运维/成本 | 适用客户 |
| :--- | :--- | :--- | :--- | :--- |
| **独立数据库** | 每租户独立 DB 实例/库 | 最高 | 成本高，Schema 变更需批量迁移 | 金融、政企私有化/大客户 |
| **独立 Schema** | 同实例，每租户一个 Schema | 中高 | 租户过千后连接池与元数据膨胀 | 中型 B2B SaaS |
| **共享表 + `tenant_id`** | 所有表加 `tenant_id` 联合索引 | 逻辑隔离（依赖框架防呆） | 成本最低，支撑百万租户 | 绝大多数互联网 SaaS |

2. **共享表模式下如何防止研发漏写 `tenant_id`？**
   - **请求入口绑定上下文**：鉴权完成后，从**可信 Token**（绝不是前端传的 Header/Query 参数！）解析 `tenant_id` 写入 Python `contextvars.ContextVar`。
   - **SQLAlchemy 2.0 `do_orm_execute` 全局拦截**：监听所有 ORM `SELECT / UPDATE / DELETE` 语句，通过 `with_loader_criteria` 自动追加 `Model.tenant_id == current_tenant_id`；`INSERT` 时通过 `before_flush` 自动填充 `tenant_id`；如果上下文未设置 `tenant_id` 且未显式标记 `bypass_tenant=True`（如系统定时任务），直接抛异常**宁可报错也不泄露**。
   - **数据库底层兜底（PostgreSQL 强烈推荐）**：启用 **RLS（Row-Level Security）**，每次连接事务开始执行 `SET LOCAL app.tenant_id = '10'`，哪怕绕过 ORM 写原生 SQL 也绝对查不到别的租户数据。
   - **行级数据权限（Data Scope）**：在 `tenant_id` 之上，按角色配置 `ALL` / `DEPT_AND_CHILD`（本部门及子部门，利用部门 `ancestors` 路径前缀匹配）/ `SELF`（仅本人），由统一的 `DataScopeFilter` 生成查询条件。

**代码：**
```python
from contextvars import ContextVar
from sqlalchemy import Select, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, with_loader_criteria

# 异步安全的协程级上下文变量（每个 FastAPI 请求完全隔离）
current_tenant_id: ContextVar[int | None] = ContextVar("current_tenant_id", default=None)

class Base(DeclarativeBase):
    pass

class TenantMixin:
    tenant_id: Mapped[int] = mapped_column(index=True, nullable=False)

class Order(TenantMixin, Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[int] = mapped_column(nullable=False)

@event.listens_for(Session, "do_orm_execute")
def inject_tenant_filter(execute_state):
    """自动为所有继承 TenantMixin 的模型查询注入 tenant_id 过滤条件"""
    if execute_state.execution_options.get("bypass_tenant", False):
        return
    if not (execute_state.is_select or execute_state.is_update or execute_state.is_delete):
        return

    tid = current_tenant_id.get()
    if tid is None:
        raise RuntimeError("Tenant context missing! Refusing to execute unscoped query.")

    execute_state.statement = execute_state.statement.options(
        with_loader_criteria(
            TenantMixin,
            lambda cls: cls.tenant_id == tid,
            include_aliases=True,
        )
    )

@event.listens_for(Session, "before_flush")
def autofill_tenant_on_insert(session, flush_context, instances):
    tid = current_tenant_id.get()
    for obj in session.new:
        if isinstance(obj, TenantMixin):
            if tid is None:
                raise RuntimeError("Tenant context missing on insert!")
            obj.tenant_id = tid  # 强制覆写，防止外部传入伪造 tenant_id
```

**追问点：**
- 使用 `ContextVar` + `do_orm_execute` 拦截时，有什么容易踩的坑？ → 第一，如果开发者写了原生 SQL（`session.execute(text("SELECT ..."))`），ORM 拦截器不会生效，必须配合 Code Review 规范、静态扫描或 PostgreSQL RLS 兜底；第二，在 `asyncio.create_task` 或后台任务 `BackgroundTasks` 中要注意上下文拷贝，并在请求结束时 `reset(token)` 防止上下文污染；第三，缓存 Key（Redis）和 MQ 消息体也必须带上 `tenant_id` 前缀，否则缓存层仍会串租户。
- 多租户共享表下，MySQL 联合索引怎么建？ → 绝大多数高频查询索引都应将 `tenant_id` 放在最左前缀，如 `INDEX idx_tenant_created (tenant_id, created_at)`，既符合最左前缀原则，又避免不同租户数据混扫。

---

### ★ 10. 角色/按钮/接口权限变更后如何实时生效？缓存一致性与性能如何权衡？

**答案要点：**
核心结论：**采用“用户权限版本号 + Redis 权限快照缓存”的两级机制，配合事件驱动的精准失效（按角色或用户粒度刷新）**，既保证平时鉴权零 DB 查询（< 1ms），又能做到管理员修改权限后**秒级生效**。

1. **为什么会有实时性难题？**
   - 如果权限存在前端本地或 JWT 里：管理员回收了某员工的“财务打款”权限，但在 Token 过期前（甚至 2 小时内）员工依然能调打款接口，这是严重安全漏洞。
   - 如果每次请求都去 MySQL 做 4 表 `JOIN` 查权限：高并发下数据库 CPU 直接被打满。

2. **生产级高并发 + 秒级生效方案**：
   - **缓存分层设计**：
     - 维度 A（推荐，适合角色多、单角色人数极多的系统）：**按角色缓存权限** `role:perms:{role_id} -> Set(perm_codes)` + **按用户缓存角色** `user:roles:{uid} -> Set(role_ids)`。
     - 维度 B（按用户聚合缓存）：`user:perms:{uid} -> Set(perm_codes)`，TTL 设 30 分钟。
   - **精准失效策略**：
     - **给单个用户换角色** ⇒ 直接 `DEL user:roles:{uid}`（或 `DEL user:perms:{uid}`），下次请求自动回源 DB 并重建缓存。
     - **修改某角色的权限集合**（可能关联 10 万员工）⇒ 若采用维度 A，**只需更新 `role:perms:{role_id}` 这 1 个 Key**，10 万员工全部毫秒级实时生效，完全避免“删 10 万个用户 Key”引发的缓存雪崩！
   - **前端菜单/按钮实时同步**：
     - 接口响应头附带当前用户最新的 `X-Perm-Version`（或在 WebSocket/SSE 推送权限变更事件），前端发现版本号变化后自动静默重新拉取 `/api/me/permissions` 刷新路由与按钮态。

**代码：**
```python
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

class PermissionCacheService:
    def __init__(self, redis: Redis, db: AsyncSession):
        self.redis = redis
        self.db = db

    async def get_user_permissions(self, user_id: int) -> set[str]:
        """二级缓存：user -> role_ids -> role_perms，避免改角色引发大规模缓存失效"""
        role_key = f"auth:u_roles:{user_id}"
        role_ids = await self.redis.smembers(role_key)
        if not role_ids:
            role_ids = await self._load_user_roles_from_db(user_id)
            if role_ids:
                await self.redis.sadd(role_key, *role_ids)
                await self.redis.expire(role_key, 1800)

        if not role_ids:
            return set()

        # 一次性用 SUNION 合并该用户所有角色的权限集合（1 次 Redis RTT）
        role_perm_keys = [f"auth:r_perms:{rid}" for rid in role_ids]
        # 生产中先检查各 role_perm_key 是否存在，缺失的回源填充后再 SUNION
        perms = await self.redis.sunion(role_perm_keys)
        return set(perms)

    async def on_role_permissions_updated(self, role_id: int, new_perms: set[str]) -> None:
        """管理员修改角色权限后：事务提交后立即原子刷新该角色 1 个 Key，全员秒级生效"""
        key = f"auth:r_perms:{role_id}"
        tmp_key = f"auth:r_perms:{role_id}:tmp"
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.delete(tmp_key)
            if new_perms:
                pipe.sadd(tmp_key, *new_perms)
                pipe.rename(tmp_key, key)
                pipe.expire(key, 3600)
            else:
                pipe.delete(key)
            await pipe.execute()

    async def _load_user_roles_from_db(self, user_id: int) -> set[str]:
        # 实际执行 SQLAlchemy 查询 sys_user_role
        return {"1", "2"}
```

**追问点：**
- 为什么代码中更新角色权限用了 `tmp_key + RENAME` 而不是先 `DEL key` 再 `SADD`？ → 先删再写之间存在时间窗口，并发请求进来会读到空集合导致合法用户瞬间 403；用临时 Key 写完再原子 `RENAME` 覆盖，可以做到零空窗平滑切换。
- 如果用户没有任何角色，缓存空集合吗？怎么防缓存穿透？ → 必须缓存哨兵占位值（如 `"__EMPTY__"`，短 TTL 如 120s），读取时过滤掉占位符，防止无权限用户高频刷接口每次都穿透打到 MySQL。

---

### 11. 开放平台鉴权设计：API Key 与 AK/SK 请求签名机制

**答案要点：**
核心结论：**面向外部开发者或服务端对服务端（S2S）调用，简单场景用带前缀/作用域的 API Key（Bearer 传输），高安全/金融/云厂商 API 必须采用 AK/SK（Access Key + Secret Key）的 HMAC 请求签名机制**，因为 SK 永不在网络上传输。

1. **API Key vs AK/SK 对比**：

| 维度 | API Key（如 `sk-proj-xxxx`） | AK/SK 请求签名（如 AWS SigV4 / 阿里云签名） |
| :--- | :--- | :--- |
| 传输方式 | 放在 HTTPS `Authorization: Bearer <key>` | 仅传公开的 `AK` + 请求摘要签名 `Signature`，**`SK` 绝不传输** |
| 防篡改/防重放 | 依赖 HTTPS 链路，无法防代理抓包后篡改或重放 | 对 Method、Path、Query、Body SHA256、Timestamp、Nonce 联合签算，天然防篡改与重放 |
| 接入成本 | 极低（1 行 Header，适合 AI API / SaaS Webhook） | 较高（需提供官方 SDK 封装规范化签名过程） |
| 密钥安全存储 | 后端**绝不存明文**，仅存 `SHA256(api_key)` + 前 8 位展示前缀 | 后端验签需要 SK 原文，必须使用 **KMS 信封加密（AES-GCM）** 密文落库 |

2. **API Key 生产级安全设计细节**：
   - **可识别前缀**：如 `sk_live_` / `sk_test_`，便于 GitHub Secret Scanning 自动发现代码泄露并第一时间告警吊销。
   - **最小权限与配额绑定**：每个 Key 绑定 Scope（如只读/可写）、IP 白名单、QPS 限流配额、过期时间，支持一键轮换（旧 Key 宽限 24 小时）。
   - **恒定时间比对**：验签或比对哈希时必须使用 `hmac.compare_digest`，严禁直接用 `==`（防时序侧信道攻击）。

**代码：**
```python
import hashlib
import hmac
import time
from fastapi import Header, HTTPException, Request

def build_canonical_signature(
    secret_key: str,
    method: str,
    path: str,
    query: str,
    body_bytes: bytes,
    timestamp: str,
    nonce: str,
) -> str:
    body_hash = hashlib.sha256(body_bytes).hexdigest()
    canonical = f"{method.upper()}\n{path}\n{query}\n{body_hash}\n{timestamp}\n{nonce}"
    return hmac.new(secret_key.encode(), canonical.encode(), hashlib.sha256).hexdigest()

async def verify_ak_sk_request(
    request: Request,
    x_access_key: str = Header(...),
    x_timestamp: str = Header(...),
    x_nonce: str = Header(...),
    x_signature: str = Header(...),
) -> str:
    # 1. 校验时间戳窗口（±5 分钟防重放）
    try:
        ts = int(x_timestamp)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid timestamp") from exc
    if abs(int(time.time()) - ts) > 300:
        raise HTTPException(status_code=401, detail="Request expired")

    # 2. 生产中此处用 Redis SET NX EX 300 校验 (x_access_key, x_nonce) 未被重放
    # 3. 从 KMS 解密缓存中根据 x_access_key 取出对应的 secret_key
    secret_key = await fetch_decrypted_sk(x_access_key)
    if not secret_key:
        raise HTTPException(status_code=401, detail="Invalid Access Key")

    body = await request.body()
    expected = build_canonical_signature(
        secret_key=secret_key,
        method=request.method,
        path=request.url.path,
        query=request.url.query,
        body_bytes=body,
        timestamp=x_timestamp,
        nonce=x_nonce,
    )
    # 4. 恒定时间比较，防时序攻击
    if not hmac.compare_digest(expected, x_signature):
        raise HTTPException(status_code=401, detail="Signature mismatch")
    return x_access_key

async def fetch_decrypted_sk(ak: str) -> str | None:
    return "demo-decrypted-secret-key" if ak == "ak_live_demo" else None
```

**追问点：**
- 为什么 API Key 数据库只存 SHA-256 哈希而不需要像用户密码那样用 Argon2id？ → 因为用户密码熵值低（可能是 `123456` 或字典词），需要慢哈希防离线暴力猜解；而系统生成的 API Key 具备 256-bit 真随机高熵，暴力穷举在物理上不可行，用高速 SHA-256 既防拖库泄露又不拖慢高频 API 鉴权性能。
- 什么是时序攻击（Timing Attack），为什么必须用 `hmac.compare_digest`？ → Python 的普通字符串 `==` 逐字节比较，遇到第一个不同字符就立即返回；攻击者通过测量微秒级响应耗时差异，可逐位反推出合法签名。`compare_digest` 无论哪里不同都会扫完整个字符串，耗时恒定。

---

## 三、服务端安全纵深防御

### ★ 12. 密码安全存储：为什么绝不能用 MD5/SHA256，而必须使用 Argon2id/bcrypt + 随机盐？

**答案要点：**
核心结论：**密码哈希的本质是“故意拖慢攻击者的离线破解速度”**；MD5/SHA256 是为高速校验设计的快速哈希，在现代 GPU 面前每秒可算百亿次，即便加盐也很容易被离线爆破；2026 年 OWASP 首选 **Argon2id**（内存硬汉型），次选 **bcrypt / scrypt**。

1. **为什么 MD5 / SHA-256（哪怕加盐）绝对不合格？**
   - **无盐 MD5/SHA256**：直接被彩虹表秒破，且相同密码对应相同密文，一眼暴露撞库用户。
   - **加随机盐的 SHA256**：虽然废掉了彩虹表，但 SHA256 在一块消费级 RTX 5090 显卡上每秒可尝试 **数百亿次**，常见 8~10 位密码几分钟内全部破解。

2. **Argon2id vs bcrypt vs PBKDF2 对比**：

| 算法 | 核心抗破解机制 | 抗 GPU/ASIC 能力 | 2026 OWASP 推荐等级 | 注意事项 |
| :--- | :--- | :--- | :--- | :--- |
| **Argon2id** | 兼具**时间成本 + 内存硬性占用（如 64MB）+ 并行度** | **极强**（GPU 显存受限无法大规模并行） | **首选（冠军算法）** | PHC 密码哈希竞赛胜出者，Python 推荐 `pwdlib` / `argon2-cffi` |
| **bcrypt** | Blowfish 密钥扩展，靠 `cost`（推荐 ≥ 12）调慢计算 | 较强（抗 GPU 较好） | 次选（成熟稳定） | **经典坑**：原生最多截断前 72 字节密码，超长密码需注意 |
| **PBKDF2-SHA256** | 多轮 HMAC 迭代（推荐 ≥ 600,000 轮） | 较弱（易被 GPU 加速） | 仅在强合规（FIPS-140）要求时用 | 无内存硬度 |

3. **工程实战关键细节**：
   - **每用户独立随机盐（Per-user Salt）**：Argon2id/bcrypt 库会自动生成 16 字节 CSPRNG 随机盐，并按 PHC 标准格式 `$argon2id$v=19$m=65536,t=3,p=1$<salt>$<hash>` 存入单个字段，无需额外建 `salt` 列。
   - **可选胡椒（Pepper）**：在应用配置/KMS 中存一份全局密钥，先做 `HMAC(pepper, password)` 再进 Argon2id，即使数据库完整泄露（未泄露应用密钥），黑客也无法离线爆破。
   - **无缝算法升级（Rehash on Login）**：老系统从 bcrypt/MD5 迁移到 Argon2id 时，用户登录验证通过后检查 `needs_rehash()`，顺手用 Argon2id 重新计算并回写数据库，实现无感平滑升级。
   - **FastAPI 异步避坑**：密码哈希是**纯 CPU 密集型**（单次故意耗时 50~150ms），在 `async def` 路由中**必须通过 `asyncio.to_thread()` 丢给线程池执行**，否则会直接卡死整个 Event Loop！

**代码：**
```python
import asyncio
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# OWASP 推荐基线参数：64 MiB 内存、3 次迭代、1 线程（单次约 80ms）
ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=1, hash_len=32, salt_len=16)

async def hash_password(plain_password: str) -> str:
    # 关键：放进线程池，避免阻塞 FastAPI asyncio 事件循环
    return await asyncio.to_thread(ph.hash, plain_password)

async def verify_and_maybe_rehash(plain_password: str, stored_hash: str) -> tuple[bool, str | None]:
    try:
        await asyncio.to_thread(ph.verify, stored_hash, plain_password)
    except VerifyMismatchError:
        return False, None

    # 如果未来调高了 memory_cost/time_cost，老用户在登录时自动静默升级哈希
    if ph.check_needs_rehash(stored_hash):
        new_hash = await hash_password(plain_password)
        return True, new_hash
    return True, None
```

**追问点：**
- 为什么登录验证密码时还要防范“用户名枚举”？ → 如果用户不存在直接 1ms 返回“账号不存在”，用户存在则耗 80ms 算 Argon2id 再返回“密码错误”，攻击者仅凭响应文案或耗时就能枚举全站注册手机号；高安全系统应统一提示“账号或密码错误”，且当用户不存在时也执行一次虚拟哈希计算抹平耗时差异。
- 前端登录时把密码先 MD5 再传给后端有用吗？ → **几乎无安全增益，反而有害**：HTTPS 已保障传输加密；前端哈希后变成“静态等价密码”，一旦抓包同样可以直接重放登录，且会破坏后端密码强度校验策略。正确做法是全程 HTTPS 传输明文（或极高安全场景用服务端一次性公钥加密），后端统一做 Argon2id 存储。

---

### ★ 13. SQL 注入底层原理与防御体系：参数化查询、ORM 误用坑与动态排序白名单

**答案要点：**
核心结论：**SQL 注入的根因是“代码与数据边界混淆”——把用户输入当成 SQL 语法树的一部分去解析**；根治手段永远是**参数化预编译查询（Prepared Statement）**，而在无法使用参数占位符的动态标识符场景（表名、列名、`ORDER BY` 排序字段）必须使用**严格白名单映射**。

1. **为什么参数化查询能 100% 根治值位置的 SQL 注入？**
   - 执行分两步：**先发送带占位符（`%s` / `:param`）的 SQL 模板给数据库编译生成 AST（语法树）和执行计划**，再将参数值作为纯数据绑定到叶子节点。无论用户输入 `' OR 1=1 --`，数据库都只把它当普通字符串字面量匹配，绝不会改变语法结构。

2. **用了 ORM（SQLAlchemy）就绝对不会有 SQL 注入吗？三大高频误用坑！**
   - **坑 1：`text()` 拼接 f-string**：如 `session.execute(text(f"SELECT * FROM users WHERE name = '{name}'"))`，完全绕过了 ORM 保护。
   - **坑 2：动态 `ORDER BY` / 列名直接拼用户入参**：如 `text(f"{sort_by} {order}")`。因为 SQL 参数占位符只能绑定**值**，不能绑定**列名或关键字（ASC/DESC）**，研发容易手滑直接字符串拼接。
   - **坑 3：`LIKE` 通配符滥用**：虽然不会注入语法，但若不转义用户输入的 `%` 和 `_`，用户输入 `%%%%%` 可触发全表扫描导致慢查询 DoS。

3. **纵深防御补充**：
   - 严禁靠黑名单正则（过滤 `select`/`union`/`'`）防注入，极易被编码、注释 `/**/`、大小写绕过。
   - 遵循数据库最小权限原则：应用连接数据库账号仅给 `SELECT/INSERT/UPDATE/DELETE`，严禁给 `DROP`、`FILE`（`LOAD_FILE`/`INTO OUTFILE`）或 `SUPER` 权限。

**代码：**
```python
from typing import Literal
from fastapi import HTTPException
from sqlalchemy import asc, desc, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[int] = mapped_column()
    created_at: Mapped[int] = mapped_column()

# 严格白名单映射：外部字符串 -> SQLAlchemy Column 对象，彻底杜绝动态排序注入
ALLOWED_SORT_COLUMNS = {
    "id": Order.id,
    "amount": Order.amount,
    "created_at": Order.created_at,
}

async def list_orders_safely(
    db: AsyncSession,
    keyword: str | None,
    sort_by: str = "created_at",
    sort_dir: Literal["asc", "desc"] = "desc",
):
    sort_col = ALLOWED_SORT_COLUMNS.get(sort_by)
    if sort_col is None:
        raise HTTPException(status_code=400, detail="Unsupported sort field")

    stmt = select(Order)
    if keyword:
        # 转义 LIKE 通配符，防止恶意 % 引发全表慢查询
        escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        stmt = stmt.where(Order.id.cast(str).like(f"{escaped}%", escape="\\"))

    stmt = stmt.order_by(desc(sort_col) if sort_dir == "desc" else asc(sort_col)).limit(50)
    return (await db.scalars(stmt)).all()

# 若必须写原生 SQL，务必使用 :param 命名参数绑定（严禁 f-string！）
async def raw_sql_safe(db: AsyncSession, min_amount: int):
    stmt = text("SELECT id, amount FROM orders WHERE amount >= :min_amount LIMIT 20")
    return (await db.execute(stmt, {"min_amount": min_amount})).mappings().all()
```

**追问点：**
- 什么是二阶 SQL 注入（Second-Order SQL Injection）？ → 攻击者注册时把恶意载荷 `admin'--` 当作用户名通过参数化查询安全存进了数据库；但后续在另一个后台报表或定时任务中，开发者认为“从数据库里读出来的数据是可信的”，直接用 f-string 拼进 SQL 执行，从而触发注入。结论：**任何数据（哪怕来自数据库）参与 SQL 执行都必须参数化**。
- `IN (...)` 列表查询在 SQLAlchemy 2.0 中如何安全参数化？ → 原生 `text()` 使用 `bindparam("ids", expanding=True)`，ORM 直接用 `Order.id.in_(id_list)`，SQLAlchemy 会自动展开为安全的绑定参数列表并处理空列表边界。

---

### ★ 14. 水平越权与垂直越权（IDOR）成因与后端系统化防御清单

**答案要点：**
核心结论：**越权漏洞（Broken Access Control）连续多年位居 OWASP Top 10 榜首**，因为自动化扫描工具很难发现业务逻辑归属问题；**垂直越权**是低权限角色调了高权限接口，**水平越权（IDOR）**是同级用户 A 改个 `order_id` 就看了或删了用户 B 的数据。

1. **两类越权核心对比**：
   - **垂直越权（Privilege Escalation）**：普通员工直接用 Postman 调用 `/api/admin/users/delete`。**根因**：只在前端隐藏了菜单，后端路由忘记挂载角色/权限码校验依赖。
   - **水平越权（IDOR, Insecure Direct Object Reference）**：用户 A 把请求 `/api/orders/10001` 改成 `/api/orders/10002`，或把请求体里的 `user_id` 改成别人的 ID。**根因**：后端只校验了“已登录”，没有校验“目标资源是否归属于当前登录用户/租户”。

2. **后端系统化 6 条防御清单（面试直接按条输出）**：
   1. **绝不信任客户端传来的身份字段**：`user_id`、`tenant_id`、`dept_id` 只能从后端已验签的 `CurrentUser` 取，严禁从 Query/Body 接收覆盖。
   2. **所有单条资源的查/改/删 SQL 强制双条件绑定**：`WHERE id = :order_id AND user_id = :current_uid AND tenant_id = :tid`（而不是先查出来再靠 `if` 忘写）。
   3. **批量操作防部分越权**：批量删除 `ids=[1,2,3]` 时，在 `WHERE id IN (...) AND user_id = :uid` 层面直接过滤，不要只校验第一个 ID。
   4. **对外暴露非自增不可预测 ID**：用 **UUIDv7 / Snowflake / Hashids** 替代纯自增主键 `1, 2, 3`，抬高遍历枚举门槛（注意：这只是纵深缓解，**不能替代归属权校验**！）。
   5. **防对象不存在信息泄露**：越权访问他人资源时统一返回 `404 Not Found`（或统一 `403`），避免通过 403 vs 404 差异探测他人订单号是否存在。
   6. **默认拒绝原则（Deny by Default）**：FastAPI Router 级别统一挂载认证依赖，公开接口显式放行，并针对关键接口编写“跨用户访问必须返回 403/404”的自动化单测。

**代码：**
```python
from typing import Annotated
from fastapi import Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

class UpdateProfileIn(BaseModel):
    # 严格禁止多余字段（如前端恶意塞入 role="admin" 或 user_id=2），防 Mass Assignment 批量赋值漏洞
    model_config = ConfigDict(extra="forbid")
    nickname: str
    bio: str

async def get_my_order(
    order_id: int,
    db: AsyncSession,
    current_user,  # 来自验签后的 Depends(get_current_user)
):
    # ✅ 正确：查询条件强制绑定资源 ID + 归属用户 + 租户 ID
    stmt = select(Order).where(
        Order.id == order_id,
        Order.user_id == current_user.user_id,
        Order.tenant_id == current_user.tenant_id,
    )
    order = await db.scalar(stmt)
    if order is None:
        # 统一返回 404，不暴露该 order_id 是否属于其他用户
        raise HTTPException(status_code=404, detail="Order not found")
    return order

async def delete_my_orders_batch(
    order_ids: list[int],
    db: AsyncSession,
    current_user,
) -> int:
    # ✅ 批量操作在数据库层面按归属权精准收口
    stmt = delete(Order).where(
        Order.id.in_(order_ids),
        Order.user_id == current_user.user_id,
        Order.tenant_id == current_user.tenant_id,
    )
    res = await db.execute(stmt)
    await db.commit()
    return res.rowcount
```

**追问点：**
- 什么是批量赋值漏洞（Mass Assignment），在 FastAPI/Pydantic 中怎么防？ → 攻击者在修改资料接口的 JSON 中额外提交 `{"nickname": "Tom", "is_admin": true, "balance": 99999}`，如果后端直接 `for k, v in data.items(): setattr(user, k, v)` 就会直接提权。防御方法是**输入模型与 ORM 模型严格分离**，定义专用的 Pydantic DTO 只包含允许修改的白名单字段，并配置 `ConfigDict(extra="forbid")`。
- 导出报表、下载私有附件接口为什么特别容易发生 IDOR？ → 研发常把文件做成 `/api/files/download?file_id=88` 或直接暴露 OSS 公网 URL，忘记校验当前用户是否有权看该文件；正确做法是校验业务归属权限后，再由后端签发 **5 分钟短效 OSS Pre-signed URL**。

---

### ★ 15. XSS 与 CSRF 的服务端纵深防御：HttpOnly、SameSite 与 CSRF Token 机制

**答案要点：**
核心结论：**XSS 是“攻击者在你的网站里执行恶意 JS”（窃取凭据、冒充操作），CSRF 是“攻击者诱导用户在第三方网站借用你网站的 Cookie 发起跨站请求”**；虽然很多防御在前端，但**服务端控制着 Cookie 属性、CSP 策略、输出清洗与 CSRF Token 校验，是安全防线的最终兜底**。

1. **XSS（跨站脚本）服务端 4 道防线**：
   - **防 Cookie 窃取**：身份 Cookie 强制设置 `HttpOnly=True`，即便发生 XSS，JS 也读不到 `document.cookie`。
   - **富文本白名单清洗**：纯文本由前端框架自动转义；若业务允许富文本（如评论/公告），后端入库或出库前必须用 **`nh3`**（Rust 驱动，替代已归档的 `bleach`）按白名单过滤 `<script>`、`onerror`、`javascript:` 协议。
   - **CSP（Content-Security-Policy）响应头**：由服务端下发 `Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-xxx'; object-src 'none'`，直接阻断内联恶意脚本与未知域外链脚本执行。
   - **正确 `Content-Type` + `X-Content-Type-Options: nosniff`**：API 响应严格返回 `application/json`，防止浏览器把含 HTML 的 JSON 嗅探渲染执行。

2. **CSRF（跨站请求伪造）服务端 3 道防线**：
   - **防线 1：`SameSite` Cookie 属性**：
     - `SameSite=Strict`：任何跨站跳转都不带 Cookie（最安全，但从微信/邮件点链接进来会掉登录态）。
     - `SameSite=Lax`（现代默认推荐）：跨站 GET 导航允许带 Cookie，跨站 POST/Ajax/表单提交一律禁带 Cookie（前提：服务端严格遵守 HTTP 语义，**绝不用 GET 执行状态修改操作**）。
   - **防线 2：Double Submit Cookie / Synchronizer CSRF Token**：对所有状态修改请求（POST/PUT/PATCH/DELETE），要求前端从可读 Cookie 或初始接口读取随机 `csrf_token` 并通过自定义请求头 `X-CSRF-Token` 回传，后端用 `hmac.compare_digest` 比对一致才放行（跨站恶意页面无法读取你域名下的 Cookie，也无法伪造自定义 Header）。
   - **防线 3：校验 `Origin` / `Referer` + 拒绝简单表单 `Content-Type`**：服务端校验 `Origin` 在白名单内，且写接口仅接受 `application/json`（触发 CORS 预检，原生 HTML `<form>` 无法发送）。

**代码：**
```python
import hmac
import secrets
from fastapi import FastAPI, HTTPException, Request, Response

app = FastAPI()
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}

@app.middleware("http")
async def csrf_double_submit_middleware(request: Request, call_next):
    # 仅对使用 Cookie 鉴权的状态修改请求强制校验 CSRF Token
    if request.method not in SAFE_METHODS and "sid" in request.cookies:
        cookie_token = request.cookies.get("csrf_token")
        header_token = request.headers.get("X-CSRF-Token")
        if not cookie_token or not header_token or not hmac.compare_digest(cookie_token, header_token):
            raise HTTPException(status_code=403, detail="CSRF token validation failed")

    response: Response = await call_next(request)
    # 首次访问时种下前端 JS 可读的 csrf_token（注意：这里故意不设 HttpOnly，以便前端读出放到 Header）
    if "csrf_token" not in request.cookies:
        response.set_cookie(
            key="csrf_token",
            value=secrets.token_urlsafe(32),
            httponly=False,
            secure=True,
            samesite="lax",
        )
    return response
```

**追问点：**
- 如果我前后端分离，使用 `Authorization: Bearer <jwt>` 而不使用 Cookie，还需要防 CSRF 吗？ → **不需要**！因为 CSRF 成立的根因是浏览器会自动附带 Cookie/HTTP Basic Auth 凭据；如果 Token 是前端代码手动添加到 `Authorization` Header 里的，跨站页面根本无法获取也无法自动携带，天然免疫 CSRF（但此时要格外重视防御 XSS）。
- 既然 `SameSite=Lax` 已经能防跨站 POST 表单了，为什么高安全系统还要叠加 CSRF Token？ → 第一，同站子域（如 `blog.example.com` 被攻陷）对 `api.example.com` 仍属于 Same-Site，`SameSite` 拦不住子域攻击；第二，老旧客户端或某些跨站顶层导航边界场景存在绕过风险，叠加 CSRF Token 构成纵深防御。

---

### ★ 16. SSRF（服务端请求伪造）成因、云元数据泄露危害与内网 IP 拦截防护

**答案要点：**
核心结论：**SSRF（Server-Side Request Forgery）是攻击者诱导后端服务器向攻击者指定的 URL 发起请求，借用服务器的“内网合法身份”去探测或攻击外网原本不可达的内网服务与云厂商元数据接口**。

1. **常见高危业务场景**：
   - Webhook 回调地址配置（如飞书/企业微信/支付通知）、URL 网页抓取（AI RAG 网页入库、链接卡片预览）、远程图片转存/头像拉取、在线 PDF 渲染（HTML 转 PDF）。

2. **SSRF 的致命危害**：
   - **窃取云服务器临时 AK/SK**：请求 AWS/阿里云/腾讯云内网元数据地址 `http://169.254.169.254/latest/meta-data/iam/security-credentials/`，直接接管整个云账号！
   - **攻击无密码内网中间件**：探测内网 Redis（`127.0.0.1:6379`）、Elasticsearch、K8s API Server、内网管理后台。

3. **生产级防 SSRF 6 大避坑要点（绝不能只用字符串正则判断 `127.0.0.1`！）**：
   1. **协议白名单**：仅允许 `http` 和 `https`，禁止 `file://`、`gopher://`、`dict://`、`ftp://`。
   2. **先解析 DNS 再校验所有 IP**：用 `socket.getaddrinfo` 解析出全部 IPv4/IPv6 地址，并用 Python 标准库 `ipaddress.ip_address(ip)` 拦截 `is_private`、`is_loopback`、`is_link_local`（覆盖 `169.254.169.254`）、`is_multicast`、`is_reserved`、`is_unspecified`（绕过八进制 `0177.0.0.1`、十进制 `2130706433`、`::ffff:127.0.0.1` IPv4 映射等一切变形）。
   3. **禁止自动跟随 301/302 重定向**（或对每一跳重定向重新执行完整校验）：防止攻击者用外网域名返回 `302 Location: http://169.254.169.254/` 绕过初始检查。
   4. **防御 DNS Rebinding（DNS 重绑定）**：攻击者域名 TTL=0，第一次解析返回公网 IP 骗过校验，10ms 后 `httpx` 真实请求时第二次解析返回 `127.0.0.1`。**解法**：校验通过后直接连接**已验证的 IP**（自定义 Transport/Connector），并手动传 `Host` 头与 TLS SNI，杜绝二次 DNS 解析。
   5. **基础设施层终极隔离**：把抓取/Webhook 服务部署在独立出网代理/DMZ 隔离网络（如 Squid/Envoy 出口代理 + K8s NetworkPolicy 禁访内网 CIDR 与 `169.254.169.254`），且云主机启用 **IMDSv2**（强制要求先 PUT 获取 Token）。

**代码：**
```python
import ipaddress
import socket
from urllib.parse import urlparse
import httpx

def is_safe_ip(ip_str: str) -> bool:
    ip = ipaddress.ip_address(ip_str)
    # 若为 IPv4-mapped IPv6（如 ::ffff:127.0.0.1），还原为 IPv4 校验
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_global and not (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )

def validate_and_resolve_url(url: str) -> tuple[str, int, str]:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only http/https schemes are allowed")
    hostname = parsed.hostname
    if not hostname:
        raise ValueError("Missing hostname")
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    if port not in (80, 443):
        raise ValueError("Only ports 80 and 443 are allowed")

    infos = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    resolved_ips = {info[4][0] for info in infos}
    if not resolved_ips or not all(is_safe_ip(ip) for ip in resolved_ips):
        raise ValueError("Blocked non-public IP address")
    return next(iter(resolved_ips)), port, hostname

async def safe_fetch_url(url: str) -> bytes:
    """带 SSRF 校验的安全抓取（禁自动重定向 + 严格超时 + 响应体积上限）"""
    validate_and_resolve_url(url)
    async with httpx.AsyncClient(follow_redirects=False, timeout=5.0) as client:
        async with client.stream("GET", url) as resp:
            if resp.is_redirect:
                raise ValueError("Redirects are disabled for SSRF safety")
            resp.raise_for_status()
            chunks, total = [], 0
            async for chunk in resp.aiter_bytes(65536):
                total += len(chunk)
                if total > 5 * 1024 * 1024:  # 限制最大 5MB 防内存打爆
                    raise ValueError("Response too large")
                chunks.append(chunk)
            return b"".join(chunks)
```

**追问点：**
- 为什么 `ip.is_global` 还需要把 IPv4 映射的 IPv6（`::ffff:127.0.0.1`）专门解包出来检查？ → 某些解析器或旧版本库对 IPv6 映射地址的属性判定存在边界差异，攻击者常利用 `http://[::ffff:169.254.169.254]/` 绕过只检查 IPv4 字符串前缀的简易过滤逻辑，显式解包 `ipv4_mapped` 可彻底堵死该绕过。
- 为什么云厂商推出了 IMDSv2 来缓解 SSRF？ → 传统的 IMDSv1 只要发一个简单 `GET http://169.254.169.254/...` 就能拿密钥；IMDSv2 强制要求先带自定义头 `X-aws-ec2-metadata-token-ttl-seconds` 发一个 `PUT` 请求换取 Token，再带着该 Token 发 `GET`，绝大多数只能控制 URL 的 GET 型 SSRF 漏洞将直接失效。

---

### 17. CORS 跨域服务端安全配置陷阱：为什么不能同时配置 `*` 与 `Allow-Credentials: true`？

**答案要点：**
核心结论：**CORS 是浏览器同源策略（SOP）的“服务端授权放行清单”**；浏览器规范严格禁止 `Access-Control-Allow-Origin: *` 与 `Access-Control-Allow-Credentials: true` 同时出现，而生产中最致命的错误是开发者为了图省事**盲目把请求头里的 `Origin` 原样反射进响应头**，这等同于向全互联网裸奔开放带 Cookie 的跨域接口！

1. **为什么规范禁止 `*` + `Credentials: true`？**
   - 如果允许，任意恶意网站 `https://evil.com` 都能在用户浏览器里用 `fetch('https://bank.com/api/profile', { credentials: 'include' })` 携带用户的银行 Cookie 读取敏感数据，彻底摧毁同源策略隔离。

2. **3 个最常见的服务端 CORS 致命配置坑**：
   - **坑 1：盲目反射 `Origin`**：后端代码写 `response.headers["Access-Control-Allow-Origin"] = request.headers["Origin"]` + `Allow-Credentials: true`，效果比 `*` 更危险（绕过了浏览器校验且直接生效）。
   - **坑 2：前缀/正则匹配不严**：判断 `origin.startswith("https://example.com")` 或 `origin.endswith("example.com")`，会被 `https://example.com.evil.com` 或 `https://evilexample.com` 轻松绕过！
   - **坑 3：放行 `Origin: null`**：沙箱 `<iframe sandbox>` 或本地文件发出的请求 `Origin` 为 `"null"`，若白名单里配了 `"null"` 会被跨站沙箱攻击利用。

3. **前端类比与排查要点**：
   - 前端常报的 CORS 错误（预检 `OPTIONS` 405/403 或缺 `Access-Control-Allow-Origin`），还有一个经典坑是：**接口内部抛了未捕获的 500 异常**，若 FastAPI 中间件顺序不对导致 500 响应没走 CORS 中间件，浏览器会误报“跨域错误”掩盖真实的 500 堆栈。

**代码：**
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# ✅ 生产环境严格配置精确域名白名单（从环境变量加载，严禁反射 Origin 或通配）
ALLOWED_ORIGINS = [
    "https://app.example.com",
    "https://admin.example.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    # 若需匹配多子域，正则必须严格锚定开头 ^ 和结尾 $，且转义点号 \.
    allow_origin_regex=r"^https://[a-z0-9-]+\.example\.com$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token", "X-Request-ID"],
    expose_headers=["X-Request-ID", "X-Perm-Version"],
    max_age=600,  # 缓存预检 OPTIONS 结果 10 分钟，减少额外 RTT
)
```

**追问点：**
- 如果服务端配置了多域名动态返回 `Access-Control-Allow-Origin`，为什么必须同时加上 `Vary: Origin` 响应头？ → 如果前端或 CDN 缓存了响应，没有 `Vary: Origin` 时，CDN 可能会把带 `ACAO: https://a.example.com` 的缓存响应直接返回给来自 `https://b.example.com` 的请求，导致随机跨域失败或缓存投毒。FastAPI 的 `CORSMiddleware` 已自动处理 `Vary: Origin`，自研网关或 Nginx 配置时务必手动加上。
- 浏览器不发预检请求（Simple Request）会不会触发后端业务执行？ → **会！** CORS 校验是浏览器在拿到响应后拦截 JS 读取，简单请求（GET/POST `application/x-www-form-urlencoded`）会直接打到后端执行。因此 **CORS 绝不能替代 CSRF 防御**，敏感写接口仍需 Token/CSRF 校验。

---

### 18. 接口签名防篡改与 Timestamp + Nonce 防重放攻击机制设计

**答案要点：**
核心结论：**HTTPS 只能防“链路中间人窃听”，防不了“客户端抓包改参数”与“合法请求被截获后重复提交（重放攻击）”**；金融支付、开放平台、核心交易接口必须在应用层采用 **参数签名（防篡改）+ Timestamp 时间窗 + Nonce 一次性随机串（防重放）** 三件套。

1. **防篡改 + 防重放完整协议设计**：
   - **Step 1（规范化排序签名）**：客户端将 HTTP Method、Path、排序后的 Query 参数、Body 的 SHA-256 摘要，以及 `X-Timestamp`（Unix 秒）、`X-Nonce`（UUID/随机串）按固定分隔符拼接，使用共享密钥做 `HMAC-SHA256` 生成 `X-Signature`。
   - **Step 2（时间戳滑窗拦截）**：服务端先检查 `abs(now - timestamp) <= 300`（如 5 分钟窗口）。超过窗口直接拒绝，**核心目的是把 Redis 中 Nonce 的存储生命周期收敛在 5 分钟内**，避免 Nonce 集合无限膨胀打爆内存！
   - **Step 3（Nonce 原子查重）**：用 Redis `SET nonce:{ak}:{nonce} 1 NX EX 300` 原子写入。若返回 `False/None` 说明 5 分钟内已经处理过相同请求，直接判定为**重放攻击**拒绝。
   - **Step 4（服务端重算验签）**：按完全一致的规范化规则重算 HMAC，并用 `hmac.compare_digest` 比对。任何字段（金额、收款人、Timestamp、Nonce）被改 1 个字节都会导致验签失败。

2. **客户端（App / 前端）与服务端（S2S）场景差异**：
   - **S2S（后端对后端）**：双方安全持有 Secret Key，防篡改强度极高。
   - **Web 前端 / H5**：前端 JS 代码完全公开，写死密钥毫无秘密可言，此时签名只能做“抬高脚本党门槛”的混淆，核心安全必须靠用户鉴权 + 业务幂等 + 风控限流。

**代码：**
```python
import hashlib
import hmac
import time
from fastapi import HTTPException, Request
from redis.asyncio import Redis

REPLAY_WINDOW_SEC = 300

async def verify_signed_and_anti_replay(
    request: Request,
    redis: Redis,
    app_secret: str,
) -> None:
    ts_str = request.headers.get("X-Timestamp")
    nonce = request.headers.get("X-Nonce")
    client_sig = request.headers.get("X-Signature")
    if not (ts_str and nonce and client_sig):
        raise HTTPException(status_code=401, detail="Missing signature headers")

    # 1. 校验时间窗（防止历史抓包无限期重放，同时限定 Redis Nonce TTL）
    try:
        ts = int(ts_str)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid timestamp") from exc
    if abs(int(time.time()) - ts) > REPLAY_WINDOW_SEC:
        raise HTTPException(status_code=401, detail="Request timestamp out of window")

    # 2. 先验签，再写 Nonce（防止攻击者用无效签名疯狂塞垃圾 Nonce 打爆 Redis 内存！）
    body = await request.body()
    sorted_query = "&".join(f"{k}={v}" for k, v in sorted(request.query_params.multi_items()))
    body_sha = hashlib.sha256(body).hexdigest()
    canonical = f"{request.method}\n{request.url.path}\n{sorted_query}\n{body_sha}\n{ts_str}\n{nonce}"
    expected_sig = hmac.new(app_secret.encode(), canonical.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected_sig, client_sig):
        raise HTTPException(status_code=401, detail="Invalid signature")

    # 3. 原子记录 Nonce（仅验签通过后才写入，TTL 略大于时间窗）
    ok = await redis.set(f"anti_replay:{nonce}", "1", nx=True, ex=REPLAY_WINDOW_SEC + 30)
    if not ok:
        raise HTTPException(status_code=409, detail="Replay attack detected")
```

**追问点：**
- 为什么代码中强调“**先验签，再写 Redis Nonce**”？ → 如果反过来先写 Nonce 再验签，攻击者无需知道密钥，直接随机生成几百万个 `nonce` 并发发包就能瞬间撑爆 Redis 内存（资源耗尽型 DoS）；先验签确保只有持有合法密钥的请求才会占用 Redis Key。
- 正常业务网络超时重试时，客户端应该复用原来的 Nonce 还是重新生成？ → 必须重新生成新的 `X-Nonce` 与 `X-Timestamp` 重新签名；如果业务层需要防重复扣款，则通过专门的业务幂等键 `Idempotency-Key` 控制（两者分工不同：Nonce 防网络层重放，幂等键保业务层只执行一次）。

---

### 19. 文件上传全链路安全校验：MIME 欺骗、文件头魔数检测与对象存储隔离

**答案要点：**
核心结论：**永远不要信任客户端传来的文件名、扩展名和 `Content-Type`（它们只是可任意伪造的 HTTP 字符串）**；安全文件上传必须做到“**魔数校验 + 体积硬限 + 随机重命名 + 独立隔离域名存储 + 二次清洗/转码**”。

1. **文件上传 5 大核心安全隐患**：
   - **Webshell / 恶意脚本执行**：把 `.py`/`.php`/`.html` 改成 `.jpg` 上传，若存储在同源 Web 目录下触发解析或存储型 XSS。
   - **路径穿越（Path Traversal）**：文件名传入 `../../etc/cron.d/evil`，若直接 `os.path.join(UPLOAD_DIR, file.filename)` 会覆写服务器任意文件！
   - **MIME 与扩展名欺骗**：抓包把 `Content-Type` 改为 `image/png`，实际内容是恶意 `<svg><script>alert(1)</script></svg>`（特别注意 **SVG 是 XML，内嵌 JS 会直接触发存储型 XSS**！）。
   - **解压炸弹 / 图片像素炸弹（Decompression Bomb）**：100KB 的恶意 PNG 解码后占 10GB 内存直接让 Python 进程 OOM 崩溃。
   - **大文件磁盘/内存打爆**：不限制读取大小，攻击者直接流式塞 50GB 数据。

2. **生产级 6 层纵深防护**：
   1. **网关 + 应用双重体积限制**：Nginx `client_max_body_size` 拦截 + Python 流式分块读取累计字节数，超限立刻中断。
   2. **白名单扩展名 + 文件头魔数（Magic Bytes）校验**：读取前 2KB 字节用 `python-magic`（libmagic）或手动校验魔数头（PNG `\x89PNG`、JPEG `\xff\xd8\xff`、PDF `%PDF-`），二者必须匹配。
   3. **图片二次重编码（终极清洗）**：用 Pillow 设定 `Image.MAX_IMAGE_PIXELS`（防像素炸弹）打开图片，**剔除 EXIF GPS 隐私元数据并重新编码保存**，可彻底清除藏在图片尾部或元数据里的恶意载荷。
   4. **强制随机重命名**：抛弃原始文件名，使用 `uuid4().hex + 白名单扩展名` 落盘，原始名仅作数据库展示字段存库。
   5. **隔离存储与独立无 Cookie 域名**：上传到私有 OSS/S3 桶，静态访问绑定**完全独立的无业务 Cookie 域名**（如主站 `example.com`，资源域 `cdn-user-content.net`），并下发 `Content-Disposition: attachment` 与 `X-Content-Type-Options: nosniff`。

**代码：**
```python
import io
import uuid
from fastapi import HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
Image.MAX_IMAGE_PIXELS = 25_000_000  # 防图片解压像素炸弹（约 5000x5000）

MAGIC_SIGNATURES = {
    b"\x89PNG\r\n\x1a\n": "PNG",
    b"\xff\xd8\xff": "JPEG",
}

def detect_image_magic(head: bytes) -> str | None:
    for sig, fmt in MAGIC_SIGNATURES.items():
        if head.startswith(sig):
            return fmt
    return None

async def validate_and_sanitize_image(file: UploadFile) -> tuple[str, bytes]:
    # 1. 流式读取并严格限制最大体积，防内存打爆
    buf = bytearray()
    while chunk := await file.read(65536):
        buf.extend(chunk)
        if len(buf) > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File exceeds 5MB limit")

    # 2. 校验文件头魔数（绝不信任 file.content_type 和 file.filename）
    detected_fmt = detect_image_magic(bytes(buf[:16]))
    if not detected_fmt:
        raise HTTPException(status_code=400, detail="Unsupported or spoofed image format")

    # 3. 使用 Pillow 解码并重编码：清洗隐藏脚本载荷 + 剥离 EXIF 位置隐私
    try:
        with Image.open(io.BytesIO(buf)) as img:
            img.verify()  # 结构完整性校验
        with Image.open(io.BytesIO(buf)) as img:
            clean_img = img.convert("RGB") if detected_fmt == "JPEG" else img.convert("RGBA")
            out = io.BytesIO()
            clean_img.save(out, format=detected_fmt)
            clean_bytes = out.getvalue()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as exc:
        raise HTTPException(status_code=400, detail="Corrupted or unsafe image") from exc

    # 4. 生成完全随机的安全对象 Key，杜绝路径穿越
    ext = "jpg" if detected_fmt == "JPEG" else "png"
    safe_object_key = f"avatars/{uuid.uuid4().hex}.{ext}"
    return safe_object_key, clean_bytes
```

**追问点：**
- 如果业务必须支持大文件（如 2GB 视频）上传，还应该走 FastAPI 后端中转吗？ → 不应该！大文件走应用服务器会占满 Worker 带宽和内存。生产标准做法是**客户端直传对象存储（OSS/S3 Pre-signed POST/PUT URL 或 STS 临时凭证）**，在策略里限定 `content-length-range` 和前缀，上传完成后由 OSS 事件回调后端触发异步病毒扫描（ClamAV）与转码。
- 为什么企业级应用通常严禁用户上传 SVG 图片作为头像？ → 因为 SVG 本质上是 XML 文档，可以直接内嵌 `<script>` 和事件处理器；若在同一源或未做沙箱隔离的页面直接渲染打开，会立刻造成存储型 XSS。如果确实要支持 SVG，必须经过 DOMPurify 严格清洗并放在独立无 Cookie 域下强制 `Content-Security-Policy: sandbox`。

---

### 20. 登录接口防暴力破解、撞库与高频接口防刷限流策略

**答案要点：**
核心结论：**单一的“按 IP 限流”或“锁账号”都很容易被绕过或反向利用（误杀同公司 NAT 出口、恶意锁死大客户账号）**；成熟风控必须采用 **多维度分层计数（账号 + IP + 设备指纹）+ 渐进式摩擦（验证码 → 指数退避锁定）**。

1. **暴力破解 vs 撞库攻击的差异**：
   - **暴力破解（Brute Force）**：固定 1 个账号，尝试 10 万个常用密码（单账号高频失败）。
   - **撞库 / 密码喷洒（Credential Stuffing / Password Spraying）**：拿外部泄露库或常见密码 `123456`，用代理 IP 池轮询几万个不同账号，每个账号只试 1~2 次，极易躲过“单账号连续失败 5 次锁定”的规则！

2. **分层防御组合拳**：
   - **第 1 层（渐进式摩擦，不轻易硬锁死账号）**：
     - 同一账号 15 分钟内失败 ≥ 3 次 ⇒ 要求弹出图形/滑块/Turnstile 人机验证。
     - 失败 ≥ 5 次 ⇒ 进入**指数退避冷却**（锁 1 分钟 → 5 分钟 → 15 分钟），并发送异地异常登录提醒邮件/短信。
   - **第 2 层（防同网段误杀的组合维度键）**：
     - 同时统计 `login_fail:acct:{account}`、`login_fail:ip:{ip}` 和 `login_fail:pair:{ip}:{account}`；IP 维度阈值给得更宽松（容忍公司/校园共享出口 NAT），而 `(ip, account)` 组合维度阈值最严格。
   - **第 3 层（短信验证码接口防轰炸）**：
     - 60 秒冷却 + 单手机号每日上限（如 10 条）+ 单 IP 每小时上限 + **发送前必须先通过人机滑块验证**，避免短信通道欠费瘫痪。
   - **第 4 层（反撞库增强）**：
     - 接入弱密码字典校验 / HaveIBeenPwned k-Anonymity 接口拦截已泄露密码，并对高危账号强制开启 **MFA / Passkey**。

**代码：**
```python
from fastapi import HTTPException
from redis.asyncio import Redis

class LoginGuard:
    """基于 Redis 的多维度登录防爆破守卫（渐进冷却，防恶意锁死）"""
    def __init__(self, redis: Redis):
        self.redis = redis

    async def check_before_login(self, account: str, client_ip: str) -> dict:
        lock_ttl = await self.redis.ttl(f"login:lock:{account}")
        if lock_ttl > 0:
            raise HTTPException(
                status_code=429,
                detail=f"Too many failed attempts, retry after {lock_ttl}s",
            )
        fail_cnt = int(await self.redis.get(f"login:fail:acct:{account}") or 0)
        ip_cnt = int(await self.redis.get(f"login:fail:ip:{client_ip}") or 0)
        if ip_cnt >= 100:
            raise HTTPException(status_code=429, detail="IP temporarily rate limited")
        # 失败 3 次以上要求人机验证码，但不立刻封号，降低误杀体验影响
        return {"require_captcha": fail_cnt >= 3 or ip_cnt >= 15}

    async def record_failure(self, account: str, client_ip: str) -> None:
        acct_key = f"login:fail:acct:{account}"
        ip_key = f"login:fail:ip:{client_ip}"
        async with self.redis.pipeline(transaction=False) as pipe:
            pipe.incr(acct_key)
            pipe.expire(acct_key, 900)  # 15 分钟窗口
            pipe.incr(ip_key)
            pipe.expire(ip_key, 900)
            acct_cnt, _, _, _ = await pipe.execute()

        # 指数退避锁定：5 次锁 60s，8 次锁 300s，12 次锁 900s
        if acct_cnt >= 12:
            await self.redis.setex(f"login:lock:{account}", 900, "1")
        elif acct_cnt >= 8:
            await self.redis.setex(f"login:lock:{account}", 300, "1")
        elif acct_cnt >= 5:
            await self.redis.setex(f"login:lock:{account}", 60, "1")

    async def clear_on_success(self, account: str) -> None:
        await self.redis.delete(f"login:fail:acct:{account}", f"login:lock:{account}")
```

**追问点：**
- FastAPI 获取客户端真实 IP 时，直接读 `X-Forwarded-For` 请求头有什么安全漏洞？ → 攻击者可以直接在 HTTP 请求中伪造 `X-Forwarded-For: 1.2.3.4` 每次换一个假 IP 绕过 IP 限流！正确做法是：**只信任部署在最外层的可信反代（如 Nginx/ALB）追加的 IP**，Uvicorn 通过 `--proxy-headers --forwarded-allow-ips="<内网网关CIDR>"` 限制可信代理列表，严禁配置 `*`。
- 如果攻击者故意用脚本不断输错你 CEO 账号的密码，导致 CEO 账号永久被锁怎么办？ → 这叫账号锁定型 DoS。解法：1）不永久封锁，只用短周期退避冷却 + 强制图形验证码；2）对已知常用设备（可信 Device Cookie / 历史登录 IP）放宽限制，仅锁异常 IP 与该账号的组合键 `pair:{ip}:{account}`。

---

### 21. 敏感数据加密存储、响应/日志脱敏与企业级操作审计合规设计

**答案要点：**
核心结论：**合规安全的核心是全生命周期保护敏感数据（PII：手机号、身份证、银行卡、密钥）——存要加密、查要索引安全、显要脱敏、日志绝不裸打、操作全程留痕不可抵赖**。

1. **数据库敏感字段加密 + 精确检索兼得方案**：
   - **密文存储**：采用 **AES-256-GCM**（认证加密 AEAD，每次随机 96-bit Nonce，自带完整性防篡改）加密落库；密钥采用**信封加密（Envelope Encryption）**：数据密钥（DEK）加密业务字段，云 KMS 主密钥（KEK）加密 DEK，杜绝密钥硬编码在代码仓库。
   - **加密后如何还能精确查询手机号？** 因为 AES-GCM 每次随机 Nonce 导致同一手机号密文不同，无法直接建索引查询！**工业标准解法**：额外增加一列 **`phone_blind_index`**，存入 `HMAC-SHA256(blind_key, normalized_phone)` 并对该列建索引；查询时先算 Blind Index 走索引定位，查出后再用 AES-GCM 解密。

2. **日志与接口响应脱敏**：
   - **严禁打印**：密码、`Authorization` Token、Cookie、身份证全号、银行卡 CVV、API Key 原文。
   - **结构化日志过滤器**：在 Python `logging.Filter` 或 `structlog` processor 中全局拦截敏感字段名（`password`, `token`, `secret`, `id_card`）及正则模式（11 位手机号、18 位身份证），自动掩码为 `138****5678`。
   - **响应按需脱敏**：列表页默认脱敏展示，仅具备 `pii:unmask` 权限的管理员点击“查看明文”时调专用接口解密，并强制写入一条高危审计日志。

3. **企业级操作审计日志设计（谁在什么时候把什么从 A 改成了 B）**：
   - 必备字段：`trace_id`, `tenant_id`, `actor_id`, `actor_ip`, `action`（如 `role.update`）, `resource_type`, `resource_id`, `before_snapshot`, `after_snapshot`, `status`, `created_at`。
   - **异步解耦 + 防篡改**：通过消息队列/独立异步写库避免拖慢主业务；金融/等保三级系统要求审计日志只追加不修改（Append-Only / WORM 存储），甚至按时间链做哈希防内部运维篡改。

**代码：**
```python
import base64
import hashlib
import hmac
import os
import re
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class FieldEncryptor:
    """AES-256-GCM 字段加密 + HMAC 盲索引（支持加密后精确检索）"""
    def __init__(self, dek_32bytes: bytes, blind_index_key: bytes):
        self._aesgcm = AESGCM(dek_32bytes)
        self._blind_key = blind_index_key

    def encrypt(self, plaintext: str, aad: bytes = b"") -> str:
        nonce = os.urandom(12)  # GCM 标准 96-bit 唯一随机 Nonce
        ct = self._aesgcm.encrypt(nonce, plaintext.encode("utf-8"), aad)
        return base64.b64encode(nonce + ct).decode("ascii")

    def decrypt(self, token: str, aad: bytes = b"") -> str:
        raw = base64.b64decode(token)
        nonce, ct = raw[:12], raw[12:]
        return self._aesgcm.decrypt(nonce, ct, aad).decode("utf-8")

    def blind_index(self, value: str) -> str:
        """用于 WHERE phone_hash = :hash 精确查询"""
        return hmac.new(self._blind_key, value.strip().encode("utf-8"), hashlib.sha256).hexdigest()

# 响应/日志敏感信息脱敏工具
PHONE_RE = re.compile(r"(?<!\d)(1[3-9]\d)\d{4}(\d{4})(?!\d)")

def mask_log_text(text: str) -> str:
    return PHONE_RE.sub(r"\1****\2", text)
```

**追问点：**
- `AES-GCM` 中的 `aad`（Additional Authenticated Data）参数有什么妙用？ → 可以传入 `f"{tenant_id}:{user_id}".encode()` 作为关联认证数据：它不加密但参与认证标签计算，能防止内部攻击者把数据库里用户 A 的加密字段直接复制到用户 B 的行中（防跨行密文替换攻击）。
- 如果业务需要对加密后的手机号或姓名做**模糊搜索（如搜后 4 位 `5678`）**怎么实现？ → 可以在存 `blind_index` 时额外对后 4 位或 N-gram 切片计算带盐 HMAC 盲索引（或仅明文存非唯一后 4 位 `phone_last4`），权衡检索便利性与信息熵泄露风险。

---

### 22. Python/FastAPI 生产级 HTTP 安全响应头与依赖供应链安全加固

**答案要点：**
核心结论：**纵深防御不止在业务代码里，还覆盖 HTTP 传输安全头、生产文档暴露管控和 Python 第三方依赖供应链治理**——这也是面试官考察候选人是否真正上过生产、过过等保/渗透测试的试金石。

1. **生产级 HTTP 安全响应头清单（通常在 Nginx/网关或 FastAPI 中间件统一注入）**：
   - `Strict-Transport-Security: max-age=31536000; includeSubDomains`（HSTS，强制浏览器全程走 HTTPS，防 SSL 降级劫持）。
   - `X-Content-Type-Options: nosniff`（禁止浏览器 MIME 嗅探）。
   - `X-Frame-Options: DENY` + `Content-Security-Policy: frame-ancestors 'none'`（防御点击劫持 Clickjacking）。
   - `Referrer-Policy: strict-origin-when-cross-origin`（防止 URL 中的敏感参数通过 Referer 泄露给外链站点）。
   - **隐藏指纹信息**：移除或覆盖 `Server`、`X-Powered-By` 头，不主动暴露服务器和框架版本号。

2. **FastAPI 生产部署安全自检 4 项**：
   - **关闭公网 Swagger 文档**：生产环境设置 `FastAPI(docs_url=None, redoc_url=None, openapi_url=None)`，防止攻击者直接拿到全站接口地图与数据结构！
   - **全局异常兜底不泄堆栈**：生产环境捕获未处理异常，返回统一错误码与 `trace_id`，绝不把 Python Traceback、SQL 语句、表结构暴露给客户端。
   - **杜绝危险反序列化**：严禁对不可信数据使用 `pickle.loads`、`yaml.load(..., Loader=yaml.Loader)`（必须用 `yaml.safe_load`）、`eval`/`exec`——这些直接等价于远程代码执行（RCE）。
   - **依赖供应链安全**：使用 `uv.lock` 锁定精确哈希版本，CI 中集成 `pip-audit` / `trivy` 扫描已知 CVE 漏洞，Docker 镜像采用非 root 用户运行并精简基础镜像。

**代码：**
```python
import os
import uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

IS_PROD = os.getenv("APP_ENV") == "production"

app = FastAPI(
    title="Core API",
    # 生产环境关闭公开文档端点，仅内网或测试环境开放
    docs_url=None if IS_PROD else "/docs",
    redoc_url=None if IS_PROD else "/redoc",
    openapi_url=None if IS_PROD else "/openapi.json",
)

@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    return response

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    trace_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    # 生产中此处用结构化日志记录 exc 完整堆栈 + trace_id，对客户端仅返回脱敏提示
    return JSONResponse(
        status_code=500,
        content={"code": "INTERNAL_ERROR", "message": "Internal server error", "trace_id": trace_id},
    )
```

**追问点：**
- 为什么 Redis 缓存或 Celery 任务序列化强烈推荐使用 `JSON` 而不是 Python `pickle`？ → `pickle` 反序列化会自动执行 `__reduce__` 中声明的任意可调用对象；一旦 Redis 未授权访问或队列被污染，攻击者写入恶意 pickle 字节流就会立刻触发服务端 **RCE（远程代码执行）**，而 JSON 是纯数据格式彻底免疫此类漏洞。
- 为什么 `subprocess.run(..., shell=True)` 也是 Python 后端高危安全雷区？ → 开启 `shell=True` 会把拼接字符串交给 `/bin/sh` 解析，若参数含 `; rm -rf /` 或 `$(whoami)` 会触发命令注入；正确做法是 `shell=False` 并传入参数列表 `["ffmpeg", "-i", safe_path, ...]`。

---

## 本模块速记清单

1. **AuthN vs AuthZ**：认证解决“你是谁”（失败返 `401`），授权解决“你能干什么”（失败返 `403`）；前端隐藏按钮只是交互优化，后端两层校验才是安全边界。
2. **Session vs JWT**：强可控纯 Web 后台优先 Redis Session + `HttpOnly/Secure/SameSite=Lax` Cookie；多端与微服务优先 **短效 Access JWT + 有状态轮换 Refresh Token**。
3. **JWT 避坑铁律**：Payload 仅 Base64 编码非加密，严禁放敏感数据；验签必传 `algorithms` 白名单防 `alg: none` 与算法混淆；主动踢人靠 **`jti` 黑名单 + `token_version` 版本号**。
4. **OAuth 2.0 & OIDC**：OAuth 2.0 是授权，OIDC 补齐 `ID Token` 实现认证与 SSO；现代规范统一采用 **Authorization Code + PKCE**，严禁用隐式模式。
5. **权限模型选型**：90% 后台用 **RBAC 5 表模型**，复杂动态属性用 **ABAC**，协同文档/网盘图谱分享用 **ReBAC（OpenFGA）**；角色权限变更靠 `user -> role -> perms` 两级缓存避免全员雪崩。
6. **多租户与 IDOR 防越权**：绝不信任前端传的 `user_id/tenant_id`，一律从 Token 写入 `ContextVar` 并通过 SQLAlchemy `do_orm_execute` 或 PostgreSQL RLS 全局强制注入。
7. **密码与注入底线**：密码存储首选 **Argon2id**（FastAPI 放 `asyncio.to_thread` 防阻塞事件循环）；SQL 防注入全靠**参数化查询 + 动态排序白名单**。
8. **Web 攻防三板斧**：XSS 靠 `HttpOnly + CSP + nh3`；CSRF 靠 `SameSite=Lax + Double Submit CSRF Token`；SSRF 靠 **DNS 解析校验公网 IP（含 IPv4-mapped IPv6）+ 禁重定向 + 出口隔离 + IMDSv2**。
9. **签名防重放与上传安全**：开放接口靠 **AK/SK HMAC 签名（`hmac.compare_digest`）+ Timestamp 滑窗 + 先验签再写 Nonce**；文件上传靠 **流式限体积 + 魔数检测 + Pillow 重编码 + 随机名 + 独立隔离域名**。
10. **合规与生产加固**：PII 敏感字段用 **AES-256-GCM 加密 + HMAC 盲索引**，日志自动脱敏，生产关闭公网 `/docs`、禁 `pickle`/`shell=True`、统一安全响应头并做好审计留痕。
