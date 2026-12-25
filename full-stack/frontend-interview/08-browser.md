# 浏览器原理

覆盖导航流程、多进程架构、渲染管线、缓存体系、存储、事件、同源策略、V8 与 GC、常用观察者 API 及 DevTools 排查，是中高级前端"原理层"必考模块。

## 目录

**一、浏览器架构与导航**
- ★ 1. 从输入 URL 到页面展示发生了什么？
- 2. Chrome 多进程架构是怎样的？为什么这样设计？

**二、渲染流程**
- ★ 3. 浏览器渲染流程（DOM / CSSOM / Layout / Paint / Composite）
- ★ 4. 重排（Reflow）与重绘（Repaint）的区别与优化
- 5. 什么是合成层？如何提升？有什么代价？
- ★ 6. JS 和 CSS 是否会阻塞 DOM 解析与渲染？
- ★ 7. script 的 defer 与 async 区别？preload / prefetch 又是什么？

**三、浏览器缓存**
- ★ 8. 强缓存与协商缓存的区别
- 9. Cache-Control 常见指令详解
- 10. Last-Modified 与 ETag 对比，为什么需要 ETag？
- 11. 缓存位置：Memory Cache / Disk Cache / Service Worker / Push Cache
- ★ 12. 浏览器缓存的完整决策流程
- 13. 普通刷新、强制刷新、地址栏回车对缓存的影响
- ★ 14. 实际项目中如何设计缓存策略？

**四、Service Worker 与 PWA**
- 15. Service Worker 生命周期与常见缓存策略
- 16. PWA 由哪些技术组成？

**五、本地存储**
- ★ 17. Cookie / localStorage / sessionStorage / IndexedDB / Cache API 对比
- 18. Cookie 有哪些属性？SameSite 的作用？

**六、事件机制与通信**
- ★ 19. DOM 事件流：捕获、目标、冒泡与事件阻止
- 20. 事件委托的原理、优缺点与实现
- 21. 跨标签页通信有哪些方式？

**七、安全基础**
- ★ 22. 什么是同源策略？Same-Origin 与 Same-Site 有何区别？

**八、JS 引擎与内存**
- 23. V8 如何执行 JS？Ignition、TurboFan 与隐藏类/内联缓存
- ★ 24. V8 垃圾回收机制（分代回收）
- 25. 常见内存泄漏场景与排查方法

**九、调度与观察者 API**
- ★ 26. requestAnimationFrame 与 requestIdleCallback 的区别
- 27. 四大 Observer：Intersection / Mutation / Resize / PerformanceObserver
- 28. 页面生命周期、visibilitychange 与 bfcache（往返缓存）

**十、调试排查**
- 29. Chrome DevTools 性能与内存排查实用技巧
- 30. 页面卡顿如何定位？什么是长任务？

---

## 一、浏览器架构与导航

### ★ 1. 从输入 URL 到页面展示发生了什么？

**答案要点：**
1. **URL 解析**：浏览器进程判断输入是搜索词还是 URL，补全协议；检查 HSTS 列表决定是否强制 HTTPS；触发 `beforeunload`。
2. **查缓存**：网络进程先查浏览器缓存（Service Worker → Memory → Disk），强缓存命中直接返回。
3. **DNS 解析**：浏览器缓存 → 系统缓存/hosts → 本地 DNS 服务器递归 → 根/顶级/权威域名服务器迭代，得到 IP（可能是 CDN 节点）。
4. **建立连接**：TCP 三次握手；HTTPS 还要 TLS 握手（TLS 1.3 为 1-RTT）；HTTP/3 则基于 QUIC/UDP 合并握手。
5. **发送请求 & 接收响应**：携带 Cookie 等请求头；处理 301/302 重定向、304 协商缓存；根据 `Content-Type` 决定是渲染还是下载。
6. **准备渲染进程**：同站点（eTLD+1 相同）可能复用渲染进程；浏览器进程发起"提交导航"，渲染进程开始接收 HTML 流，地址栏、历史记录更新。
7. **渲染**：解析 HTML 生成 DOM、解析 CSS 生成 CSSOM → 样式计算 → 布局 → 分层 → 绘制 → 分块/光栅化（GPU）→ 合成显示。期间遇到 JS 可能阻塞解析。
8. **加载完成**：`DOMContentLoaded`（DOM 解析完、defer 脚本执行完）→ `load`（图片等子资源全部完成）。

**追问点：**
- 为什么 DNS 用 UDP？→ 报文小、无需建连更快；响应超 512 字节（或区域传送）会用 TCP。
- 怎么优化这条链路？→ dns-prefetch/preconnect、CDN、HTTP/2/3、压缩、缓存、关键 CSS 内联、SSR/流式渲染。
- 提交导航后旧页面何时消失？→ 新页面首帧可绘制前旧页面仍显示，期间是"解析白屏"阶段。

---

### 2. Chrome 多进程架构是怎样的？为什么这样设计？

**答案要点：**
1. **主要进程**：
   - **Browser 进程**：地址栏、书签、前进后退、子进程管理、存储。
   - **Renderer 进程**：Blink + V8，负责 HTML/CSS/JS 解析与执行；默认运行在沙箱中。
   - **GPU 进程**：光栅化、合成、3D 绘制。
   - **Network Service**：网络请求（现已作为独立服务进程）。
   - **插件进程 / 工具类 Utility 进程**（音频、存储等）。
2. **站点隔离（Site Isolation）**：按"站点"（协议 + eTLD+1）分配渲染进程，跨站 iframe 也运行在独立进程，防止 Spectre 类侧信道攻击读取跨站内存。
3. **设计收益**：稳定性（一个页面崩溃不影响其他）、安全性（沙箱 + 进程隔离）、流畅性（JS 卡死不影响浏览器 UI）。
4. **代价**：内存占用高、进程间通信（IPC）开销；Chrome 在低内存设备上会合并进程（服务化架构可弹性拆分/合并）。
5. **渲染进程内部线程**：主线程（JS、样式、布局、绘制记录）、合成线程（Compositor）、光栅化线程、Worker 线程等。

**追问点：**
- 打开同一站点的两个标签页一定共用进程吗？→ 不一定；`window.open` 打开且有 opener 关系的同站页面通常共享（同 browsing context group），独立打开的通常各自进程。`rel="noopener"` 会切断关联。
- 为什么 JS 卡死但页面还能滚动？→ 若无阻止默认行为的监听器，滚动由合成线程直接处理，不依赖主线程。

---

## 二、渲染流程

### ★ 3. 浏览器渲染流程（DOM / CSSOM / Layout / Paint / Composite）

**答案要点：**
1. **解析 HTML → DOM 树**：字节 → 字符 → Token → Node → DOM，边下载边解析（流式）；预加载扫描器（Preload Scanner）会提前发现并下载资源。
2. **解析 CSS → CSSOM**：生成 styleSheets，属性值标准化（如 `em` → `px`、`bold` → `700`）。
3. **样式计算（Recalculate Style）**：依据继承和层叠规则得到每个节点的 ComputedStyle。
4. **布局（Layout）**：生成布局树（不含 `display:none`、`head`，含伪元素），计算几何位置和尺寸。
5. **分层（Layer）**：满足条件的元素生成独立图层（transform 3D、will-change、video、canvas、z-index 层叠上下文等），形成图层树。
6. **绘制（Paint）**：为每个图层生成绘制指令列表（Paint Record / Display List），只是"记录"并非真正画像素。
7. **分块 & 光栅化（Raster）**：合成线程将图层分成 tile，优先光栅化视口附近的块，通常由 GPU 加速完成。
8. **合成（Composite）& 显示**：合成线程生成合成帧（Compositor Frame）提交给 GPU 进程（Viz）显示。

**追问点：**
- 为什么 transform 动画比 top/left 流畅？→ transform 只触发合成阶段，在合成线程完成，跳过布局和绘制，不占主线程。
- `display:none` 与 `visibility:hidden` 差别？→ 前者不在布局树中（改变会重排）；后者占位、只重绘，且不可点击。

---

### ★ 4. 重排（Reflow）与重绘（Repaint）的区别与优化

