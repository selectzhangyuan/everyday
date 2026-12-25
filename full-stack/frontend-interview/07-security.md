# 前端安全与认证授权面试题库

覆盖 Web 常见攻击原理与纵深防御、认证授权体系（Cookie/JWT/OAuth 2.0/SSO）、浏览器通信与供应链安全，面向中高级前端工程师（3-5 年）。

**目录**
- 一、常见 Web 攻击与核心防御
  - ★ 1. XSS 攻击的原理、分类及全链路防御方案？
  - ★ 2. CSRF 攻击的原理是什么？如何系统防御？
  - ★ 3. 什么是 CSP（内容安全策略）？如何配置及核心作用？
  - 4. 什么是点击劫持（Clickjacking）？如何防御？
  - 5. 中间人攻击（MITM）的原理与 HTTPS / HSTS 防御机制？
  - 6. 什么是 Open Redirect（开放重定向）漏洞？如何防御？
- 二、认证、会话与授权体系
  - ★ 7. Cookie 的安全属性有哪些？SameSite 的三种取值有什么区别？
  - ★ 8. JWT 的结构、原理、优缺点是什么？应该存放在 localStorage 还是 HttpOnly Cookie？
  - ★ 9. 如何设计双 Token 无感刷新机制？并发请求过期时如何处理？
  - ★ 10. OAuth 2.0 授权码模式与 PKCE 的流程是什么？为什么隐式流（Implicit Flow）被废弃？
  - 11. 单点登录（SSO）有哪些主流实现方案？各自适用什么场景？
- 三、浏览器通信、跨域与接口安全
  - ★ 12. CORS 配置有哪些常见安全陷阱？
  - 13. iframe 与 postMessage 通信有哪些安全风险？如何做好安全校验？
  - 14. 前端如何配合后端实现接口防刷与防重放攻击？
  - 15. 前端加密与敏感信息保护有哪些实践和局限？
- 四、运行时、供应链与后端联动安全
  - 16. 什么是 JavaScript 原型污染（Prototype Pollution）？原理与防御方案？
  - 17. 什么是 SRI（Subresource Integrity）？如何防止 CDN 资源被篡改？
  - 18. 前端供应链与 npm 依赖安全有哪些风险？如何治理？
  - 19. SQL 注入的原理是什么？从前端视角有哪些防御与配合点？
  - 20. 前端常见的敏感信息泄露场景有哪些？如何做全链路排查？
- 本模块速记清单

---

## 一、常见 Web 攻击与核心防御

### ★ 1. XSS 攻击的原理、分类及全链路防御方案？

**答案要点：**
1. **核心原理**：XSS（Cross-Site Scripting，跨站脚本攻击）本质是“数据被当成了代码执行”。攻击者将恶意脚本注入到网页中，当其他用户浏览页面时，脚本在受害者浏览器上下文执行，从而窃取 Cookie/Token、劫持 DOM、伪造请求或挂马。
2. **三大分类对比**：

| 类型 | 注入与触发链路 | 持久性 | 典型场景 |
| --- | --- | --- | --- |
| 存储型（Stored） | 恶意脚本提交并存入数据库 → 服务端取出渲染给所有访问者 | 持久、危害最大 | 评论区、富文本文章、个人昵称 |
| 反射型（Reflected） | 恶意脚本藏在 URL 参数中 → 服务端直接拼接返回到 HTML 响应 | 非持久（需诱导点击链接） | 搜索结果页、错误提示页 |
| DOM 型（DOM-based） | 纯前端 JS 读取 `location.search/hash` 并直接写入 `innerHTML`/`eval` | 非持久（完全不经过服务端） | 前端路由跳转、纯客户端渲染拼接 |

3. **全链路防御（纵深防御）**：
   - **输入校验**：按业务白名单限制格式（如手机号、URL 仅允许 `http:`/`https:` 协议，拦截 `javascript:` 伪协议）。
   - **输出上下文转义**：HTML 文本节点转义 `& < > " '`；HTML 属性加引号并转义；JS 字符串用 `JSON.stringify` 并转义 `<`（防 `</script>` 闭合）；URL 参数用 `encodeURIComponent`。现代框架（Vue `{{ }}`、React `{}`）默认自动转义文本节点。
   - **富文本安全渲染**：使用 `v-html` 或 `dangerouslySetInnerHTML` 前，必须经过 **DOMPurify** 按白名单清洗 HTML，移除 `<script>`、`<iframe>`、`onerror` 等危险标签与事件属性。
   - **限制攻击收益与兜底**：敏感凭证 Cookie 设置 `HttpOnly` 防止 JS 读取；配置严格的 **CSP** 禁止内联脚本与未授权外链脚本执行。

**代码：**
```js
import DOMPurify from 'dompurify';

// 1. URL 协议白名单校验（防止 <a href="javascript:alert(1)">）
function sanitizeUrl(url) {
  try {
    const parsed = new URL(url, window.location.origin);
    return ['http:', 'https:'].includes(parsed.protocol) ? parsed.href : 'about:blank';
  } catch {
    return 'about:blank';
  }
}

// 2. React / Vue 渲染富文本前必须使用 DOMPurify 清洗
const safeHtml = DOMPurify.sanitize(dirtyHtml, {
  ALLOWED_TAGS: ['b', 'i', 'em', 'strong', 'a', 'p', 'ul', 'li'],
  ALLOWED_ATTR: ['href', 'title', 'target'],
});
// React: <div dangerouslySetInnerHTML={{ __html: safeHtml }} />
// Vue:   <div v-html="safeHtml" />
```

**追问点：**
- 为什么仅在入库时做 HTML 转义不够？→ 同一份数据可能输出到 HTML、JSON、App、导出 Excel 等不同上下文，入库转义会导致乱码或二次转义；应在**输出阶段按目标上下文转义**（富文本场景可入库前与渲染前双重净化）。
- SSR（Next.js/Nuxt）注水 `window.__INITIAL_STATE__` 有什么 XSS 风险？→ 若直接 `JSON.stringify(data)` 插入 `<script>`，字符串中包含 `</script><script>...` 会提前闭合脚本标签；需将 `<` 替换为 `\u003c`。

---

### ★ 2. CSRF 攻击的原理是什么？如何系统防御？