**答案要点：**
1. **重排**：几何属性变化（宽高、位置、字体、内容、窗口大小、增删 DOM）需重新布局，后续绘制、合成都要重新走，代价最大。
2. **重绘**：只改外观不影响布局（color、background、visibility），跳过布局，执行绘制和合成。
3. **只合成**：transform、opacity（在已提升合成层上）只触发合成，代价最小。**重排必然重绘，重绘不一定重排。**
4. **强制同步布局**：浏览器会批量异步处理样式变更，但读取 `offsetTop/offsetWidth/scrollTop/clientWidth/getBoundingClientRect()/getComputedStyle()` 会强制立刻刷新布局；读写交替会造成"布局抖动（Layout Thrashing）"。
5. **优化手段**：
   - 读写分离，先批量读再批量写；或用 `requestAnimationFrame` 统一写。
   - 用 class 批量改样式，避免逐条改 `style`。
   - 批量 DOM 操作：`DocumentFragment`、先 `display:none` 再改、或离线克隆后替换。
   - 动画用 transform/opacity，必要时 `will-change`。
   - 复杂动画元素脱离文档流（absolute/fixed）缩小影响范围。
   - `contain: layout paint` / `content-visibility: auto` 限制重排范围、跳过屏外渲染。

**代码：**
```js
// ❌ 布局抖动：每次循环都读写交替
items.forEach(el => {
  el.style.width = box.offsetWidth + 'px';
});

// ✅ 读写分离
const w = box.offsetWidth;
requestAnimationFrame(() => {
  items.forEach(el => { el.style.width = w + 'px'; });
});
```

**追问点：**
- 如何观察重排？→ Performance 面板里紫色 Layout 块、"Forced reflow" 警告；Rendering 面板开启 Paint flashing / Layout Shift Regions。
- `content-visibility: auto` 有什么注意点？→ 需要配合 `contain-intrinsic-size` 占位，否则滚动条跳动。

---

### 5. 什么是合成层？如何提升？有什么代价？

**答案要点：**
1. **合成层（Compositing Layer）**：拥有独立 backing store（位图）的图层，由合成线程/GPU 独立合成，自身变化不会导致其他层重绘。
2. **常见提升条件**：3D transform（`translateZ(0)`/`translate3d`）、`will-change: transform/opacity`、正在执行 transform/opacity 动画、`<video>`、`<canvas>`(WebGL)、`<iframe>`、`position: fixed`（部分情况）、`backdrop-filter`；以及**与合成层重叠且在其上方**的元素（隐式合成）。
3. **收益**：transform/opacity 动画不走 Layout/Paint，主线程繁忙时依然流畅。
4. **代价**：每层占用 GPU 内存（宽×高×4 字节），层过多导致**层爆炸**；隐式合成会产生大量意外层。
5. **最佳实践**：仅对确实需要动画的元素使用 `will-change`，动画结束后移除；为动画元素设置较高 `z-index` 减少隐式合成。

**追问点：**
- 如何查看图层？→ DevTools → More tools → Layers 面板，可看到提升原因（Compositing Reasons）和内存占用。
- 合成层与层叠上下文是一回事吗？→ 不是，层叠上下文是 CSS 绘制顺序概念，合成层是渲染实现层面概念。

---

### ★ 6. JS 和 CSS 是否会阻塞 DOM 解析与渲染？

**答案要点：**
1. **CSS 不阻塞 DOM 解析，但阻塞渲染**：渲染需要 DOM + CSSOM，CSSOM 未完成不会首次绘制（避免 FOUC）。
2. **普通 `<script>` 阻塞 DOM 解析**：解析器遇到同步脚本会暂停，下载 + 执行完再继续（JS 可能 `document.write` 或修改 DOM）。
3. **CSS 会间接阻塞 JS 执行**：JS 可能读取样式，所以脚本前面的 CSS 未加载完时，脚本会等待 CSSOM 构建完成再执行 → 进而阻塞 DOM 解析。
4. **预加载扫描器**：主解析器被阻塞时，Preload Scanner 仍会提前下载后续的 CSS/JS/图片，缓解串行加载。
5. **`DOMContentLoaded` 时机**：DOM 解析完且 defer 脚本执行完后触发；如果页面中有同步脚本位于 CSS 之后，CSS 也会间接推迟 DCL。
6. **优化**：CSS 放 `<head>`、关键 CSS 内联、非关键 CSS 异步加载（`media="print" onload`）；JS 放 body 底部或用 `defer`/`async`/`type="module"`。

**追问点：**
- 浏览器会不会在 HTML 全部解析前就渲染？→ 会，浏览器可在解析中途进行首次绘制（遇到阻塞脚本前已有内容且 CSS 就绪时）。
- `@import` 为什么慢？→ 被引用的 CSS 要等父 CSS 下载解析后才发现，形成串行请求链。

---

### ★ 7. script 的 defer 与 async 区别？preload / prefetch 又是什么？

**答案要点：**
1. 对比：

| | 普通 script | defer | async | type="module" |
|---|---|---|---|---|
| 下载 | 阻塞解析 | 并行 | 并行 | 并行（默认 defer 行为） |
| 执行时机 | 下载完立即执行 | DOM 解析完、DCL 之前 | 下载完立即执行（可能中断解析） | 同 defer；加 async 则同 async |
| 执行顺序 | 文档顺序 | 文档顺序 | 谁先下完谁执行 | 文档顺序 |
| 适用 | 极少 | 依赖 DOM / 有依赖顺序的业务脚本 | 独立第三方脚本（统计、广告） | 现代模块化 |

2. `defer`/`async` 只对外链脚本有效（内联模块脚本支持 async）。
3. **preload**：`<link rel="preload" as="font" crossorigin>` 高优先级提前加载**当前页面必用**资源（字体、首屏图、关键 JS），不执行。
4. **prefetch**：低优先级空闲时加载**未来页面可能用**的资源，存入 HTTP 缓存。
5. **preconnect / dns-prefetch**：提前建立连接 / 解析 DNS；**modulepreload** 预加载 ES 模块并可提前解析。
6. 还可用 `fetchpriority="high"` 提升首屏 LCP 图片优先级。

**追问点：**
- preload 了但没用会怎样？→ 控制台约 3 秒后警告，浪费带宽；字体 preload 必须加 `crossorigin`，否则会重复下载。
- 动态插入的 script 默认是什么行为？→ 默认 `async = true`，可手动设 `async=false` 保持插入顺序执行。

---

## 三、浏览器缓存

### ★ 8. 强缓存与协商缓存的区别

**答案要点：**
1. **强缓存**：在有效期内直接用本地副本，**不发请求**，状态显示 `200 (from memory cache / disk cache)`。
   - `Expires`（HTTP/1.0）：绝对时间，依赖客户端时钟，不准。
   - `Cache-Control: max-age=秒`（HTTP/1.1）：相对时间，**优先级高于 Expires**。
2. **协商缓存**：强缓存失效（或 `no-cache`）时，带校验信息请求服务器，未变返回 **304**（无响应体），变了返回 200 + 新内容。
   - `Last-Modified` / `If-Modified-Since`：基于修改时间。
   - `ETag` / `If-None-Match`：基于内容标识，**优先级高于 Last-Modified**。
3. 对比：

| | 强缓存 | 协商缓存 |
|---|---|---|
| 是否发请求 | 否 | 是 |
| 状态码 | 200（from cache） | 304 / 200 |
| 头部 | Cache-Control / Expires | ETag / Last-Modified |
| 节省 | 请求 + 传输 | 只节省传输 |

4. 都没设置时，浏览器会**启发式缓存**：通常取 `(Date - Last-Modified) * 10%` 作为有效期。

**追问点：**
- 两者是什么关系？→ 先判断强缓存，失效才走协商缓存。
- 没有任何缓存头也会被缓存吗？→ 有 Last-Modified 时会启发式缓存，常导致"发版后用户看到旧页面"，所以 HTML 应显式设置 `no-cache`。

---

### 9. Cache-Control 常见指令详解

**答案要点：**
1. **响应头指令**：

| 指令 | 含义 |
|---|---|
| `max-age=N` | 资源在 N 秒内新鲜 |
| `s-maxage=N` | 仅对共享缓存（CDN/代理）生效，优先于 max-age |
| `no-cache` | 可缓存，但每次使用前必须向服务器校验（走协商） |
| `no-store` | 完全不缓存（敏感数据） |
| `public` / `private` | 是否允许 CDN 等共享缓存存储；带 Authorization 的响应默认 private |
| `immutable` | 有效期内资源不会变，刷新时也不再校验 |
| `must-revalidate` | 过期后必须校验，不允许使用过期副本 |
| `stale-while-revalidate=N` | 过期 N 秒内可先返回旧值，同时后台重新校验 |

2. **请求头指令**：`no-cache`（强制校验）、`max-age=0`、`only-if-cached` 等，浏览器刷新时就会附带。
3. 易混淆：**`no-cache` ≠ 不缓存**，`no-store` 才是不缓存。

**追问点：**
- `max-age=0` 与 `no-cache` 区别？→ 效果接近，都会每次校验；但 `max-age=0` 在网络错误等场景下某些缓存可能允许用过期副本，`no-cache` + `must-revalidate` 更严格。
- `Vary` 头作用？→ 告诉缓存按哪些请求头区分版本，如 `Vary: Accept-Encoding`，防止把 gzip 版本返回给不支持的客户端。

---

### 10. Last-Modified 与 ETag 对比，为什么需要 ETag？

**答案要点：**
1. **Last-Modified 的问题**：
   - 精度只到秒，1 秒内多次修改识别不到。
   - 文件内容没变但修改时间变了（重新部署、touch）会导致缓存失效。
   - 某些服务器拿不到准确修改时间。
2. **ETag**：资源内容的唯一标识（通常是内容哈希或 inode+size+mtime），内容不变则不变；精度更高。
3. **强/弱 ETag**：`"abc"` 强校验，要求字节完全一致；`W/"abc"` 弱校验，语义等价即可（如 gzip 前后）。
4. **代价**：ETag 需要服务器计算，有性能开销；分布式集群中如果各节点 ETag 生成算法依赖 inode，会不一致导致缓存命中率下降（Nginx 默认用 mtime+size，可一致）。
5. 同时存在时，服务器**优先校验 ETag**。

**追问点：**
- Nginx 开启 gzip 后 ETag 会怎样？→ 会被转换成弱 ETag。

---

### 11. 缓存位置：Memory Cache / Disk Cache / Service Worker / Push Cache

**答案要点：**
1. **查找顺序**：Service Worker → Memory Cache → Disk Cache（HTTP Cache）→ Push Cache → 网络。
2. **Service Worker Cache**：开发者用 Cache API 完全控制，持久化，需 HTTPS；DevTools 显示 `(ServiceWorker)`。
3. **Memory Cache**：内存中，读取最快，随标签页关闭释放；主要存当前页面已解析的资源（如 preload 资源、图片、脚本）。对它浏览器会忽略部分缓存头。
4. **Disk Cache**：硬盘中，持久、容量大，严格依据 HTTP 缓存头；跨站点共享（但现代浏览器已按顶级站点做**缓存分区**，防跨站追踪）。
5. **Push Cache**：HTTP/2 Server Push 的会话级缓存；**Chrome 106 起已移除 Server Push 支持**，基本退出历史舞台，改用 `103 Early Hints` + preload。
6. 浏览器何时放内存/磁盘由其启发式决定：大文件、CSS 倾向磁盘，小 JS/图片且当前页面在用倾向内存。

**追问点：**
- 为什么刷新页面后很多资源变成 from memory cache？→ 页面未关闭，渲染进程内存中仍有该资源。
- bfcache 是什么？→ 前进/后退缓存，整页（含 JS 堆）快照保存在内存，返回时秒开；`unload` 监听器、`Cache-Control: no-store` 等会使页面不可进入 bfcache。

---

### ★ 12. 浏览器缓存的完整决策流程

**答案要点：**
1. 发起请求 → 是否有 Service Worker 拦截，有则由其决定。
2. 查找本地缓存副本，**没有** → 直接请求服务器。
3. 有副本 → 检查 `Cache-Control`（`no-store` 不存，`no-cache` 直接去协商）→ 检查 `max-age` / `Expires` 是否新鲜。
4. **新鲜** → 强缓存命中，200 from cache，结束。
5. **过期** → 带上 `If-None-Match`（ETag）/ `If-Modified-Since`（Last-Modified）请求服务器。
6. 服务器校验：**未修改 → 304**，浏览器用本地副本并更新缓存元数据（新的过期时间）；**已修改 → 200** + 新资源，按新头部更新缓存。
7. 都没有校验头 → 直接 200 拉新资源。

```text
请求 → SW? → 有缓存? ─否→ 请求服务器 → 200 → 存缓存
              │是
              ↓
          未过期? ─是→ 200 from cache
              │否
              ↓
     带 If-None-Match/If-Modified-Since → 304 用缓存 / 200 新资源
```

**追问点：**
- 304 有响应体吗？→ 没有，只有头部，可更新缓存的过期时间等元数据。

---

### 13. 普通刷新、强制刷新、地址栏回车对缓存的影响

**答案要点：**
1. **地址栏回车 / 链接跳转**：正常流程，强缓存有效就用。
2. **普通刷新（F5 / Cmd+R）**：主文档请求带 `Cache-Control: max-age=0`，跳过强缓存走协商；现代 Chrome 对**子资源**仍会使用有效的强缓存（只重新校验主资源），`immutable` 资源也不校验。
3. **强制刷新（Ctrl+F5 / Cmd+Shift+R）**：所有请求带 `Cache-Control: no-cache`（和 `Pragma: no-cache`），不带校验头，强缓存和协商缓存都跳过，全部 200 重新下载。
4. **DevTools 勾选 Disable cache**：效果类似强制刷新（仅在 DevTools 打开时生效）。
5. **前进/后退**：优先 bfcache，其次可能使用过期的 HTTP 缓存。

**追问点：**
- 用户反馈"发版后还是旧页面"怎么排查？→ 看 HTML 是否被强缓存或启发式缓存、CDN 是否未刷新、Service Worker 是否缓存了旧 index.html。

---

### ★ 14. 实际项目中如何设计缓存策略？

**答案要点：**
1. **HTML 入口**：`Cache-Control: no-cache`（每次协商，保证拿到最新资源引用）；SPA 的 index.html 尤其关键。
2. **带内容哈希的静态资源**（`app.3f9a1c.js`、`style.8bd2.css`）：`Cache-Control: public, max-age=31536000, immutable`，内容变即文件名变，天然失效。
3. **图片/字体等不常变资源**：长缓存 + 哈希文件名，或中等 max-age + ETag。
4. **API 接口**：一般 `no-store` 或 `no-cache`；可缓存的公共数据可用短 max-age + `stale-while-revalidate`。
5. **CDN 层**：用 `s-maxage` 控制边缘缓存；发版时刷新 HTML 的 CDN 缓存，静态资源不需要刷新。
6. **发布顺序**：先上传新静态资源，再更新 HTML（非覆盖式发布），避免新 HTML 引用不存在的资源或旧 HTML 引用被删的资源；旧资源保留一段时间应对已打开页面的懒加载 chunk。
7. **构建配置**：Vite/Rollup 默认输出 `[name]-[hash].js`；Webpack 用 `[contenthash]`，并配合 `runtimeChunk`、`moduleIds: 'deterministic'` 保持哈希稳定。

**代码：**
```bash
# Nginx 示例
location = /index.html {
  add_header Cache-Control "no-cache";
}
location /assets/ {
  add_header Cache-Control "public, max-age=31536000, immutable";
}
```

**追问点：**
- 为什么用 contenthash 而不是 chunkhash/hash？→ contenthash 只与文件自身内容相关，改 JS 不会导致 CSS 哈希变化，缓存利用率最高。
- 懒加载 chunk 404（ChunkLoadError）怎么处理？→ 保留旧版本资源，或捕获错误后提示刷新 / 自动 reload。

---

## 四、Service Worker 与 PWA

### 15. Service Worker 生命周期与常见缓存策略