**答案要点：**
1. **核心原理**：CSRF（Cross-Site Request Forgery，跨站请求伪造）利用浏览器**自动携带目标域 Cookie**的机制。用户登录 A 站后未退出，访问恶意 B 站时，B 站通过隐藏 `<form>` 提交、`<img>` 或跨站请求伪造用户向 A 站发起转账、改密等写操作；A 站看到合法 Cookie 便执行操作。
2. **与 XSS 的本质区别**：XSS 是在目标站点内执行了攻击者脚本（通常不需要借用第三方站点）；CSRF 是攻击者无法读取目标站点的响应和 Cookie，只是“借用”用户的登录态发起请求。
3. **系统防御手段**：
   - **SameSite Cookie（现代首选基线）**：将登录 Cookie 设置为 `SameSite=Lax`（现代浏览器默认值，阻断跨站 POST/AJAX/iframe，允许顶级导航 GET）或 `SameSite=Strict`（完全禁止跨站携带）。
   - **CSRF Token（最通用强防御）**：服务端生成高熵随机 Token 下发给前端（如种在可读 Cookie 或接口返回），前端在写请求（POST/PUT/DELETE）时将其放入自定义请求头（如 `X-CSRF-Token`）或表单字段，服务端校验一致才放行。攻击者在跨站页面既读不到 A 站 Cookie，也无法伪造合法 Token。
   - **校验 `Origin` / `Referer` 请求头**：服务端校验写请求的 `Origin`（优先）或 `Referer` 是否在白名单域名内，拦截跨站来源。
   - **RESTful 语义与二次验证**：禁止使用 GET 请求执行状态变更操作；支付、改密等高敏操作增加验证码或二次密码校验。

**追问点：**
- 为什么把 Token 放在自定义 Header（如 `Authorization: Bearer`）里天然防 CSRF？→ 浏览器不会自动给跨站请求附加自定义 Header，且发送自定义 Header 会触发 CORS 预检（OPTIONS），只要服务端 CORS 白名单严格，跨站攻击就无法发出该请求。
- 如果网站本身存在 XSS，CSRF Token 还有效吗？→ 无效。XSS 脚本运行在同源环境下，可以直接读取页面或 Cookie 中的 CSRF Token 并发起任意请求。

---

### ★ 3. 什么是 CSP（内容安全策略）？如何配置及核心作用？

**答案要点：**
1. **定义与作用**：CSP（Content Security Policy）是浏览器层面的白名单安全机制，由服务端通过响应头 `Content-Security-Policy`（或 HTML `<meta>` 标签）下发，用来限制页面能加载和执行哪些来源的脚本、样式、图片、接口连接及被哪些站点嵌入，是防御 **XSS**、数据外泄和点击劫持的重要纵深防线。
2. **核心指令**：
   - `default-src`：兜底默认策略（如 `'self'` 仅允许同源）。
   - `script-src`：限制 JS 来源，**默认禁止内联脚本（`<script>...</script>`、`onclick`）和 `eval()`**。
   - `style-src` / `img-src` / `connect-src`：分别限制样式、图片以及 `fetch`/XHR/WebSocket 的目标域（可阻止 XSS 窃取数据后发送到攻击者服务器）。
   - `frame-ancestors`：控制当前页面允许被哪些站点通过 `<iframe>` 嵌入（现代防点击劫持标准）。
   - `report-to` / `report-uri`：将违规拦截日志自动上报给监控接口。
3. **现代化配置实践**：
   - 避免开启 `'unsafe-inline'` 和 `'unsafe-eval'`（否则会大幅削弱防 XSS 能力）。
   - 对合法内联脚本使用服务端每次请求随机生成的 **`'nonce-<random>'`** 或内容哈希 **`'sha256-...'`**，配合 `'strict-dynamic'` 信任其动态加载的下游脚本。
   - 存量项目上线前，先使用 **`Content-Security-Policy-Report-Only`** 仅上报不阻断，收集全量白名单后再切换强制模式。

**代码：**
```http
Content-Security-Policy:
  default-src 'self';
  script-src 'self' 'nonce-rAnd0m123' https://cdn.example.com;
  style-src 'self' 'unsafe-inline' https://cdn.example.com;
  img-src 'self' data: https:;
  connect-src 'self' https://api.example.com wss://ws.example.com;
  frame-ancestors 'none';
  object-src 'none';
  base-uri 'self';
  report-uri /api/csp-report;
```

**追问点：**
- `<meta http-equiv="Content-Security-Policy">` 和 HTTP 响应头配置 CSP 有什么区别？→ `<meta>` 不支持 `frame-ancestors`、`report-uri` 和 `Content-Security-Policy-Report-Only`，且在 `<meta>` 之前的标签不受约束，因此生产环境优先用 HTTP 响应头。
- `base-uri 'self'` 和 `object-src 'none'` 为什么重要？→ 防止攻击者注入 `<base href="https://evil.com/">` 劫持相对路径脚本加载，以及禁用 Flash 等插件对象攻击面。

---

### 4. 什么是点击劫持（Clickjacking）？如何防御？

**答案要点：**
1. **攻击原理**：攻击者构建一个诱导页面（如“点击领取红包”），在按钮上方覆盖一个 `opacity: 0` 的透明 `<iframe>`，内部加载目标网站（如转账确认页、授权按钮）。用户以为在点击红包，实际点击了目标网站的敏感按钮，在不知情下完成操作。
2. **主流防御方案**：
   - **CSP `frame-ancestors`（推荐标准）**：通过响应头 `Content-Security-Policy: frame-ancestors 'none'`（禁止任何嵌入）或 `'self' https://trusted.com`（精确控制多域白名单）。
   - **`X-Frame-Options`（兼容旧浏览器）**：设为 `DENY`（禁止一切嵌入）或 `SAMEORIGIN`（仅允许同源嵌入）。当两者同时存在时，现代浏览器优先遵守 `frame-ancestors`。
   - **Cookie `SameSite=Lax/Strict`**：即使页面被跨站 iframe 嵌入，浏览器也不会在跨站 iframe 中携带登录 Cookie，从会话层阻断敏感操作。
   - **JS Frame Busting（仅作弱兜底）**：判断 `window.top !== window.self` 尝试跳出，但可被 `<iframe sandbox="allow-forms">` 禁用脚本或拦截跳转绕过，不可单独依赖。

**追问点：**
- 为什么 `X-Frame-Options: ALLOW-FROM` 已经不推荐使用？→ 现代主流浏览器（Chrome/Safari/Edge）已不支持 `ALLOW-FROM`，多域名白名单场景必须使用 CSP `frame-ancestors`。

---

### 5. 中间人攻击（MITM）的原理与 HTTPS / HSTS 防御机制？