**答案要点：**
1. **本质**：运行在独立线程的事件驱动 Worker，作为页面与网络之间的可编程代理；不能访问 DOM，需 HTTPS（localhost 例外），作用域默认为脚本所在路径。
2. **生命周期**：`register` → `install`（预缓存资源）→ `waiting`（若有旧 SW 控制页面则等待）→ `activate`（清理旧缓存）→ 控制页面，监听 `fetch`/`push`/`sync`。
3. **更新机制**：浏览器逐字节比对 SW 脚本，有变化则安装新版本，但要等所有旧页面关闭才激活；可用 `self.skipWaiting()` + `clients.claim()` 立即接管（需注意新旧资源混用问题）。
4. **缓存策略**：
   - Cache First：静态资源。
   - Network First：HTML、接口，离线时回退缓存。
   - Stale-While-Revalidate：先返回缓存，后台更新，适合头像、非关键数据。
   - Network Only / Cache Only。
5. 工程上常用 **Workbox**（如 `vite-plugin-pwa`）生成 SW。

**代码：**
```js
// sw.js
const CACHE = 'v2';
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(['/', '/offline.html'])));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k)))));
});
self.addEventListener('fetch', e => {
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request))
  );
});
```

**追问点：**
- SW 出 bug 导致用户一直拿到旧页面怎么办？→ 部署一个空 SW / `self.registration.unregister()` 的"自杀"脚本；SW 脚本本身不要设强缓存（浏览器对 SW 脚本最多缓存 24h 后会强制校验）。

---

### 16. PWA 由哪些技术组成？

**答案要点：**
1. **Web App Manifest**：`manifest.json` 定义名称、图标、`start_url`、`display: standalone`、主题色，支持"添加到主屏幕/安装"。
2. **Service Worker**：离线缓存、后台同步（Background Sync）、推送（Push API + Notification）。
3. **HTTPS**：SW 的前提。
4. **体验特性**：App Shell 模型（壳缓存 + 内容动态加载）、离线页面、可安装。
5. 现状：桌面 Chrome/Edge 安装体验完善；iOS Safari 16.4+ 支持主屏 Web App 推送，但整体能力仍弱于 Android。

**追问点：**
- App Shell 是什么？→ 最小化的 UI 骨架（导航、布局）预缓存，内容区按需加载，实现秒开。

---

## 五、本地存储

### ★ 17. Cookie / localStorage / sessionStorage / IndexedDB / Cache API 对比

**答案要点：**

| | Cookie | localStorage | sessionStorage | IndexedDB | Cache API |
|---|---|---|---|---|---|
| 容量 | 约 4KB/条 | 约 5MB/源 | 约 5MB/源 | 大（按磁盘配额，通常可达数百 MB 以上） | 大（与 IndexedDB 共享源配额） |
| 生命周期 | 可设过期，默认会话 | 永久，需手动清除 | 标签页关闭即清除 | 永久 | 永久，需手动清除或受存储淘汰 |
| 是否随请求发送 | 是（同域自动携带） | 否 | 否 | 否 | 否（由 SW/代码显式读写） |
| 作用域 | 域名 + 路径 | 同源共享 | 同源 + 同一标签页 | 同源 | 同源（HTTPS/localhost） |
| API | 字符串拼接 | 同步 | 同步 | 异步、事务、索引 | 异步（Promise） |
| 数据类型 | 字符串 | 字符串 | 字符串 | 结构化克隆（对象、Blob、File） | `Request` / `Response` 对 |
| Worker 可用 | 否 | 否 | 否 | 是 | 是（常与 SW 配合） |

**要点补充：**
1. localStorage 同步 API 会阻塞主线程，不宜存大量数据。
2. sessionStorage：同一标签页刷新仍在；通过 `window.open`/链接新开同源标签页会**复制**一份初始值，之后相互独立。
3. IndexedDB 原生 API 繁琐，常用 `idb`、`Dexie` 封装；适合离线结构化数据、大文件缓存。
4. **Cache API**：专门用于缓存 HTTP 请求与响应对象（HTML/JS/CSS/图片/API 响应），不仅 Service Worker 可用，普通页面和 Worker 也能通过 `caches.open()` 读写，是 PWA 离线缓存的底层存储。
5. Cookie 用于身份态，需要服务端可读；敏感 token 推荐 HttpOnly Cookie，防 XSS 窃取。

**追问点：**
- localStorage 存满会怎样？→ 抛 `QuotaExceededError`，需 try/catch。
- 隐私模式/存储清理策略？→ 浏览器存储压力大时可能按 LRU 清除非持久化的源，可用 `navigator.storage.persist()` 申请持久存储，`navigator.storage.estimate()` 查看配额。

---

### 18. Cookie 有哪些属性？SameSite 的作用？

**答案要点：**
1. **Domain / Path**：作用范围；Domain 设为 `.example.com` 则子域共享。
2. **Expires / Max-Age**：过期时间，不设则为会话 Cookie。
3. **HttpOnly**：JS 无法通过 `document.cookie` 读取，防 XSS 窃取。
4. **Secure**：仅 HTTPS 发送。
5. **SameSite**：控制跨站请求是否携带，防 CSRF：
   - `Strict`：任何跨站请求都不带。
   - `Lax`（Chrome 默认）：跨站只有顶级导航的 GET（如点链接）携带，跨站表单 POST、iframe、fetch/img 不带。
   - `None`：都带，**必须同时设置 Secure**。
6. **Partitioned（CHIPS）**：分区 Cookie，第三方 Cookie 按顶级站点隔离存储，用于第三方 Cookie 受限后的嵌入场景。
7. "站点（site）"指 eTLD+1，`a.example.com` 与 `b.example.com` 同站但不同源。

**追问点：**
- 第三方 Cookie 现状？→ Safari/Firefox 默认拦截；Chrome 放弃了强制淘汰计划，改为保留用户选择，因此业务仍应做好降级（CHIPS、Storage Access API）。

---


## 六、事件机制与通信

### ★ 19. DOM 事件流：捕获、目标、冒泡与事件阻止

**答案要点：**
1. **三阶段事件流（W3C 标准）**：
   - **捕获阶段（Capturing）**：从 `window` → `document` → `html` → `body` → … → 目标父节点，自上而下传播。
   - **目标阶段（Target）**：到达实际触发事件的元素 `e.target`。在目标节点上，监听器按**注册顺序**执行（无论 `capture` 为 true 还是 false）。
   - **冒泡阶段（Bubbling）**：从目标元素沿祖先链自下而上回到 `window`。
2. **`addEventListener(type, listener, options)`**：
   - 第三参默认 `false`（冒泡阶段触发）；传 `{ capture: true }` 在捕获阶段触发。
   - 常用 options：`once`（触发一次自动移除）、`passive: true`（承诺不调用 `preventDefault()`，让 `touchstart`/`wheel` 不阻塞合成线程滚动）、`signal: AbortController.signal`（批量解绑监听器）。
3. **关键属性与阻止方法对比**：

| 方法 / 属性 | 作用 |
|---|---|
| `e.target` vs `e.currentTarget` | `target` 是实际触发源；`currentTarget` 是当前绑定的元素（等于回调里的 `this`） |
| `e.stopPropagation()` | 阻止事件继续向后续节点捕获或冒泡，**不影响**当前节点上同类型的其他监听器 |
| `e.stopImmediatePropagation()` | 既阻止继续传播，也**阻止当前节点上后续注册的同类型监听器**执行 |
| `e.preventDefault()` | 阻止浏览器默认行为（如 `<a>` 跳转、表单提交），不阻止传播 |

4. **不冒泡的常见事件**：`focus` / `blur`（对应的 `focusin` / `focusout` 会冒泡）、`mouseenter` / `mouseleave`、`load` / `error` / `scroll` / `resize`（但它们仍经历捕获阶段，因此可在捕获阶段统一监听资源 `error`）。

**代码：**
```js
const ac = new AbortController();

// 捕获阶段监听
parent.addEventListener('click', () => console.log('parent capture'), {
  capture: true,
  signal: ac.signal,
});

// 目标上两个监听器演示 stopImmediatePropagation
btn.addEventListener('click', (e) => {
  console.log('btn 1');
  e.stopImmediatePropagation(); // btn 2 和 parent bubble 都不会执行
});
btn.addEventListener('click', () => console.log('btn 2'));

// 批量清理监听
// ac.abort();
```

**追问点：**
- React 17+ 合成事件和原生事件混用时执行顺序？→ React 17 起事件委托挂在根容器 `#root`（而非 `document`），且模拟了捕获与冒泡；若在原生子元素监听器里 `stopPropagation()`，会阻止事件到达 `#root`，从而阻止 React 冒泡事件触发。
- `passive: true` 为什么能优化滚动？→ 浏览器无需等 JS 执行完确认有没有 `preventDefault()`，合成线程可直接启动滚动。

---

### 20. 事件委托的原理、优缺点与实现

**答案要点：**
1. **原理**：利用事件冒泡（或捕获），把原本绑在多个子元素上的监听器，统一绑定到共同的祖先元素上；回调中通过 `e.target` 匹配目标子节点再处理。
2. **优点**：
   - **减少内存占用**：1 万个列表项只需 1 个监听器，避免大量闭包和回调引用。
   - **动态元素自动生效**：后续新增的子节点无需重新绑定，删除节点也无需逐一解绑。
3. **缺点与注意点**：
   - 不冒泡的事件（如 `focus`/`blur`/`mouseenter`）无法直接用冒泡委托，需改用捕获阶段或 `focusin`/`focusout`。
   - 高频事件（如 `mousemove`）挂在过高层级会导致大量无用回调和选择器匹配开销，应挂在**最近的稳定父容器**上。
   - 子元素内部嵌套标签（如 `<li><span>文字</span></li>`）时，`e.target` 可能是 `<span>`，必须用 `e.target.closest(selector)` 向上查找，且要校验找到的节点仍在当前容器内。
   - 若中间某个子元素调用了 `e.stopPropagation()`，委托会失效。

**代码：**
```js
function delegate(container, eventType, selector, handler) {
  container.addEventListener(eventType, (e) => {
    const matched = e.target.closest(selector);
    if (matched && container.contains(matched)) {
      handler.call(matched, e, matched);
    }
  });
}

// 用法：点击 ul 内任意 .item（含其内部 span/icon）均可命中
delegate(document.querySelector('#list'), 'click', 'li.item', (e, item) => {
  console.log('clicked id:', item.dataset.id);
});
```

**追问点：**
- 为什么判断 `container.contains(matched)`？→ 防止 `closest(selector)` 一路向上匹配到 `container` 之外的祖先元素。

---

### 21. 跨标签页通信有哪些方式？

**答案要点：**
1. **主流方案全对比**：

| 方案 | 同源要求 | 通信模式 | 特点与适用场景 |
|---|---|---|---|
| **BroadcastChannel** | 同源 | 发布/订阅（一对多） | API 最简洁，支持结构化克隆，现代浏览器全支持；**同源多页首选** |
| **localStorage + `storage` 事件** | 同源 | 广播（其他页触发） | 兼容最好；仅存字符串、当前页修改**不触发**自身 `storage` 事件，且值不变不触发 |
| **SharedWorker** | 同源 | 中心转发（多对多） | 独立共享线程，可维护共享状态/复用 WebSocket 连接；调试略麻烦，部分移动端不支持 |
| **Service Worker** | 同源 + HTTPS | 中心转发（`clients.matchAll`） | 可跨所有受控窗口广播，配合 PWA/推送天然可用 |
| **`window.postMessage`** | **支持跨源** | 点对点 | 需要持有目标窗口引用（`window.open` 返回值、`window.opener`、`iframe.contentWindow`） |
| **Cookie / IndexedDB 轮询** | 同源（Cookie 可同父域） | 轮询 | 实时性差、开销大，仅作兜底 |

2. **实际选型建议**：
   - 同源标签页同步登录态/主题/退出登录：优先 **BroadcastChannel**，必要时降级到 `localStorage` `storage` 事件。
   - 跨源页面或 iframe 通信：**`window.postMessage`**，务必显式指定 `targetOrigin`（不要滥用 `'*'`），并在接收方严格校验 `e.origin`。
   - 多标签页复用单条 WebSocket 长连接：**SharedWorker**（或 Web Locks API 选主标签页 + BroadcastChannel 转发）。

**代码：**
```js
// 1. BroadcastChannel（推荐）
const channel = new BroadcastChannel('auth-sync');
channel.postMessage({ type: 'LOGOUT' });
channel.onmessage = (e) => {
  if (e.data.type === 'LOGOUT') location.reload();
};

// 2. localStorage storage 事件（仅其他同源标签页收到）
window.addEventListener('storage', (e) => {
  if (e.key === 'theme') applyTheme(e.newValue);
});
```

**追问点：**
- 用 `localStorage` 通信时，连续发两次相同消息怎么触发？→ 附带时间戳（如 `{ msg, ts: Date.now() }`），或在写入后立刻 `removeItem`。
- 怎么知道同源多个标签页里谁是“主标签页”？→ 用 **Web Locks API**（`navigator.locks.request('leader', ...)`），持锁者即主标签页，标签页关闭锁自动释放，其他页接管。

---

## 七、安全基础

### ★ 22. 什么是同源策略？Same-Origin 与 Same-Site 有何区别？

**答案要点：**
1. **同源（Same-Origin）定义**：**协议（Scheme）+ 域名（Host）+ 端口（Port）**三者完全一致。例如 `https://a.example.com:443` 与 `https://b.example.com:443` 不同源，`http://` 与 `https://` 也不同源。
2. **同源策略（SOP）限制了什么**（防恶意网站窃取用户凭证与数据）：
   - **DOM 访问**：无法读写跨域 `iframe` 或 `window.open` 页面的 DOM。
   - **本地存储**：无法读取跨域的 Cookie、localStorage、IndexedDB。
   - **网络请求（读响应）**：XHR / Fetch 发往跨域的请求默认可以发出（简单请求），但浏览器会**拦截响应**不交给 JS，除非服务端返回合法的 CORS 头（非简单请求会先发 OPTIONS 预检）。
   - **部分标签默认允许跨源嵌入**（`<script>`、`<img>`、`<link>`、`<video>`），但读取像素（Canvas 污染）或错误详情（`Script error.`）仍受限，需 `crossorigin="anonymous"` + CORS。
3. **Same-Origin vs Same-Site（同站）对比**：

| 维度 | Same-Origin（同源） | Same-Site（同站） |
|---|---|---|
| 判断标准 | 协议 + 完整域名 + 端口 | 协议（Schemeful Same-Site）+ **eTLD+1**（有效顶级域 + 一级域名） |
| `https://a.foo.com` 与 `https://b.foo.com` | **不同源** | **同站**（eTLD+1 均为 `foo.com`） |
| `http://foo.com` 与 `https://foo.com` | 不同源 | **跨站**（现代浏览器已启用 Schemeful Same-Site） |
| `https://a.github.io` 与 `https://b.github.io` | 不同源 | **跨站**（`github.io` 在 Public Suffix List 中属于 eTLD） |
| 主要应用场景 | CORS、DOM 访问、localStorage、SW | Cookie `SameSite` 属性、Chrome 站点隔离、缓存/存储分区 |

4. **常见跨域方案**：CORS（主流，服务端配置 `Access-Control-Allow-Origin` 等）、开发期代理（Vite/Webpack proxy）、生产期 Nginx 反向代理、跨窗口 `postMessage`、WebSocket（不受 SOP 限制但服务端应校验 `Origin`）。

**追问点：**
- 浏览器发跨域简单请求时，后端会收到并执行吗？→ 会！SOP 拦的是“前端读响应”而不是发请求，所以防 CSRF 不能靠 CORS，要靠 `SameSite` Cookie + CSRF Token / Origin 校验。
- 带 Cookie 的 CORS 请求有什么要求？→ 前端 `credentials: 'include'`，后端必须设 `Access-Control-Allow-Credentials: true`，且 `Access-Control-Allow-Origin` **不能为 `*`**，必须精确指定来源。

---

## 八、JS 引擎与内存

### 23. V8 如何执行 JS？Ignition、TurboFan 与隐藏类/内联缓存