**答案要点：**
1. **MITM 原理**：攻击者插入到客户端与服务器之间的通信链路（如公共恶意 Wi-Fi、ARP 欺骗、DNS 劫持、恶意代理），窃听、篡改甚至伪造双方通信内容。常见手段还包括 **SSL 剥离（SSL Stripping）**——当用户首次输入不带协议的域名触发 HTTP 访问时，中间人劫持 301/302 重定向，使客户端始终停留在明文 HTTP，而中间人与服务端保持 HTTPS。
2. **HTTPS 如何防御 MITM**：
   - **机密性**：握手后使用对称加密传输数据，窃听者无法解密。
   - **完整性**：AEAD 算法（如 AES-GCM）附带认证标签，数据被篡改会立即校验失败断开。
   - **身份认证**：服务端提供 CA 签发的数字证书，浏览器通过内置根证书链验证域名与公钥归属，攻击者无法伪造合法站点证书。
3. **HSTS 防御首次 HTTP 降级**：
   - 服务端返回响应头 `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload`。
   - 浏览器记住该策略后，在有效期内对所有该域名的 HTTP 请求**在本地直接内部 307 转为 HTTPS**，绝不发出明文 HTTP 请求，且证书出错时禁止用户手动点击“继续访问”。
   - 加入浏览器内置的 **HSTS Preload List** 可彻底消除用户“首次访问”的窗口期。

**追问点：**
- 启用 HSTS `includeSubDomains` 有什么风险？→ 如果任意一个测试/内部子域名尚未配置有效 HTTPS 证书，用户在 `max-age` 期间将完全无法访问该子域名，需先小 `max-age` 灰度验证再拉长。

---

### 6. 什么是 Open Redirect（开放重定向）漏洞？如何防御？

**答案要点：**
1. **攻击原理**：业务常在登录、退出或授权链接中通过 URL 参数指定回调地址（如 `/login?redirect=https://...`）。若未对 `redirect` 校验，攻击者可构造 `https://trusted.com/login?redirect=https://evil.com`。用户信任主域点击登录后，被跳转到高仿钓鱼站，甚至在 OAuth 场景下将 `code` 或 `token` 泄露到攻击者域名。
2. **防御方案**：
   - **域名白名单校验**：使用 `new URL(target, location.origin)` 解析后，严格比对 `parsed.origin` 是否在允许列表中（且限制协议为 `http:`/`https:`）。
   - **仅允许站内相对路径时注意绕过**：不能只判断 `startsWith('/')`，因为 `//evil.com`（协议相对 URL）和 `/\evil.com`（部分浏览器会将反斜杠规范化为正斜杠）都会跳转到外部域！正确做法是校验 `parsed.origin === window.location.origin`。
   - **映射表代替直接传 URL**：用枚举 ID（如 `redirectId=order_list`）在服务端或前端映射表查出固定目标路径。

**代码：**
```js
const ALLOWED_ORIGINS = new Set(['https://app.example.com', 'https://admin.example.com']);

function getSafeRedirectUrl(rawUrl, fallback = '/') {
  if (!rawUrl || rawUrl.includes('\\')) return fallback;
  try {
    const parsed = new URL(rawUrl, window.location.origin);
    if (!['http:', 'https:'].includes(parsed.protocol)) return fallback;
    return ALLOWED_ORIGINS.has(parsed.origin) ? parsed.href : fallback;
  } catch {
    return fallback;
  }
}
```

**追问点：**
- 为什么前端校验了 `redirect`，后端仍然必须校验？→ 攻击者可以绕过前端路由直接构造服务端 302 跳转链接，服务端重定向接口必须做同样的白名单校验。

---

## 二、认证、会话与授权体系

### ★ 7. Cookie 的安全属性有哪些？SameSite 的三种取值有什么区别？

**答案要点：**
1. **核心安全属性**：
   - **`HttpOnly`**：禁止客户端 JS（`document.cookie`）读取或修改该 Cookie，是防御 XSS 窃取会话凭证的核心防线。
   - **`Secure`**：仅允许通过 HTTPS 加密连接传输（`localhost` 例外），防止明文窃听。
   - **`SameSite`**：控制跨站请求是否携带 Cookie，核心防御 CSRF。
   - **`Domain` 与 `Path`**：遵循最小作用域原则。不设 `Domain` 时为 Host-only Cookie（仅当前精确域名生效，子域不可访问，最安全）；设 `Domain=.example.com` 会扩大到所有子域，若某子域有 XSS 会波及主站。
   - **`Max-Age` / `Expires`**：控制生命周期，不设置则为会话级 Cookie；`Max-Age` 优先级高于 `Expires`。
   - **Cookie 前缀（Cookie Prefixes）**：`__Secure-` 要求必须带 `Secure` 且由 HTTPS 设置；`__Host-` 要求同时满足 `Secure`、`Path=/` 且不指定 `Domain`，防止子域覆盖（Cookie Tossing）。
2. **`SameSite` 三种取值对比**：

| 取值 | 跨站异步请求/表单/iframe | 跨站顶级导航（如 `<a>` 链接 GET 跳转） | 额外约束与适用场景 |
| --- | --- | --- | --- |
| `Strict` | 不携带 | 不携带 | 最安全，但从外部链接点进网站会丢登录态；适合银行/高敏后台 |
| `Lax`（默认） | 不携带 | **携带**（仅安全方法如 GET） | 兼顾安全与体验，防绝大多数 CSRF；绝大多数业务首选 |
| `None` | **携带** | **携带** | **必须同时设置 `Secure`**（HTTPS）；用于跨站嵌入、SSO、第三方 SDK |

**追问点：**
- 跨站（Cross-Site）和跨域（Cross-Origin）判断标准一样吗？→ 不一样。跨域看 `协议 + 域名 + 端口`；跨站看 `eTLD+1`（有效顶级域名+一级域名，加上 Scheme 组成 schemeful same-site）。例如 `a.example.com` 与 `b.example.com` 是**跨域但同站**，SameSite Cookie 会正常携带。

---

### ★ 8. JWT 的结构、原理、优缺点是什么？应该存放在 localStorage 还是 HttpOnly Cookie？

**答案要点：**
1. **结构与原理**：JWT（JSON Web Token）由三段 Base64Url 编码字符串用 `.` 拼接：`Header.Payload.Signature`。
   - **Header**：声明类型 `typ: "JWT"` 和签名算法（如 `HS256`、`RS256`）。
   - **Payload**：存放标准声明（`sub`、`iat`、`exp`、`jti`）与业务非敏感字段（如 `userId`、`role`）。注意 Base64Url 是**编码而非加密**，任何人可解码查看，绝不能放密码等敏感信息。
   - **Signature**：用密钥对 `Header.Payload` 做 HMAC 或非对称签名，服务端收到后重新验签，保证内容未被篡改且未过期。