**答案要点：**
1. **为什么需要 JIT**：JS 是动态类型语言，纯解释执行慢，纯 AOT 编译启动慢且难以提前确定类型；V8 采用**解释器 + 分层 JIT 编译器**的流水线，兼顾启动速度与峰值性能。
2. **完整执行流水线**：
   - **词法/语法分析（Scanner & Parser）**：将源码转为 AST，同时生成作用域信息；未立刻执行的函数会走 **Pre-Parser（惰性解析）**，跳过 AST 生成加快首屏启动。
   - **Ignition（字节码解释器）**：将 AST 编译为紧凑的字节码并执行，同时收集类型反馈（Type Feedback，记录参数和属性的实际类型）。
   - **Sparkplug / Maglev（中层快速编译器）**：在 Ignition 与 TurboFan 之间提供更快的非优化/轻量优化机器码，缩短预热期。
   - **TurboFan（优化 JIT 编译器）**：对**热点函数**结合类型反馈进行激进优化（内联函数、消除冗余类型检查、逃逸分析），编译为高效机器码。
   - **去优化（Deoptimization）**：当后续传入的类型违背之前假设时，TurboFan 放弃机器码并回退到 Ignition 继续执行，频繁去优化会显著拖慢性能。
3. **两大关键加速机制**：
   - **隐藏类（Hidden Class / Map / Shape）**：V8 为结构相同的对象分配同一个“隐藏类”，记录每个属性的固定内存偏移量，把动态哈希表查找变成类似 C++ 的固定偏移读取。**同构对象应按相同顺序初始化所有属性**，避免动态增删属性（`delete` 会退化为慢速字典模式）。
   - **内联缓存（Inline Cache, IC）**：在字节码调用点缓存“上次见到的隐藏类 → 属性偏移量”。若后续对象隐藏类一致（单态 Monomorphic），直接按偏移取值；多态（2-4 种）次之；超态（Megamorphic）退化为查表。

**代码：**
```js
// ✅ 保持隐藏类稳定：构造函数按固定顺序初始化所有属性
function Point(x, y) {
  this.x = x;
  this.y = y;
}
const p1 = new Point(1, 2);
const p2 = new Point(3, 4); // 与 p1 共享同一隐藏类

// ❌ 破坏隐藏类：属性初始化顺序不同 / 运行时 delete
const a = {}; a.x = 1; a.y = 2;
const b = {}; b.y = 2; b.x = 1; // 隐藏类不同
delete a.x; // 退化为字典模式（Slow Properties），不如设为 a.x = undefined
```

**追问点：**
- 数组在 V8 里有什么优化？→ 区分 Elements Kind（如全小整数 `PACKED_SMI_ELEMENTS` → 浮点数 `PACKED_DOUBLE` → 通用 `PACKED_ELEMENTS` → 稀疏 `HOLEY_*`），一旦降级不可逆；因此避免创建稀疏数组或在数字数组中混入其他类型。
- 什么是字节码缓存（Code Caching）？→ 同一脚本多次执行后，Chrome 会把 Ignition 生成的字节码存入 Disk Cache，下次加载直接跳过解析与编译。

---

### ★ 24. V8 垃圾回收机制（分代回收）

**答案要点：**
1. **理论基础（代际假说）**：大多数对象“朝生夕死”（存活时间极短），而熬过多次回收的对象通常会存活很久。因此 V8 将堆分为**新生代（Young Generation）**和**老生代（Old Generation）**，分别采用最合适的算法。
2. **新生代（小而快，通常 1~64MB）—— Scavenge（Cheney 复制算法）**：
   - 将空间均分为 **From（使用区）** 和 **To（空闲区）**。
   - GC 时从根集合（全局对象、调用栈、闭包引用等）标记存活对象，将其**复制到 To 区并紧凑排列**（天然无碎片），然后清空 From 区，From 与 To 角色互换。
   - **晋升（Promotion）机制**：经历过一次/两次 Scavenge 仍存活的对象，或复制时 To 区使用率超过 **25%**，会晋升到老生代；超大对象直接分配在 Large Object Space。
3. **老生代（大而稳）—— Mark-Sweep-Compact**：
   - **标记（Mark）**：基于**三色标记法**（白=未访问、灰=已访问但子节点未扫描、黑=已扫描完毕），从 GC Roots 遍历标记所有可达对象。
   - **清除（Sweep）**：回收所有白色不可达对象内存，但会产生内存碎片。
   - **整理（Compact）**：当碎片过多无法分配连续大对象时，把存活对象向一端移动并更新指针，释放末端连续空间。
4. **降低停顿（STW, Stop-The-World）的 Orinoco 优化**：
   - **并行回收（Parallel）**：主线程与多个辅助线程一起在 STW 期间加快回收（新生代与整理阶段常用）。
   - **增量标记（Incremental Marking）**：将老生代标记拆成小切片穿插在 JS 执行间隙，配合**写屏障（Write Barrier）**记录增量期间的引用变化防止漏标。
   - **并发标记与清理（Concurrent）**：辅助线程在后台与 JS 主线程**同时**执行标记与清理，极大缩短主线程卡顿。
   - **惰性清理（Lazy Sweeping）**：标记完后不立即全量清理，按需分配内存时再清理。

**追问点：**
- 为什么需要写屏障（Write Barrier）？→ 增量/并发标记期间，如果 JS 把一个白色对象挂到已变黑的对象下，不记录的话白色对象会被误回收；写屏障在赋值时将目标对象染灰重新扫描。
- 为什么不用引用计数法？→ 无法解决循环引用问题（A 引 B、B 引 A，计数永不为 0），现代 JS 引擎都使用基于可达性的标记算法。

---

### 25. 常见内存泄漏场景与排查方法

**答案要点：**
1. **常见泄漏场景**：
   - **意外全局变量**：非严格模式下未声明直接赋值，或挂在 `window` 上的缓存永不清理。
   - **未清理的定时器 / 事件监听 / 订阅**：组件卸载时忘记 `clearInterval`、`removeEventListener`、取消 EventBus / RxJS / ResizeObserver 订阅。
   - **游离 DOM（Detached DOM）**：节点已从文档树 `remove()`，但 JS 数组/Map/闭包仍持有该 DOM 或其子节点的引用，导致整棵子树无法释放。
   - **不当闭包**：大对象被长期存活的回调闭包捕获（即使同一作用域内只有另一个变量被引用，V8 共享 Context 也可能意外保活大对象）。
   - **无限增长的缓存**：用普通 `Object`/`Map` 做缓存不设上限（应改用 LRU 淘汰或 `WeakMap`）。
2. **排查步骤（Chrome DevTools）**：
   - **确认泄漏**：打开 **Performance 面板**（勾选 Memory）或 Chrome 任务管理器（Shift+Esc），重复操作并手动点垃圾桶触发 GC；若 JS Heap 曲线呈**阶梯式上升**无法回落，则存在泄漏。
   - **定位对象（Memory 面板 — 三次快照法）**：
     1. 初始状态拍快照 S1（先点 GC）；
     2. 执行可疑操作（如打开再关闭弹窗）后拍快照 S2；
     3. 重复操作一次拍快照 S3，切换到 **Comparison** 视图对比 S3 与 S2，或使用 **Objects allocated between Snapshot 1 and 2**，重点看 `Delta > 0` 的对象及 `Detached` DOM。
   - **顺藤摸瓜**：选中泄漏对象，查看下方 **Retainers（保留树）**，沿 `Distance` 最短的引用链即可定位具体是哪个变量、闭包或监听器拉住了它。
   - **动态定位**：使用 **Allocation instrumentation on timeline** 录制时间线，蓝色竖条代表分配后一直未释放的内存，点进去直接定位创建堆栈。

**追问点：**
- `WeakMap` / `WeakSet` 为什么能防内存泄漏？→ 对键保持弱引用，不计入 GC 可达性；当键对象外部无其他强引用时，键值对会被自动回收。
- 生产环境怎么发现内存泄漏？→ 用 `performance.memory`（Chrome 非标准）或 `performance.measureUserAgentSpecificMemory()`（需跨源隔离 COOP/COEP）做抽样上报，结合长期驻留页面监控。

---

## 九、调度与观察者 API

### ★ 26. requestAnimationFrame 与 requestIdleCallback 的区别

**答案要点：**
1. **核心定位**：
   - **`requestAnimationFrame (rAF)`**：由浏览器在**下一次重绘（Paint）之前**触发，频率与显示器刷新率同步（60Hz 约 16.6ms，120Hz 约 8.3ms），用于**高优先级视觉动画与 DOM 更新**。
   - **`requestIdleCallback (rIC)`**：在一帧的渲染流程完成后，若距下一帧还有**剩余空闲时间**（或用户无交互的空闲期，单次最多给 50ms），才执行低优先级后台任务。
2. **对比表**：

| 维度 | `requestAnimationFrame` | `requestIdleCallback` |
|---|---|---|
| 执行时机 | 每帧渲染前（Layout/Paint 之前） | 每帧渲染后若仍有空闲时间 |
| 优先级 | 高（保证动画流畅） | 低（不阻塞渲染与用户输入） |
| 回调参数 | `timestamp`（高精时间戳） | `deadline`（`timeRemaining()`、`didTimeout`） |
| 后台标签页 | 暂停或大幅降频（省电） | 极低频率执行 |
| 适合场景 | 动画、滚动联动、读写分离批写 DOM | 日志上报、非紧急预计算、数据预取、大任务分片 |
| 兼容性 | 全浏览器支持 | Safari 长期不支持（需 `MessageChannel`/`setTimeout` polyfill） |

3. **使用注意事项**：
   - `rIC` 中**不要做 DOM 修改**（会引发强制重排使空闲估算失效，且下一帧又要重绘；若需改 DOM 应在 `rIC` 里算好数据，交给 `rAF` 写入）。
   - `rIC` 可传 `{ timeout: 2000 }` 防止低优任务“饿死”，超时后即使不空闲也会强制执行。
   - 现代调度补充：Chrome 已提供 `scheduler.postTask()` / `scheduler.yield()`，支持更细粒度的优先级（`user-blocking` / `user-visible` / `background`）。

**代码：**
```js
// rIC 分片处理低优任务
function runIdleTasks(tasks) {
  requestIdleCallback((deadline) => {
    while ((deadline.timeRemaining() > 1 || deadline.didTimeout) && tasks.length) {
      tasks.shift()();
    }
    if (tasks.length) runIdleTasks(tasks);
  }, { timeout: 2000 });
}
```

**追问点：**
- React Scheduler 为什么不用 `requestIdleCallback`？→ Safari 兼容问题、rIC 触发频率不稳定（约 20fps 的 50ms 周期）不够精细；React 改用 `MessageChannel` 创建宏任务切片（约 5ms/片）自行让出主线程。
- `rAF` 是宏任务还是微任务？→ 都不严格属于，它是浏览器渲染管线中的一个独立阶段（在宏任务 + 清空微任务之后、Style/Layout/Paint 之前执行）。

---

### 27. 四大 Observer：Intersection / Mutation / Resize / PerformanceObserver

**答案要点：**
1. 浏览器提供的四大异步观察者 API，共同优势是**由浏览器底层调度、批量异步回调**，避免频繁轮询与强制同步布局。

| Observer | 监听目标 | 回调时机（任务类型） | 典型应用场景 |
|---|---|---|---|
| **IntersectionObserver** | 元素与视口（或指定容器）的交叉比例 | 异步（不阻塞滚动） | 图片懒加载、无限滚动触底、曝光埋点、吸顶状态切换 |
| **MutationObserver** | DOM 树结构变化（子节点增删、属性/文本变更） | **微任务（Microtask）** | 富文本编辑、防篡改水印保护、第三方插件 DOM 适配 |
| **ResizeObserver** | 元素内容盒/边框盒尺寸变化 | 渲染前（Layout 之后、Paint 之前） | 自适应图表（ECharts resize）、容器级响应式布局、虚拟列表动态测高 |
| **PerformanceObserver** | 浏览器性能条目（LCP/INP/CLS/LongTask/Resource） | 异步批量 | 前端性能监控 SDK、Core Web Vitals 采集、长任务告警 |

2. **关键细节与避坑**：
   - **IntersectionObserver**：`rootMargin: '200px'` 可提前触发预加载；`threshold: [0, 0.5, 1]` 控制触发阈值；曝光埋点注意结合停留时长和去重。
   - **MutationObserver**：微任务批量合并同一轮的所有 DOM 变更；替代已废弃的同步事件 `MutationEvents`。
   - **ResizeObserver**：比 `window.onresize` 更细粒度（非窗口变化引起的侧边栏折叠、字体变化也能感知）；回调中若又反向改变自身尺寸会导致循环告警（`ResizeObserver loop completed with undelivered notifications`），需用 `rAF` 延迟或加阈值守卫。
   - **PerformanceObserver**：务必加 `buffered: true`，否则会漏掉观察者注册前已产生的历史条目（如 FCP、早期资源加载）。
   - **记得清理**：组件卸载时统一调用 `observer.disconnect()`，防止游离 DOM 泄漏。

**代码：**
```js
// 1. ResizeObserver 监听容器缩放
const ro = new ResizeObserver((entries) => {
  for (const entry of entries) {
    const { width, height } = entry.contentRect;
    chart.resize({ width, height });
  }
});
ro.observe(chartContainer);

// 2. PerformanceObserver 采集长任务（含历史缓冲）
const po = new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    if (entry.duration > 100) reportLongTask(entry);
  }
});
po.observe({ type: 'longtask', buffered: true });
```

**追问点：**
- `MutationObserver` 的回调为什么是微任务？→ 确保在当前 JS 同步修改完 DOM 后、浏览器下一次渲染前集中拿到所有变更记录，避免渲染闪烁。
- 防删水印怎么用 `MutationObserver` 实现？→ 监听水印节点自身属性（`attributes: true`）和父节点子节点增删（`childList: true`），一旦被移除或修改样式立刻重新插入。

---

### 28. 页面生命周期、visibilitychange 与 bfcache（往返缓存）

**答案要点：**
1. **标准加载与卸载事件顺序**：
   - 加载：`DOMContentLoaded`（DOM 解析完 + defer 脚本执行完）→ `load`（所有子资源完成）→ `pageshow`（首次加载和从 bfcache 恢复都会触发，`e.persisted === true` 表示来自 bfcache）。
   - 离开：`beforeunload`（仅用于提醒未保存数据，不应放统计上报）→ `pagehide`（离开或进入 bfcache 都会触发）→ `visibilitychange`（切后台/关闭标签页）→ `unload`（**已废弃，强烈不推荐使用**）。
2. **Page Lifecycle API 完整状态**：`Active`（聚焦）↔ `Passive`（可见未聚焦）↔ `Hidden`（不可见）→ `Frozen`（冻结省电，`freeze`/`resume` 事件）→ `Terminated` / `Discarded`（被系统回收，恢复时 `document.wasDiscarded === true`）。
3. **`visibilitychange` 的核心价值**：
   - 通过 `document.visibilityState === 'hidden' | 'visible'` 判断页面前后台切换。
   - **移动端最可靠的离场信号**：用户直接切 App 或杀进程时，`unload` 往往根本不触发，因此**埋点/性能数据上报应监听 `visibilitychange`（变为 `hidden` 时）配合 `pagehide` + `sendBeacon`**。
   - 切后台时可暂停视频、轮询、非必要动画以省电省流量；切回前台时刷新过期数据。
4. **bfcache（Back/Forward Cache，往返缓存）**：
   - 浏览器将整个页面的**完整内存快照（DOM + JS 堆状态）**保存在内存中，点击前进/后退时**毫秒级瞬时恢复**，极大提升用户体验与 LCP。
   - **破坏 bfcache 的常见杀手**：
     - 注册了 `unload` 监听器（头号杀手，改用 `pagehide` / `visibilitychange`）；
     - 主文档响应头含 `Cache-Control: no-store`（非敏感页面改用 `no-cache`）；
     - 离开时仍有未关闭的 `WebSocket`、IndexedDB 事务或 Web Locks（应在 `pagehide` 中主动关闭，在 `pageshow` 中重连）。