2. **核心优缺点**：
   - **优点**：服务端无状态（无需查 Session 存储，天然适合分布式微服务与跨域/多端）；自包含用户信息减少查库次数。
   - **缺点**：**难以主动吊销**（退出登录、封号、改密时旧 Token 在过期前仍有效，通常需配合短有效期或 Redis 黑名单，这会部分抵消无状态优势）；体积比 Session ID 大，每次请求携带增加带宽开销；密钥泄露影响面大。
3. **存储位置对比（`localStorage` vs `HttpOnly Cookie`）**：

| 维度 | `localStorage` / `sessionStorage` | `HttpOnly` + `Secure` + `SameSite` Cookie | 内存变量（配合 HttpOnly Refresh Cookie） |
| --- | --- | --- | --- |
| 抗 XSS 窃取 | **差**（XSS 可直接 `localStorage.getItem` 盗走） | **强**（JS 无法读取，但 XSS 仍可同源代发请求） | 较强（不落盘，刷新即失效） |
| 抗 CSRF 攻击 | **强**（需手动塞入 `Authorization` 头） | 中强（需配合 `SameSite=Lax/Strict` 或 CSRF Token） | **强** |
| 跨端/跨域便利性 | 好（App/多域 API 统一头传递） | 跨站需配置 `SameSite=None; Secure` 与 CORS 凭证 | 较好 |
| 推荐用法 | 仅限低敏场景或严格无 XSS 风险控制 | **Web 应用最主流安全方案** | **高安全 SPA 最佳实践**（AccessToken 放内存，RefreshToken 放 HttpOnly Cookie） |

**追问点：**
- 服务端验签 JWT 时有哪些常见安全漏洞？→ 1）未限制算法白名单，被篡改为 `alg: "none"` 绕过验签；2）RS256 公钥被当成 HS256 对称密钥的算法混淆攻击；3）未校验 `exp`、`iss`、`aud`。

---

### ★ 9. 如何设计双 Token 无感刷新机制？并发请求过期时如何处理？

**答案要点：**
1. **双 Token 设计思路**：
   - **AccessToken（短效，如 15~30 分钟）**：用于常规业务接口鉴权，即使泄露危害窗口极短。
   - **RefreshToken（长效，如 7~30 天）**：仅用于换取新的 AccessToken，建议存放在 `HttpOnly + Secure + SameSite=Strict` Cookie 且限定 `Path=/api/auth/refresh`，减少暴露面。
2. **核心流程与并发队列处理**：
   - 业务请求返回 `401`（AccessToken 过期）时，在响应拦截器中拦截，**不直接报错或跳登录**。
   - 使用锁标志 `isRefreshing`：第一个触发 401 的请求发起刷新接口；期间并发到达的其他 401 请求**不重复调用刷新接口**，而是将各自的重试回调（返回新的 Promise）推入 `pendingQueue` 队列挂起。
   - 刷新成功后：更新本地 AccessToken，遍历 `pendingQueue` 用新 Token 重新发起所有挂起的请求并 resolve；刷新失败（RefreshToken 过期或被吊销）时，reject 队列中的所有请求、清理登录态并跳转登录页。
   - **防死循环**：刷新接口本身返回 401，或标记过 `_retry` 的请求再次 401 时，必须直接退出登录，不能再次进入刷新逻辑。

**代码：**
```js
import axios from 'axios';

const http = axios.create({ baseURL: '/api', withCredentials: true });
let accessToken = '';
let isRefreshing = false;
let pendingQueue = [];

const flushQueue = (error, token = null) => {
  pendingQueue.forEach(({ resolve, reject }) => (error ? reject(error) : resolve(token)));
  pendingQueue = [];
};

http.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`;
  return config;
});

http.interceptors.response.use(
  (res) => res,
  async (error) => {
    const { config, response } = error;
    if (response?.status !== 401 || config._retry || config.url.includes('/auth/refresh')) {
      return Promise.reject(error);
    }

    if (isRefreshing) {
      return new Promise((resolve, reject) => {
        pendingQueue.push({
          resolve: (newToken) => {
            config.headers.Authorization = `Bearer ${newToken}`;
            resolve(http(config));
          },
          reject,
        });
      });
    }

    config._retry = true;
    isRefreshing = true;
    try {
      // RefreshToken 由 HttpOnly Cookie 自动携带
      const { data } = await axios.post('/api/auth/refresh', null, { withCredentials: true });
      accessToken = data.accessToken;
      flushQueue(null, accessToken);
      config.headers.Authorization = `Bearer ${accessToken}`;
      return http(config);
    } catch (refreshErr) {
      flushQueue(refreshErr);
      accessToken = '';
      window.location.href = '/login';
      return Promise.reject(refreshErr);
    } finally {
      isRefreshing = false;
    }
  }
);
```

**追问点：**
- 什么是 RefreshToken 轮换（Rotation）与重用检测？→ 每次用 RefreshToken 换取新 AccessToken 时，服务端同时签发新的 RefreshToken 并作废旧的；如果旧 RefreshToken 再次被使用，说明可能已泄露，服务端立即吊销整个令牌家族强制重新登录。
- 多标签页同时打开时同时触发刷新怎么办？→ 可借助 `BroadcastChannel` 或 `localStorage` 事件同步新 Token 与刷新状态，或使用 Web Locks API（`navigator.locks`）做跨标签页互斥锁。

---

### ★ 10. OAuth 2.0 授权码模式与 PKCE 的流程是什么？为什么隐式流（Implicit Flow）被废弃？

**答案要点：**
1. **标准授权码模式（Authorization Code）**：
   - 前端将用户重定向至授权服务器（带 `client_id`、`redirect_uri`、`scope`、`state`）。
   - 用户登录同意授权后，授权服务器 302 重定向回 `redirect_uri?code=xxx&state=yyy`。
   - 前端校验 `state` 防 CSRF，将 `code` 发给自家后端，由后端携带 `client_secret` 通过服务器到服务器（Back-channel）换取 `access_token`。
2. **为什么需要 PKCE（Proof Key for Code Exchange）**：
   - 纯前端 SPA、移动端 App 属于“公开客户端（Public Client）”，无法安全保管 `client_secret`。若攻击者截获了回调 URL 中的 `code`，就可以直接冒充客户端换取 Token。
   - **PKCE 流程**：
     1. 前端发起授权前，本地随机生成高熵字符串 `code_verifier`，并计算哈希 `code_challenge = BASE64URL(SHA256(code_verifier))`。
     2. 跳转授权页时带上 `code_challenge` 和 `code_challenge_method=S256`。
     3. 拿到回调 `code` 后，用 `code` + 原始明文 `code_verifier` 换取 Token。
     4. 授权服务器对收到的 `code_verifier` 同样做 SHA256，与之前存的 `code_challenge` 比对一致才发 Token。即使 `code` 被截获，攻击者没有 `code_verifier` 也无法兑换。
3. **为什么隐式流（Implicit Flow）被废弃（OAuth 2.1 已正式移除）**：
   - 隐式流直接把 `access_token` 放在重定向 URL 的 `#hash`（Fragment）中返回，极易通过浏览器历史记录、扩展程序、XSS、日志或恶意重定向泄露。
   - 不支持签发 `refresh_token`，且授权服务器无法验证接收 Token 的是不是合法发起方，也容易遭受 Token 注入攻击。
   - 现代规范（RFC 9700 / OAuth 2.1）明确要求：**SPA 等公开客户端一律使用“授权码模式 + PKCE”**，更高安全要求可采用 BFF（Backend for Frontend）架构让 Token 完全不触达浏览器。

**追问点：**
- 授权请求里的 `state` 参数和 PKCE 的职责有什么区别？→ `state` 防的是 **Login CSRF**（攻击者诱导受害者绑定攻击者的回调授权码）；PKCE 防的是**授权码被第三方截获盗用**，两者互补，缺一不可。

---
### 11. 单点登录（SSO）有哪些主流实现方案？各自适用什么场景？

**答案要点：**
1. **SSO 核心目标**：用户在企业/平台多个相互独立的子系统（A 站、B 站、C 站）中，只需登录一次即可免密访问所有信任的应用，并支持统一注销（SLO）。
2. **三大主流方案对比**：

| 方案 | 核心实现原理 | 跨域支持 | 适用场景 |
| --- | --- | --- | --- |
| **同主域 Cookie 共享** | 登录中心种下 `Domain=.example.com` 的 `HttpOnly` Cookie，各子域自动携带；后端共享 Redis Session 或统一验签 JWT | 仅限**同主域**（`a.example.com` 与 `b.example.com`） | 中小型公司内部同主域多业务线，开发成本最低 |
| **CAS（中心认证服务）** | 访问未登录子系统 → 跳 CAS 认证中心登录（CAS 域种 TGC）→ 带一次性 `ST（Service Ticket）` 跳回子系统 → 子系统后端拿 ST 向 CAS 验票并建立本地局部会话 | **支持完全不同主域** | 传统企业内部多域系统、高校门户、强内网统一管控 |
| **OIDC（OpenID Connect）** | 基于 **OAuth 2.0 授权码 + PKCE** 扩展出的标准身份认证层，除 `access_token` 外额外签发 JWT 格式的 **`id_token`** 声明用户身份（`sub`/`email`/`roles`） | **支持完全不同主域、多端（Web/App/小程序）** | **现代云原生与互联网企业首选标准**（Okta、Auth0、Keycloak、企业微信/飞书接入） |

3. **统一登出（Single Logout）思路**：子系统发起登出时通知认证中心清理全局会话（CAS TGC 或 OIDC Session），再通过后端回调（Back-channel Logout）或前端通知广播各已登录子系统清理本地会话。

**追问点：**
- OAuth 2.0 和 OIDC 有什么区别？→ OAuth 2.0 解决的是**授权（Authorization）**（“允许第三方应用访问我的哪些资源”），规范本身并未定义用户身份格式；OIDC 在 OAuth 2.0 之上补齐了标准**身份认证（Authentication）**（`id_token` + `/userinfo` 端点），直接说明“当前登录用户是谁”。

---

## 三、浏览器通信、跨域与接口安全

### ★ 12. CORS 配置有哪些常见安全陷阱？

**答案要点：**
1. **陷阱一：`Access-Control-Allow-Origin: *` 与 `Access-Control-Allow-Credentials: true` 冲突**：
   - 浏览器规范明文禁止两者同时使用（报错拦截），防止任意恶意网站携带受害者 Cookie 跨域读取私密响应。
   - 需要携带 Cookie/凭证时，服务端必须返回**精确的单一 Origin**（如 `https://app.example.com`）。
2. **陷阱二：服务端无脑反射请求头 `Origin`（极高危）**：
   - 很多后端为了绕过上述限制，直接把请求头 `req.headers.origin` 原样写进 `Access-Control-Allow-Origin` 且开启 `Allow-Credentials: true`。这等价于向全互联网敞开带 Cookie 的读写权限，任意恶意站点都能直接 `fetch` 窃取用户敏感数据。
   - **正确做法**：维护严格的**精确域名白名单集合（Set）**，仅在命中白名单时才返回该 `Origin`，并附带 `Vary: Origin` 防止 CDN 缓存污染。
3. **陷阱三：宽松正则校验与 `Origin: null` 绕过**：
   - 正则如 `/example\.com$/` 会被 `https://evilexample.com` 绕过；前缀匹配 `/^https:\/\/example\.com/` 会被 `https://example.com.evil.com` 绕过。
   - 沙盒 iframe（`<iframe sandbox="allow-scripts">`）和本地 `file://` 发出的请求会携带 `Origin: null`，绝不能将 `"null"` 加入 CORS 白名单。

**追问点：**
- CORS 拦截的是请求发送还是响应读取？→ 对于**简单请求**，浏览器会先把请求发到服务端执行，只是拦截前端 JS 读取响应（所以 CORS 本身不能单独防 CSRF）；对于触发 **OPTIONS 预检**的非简单请求，若预检失败则不会发送真正业务请求。

---

### 13. iframe 与 postMessage 通信有哪些安全风险？如何做好安全校验？

**答案要点：**
1. **主要安全风险**：
   - **发送方风险**：调用 `targetWindow.postMessage(data, '*')` 时将 `targetOrigin` 设为通配符 `*`，如果 iframe 被劫持导航到恶意页面，敏感数据（如 Token、用户信息）会直接泄露给攻击者。
   - **接收方风险**：监听 `message` 事件时未校验 `event.origin`，任意第三方窗口或恶意脚本都可以向当前页面发送伪造指令；若把 `event.data` 直接写入 `innerHTML` 或 `location.href`，会直接导致 DOM XSS 或开放重定向。