**代码：**
```js
// 可靠的离场上报 + bfcache 兼容
let reported = false;
function flushMetrics() {
  if (reported) return;
  reported = true;
  navigator.sendBeacon('/log', JSON.stringify(collectMetrics()));
}

document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') flushMetrics();
});
window.addEventListener('pagehide', flushMetrics);

// 从 bfcache 恢复时重新同步实时状态
window.addEventListener('pageshow', (e) => {
  if (e.persisted) {
    reported = false;
    reconnectWebSocket();
  }
});
```

**追问点：**
- 如何检测页面为什么没进 bfcache？→ Chrome DevTools → Application → Back/forward cache，点击 **Test back/forward cache**，会直接列出阻塞原因（如 `unload` handler、`no-store`、未关连接等）。

---

## 十、调试排查

### 29. Chrome DevTools 性能与内存排查实用技巧

**答案要点：**
1. **Performance 面板（性能瓶颈定位）**：
   - **实时视图（Live Metrics）**：打开 Performance 面板即可实时看到当前页面的 LCP、INP、CLS 及归因。
   - **录制环境模拟**：开启 **CPU 4x/6x slowdown** 与 **Network Slow 4G** 模拟中低端机，勾选 Screenshots 和 Memory。
   - **读懂火焰图（Main）**：横轴时间、纵轴调用栈；找顶部带**红色斜线三角**的 Long Task，点开 Bottom-Up / Call Tree 按 `Self Time` 和 `Total Time` 排序找热点函数；紫色块是 Layout（警惕 `Forced reflow`），绿色块是 Paint。
2. **Memory 面板（内存泄漏定位）**：
   - **Heap Snapshot**：三次快照法对比（Comparison），搜索 `Detached` 查游离 DOM，通过 Retainers 找根引用链。
   - **Allocation instrumentation on timeline**：实时录制分配曲线，点击残留的蓝色柱子直接定位未释放对象的分配代码行。
3. **Rendering & Layers 面板（渲染层排查）**：
   - `Cmd+Shift+P` 调出命令菜单开启 Rendering：**Paint flashing**（绿框高亮重绘区域）、**Layout Shift Regions**（蓝框高亮 CLS 偏移）、**Frame Rendering Stats**（实时 FPS 与 GPU 内存）。
   - **Layers 面板**：3D 预览合成层数量、每层显存占用与提升原因（Compositing Reasons），排查层爆炸。
4. **Network 与 Coverage 面板（加载与体积排查）**：
   - **Waterfall 瀑布图**：看 Queueing（并发连接数限制）、Stalled、TTFB（绿条）、Content Download（蓝条）判断是网络慢、服务端慢还是包太大。
   - **Coverage 面板**：统计每个 JS/CSS 文件的未使用代码比例（红色条），指导拆包与懒加载。
   - **Overrides（本地替换）**：直接修改线上响应头或 JS 文件在本地复现验证修复方案，无需发版。

**追问点：**
- Network 面板里 Queueing 时间很长说明什么？→ 同域名 HTTP/1.1 并发连接数达到上限（Chrome 为 6 个），或者主线程繁忙/资源优先级低被延后调度；升级 HTTP/2 或减少首屏低优请求可缓解。
- 怎么拦截特定请求验证弱网或接口异常？→ Network 右键请求选择 **Block request URL** 或配置 **Network Request Blocking**，或在 Fetch/XHR Breakpoints 下断点。

---

### 30. 页面卡顿如何定位？什么是长任务？

**答案要点：**
1. **什么是长任务（Long Task）**：在浏览器主线程上**连续占用超过 50ms** 的任务。按 RAIL 模型，用户交互需在 100ms 内给出反馈，留给事件处理与渲染的预算各约 50ms；一旦出现 > 50ms 的任务，输入响应和帧绘制（60Hz 每帧仅 16.6ms）就会被阻塞，用户明显感到卡顿、掉帧。
2. **进阶概念 LoAF（Long Animation Frames）**：Chrome 引入的新性能指标，统计耗时 > 50ms 的**完整渲染帧**（包含 JS 执行 + 样式 + 布局 + 绘制），相比旧版 `longtask` 能直接提供导致卡顿的具体**脚本 URL、函数名和归因**，是排查 INP 问题的利器。
3. **卡顿排查标准流程（四步法）**：
   - **第一步：复现与定性** → 用 Performance 面板（可开 4x CPU 降速）录制卡顿操作，看 FPS 红条、Frames 掉帧情况，确认是 **JS 执行慢（黄）**、**样式/布局重（紫）** 还是 **绘制/合成重（绿）**。
   - **第二步：定位根因**：
     - 黄色长块：在 Bottom-Up 中找 `Self Time` 高的函数（大 JSON 解析、深度递归、频繁状态重算、大列表全量 diff）。
     - 紫色密集块：查找 `Forced reflow` 警告，定位读写交替造成的布局抖动或超大 DOM 树重排。
     - 绿色/GPU 慢：打开 Layers / Paint flashing，排查大图解码、复杂 `box-shadow`/`filter: blur` 或合成层爆炸。
     - 周期性毛刺：看 Memory 曲线，若伴随锯齿骤降与 Major GC 块，说明高频创建临时对象触发频繁垃圾回收。
   - **第三步：针对性治理**：拆分长任务（`scheduler.yield()` / 时间分片）、重计算移入 Web Worker、虚拟列表减 DOM、读写分离、transform 合成层动画、减少对象频繁分配。
   - **第四步：量化回归**：对比优化前后 TBT、INP、长任务数量与帧率，接入 `PerformanceObserver`（`long-animation-frame` / `longtask`）做线上持续告警。

**追问点：**
- 60fps 每帧 16.6ms，为什么长任务阈值是 50ms 而不是 16.6ms？→ 16.6ms 是连续动画流畅的帧预算；50ms 来源于 RAIL 模型：用户操作后 100ms 内响应感觉“瞬时”，若主线程正执行一个最长 50ms 的后台任务，留给处理新输入并渲染的余量刚好还有 50ms。

---

## 本模块速记清单

1. **渲染管线**：DOM + CSSOM → 样式计算 → 布局（Layout）→ 分层 → 绘制（Paint）→ 光栅化 → 合成（Composite）；`transform`/`opacity` 直通合成线程不占主线程，读写交替触发强制同步布局。
2. **资源阻塞**：CSS 不阻塞 DOM 解析但阻塞渲染并间接阻塞后续 JS；普通 `<script>` 阻塞解析，`defer`/`type="module"` 并行下载且 DOM 解析完按序执行，`async` 下完即执行不保序。
3. **缓存策略黄金法则**：HTML 用 `Cache-Control: no-cache`（协商缓存保最新），带 contenthash 的静态资源用 `max-age=31536000, immutable`（强缓存一年），发版先传静态资源再更新 HTML。
4. **存储与通信选型**：身份态选 HttpOnly + SameSite Cookie，结构化大数据选 IndexedDB，HTTP 离线缓存用 Cache API；同源跨页通信首选 `BroadcastChannel`，跨源用 `postMessage` 并校验 `origin`。
5. **同源与同站**：Same-Origin 看协议+域名+端口（管 CORS/DOM/存储）；Same-Site 看协议+eTLD+1（管 Cookie `SameSite` 与站点隔离），`a.foo.com` 与 `b.foo.com` 同站不同源。
6. **V8 与 GC**：Ignition 解释收集类型 + TurboFan JIT 优化机器码，保持对象隐藏类一致避免去优化；GC 分代回收（新生代 Scavenge 复制、老生代三色标记-清除-整理 + 增量/并发优化）。
7. **调度与观察者**：动画用 `rAF`（渲染前），后台低优用 `rIC` / `scheduler.yield()`；懒加载用 `IntersectionObserver`，DOM 变化用 `MutationObserver`（微任务），尺寸用 `ResizeObserver`，指标用 `PerformanceObserver`（记得 `buffered: true`）。
8. **离场与 bfcache**：禁止注册 `unload` 监听器、非敏感页避免 `no-store`，离场上报改用 `visibilitychange` + `pagehide` + `sendBeacon`，保住 bfcache 秒开体验。
9. **排查心法**：卡顿看 Performance 火焰图找 >50ms 长任务与 `Forced reflow`；内存泄漏用 Memory 三次快照对比（Comparison）查 `Detached` DOM 与 Retainers 引用链。