2. **全套安全规范**：
   - **发送方**：永远指定**精确的 `targetOrigin`**（如 `'https://child.example.com'`），禁止在传敏感数据时使用 `'*'`。
   - **接收方**：第一行必须用精确白名单校验 **`event.origin`**（不要用 `includes` 模糊匹配），高敏场景同时校验 `event.source === expectedIframe.contentWindow`；对 `event.data` 做结构与类型校验（如校验 `type` 白名单字段），严禁直接 `eval` 或 `innerHTML`。
   - **iframe 最小权限隔离**：嵌入不可信或第三方页面时，务必加上 **`sandbox`** 属性（如 `sandbox="allow-scripts allow-forms"`），**严禁同时开启 `allow-scripts` 和 `allow-same-origin`**（同时开启会让同源 iframe 能够自行移除自身的 sandbox 属性）。

**代码：**
```js
const TRUSTED_ORIGIN = 'https://widget.example.com';

// 发送方：明确指定 targetOrigin
iframeEl.contentWindow.postMessage({ type: 'SYNC_THEME', theme: 'dark' }, TRUSTED_ORIGIN);

// 接收方：严格校验 origin、source 和消息结构
window.addEventListener('message', (event) => {
  if (event.origin !== TRUSTED_ORIGIN) return;
  if (event.source !== iframeEl.contentWindow) return;
  if (!event.data || typeof event.data !== 'object') return;

  if (event.data.type === 'RESIZE' && typeof event.data.height === 'number') {
    iframeEl.style.height = `${Math.min(Math.max(event.data.height, 100), 2000)}px`;
  }
});
```

**追问点：**
- 为什么说 `<iframe sandbox="allow-scripts allow-same-origin">` 嵌入同源内容是不安全的？→ 允许同源意味着 iframe 内脚本可以访问 `window.frameElement`（父页面 DOM 中的 iframe 节点），从而删掉 `sandbox` 属性再重载自己，彻底逃逸沙盒限制。

---

### 14. 前端如何配合后端实现接口防刷与防重放攻击？

**答案要点：**
1. **防重放攻击（Anti-Replay）**：攻击者抓包拿到合法请求（含鉴权头和参数）后原样反复重发，导致刷票、重复下单或资源耗尽。核心防御是 **`timestamp + nonce + sign`**：
   - **`timestamp`（时间戳）**：服务端校验与当前服务器时间差（如 ±60 秒内），过期直接拒绝，限制攻击窗口期（需处理客户端本地时钟偏差，可通过响应头 `Date` 或校准接口同步偏移量）。
   - **`nonce`（一次性随机串，如 UUID）**：服务端在时间窗口内将已消费的 `nonce` 写入 Redis（设置 TTL 等于时间窗口），同一 `nonce` 二次出现立即判定为重放拒绝。
   - **`sign`（请求签名）**：将请求参数按 key 字典序排序，拼接 `timestamp`、`nonce` 及密钥计算 HMAC-SHA256，防止攻击者篡改参数或修改 `timestamp`/`nonce` 绕过校验。
2. **接口防刷（Rate Limiting & 风控）**：
   - **服务端兜底（核心防线）**：基于 IP、用户 ID、设备指纹的令牌桶/滑动窗口限流（触发返回 `429 Too Many Requests`）；高风险场景（短信验证码、秒杀、登录）接入行为验证码（滑块/无感风控）。
   - **前端配合**：按钮防连点（loading 锁 / 节流）、携带设备风险指纹与人机校验凭证、对非幂等写接口携带**业务幂等键（`Idempotency-Key`）**防止弱网重试导致重复扣款。

**追问点：**
- 纯 Web 前端生成的签名密钥最终都能被逆向出来，签名还有意义吗？→ 签名的作用是**防篡改 + 提高自动化脚本门槛**，而非绝对防伪造。对于登录态接口，更安全的做法是使用与用户会话绑定的动态临时密钥，并结合服务端风控、限流和业务逻辑校验做纵深防御。

---

### 15. 前端加密与敏感信息保护有哪些实践和局限？

**答案要点：**
1. **传输与明文防护**：
   - **HTTPS（TLS 1.3）是底线**：保障链路层传输不被窃听与篡改。
   - **应用层字段加密（防明文暴露）**：登录密码、身份证号、银行卡等高敏字段可在前端用服务端下发的 **RSA/SM2 公钥**加密后再提交，防止明文出现在浏览器开发者工具、代理日志、网关 Access Log 或 WAF 审计日志中（服务端落地密码仍必须使用加盐慢哈希如 Argon2id / bcrypt 存储）。
2. **代码混淆与反调试的局限性**：
   - JavaScript 运行在用户完全可控的终端环境中，无论是代码混淆、AST 控制流平坦化、Wasm 编译还是检测 DevTools / 定时 `debugger`，**本质上只能提高逆向分析的时间成本，无法实现绝对保密**。
   - 切勿在生产环境过度使用死循环 `debugger` 或重度混淆，否则会破坏线上排错（监控堆栈）、拖慢首屏和运行时性能。
3. **绝对红线：禁止将私有 API Key / Secret 放在前端**：
   - OpenAI/Gemini API Key、云存储 AK/SK、支付商户私钥、第三方付费接口密钥**严禁写入 `.env`（如 `VITE_*` / `NEXT_PUBLIC_*`）打包进前端产物**，因为任何打包进 JS Bundle 或发出的网络请求对用户都是透明的。
   - **正确架构**：通过 **BFF / 自建后端代理**调用第三方敏感 API，前端仅通过登录态请求自家后端；云存储直传（OSS/S3）采用后端签发的**临时 STS 凭证或预签名 URL（Pre-signed URL）**，严格限制上传路径、大小和分钟级有效期。

**追问点：**
- 为什么有些 SDK（如高德地图、Firebase、Sentry DSN）的 Key 会出现在前端代码里？→ 这些属于**公开客户端标识符**而非权限密钥，它们的安全不靠隐藏 Key，而是靠服务端配置的 **HTTP Referer 白名单、域名绑定、配额限制与权限隔离**来防护。

---

## 四、运行时、供应链与后端联动安全

### 16. 什么是 JavaScript 原型污染（Prototype Pollution）？原理与防御方案？

**答案要点：**
1. **攻击原理**：JavaScript 对象通过原型链继承 `Object.prototype`。当业务代码（或老旧第三方库如低版本 `lodash.merge`、`qs`）对来自用户输入（JSON、URL Query）的嵌套对象执行**递归深拷贝 / 路径赋值**且未过滤特殊属性名时，攻击者传入 `{"__proto__": {"isAdmin": true}}` 或 `{"constructor": {"prototype": {"isAdmin": true}}}`，就会篡改全局 `Object.prototype`。
2. **实际危害**：
   - **权限/逻辑绕过**：后续代码判断 `if (user.isAdmin)` 时，即使 `user` 自身没有该属性，也会沿原型链读到被污染的 `true`。
   - **DOM XSS 与服务端 RCE**：在前端可污染配置项（如注入默认 `src`/`innerHTML` 属性触发 XSS）；在 Node.js 后端可能污染 `child_process` 选项或模板引擎选项导致远程代码执行（RCE）。
3. **防御方案**：
   - **过滤危险键名**：递归合并或动态属性赋值时，显式拒绝 `__proto__`、`constructor`、`prototype`，并校验 `Object.hasOwn(src, key)`。
   - **使用无原型对象或 `Map`**：纯字典映射优先用 `Object.create(null)` 或 ES6 `Map`，彻底切断原型链。
   - **Schema 严格校验**：在入口层用 Zod / Ajv 等校验并剥离未声明字段（strip unknown keys）。
   - **冻结原型（谨慎）**：在安全敏感环境可调用 `Object.freeze(Object.prototype)`（注意需评估老旧第三方库兼容性）。

**代码：**
```js
const FORBIDDEN_KEYS = new Set(['__proto__', 'constructor', 'prototype']);

function safeMerge(target, source) {
  for (const key of Object.keys(source)) {
    if (FORBIDDEN_KEYS.has(key)) continue;
    const val = source[key];
    if (val && typeof val === 'object' && !Array.isArray(val)) {
      if (!Object.hasOwn(target, key) || typeof target[key] !== 'object') {
        target[key] = Object.create(null);
      }
      safeMerge(target[key], val);
    } else {
      target[key] = val;
    }
  }
  return target;
}
```

**追问点：**
- 为什么 `JSON.parse('{"__proto__": {"polluted": 1}}')` 本身不会触发原型污染？→ `JSON.parse` 把 `"__proto__"` 当作普通自有数据属性创建，不会修改对象的 `[[Prototype]]`；真正触发污染的是后续代码执行 `target[key] = value` 递归拷贝到普通对象时。

---

### 17. 什么是 SRI（Subresource Integrity）？如何防止 CDN 资源被篡改？

**答案要点：**
1. **核心原理**：SRI（子资源完整性）允许开发者在 `<script>` 和 `<link>` 标签上通过 `integrity` 属性提供该外部资源的加密哈希值（如 `sha384-...`）。浏览器从第三方 CDN 拉取资源后，在**执行脚本或应用样式前**先计算实际内容的哈希；若与 `integrity` 不匹配，浏览器直接拒绝执行并触发 `onerror`，彻底阻断 CDN 被劫持或投毒后的代码执行。
2. **关键配合属性 `crossorigin`**：
   - 加载跨域 CDN 资源启用 SRI 时，必须同时添加 **`crossorigin="anonymous"`**，且 CDN 响应必须携带正确的 `Access-Control-Allow-Origin` 头。否则浏览器因同源策略无法读取跨域脚本字节流，会直接拒绝校验并加载失败。
3. **工程落地**：
   - 手动维护哈希易出错，通常在构建工具（如 Vite `vite-plugin-sri`、Webpack `webpack-subresource-integrity`）打包时自动为产物生成 `integrity`。
   - **降级兜底**：监听 `onerror`，当第三方 CDN 校验失败或不可用时，动态回源加载自有主站静态资源。

**代码：**
```html
<script
  src="https://cdn.example.com/libs/vue@3.5.13/vue.global.prod.js"
  integrity="sha384-oqVuAfXRKap7fdgcCY5uykM6+R9GqQ8K/uxy9rx7HNQlGYl1kPzQho1wx4JwY8wC"
  crossorigin="anonymous"
></script>
```

**追问点：**
- 为什么动态实时更新的 CDN 脚本（如第三方统计 SDK、最新 `@latest` 链接）不能直接加 SRI？→ 只要远端文件内容改动一个字节，哈希就会不匹配导致浏览器直接拒绝加载；SRI 仅适用于**锁定精确版本号且内容不可变**的静态资源。

---

### 18. 前端供应链与 npm 依赖安全有哪些风险？如何治理？

**答案要点：**
1. **常见供应链攻击面**：
   - **生命周期恶意脚本（`postinstall` / `preinstall`）**：执行 `npm install` 时自动运行包内恶意脚本，窃取开发者或 CI 环境的 `.npmrc`、`~/.ssh`、环境变量（如云密钥、GitHub Token）。
   - **Typosquatting（名称仿冒）与依赖混淆（Dependency Confusion）**：发布与热门包或公司内部私有包同名的恶意公网高版本包，诱导安装拉取。
   - **上游维护者账号被盗 / 开源投毒**：知名基础库发布含后门的小版本，通过 `^` / `~` 范围依赖自动扩散。
2. **工程治理体系**：
   - **严格锁定依赖版本**：提交并锁定 `pnpm-lock.yaml` / `package-lock.json`；CI/CD 强制使用 **`npm ci`** 或 **`pnpm install --frozen-lockfile`**，确保构建产物完全可复现。
   - **限制安装脚本执行**：pnpm 10+ 默认阻止未显式白名单授权的依赖执行构建脚本（`onlyBuiltDependencies`）；npm/CI 环境可默认开启 `--ignore-scripts`，仅对明确需要的包（如 `esbuild`、`sharp`）放行。
   - **自动化漏洞扫描与治理**：CI 集成 `npm audit` / `pnpm audit`、Dependabot / Renovate、Socket.dev 或 Snyk，对高危 CVE 阻断合入；使用 `overrides` / `pnpm.overrides` 强制修复深层传递依赖的漏洞版本。
   - **私有源隔离**：企业内部包使用带 Scope 的命名（`@company/pkg`），在 `.npmrc` 中将 Scope 绑定至私有 Registry（Verdaccio/Artifactory），阻断依赖混淆。

**追问点：**
- `npm audit` 报出深层间接依赖存在高危漏洞，但直接依赖作者还没发新版，怎么处理？→ 1）先评估该漏洞是否真的影响前端运行时（很多漏洞只在 `devDependencies` 构建期触发）；2）若影响生产，利用 `package.json` 的 `overrides`（npm）或 `pnpm.overrides` / `resolutions`（yarn）强制锁定该子依赖到安全版本并回归测试。

---

### 19. SQL 注入的原理是什么？从前端视角有哪些防御与配合点？

**答案要点：**
1. **攻击原理**：服务端直接将用户输入的字符串拼接到 SQL 语句中（如 `WHERE name = '${input}'`），攻击者输入 `' OR '1'='1' --` 闭合原字符串并篡改查询语义，从而绕过登录验证、拖库甚至删表。
2. **根本防线在后端**：
   - **参数化查询（Prepared Statements / 预编译占位符）**：让数据库引擎严格区分 SQL 指令结构与纯数据参数，彻底根治注入（现代 ORM 如 Prisma、Drizzle、TypeORM 均默认使用）。
   - **最小权限原则**：应用数据库账号不赋予 `DROP` / `FILE` 等高危权限。
3. **前端与 BFF 视角的防御与配合点**：
   - **绝不依赖前端防 SQL 注入**：任何前端校验都可被 curl / Burp Suite 直接绕过，前端不能充当安全边界。
   - **接口设计与输入约束**：严禁设计“由前端拼接 SQL `WHERE`/`ORDER BY` 片段透传给后端执行”的接口，排序字段和筛选条件必须改为**枚举值白名单**（如 `sortBy: 'createdAt' | 'price'`）。
   - **提升体验与减少噪音**：前端做好表单类型、长度和格式校验，快速拦截合法用户的误输入；在 Node.js BFF / SSR（Next.js Server Actions / API Routes）层编写数据库访问代码时，严格使用参数化查询与 Schema 校验，不暴露原始数据库错误堆栈给前端响应（防报错注入泄漏表结构）。

**追问点：**
- 使用了 ORM（如 Prisma / Sequelize）就一定不会发生 SQL 注入吗？→ 不一定。常规 ORM API 是参数化的，但开发者一旦使用 `$queryRawUnsafe` / `sequelize.literal()` 拼接动态字段（尤其是动态 `ORDER BY` 列名，占位符无法绑定标识符），依然会产生 SQL 注入，必须用白名单映射列名。

---

### 20. 前端常见的敏感信息泄露场景有哪些？如何做全链路排查？

**答案要点：**
1. **六大高频泄露场景**：
   - **生产环境暴露 SourceMap**：`.map` 文件上传到公网 CDN，任何人打开 DevTools 就能还原全部未压缩源码、注释及隐藏接口路径。正确做法是构建生成 `hidden-source-map` 仅上传至内网 Sentry 等监控平台，不随静态资源发布到公网。
   - **环境变量与 Git 历史泄露**：误把后端密钥写进 `VITE_*` / `NEXT_PUBLIC_*` 打入客户端 Bundle，或曾将 `.env` 提交到 Git 仓库。
   - **URL Query 携带敏感信息**：将 `token`、`password`、身份证号拼在 URL 参数中，会被浏览器历史记录、代理服务器、Nginx Access Log 以及跳转外链时的 `Referer` 头泄露（跨站跳外链建议设置 `Referrer-Policy: strict-origin-when-cross-origin`）。
   - **日志与错误上报脱敏缺失**：线上残留 `console.log` 打印用户凭证，或监控 SDK 自动录制表单输入/请求体时未对密码、Cookie、Authorization 头做脱敏。
   - **接口过度返回（Over-fetching）**：后端把整张用户表字段（含手机号、内部标识、盐值等）直接塞给前端，虽页面未渲染但 Network 面板一览无余。
   - **公共设备缓存残留**：退出登录时未彻底清空内存状态、IndexedDB、Service Worker 缓存及 `sessionStorage`/`localStorage`。
2. **自动化排查与治理**：
   - Git 提交前用 `gitleaks` / `trufflehog` 钩子拦截硬编码密钥；
   - CI 构建后扫描 `dist/` 产物，确保无 `.map` 文件且无疑似密钥正则命中；
   - 响应头统一配置 `Referrer-Policy`、敏感接口配置 `Cache-Control: no-store`。

**追问点：**
- 如何在生产环境既不向公网暴露 SourceMap，又能让线上报错监控还原可读堆栈？→ 构建时生成 `hidden` SourceMap（JS 末尾不附加 `//# sourceMappingURL=`），在 CI 流水线中通过插件将 `.map` 文件上传到私有 Sentry/监控服务后立即从发布目录删除。

---

## 本模块速记清单

1. **XSS 靠纵深防御**：输出按上下文转义，富文本必经 DOMPurify 白名单清洗，凭证设 `HttpOnly`，叠加严格 CSP（`nonce` 替代 `unsafe-inline`）。
2. **CSRF 靠阻断“自动携带+无法伪造”**：`SameSite=Lax/Strict` 作为基线，写操作叠加 CSRF Token 或自定义 Header + 严格 `Origin` 校验。
3. **点击劫持看响应头**：优先配 CSP `frame-ancestors`，兼容旧端补 `X-Frame-Options`，切勿单靠 JS Frame Busting。
4. **HTTPS + HSTS 抗 MITM**：数字证书防公钥替换，HSTS（含 Preload）堵死首次明文 HTTP 被 SSL 剥离的窗口。
5. **凭证存储黄金组合**：AccessToken 短效放内存或 `HttpOnly` Cookie，RefreshToken 放 `HttpOnly + Secure + SameSite=Strict` Cookie，高并发 401 刷新用锁 + 队列防重复刷新。
6. **公开客户端授权唯一正道**：SPA/移动端统一使用 **OAuth 2.0 授权码模式 + PKCE**，彻底告别已废弃的隐式流，并校验 `state` 防 Login CSRF。
7. **CORS 配置两条红线**：带凭证绝不用 `*`，服务端绝不盲目反射 `Origin`，必须精确白名单 + `Vary: Origin` 且拒绝 `"null"`。
8. **客户端代码天生透明**：前端校验与混淆只防君子不防小人，API Key / Secret 绝不放前端，敏感校验与限流必须由服务端/BFF 兜底。
9. **通信与原型安全细节**：`postMessage` 发控 `targetOrigin` 收验 `event.origin`；递归合并对象必防 `__proto__`/`constructor`/`prototype` 污染。
10. **供应链与产物防护**：锁死 lockfile + CI `--frozen-lockfile` + 限制 `postinstall` 脚本 + 外链固定资源加 SRI + 生产不发公网 SourceMap。
