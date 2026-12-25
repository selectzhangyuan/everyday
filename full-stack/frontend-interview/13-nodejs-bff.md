# Node.js & BFF

覆盖 Node.js 运行机制（事件驱动、六阶段 Event Loop、`nextTick`/`setImmediate`）、模块系统（CommonJS 与 ESM 互操作）、Buffer 与 Stream 背压、Express vs Koa 与手写洋葱模型 `compose`、BFF 架构与 SSR 实践、多进程与 PM2、内存泄漏排查、异常治理、Nest.js 架构及前端 CLI 工具开发。

**目录**

- 一、Node.js 核心机制与模块系统
  - ★ 1. Node.js 的核心特点是什么？适用和不适用的场景有哪些？
  - ★ 2. Node.js 事件循环（Event Loop）六个阶段及与浏览器的核心差异
  - ★ 3. `process.nextTick`、`setImmediate` 与 `setTimeout(fn, 0)` 的执行顺序
  - ★ 4. CommonJS 模块加载机制、require 缓存与循环依赖处理
  - 5. Node.js 中 ESM 与 CommonJS 如何互操作？
- 二、I/O、流与 Web 框架
  - ★ 6. Buffer 与 Stream 流是什么？背压（Backpressure）与 `pipe` 的原理
  - 7. `fs` 同步与异步 API 区别及大文件流式读写实践
  - ★ 8. Express vs Koa 深度对比
  - ★ 9. Koa 洋葱模型原理（附手写 `compose` 完整代码）
  - 10. 中间件设计模式的核心思想与常见应用场景
- 三、BFF 架构与 SSR
  - ★ 11. 什么是 BFF（Backend for Frontend）？在前端架构中的价值与弊端
  - 12. BFF 核心实战：接口聚合、字段裁剪、鉴权与容错降级
  - ★ 13. SSR 服务端渲染原理与 Next.js / Nuxt 架构要点
  - 14. Node 中间层 JWT 鉴权中间件实践
- 四、多进程、稳定性与工程化
  - 15. Node 多进程（`child_process` / `cluster`）与工作线程（`worker_threads`）的区别与选型
  - 16. PM2 进程守护、集群模式与零停机重载原理
  - 17. Node 内存泄漏常见原因与排查工具（`--inspect` / heapdump / clinic.js）
  - 18. Node 异常捕获与进程健壮性（`uncaughtException` / `unhandledRejection`）
  - 19. Nest.js 核心架构思想（模块化、装饰器、DI 依赖注入）
  - 20. 如何使用 Node.js 编写前端工程化 CLI 工具？

---

## 一、Node.js 核心机制与模块系统

### ★ 1. Node.js 的核心特点是什么？适用和不适用的场景有哪些？

**答案要点：**
1. **底层架构**：基于 Chrome **V8 引擎**执行 JS，底层依赖 **libuv**（C 库）实现跨平台事件循环、异步 I/O 与线程池。
2. **三大核心特点**：
   - **主线程单线程**：JS 代码在单一主线程执行，避免了传统多线程（如 Java/C++）频繁的线程创建、上下文切换与共享内存锁竞争开销（注意：Node 底层 libuv 仍有默认 4 个工作线程的线程池处理文件 I/O、DNS、加密等）；
   - **事件驱动（Event-Driven）**：通过事件循环监听回调事件，完成即触发；
   - **非阻塞异步 I/O**：网络请求、文件读写等耗时 I/O 交给操作系统或 libuv 线程池异步执行，主线程立刻腾出来处理下一个请求，从而以极低资源支撑高并发连接。
3. **适用场景**：**I/O 密集型**、高并发短连接、前后端同构场景——如 BFF 聚合层、SSR 服务端渲染（Next.js/Nuxt）、API 网关/代理、实时聊天/推送（WebSocket）、前端工程化工具链（Vite/CLI/脚本）。
4. **不适用场景**：**CPU 密集型计算**——如大视频转码、复杂图像处理、大规模加密/机器学习训练；长时间同步计算会阻塞事件循环，导致所有并发请求“假死”。若确需在 Node 中执行，应拆给 `worker_threads`、独立子进程或交给 C++/Rust Addon / 微服务处理。

**追问点：**
- 为什么说“Node.js 是单线程的”这句话不够严谨？ → 准确说法是 **JS 执行主线程是单线程的**，但进程内还有 libuv I/O 线程池（默认 `UV_THREADPOOL_SIZE=4`）、V8 的 GC/编译辅助线程，且可以显式开启 `worker_threads`。

---

### ★ 2. Node.js 事件循环（Event Loop）六个阶段及与浏览器的核心差异

**答案要点：**
1. **libuv 事件循环的 6 个阶段**（按顺序循环执行）：
   1. **`timers`**：执行已到期的 `setTimeout` 和 `setInterval` 回调；
   2. **`pending callbacks`**：执行上一轮延迟的底层系统 I/O 错误回调（如 TCP 错误）；
   3. **`idle, prepare`**：仅 libuv 内部使用；
   4. **`poll`（轮询，最核心阶段）**：检索新的 I/O 事件并执行 I/O 回调（文件、网络等）；若队列为空且有 `setImmediate` 则立刻进入 `check`，否则阻塞等待新 I/O 事件或直到最近的 `timer` 到期；
   5. **`check`**：专门执行 `setImmediate()` 注册的回调；
   6. **`close callbacks`**：执行关闭事件回调（如 `socket.on('close')`）。
2. **微任务执行时机（Node 11+ 已对齐浏览器）**：
   - 每次**单个宏任务回调执行完**后，都会立刻清空微任务队列；
   - **微任务内部优先级**：`process.nextTick` 队列优先于 `Promise.then` / `queueMicrotask` 队列（先完全清空 `nextTick`，再清空 Promise 微任务）。
3. **Node vs 浏览器 Event Loop 核心差异**：

| 维度 | 浏览器 Event Loop | Node.js Event Loop（libuv） |
| --- | --- | --- |
| 驱动模型 | HTML 规范定义，围绕任务队列 + 渲染管线（`rAF` / Layout / Paint） | libuv 定义的 6 个明确阶段 |
| 微任务分类 | `Promise.then`、`MutationObserver`、`queueMicrotask` | `process.nextTick`（优先级最高） + `Promise.then` / `queueMicrotask` |
| 宏任务特性 | 单一/多源任务队列按优先级取一个执行 | 按 6 个阶段队列循环流转，有专属于 Node 的 `setImmediate` |
| 渲染步骤 | 每轮视帧率（如 16.6ms）插入 UI 渲染 | 无 UI 渲染概念 |

**追问点：**
- Node 10 及更早版本和 Node 11+ 在微任务执行时机上有什么区别？ → Node 10 及以前是在**每个阶段所有回调全部清空后**才执行微任务；Node 11+ 改为**每执行完一个定时器/宏任务回调就立刻清空微任务**，行为与浏览器保持一致。

---

### ★ 3. `process.nextTick`、`setImmediate` 与 `setTimeout(fn, 0)` 的执行顺序

**答案要点：**
1. **`process.nextTick` 永远最先执行**：它不属于 libuv 六阶段，而是挂在当前操作结束后、下一阶段/下一个回调开始前立刻执行的最高优先级微任务队列（甚至早于 `Promise.then`）。注意递归调用 `process.nextTick` 会**饿死 I/O（I/O starvation）**。
2. **在顶层主模块中：`setTimeout(fn, 0)` vs `setImmediate` 顺序不确定**：
   - Node 中 `setTimeout(fn, 0)` 内部会被强制修正为至少 `1ms`；
   - 进入事件循环 `timers` 阶段时，如果进程启动耗时已 ≥ 1ms，则 `setTimeout` 先执行；若 < 1ms，则跳过 `timers` 走到 `check` 阶段，`setImmediate` 先执行，受机器负载影响。
3. **在 I/O 回调中（如 `fs.readFile` 回调内）：`setImmediate` 永远先于 `setTimeout(fn, 0)`**：
   - 因为 I/O 回调运行在 **`poll` 阶段**，紧接着的下一个阶段就是 **`check`（`setImmediate`）**，而 `setTimeout` 必须等这一轮走完绕回下一轮的 `timers` 阶段才能执行。

**代码：**
```js
const fs = require('node:fs')

fs.readFile(__filename, () => {
  setTimeout(() => console.log('4. timeout'), 0)
  setImmediate(() => console.log('3. immediate'))
  Promise.resolve().then(() => console.log('2. promise'))
  process.nextTick(() => console.log('1. nextTick'))
})
// 确定输出顺序：1. nextTick -> 2. promise -> 3. immediate -> 4. timeout
```

**追问点：**
- 什么时候该用 `setImmediate` 而不是 `process.nextTick`？ → 当想把一个耗时拆分的回调推迟到当前 I/O 处理之后执行、避免阻塞事件循环时，官方推荐优先使用 `setImmediate`。

---

### ★ 4. CommonJS 模块加载机制、require 缓存与循环依赖处理

**答案要点：**
1. **加载流程（同步执行）**：
   - **路径解析（`Module._resolveFilename`）**：核心模块（`node:fs`）优先 → 相对/绝对路径文件（按 `.js` / `.json` / `.node` 或目录 `package.json#main` / `index.js` 查找）→ 逐级向上查找 `node_modules`；
   - **缓存检查（`Module._cache`）**：以解析后的**绝对路径**为 key，命中缓存直接返回 `module.exports`（同一模块只执行一次）；
   - **编译包裹执行**：读取 `.js` 文件内容，用函数包裹 `(function(exports, require, module, __filename, __dirname) { ... })` 隔离作用域，然后传入模块对象同步执行。
2. **`exports` vs `module.exports`**：初始时 `exports === module.exports`（指向同一空对象），但 `require` 最终返回的是 `module.exports`；直接写 `exports = fn` 会断开引用导致导出失效，必须写 `module.exports = fn`。
3. **循环依赖处理机制**：
   - CommonJS 采用**值拷贝 + 加载即缓存**策略：A `require(B)` 前，A 的 `Module` 对象已经放入缓存；当 B 反过来 `require(A)` 时，不会死循环，而是直接拿到 **A 当前已经执行到的部分导出对象（不完整副本）**；
   - 等 B 执行完回到 A，A 继续执行完剩余代码更新 `module.exports`。
4. **清除缓存**：可通过 `delete require.cache[require.resolve('./foo')]` 实现开发环境热重载（但需注意已被其他模块引用的旧对象不会自动替换）。

**追问点：**
- CommonJS 和 ESM 处理循环依赖的本质区别是什么？ → CJS 导出的是**值的浅拷贝**，循环引用拿到的是未执行完时的快照；ESM 导出的是**只读实时绑定（live binding）**，只要不在模块顶层同步读取未初始化的 `let/const`（触发 TDZ 报错），函数内部后续访问都能拿到初始化后的最新值。

---

### 5. Node.js 中 ESM 与 CommonJS 如何互操作？

**答案要点：**
1. **如何启用 ESM**：在 `package.json` 中设置 `"type": "module"`，或使用 `.mjs` 文件后缀（相反，`.cjs` 强制为 CommonJS）。
2. **ESM 引入 CJS（天然支持）**：
   - 支持默认导入 `import pkg from './cjs.cjs'`（`pkg` 对应 `module.exports`）；
   - Node 会对 CJS 做静态词法分析，大部分常见写法也支持命名导入 `import { foo } from './cjs.cjs'`；复杂动态导出则需先默认导入再解构。
3. **CJS 引入 ESM**：
   - **通用跨版本方案**：使用动态 `await import('./esm.mjs')`（返回 Promise，CJS 中可用）；
   - **同步 `require(esm)`**：Node 22+ 已逐步支持同步 `require()` 加载**不含顶层 `await`** 的 ESM 模块（Node 22.12+ 默认开启，无需 flag）；若需兼容 Node 18/20，仍应使用动态 `import()` 或将库双格式发布。
4. **常见语法差异坑**：ESM 中没有 `__filename`、`__dirname`、`require`；可用 `import.meta.filename` / `import.meta.dirname`（Node 20.11+）或 `fileURLToPath(import.meta.url)`，需要 `require` 时用 `module.createRequire(import.meta.url)`。
5. **双模块包发布（Dual Package）**：通过 `package.json` 的 `exports` 条件导出同时提供 `import`（ESM）和 `require`（CJS）入口，并注意避免双包危害（同一库被 ESM 和 CJS 各加载一份导致单例失效）。

**追问点：**
- 为什么 ESM 里 `import` 相对路径必须写完整文件扩展名（如 `./utils.js`）？ → Node 的 ESM 解析规范取消了隐式扩展名猜测和目录 `index.js` 自动补全，以减少大量 `fs.stat` 探测开销并与浏览器 URL 解析对齐。

---

## 二、I/O、流与 Web 框架

### ★ 6. Buffer 与 Stream 流是什么？背压（Backpressure）与 `pipe` 的原理

**答案要点：**
1. **Buffer**：用于直接操作二进制字节数据的类数组对象，内存分配在 **V8 堆外（C++ 层面）**，不受 V8 堆内存上限限制；处理网络包、图片、加密哈希、文件二进制读写时必不可少。
2. **Stream（流）**：将大数据切分成小块（chunk）边读边处理，而不是一次性全部读入内存，极大降低内存峰值并缩短首字节响应时间（TTFB）。
   - 四种核心类型：`Readable`（可读，如 `fs.createReadStream`、`req`）、`Writable`（可写，如 `fs.createWriteStream`、`res`）、`Duplex`（双工，如 TCP Socket）、`Transform`（转换，如 `zlib.createGzip`）。
3. **背压（Backpressure）问题**：当上游可读流**生产数据速度远大于**下游可写流**消费速度**（如高速读本地 SSD 写入慢速网络 Socket）时，未写入的数据会在内存中不断积压，最终导致进程 OOM 崩溃。
4. **`pipe` 与 `stream.pipeline` 解决背压的原理**：
   - 调用 `writable.write(chunk)` 时，若内部缓冲区达到阈值（`highWaterMark`），会返回 `false`；
   - `pipe` 监听到 `false` 后立刻调用 `readable.pause()` 暂停上游读取；
   - 等下游数据消费完毕触发 `drain` 事件时，再调用 `readable.resume()` 恢复读取，实现自动流量控制。
   - **工程推荐用 `stream.pipeline()`（`node:stream/promises`）替代手写 `.pipe()`**：`pipe` 不会自动传播错误和销毁上游流（易造成文件句柄/内存泄漏），而 `pipeline` 能统一捕获任意环节异常并自动关闭所有流。

**代码：**
```js
import { createReadStream, createWriteStream } from 'node:fs'
import { createGzip } from 'node:zlib'
import { pipeline } from 'node:stream/promises'

// 自动处理背压、错误传播与流销毁
await pipeline(
  createReadStream('./large.log'),
  createGzip(),
  createWriteStream('./large.log.gz')
)
```

**追问点：**
- `Buffer.alloc(size)` 和 `Buffer.allocUnsafe(size)` 有什么区别？ → `alloc` 会清零填充内存，安全但略慢；`allocUnsafe` 直接分配未清零的旧内存，速度快但可能残留敏感数据，必须立即覆写。

---

### 7. `fs` 同步与异步 API 区别及大文件流式读写实践

**答案要点：**
1. **三种 API 形态**：
   - **同步 API（`*Sync`）**：直接阻塞主线程直到磁盘 I/O 完成，**严禁在 Web 请求处理链路中使用**，仅适用于服务启动前读取配置文件或短生命周期 CLI 脚本；
   - **回调异步 API（`node:fs`）**：交由 libuv 线程池异步执行，不阻塞主线程；
   - **Promise 异步 API（`node:fs/promises`）**：现代开发首选，配合 `async/await` 可读性最好。
2. **大文件读写反模式 vs 正确实践**：
   - 反模式：`fs.promises.readFile('2gb.zip')` 会把整份 2GB 文件一次载入内存，直接触发进程 OOM 或严重卡顿；
   - 正确实践：使用 `createReadStream` + `createWriteStream` + `pipeline` 流式处理，内存占用恒定在几百 KB 级别（由 `highWaterMark` 控制，默认 64KB）；按行解析超大日志/CSV 时可配合 `readline.createInterface({ input: readStream })`。
3. **文件下载/视频分片响应**：在 HTTP 服务中返回大文件时，配合 `Range` 请求头设置 `createReadStream(path, { start, end })` 返回 `206 Partial Content`，支持断点续传与拖拽播放。

**追问点：**
- 高并发文件读写为什么有时会让看似无关的 `crypto` 或 DNS 查询变慢？ → 因为 `fs`、`crypto`、`zlib`、`dns.lookup` 共用 libuv 默认大小为 4 的线程池；高并发磁盘场景可适当调大环境变量 `UV_THREADPOOL_SIZE`（上限 1024，通常设为 CPU 核数附近）。

---

### ★ 8. Express vs Koa 深度对比

**答案要点：**

| 维度 | Express | Koa |
| --- | --- | --- |
| 设计哲学 | 大而全的轻量框架，内置路由、静态资源、模板引擎支持 | 极简微内核，自身只提供 `ctx` 封装和洋葱中间件机制，路由/解析全靠生态中间件 |
| 中间件模型 | 线性链式（`req, res, next`），早期基于回调，对异步链路收尾不直观 | **洋葱模型（`async/await` + `Promise`）**，天然支持请求进入与响应返回双向切面 |
| 上下文封装 | 分离的 `req` 和 `res` 对象 | 统一封装为 `ctx`（代理 `ctx.request`、`ctx.response`），API 更优雅 |
| 异步错误处理 | Express 4 需手动 `try/catch` 后 `next(err)`（Express 5 才原生支持 async 错误捕获） | 顶层一个 `try { await next() } catch (e)` 即可捕获下游所有同步与异步错误 |
| 生态与定位 | 生态最庞大、历史项目多，Nest.js 默认底层适配之一 | 结构清晰、适合自研 BFF / 中间层（如 Egg.js 基于 Koa） |

**补充**：当前新项目若追求极致吞吐与原生 JSON Schema 校验，**Fastify** 也是高并发 Node 服务的常见选型；大型企业级工程则多选 **Nest.js**（可插拔 Express 或 Fastify 底座）。

**追问点：**
- 为什么 Express 中间件难以像 Koa 一样优雅统计“整个下游所有异步逻辑的总耗时”？ → 在 Express 中 `next()` 不返回 Promise，调用 `next()` 后立刻继续执行后续同步代码，下游异步操作尚未结束，只能靠监听 `res.on('finish')` 曲线实现；而 Koa 中 `await next()` 会精准等待下游所有异步中间件完成后再返回。

---

### ★ 9. Koa 洋葱模型原理（附手写 `compose` 完整代码）

**答案要点：**
1. **洋葱模型表现**：中间件按注册顺序依次执行 `await next()` 之前的代码（请求进入，由外向内），遇到最后一个中间件返回后，再**逆序**依次执行每个中间件 `await next()` 之后的代码（响应回溯，由内向外）。
2. **核心原理（`koa-compose`）**：
   - 将中间件数组 `[mw1, mw2, mw3]` 组合成一个返回 Promise 的递归调度函数 `dispatch(i)`；
   - `dispatch(i)` 取出第 `i` 个中间件 `fn`，以 `Promise.resolve(fn(ctx, () => dispatch(i + 1)))` 执行——把 `dispatch(i + 1)` 作为 `next` 传给当前中间件；
   - 当中间件内部 `await next()` 时，实际是在等待下一个中间件及其后续整条链的 Promise 解决；
   - **防重复调用保护**：通过闭包变量 `index` 记录已执行的最大下标，如果同一个中间件内多次调用 `next()`（`i <= index`），直接 `Promise.reject` 抛出错误。

**代码（完整可运行的 `compose` 实现）：**
```js
function compose(middlewares) {
  if (!Array.isArray(middlewares)) throw new TypeError('Middleware stack must be an array')
  for (const fn of middlewares) {
    if (typeof fn !== 'function') throw new TypeError('Middleware must be composed of functions')
  }

  return function (context, next) {
    let index = -1
    function dispatch(i) {
      if (i <= index) return Promise.reject(new Error('next() called multiple times'))
      index = i
      let fn = middlewares[i]
      if (i === middlewares.length) fn = next
      if (!fn) return Promise.resolve()
      try {
        return Promise.resolve(fn(context, () => dispatch(i + 1)))
      } catch (err) {
        return Promise.reject(err)
      }
    }
    return dispatch(0)
  }
}

// 验证洋葱顺序：1 -> 2 -> 3 -> 4
const fn = compose([
  async (ctx, next) => { console.log(1); await next(); console.log(4) },
  async (ctx, next) => { console.log(2); await next(); console.log(3) },
])
fn({})
```

**追问点：**
- 如果某个中间层忘了写 `await`（只写了 `next()`），会发生什么？ → 当前中间件不会等待下游异步逻辑完成就提前结束了，会导致响应提前返回、耗时统计失真，且下游异步抛错无法被上游 `try/catch` 捕获。

---

### 10. 中间件设计模式的核心思想与常见应用场景

**答案要点：**
1. **核心思想**：**职责链模式 + 面向切面编程（AOP）**。将一次请求处理流程拆分为多个单一职责、可插拔、可复用的独立函数单元，按顺序编排，使横切关注点（鉴权、日志、限流、错误兜底）与核心业务逻辑彻底解耦。
2. **常见典型中间件及推荐注册顺序**：
   1. **全局异常捕获中间件**（放最外层，兜底所有下游报错并统一响应格式）；
   2. **链路追踪与访问日志**（注入 `traceId`、记录耗时与状态码）；
   3. **安全与跨域**（CORS、Helmet 安全响应头、限流 Rate Limit）；
   4. **请求体解析与压缩**（Body Parser、Gzip/Brotli）；
   5. **鉴权与权限校验**（JWT / Session 解析，将用户信息挂到 `ctx.state.user`）；
   6. **业务路由与参数校验**（核心业务处理）。
3. **复用与扩展**：不仅限于服务端 HTTP 框架，Redux 中间件、Axios 拦截器、Vite 插件钩子本质上都运用了类似的管道/中间件编排思想。

**追问点：**
- 为什么全局错误捕获中间件必须放在洋葱最外层？ → 只有处于最外层的 `try { await next() } catch (err)` 才能包住后面注册的所有中间件和路由控制器抛出的同步/异步异常。

---

## 三、BFF 架构与 SSR

### ★ 11. 什么是 BFF（Backend for Frontend）？在前端架构中的价值与弊端

**答案要点：**
1. **定义**：**服务于前端的后端层**（由前端团队用 Node.js 主导开发维护），位于客户端（Web / App / 小程序）与底层核心微服务（Java / Go）之间，作为面向特定端体验的轻量级适配与聚合层。
2. **核心价值**：
   - **多端差异化适配**：PC 端、移动端、小程序展示字段完全不同，底层微服务保持领域通用，BFF 按端定制数据结构（裁剪冗余字段、格式转换）；
   - **接口聚合（减少 RTT）**：将页面原本需要串行/并行调 5~6 个微服务的请求合并为 1 个 BFF 接口，在内网高速并行拉取后聚合返回，显著降低弱网延迟；
   - **前后端并行解耦与体验自治**：前端掌控路由、SSR 渲染、登录态/Cookie 安全代理、接口 Mock 与灰度，减少跨团队等后端改字段的沟通扯皮；
   - **安全收敛**：隐藏内部微服务拓扑、在服务端安全持有三方 API Key，浏览器端只暴露 BFF 网关。
3. **主要弊端与风险**：
   - **增加一跳网络链路与运维成本**：多了一层服务部署、监控告警、扩缩容和排查节点；
   - **稳定性单点风险**：若 BFF 内存泄漏或未做限流降级，可能直接拖垮前端所有入口；
   - **职责越界隐患**：切忌把核心事务、复杂业务规则写进 BFF，否则会沦为难以维护的“第二套后端”。

**追问点：**
- 什么情况下不该上 BFF？ → 业务简单、只有单一端（如纯内部管理系统），或者后端团队本身就按页面提供 REST/GraphQL 接口时，强行加一层 Node BFF 只会徒增维护成本。

---

### 12. BFF 核心实战：接口聚合、字段裁剪、鉴权与容错降级

**答案要点：**
1. **并发聚合与容错降级（核心考点）**：
   - 多个无依赖的下游微服务调用必须用 **`Promise.allSettled`**（而非 `Promise.all`）并行发起，区分**核心数据**（如商品基础信息，失败则整体报错）与**非核心数据**（如推荐列表、广告位、评论数，失败或超时则降级返回空数组/缓存数据，保障主流程可用）。
2. **超时控制与熔断**：
   - 每个下游请求必须设置独立超时（如 `AbortController` + `AbortSignal.timeout(1500)`），防止单个慢接口拖垮整个聚合接口的响应时间；下游故障率飙升时配合熔断器快速失败。
3. **字段裁剪与数据整形**：
   - 按白名单显式 pick 前端所需字段（避免透传数据库敏感字段如手机号明文、内部成本价），统一空值、枚举文案和日期格式，减少移动端传输流量。
4. **统一鉴权与透传**：
   - BFF 校验客户端 Cookie/JWT，提取 `userId` 和权限后以受信任内部 Header（如 `X-User-Id`、`X-Trace-Id`）透传给下游微服务；严禁盲目信任前端传来的 `userId` 参数。

**代码：**
```js
async function getHomePageData(userId) {
  const [profileRes, bannerRes, recRes] = await Promise.allSettled([
    fetchService('/user/profile', { userId, timeout: 1500 }),      // 核心接口
    fetchService('/cms/banners', { timeout: 1000 }),               // 非核心
    fetchService('/recommend/list', { userId, timeout: 1200 }),    // 非核心
  ])
  if (profileRes.status === 'rejected') {
    throw new Error('Core profile service unavailable') // 核心失败直接抛错
  }
  return {
    user: { id: profileRes.value.id, name: profileRes.value.nickname }, // 字段裁剪
    banners: bannerRes.status === 'fulfilled' ? bannerRes.value : [],   // 降级兜底
    recommends: recRes.status === 'fulfilled' ? recRes.value : [],
  }
}
```

**追问点：**
- BFF 调用下游接口出现“雪崩效应”怎么防？ → 给下游加严格超时 + 熔断降级 + 热点数据 Redis/本地短缓存 + 针对大并发接口做请求合并（Singleflight，同 key 并发请求只发一次下游）。

---

### ★ 13. SSR 服务端渲染原理与 Next.js / Nuxt 架构要点

**答案要点：**
1. **SSR 核心流程**：
   - 用户请求 URL → Node 服务端匹配路由并拉取首屏数据 → 在服务端将组件树渲染为完整 **HTML 字符串**（同时把首屏数据序列化内联到 HTML，如 `__NEXT_DATA__` / `__NUXT__`）返回浏览器；
   - 浏览器立即解析渲染首屏 HTML（**极佳的 FCP 与 SEO**）；
   - 浏览器下载前端 JS bundle 后执行 **Hydration（注水/激活）**：复用服务端已生成的 DOM，绑定事件监听器和响应式状态，接管为常规 SPA 交互。
2. **Next.js（App Router / React 19）与 Nuxt（Vue 3 / Nitro）架构要点**：
   - **渲染策略多元化**：不再只有纯 SSR，而是按页面/路由混合使用 **SSR**（实时个性化页）、**SSG**（构建期静态生成，博客/文档）、**ISR**（增量静态再生，按周期或按需刷新静态页）与 **CSR**；
   - **流式 SSR（Streaming）**：借助 React `Suspense` / HTTP Chunked 传输，先吐出页面骨架和首屏核心内容，慢接口区块随后流式补全，大幅缩短 TTFB；
   - **React Server Components（RSC）**：Next.js App Router 默认使用服务端组件，直接在服务端读数据库/调内网接口，**组件代码不打入浏览器 JS 包**，显著减小前端包体积；
   - **Nuxt Nitro 引擎**：统一服务端运行时，支持打包到 Node、Cloudflare Workers / Edge 等多运行环境，内置 `server/api` 直接充当 BFF。
3. **SSR 经典避坑**：
   - **水合不匹配（Hydration Mismatch）**：服务端和客户端首次渲染结果不一致（如直接渲染 `Date.now()`、`Math.random()`、依赖 `window`/`localStorage`）；
   - **跨请求状态污染**：服务端模块级单例变量（如全局 Store）会被多个并发用户共享，**必须为每次请求创建独立的 App/Router/Store 实例**。

**追问点：**
- 服务端组件（RSC）和传统 SSR 有什么区别？ → 传统 SSR 组件仍需把 JS 发送到浏览器做 Hydration；RSC 仅在服务端执行并输出序列化组件树载荷，**零客户端 JS 体积**，但不能使用 `useState`/`useEffect` 和浏览器事件，交互部分需拆到 `'use client'` 客户端组件。

---

### 14. Node 中间层 JWT 鉴权中间件实践

**答案要点：**
1. **JWT 结构**：由 `Header.Payload.Signature` 三段 Base64Url 拼接。Payload 仅做编码**并非加密**，严禁存放密码等敏感信息；服务端通过私钥/密钥验证 `Signature` 防篡改。
2. **中间件核心职责**：
   - 跳过白名单路由（如 `/login`、`/health`）；
   - 从 `Authorization: Bearer <token>` 或 `HttpOnly Cookie` 提取 token；
   - 调用 `jwt.verify(token, secret)` 校验签名与过期时间（`exp`）；
   - 校验通过将解码出的 `userId`/`roles` 写入 `ctx.state.user` 放行；失败统一返回 `401 Unauthorized`（区分过期与非法签名，便于前端触发无感刷新）。
3. **安全最佳实践**：
   - 采用 **短效 `accessToken`（如 15~30 分钟）+ 长效 `refreshToken`（存 `HttpOnly + Secure + SameSite` Cookie）** 组合；
   - **主动吊销/踢人下线**：纯无状态 JWT 无法提前作废，生产中常在 Redis 维护极简黑名单（登出/改密时将 `jti` 加入黑名单，TTL 设为剩余过期时间）或校验用户 `tokenVersion`。

**代码：**
```js
import jwt from 'jsonwebtoken'

export function jwtAuth(secret, whitelist = ['/api/login', '/health']) {
  return async (ctx, next) => {
    if (whitelist.includes(ctx.path)) return next()
    const auth = ctx.headers.authorization || ''
    const token = auth.startsWith('Bearer ') ? auth.slice(7) : ctx.cookies.get('access_token')
    if (!token) ctx.throw(401, 'Missing token')

    try {
      ctx.state.user = jwt.verify(token, secret, { algorithms: ['HS256'] })
    } catch (err) {
      ctx.throw(401, err.name === 'TokenExpiredError' ? 'Token expired' : 'Invalid token')
    }
    await next()
  }
}
```

**追问点：**
- `jwt.verify` 里为什么要显式指定 `algorithms` 白名单？ → 防止经典的算法降级攻击（如攻击者伪造 `alg: "none"` 或把非对称公钥当 HMAC 密钥伪造签名）。

---

## 四、多进程、稳定性与工程化

### 15. Node 多进程（`child_process` / `cluster`）与工作线程（`worker_threads`）的区别与选型

**答案要点：**

| 机制 | 核心原理与特点 | 通信方式 | 适用场景 |
| --- | --- | --- | --- |
| **`child_process`** | 创建独立子进程（`spawn`/`exec`/`execFile`/`fork`），拥有独立 V8 实例与内存空间 | IPC 通道（`fork`）或 stdio 管道 | 调用外部系统命令（ffmpeg、git）、隔离执行不稳定的外部脚本 |
| **`cluster`（集群）** | 基于 `child_process.fork` 封装，Master 主进程统一监听端口，通过 **Round-Robin 轮询**（Linux/macOS 默认）分发 TCP 连接给多个 Worker 进程 | IPC（`process.send`） | **充分利用多核 CPU 提升 HTTP 服务吞吐与高可用** |
| **`worker_threads`** | 同一进程内启动多个 JS 工作线程，各自拥有独立 V8/Event Loop，但开销远小于进程 | `postMessage` + **`SharedArrayBuffer` 共享内存**（零拷贝） | **CPU 密集型任务**（数据压缩、加解密、AST 解析、图像处理） |

1. **为什么 `cluster` 多个子进程可以“监听同一个端口”？**
   - 实际上**只有 Master 主进程真正绑定并监听了该端口**，Worker 调用 `server.listen(port)` 时会被 `cluster` 模块拦截，由 Master 接收新连接后再通过 IPC 把 socket 句柄轮询分发给空闲 Worker。
2. **注意**：多进程间内存不共享，原存在进程内存里的 Session、限流计数器、本地缓存必须外置到 **Redis** 等集中存储。

**追问点：**
- 既然有了 `worker_threads`，为什么处理 Web 多核扩展还是优先用 `cluster` 或容器多副本？ → 进程间内存强隔离，单个 Worker 崩溃或 OOM 不会连带拖垮整个进程；而工作线程共享进程地址空间，更适合承接 CPU 计算子任务（配合线程池如 `piscina`）。

---

### 16. PM2 进程守护、集群模式与零停机重载原理

**答案要点：**
1. **核心能力**：Node.js 生产环境最常用的进程管理器，提供**进程守护**（异常崩溃自动拉起）、**集群模式**（`exec_mode: 'cluster'`，`instances: 'max'` 一键多核扩展）、**日志切割管理**、资源监控与开机自启。
2. **零停机重载（`pm2 reload` vs `pm2 restart`）**：
   - `restart` 会先杀掉所有旧进程再启动新进程，期间服务短暂中断；
   - **`reload`（零停机）**：逐个滚动替换 Worker——先启动一个新 Worker，待新 Worker 监听就绪（可配置 `wait_ready: true`，等业务发 `process.send('ready')` 确认连完 DB/Redis）后，再向对应的旧 Worker 发送 `SIGINT` 信号；旧 Worker 停止接收新请求，处理完手头正在进行的请求后优雅退出，如此循环直到全部替换完成。
3. **云原生容器（K8s）下的取舍**：在 Kubernetes 环境中，通常**推荐单容器跑单 Node 进程**（由 K8s 负责多副本负载均衡、健康探针重启与滚动发布），避免容器内再套一层 PM2 导致信号传递复杂、资源配额统计失真；PM2 更适合传统虚拟机 / 物理机部署。

**追问点：**
- `pm2 reload` 如果旧进程一直有长连接（如 WebSocket 或未关闭的 Keep-Alive）导致不退出怎么办？ → PM2 有 `kill_timeout` 超时强杀兜底（默认 1600ms，可按需调大），同时业务层监听 `SIGINT` 时要主动调用 `server.close()` 并优雅断开长连接。

---

### 17. Node 内存泄漏常见原因与排查工具（`--inspect` / heapdump / clinic.js）

**答案要点：**
1. **常见内存泄漏原因**：
   - **无界缓存**：用普通对象/Map 做内存缓存但没有设置过期时间（TTL）或容量上限（应使用 `lru-cache`）；
   - **事件监听只增不减**：反复向长生命周期对象（如全局 EventEmitter、socket）注册监听器而忘记 `off`/`removeListener`（常见 `MaxListenersExceededWarning` 告警）；
   - **闭包意外持有大对象**：如在长生命周期回调或定时器里引用了整个请求 `req`/`ctx` 或大 Buffer；
   - **全局变量污染**与未清理的定时器/流句柄。
2. **排查流程与工具**：
   - **现象确认**：监控进程 RSS / `process.memoryUsage().heapUsed` 曲线，若在持续请求下呈现“锯齿状**只升不降**”且 Full GC 后仍无法回落，基本确认泄漏；
   - **本地复现与堆快照对比**：启动 `node --inspect app.js`，在 Chrome `chrome://inspect` 打开 DevTools Memory 面板，分别在压测前、压测一次并 GC 后、压测两次并 GC 后拍 **3 次 Heap Snapshot**，使用 **Comparison 视图**定位持续增长的对象及 Retainers（引用链）；
   - **线上抓取快照**：引入 `v8.writeHeapSnapshot()`（Node 内置，无需装原生扩展）或 `heapdump`，通过信号/管理端口按需导出 `.heapsnapshot` 文件拖到本地 Chrome 分析（注意抓取瞬间会短暂阻塞主线程，需先摘流）；
   - **综合性能诊断**：使用 **`clinic.js`**（`clinic doctor` 看整体瓶颈、`clinic flame` 火焰图查 CPU、`clinic heap-profiler` 查内存分配热点）。

**追问点：**
- V8 的堆内存上限是多少？能直接调大 `--max-old-space-size` 来解决内存泄漏吗？ → 64 位系统 V8 默认老生代上限约 2GB~4GB（随宿主机内存自适应）。调大参数只能**推迟崩溃时间**，不能根治泄漏，必须定位并断开多余引用链。

---

### 18. Node 异常捕获与进程健壮性（`uncaughtException` / `unhandledRejection`）

**答案要点：**
1. **三层异常防线**：
   - **业务与中间件层**：同步代码 `try/catch`，异步逻辑统一 `async/await` + 顶层错误中间件兜底，返回规范错误码并打全量堆栈日志；
   - **全局未捕获异常兜底**：监听 `process.on('uncaughtException', ...)` 和 `process.on('unhandledRejection', ...)`（注意：Node 15+ 默认未处理的 Promise rejection 会直接导致进程异常退出）。
2. **核心原则：捕获 `uncaughtException` 后绝不能假装没事继续运行！**
   - 官方明确指出：触发 `uncaughtException` 意味着当前进程处于**未知的不一致状态**（可能丢失文件描述符、锁未释放、内存泄漏）；
   - 正确做法是**优雅退出（Graceful Shutdown）**：立即打印错误日志与上报监控 → 停止接收新请求（`server.close()`）→ 设置超时兜底（如 5~10 秒后强制 `process.exit(1)`）→ 等待已有请求完成并关闭数据库连接后退出 → 由 PM2 / K8s 拉起全新健康进程接管流量。
3. **系统信号处理**：同时监听 `SIGTERM`（K8s/Docker 停机信号）和 `SIGINT`（Ctrl+C / PM2 重载），走同一套优雅关闭逻辑，避免发版或缩容时粗暴掐断用户正在进行的请求。

**代码：**
```js
function gracefulShutdown(server, reason, err) {
  console.error(`[Shutdown] ${reason}`, err || '')
  server.close(() => {
    // 关闭 DB / Redis 连接后安全退出
    process.exit(err ? 1 : 0)
  })
  // 超时强杀，防止长连接卡死退出流程
  setTimeout(() => process.exit(1), 10_000).unref()
}

process.on('uncaughtException', (err) => gracefulShutdown(server, 'uncaughtException', err))
process.on('unhandledRejection', (err) => gracefulShutdown(server, 'unhandledRejection', err))
process.on('SIGTERM', () => gracefulShutdown(server, 'SIGTERM'))
```

**追问点：**
- 上面代码里 `setTimeout(...).unref()` 的 `.unref()` 有什么作用？ → 告诉 Node 事件循环不要仅仅因为这个兜底定时器而阻止进程自然退出；如果 `server.close` 提前顺利完成了，进程可以立刻退出而不用干等 10 秒。

---

### 19. Nest.js 核心架构思想（模块化、装饰器、DI 依赖注入）

**答案要点：**
1. **定位**：面向企业级中大型后端 / BFF 的渐进式 TypeScript 框架，底层默认兼容 Express / Fastify，吸收了 Angular 和 Spring 的工程架构理念，解决了原生 Express/Koa 项目目录散乱、多人协作难以规范的痛点。
2. **三大核心架构思想**：
   - **模块化（Module）**：以 `@Module()` 为组织边界（声明 `controllers`、`providers`、`imports`、`exports`），高内聚划分业务域，天然支持懒加载与清晰依赖图；
   - **装饰器与元数据（Decorator + `reflect-metadata`）**：通过 `@Controller`、`@Get`、`@Body`、`@Injectable` 声明路由、参数提取与依赖关系，极大减少样板代码；
   - **控制反转与依赖注入（IoC / DI）**：服务类通过构造函数声明依赖（`constructor(private userService: UserService) {}`），由 Nest IoC 容器统一实例化、缓存（默认单例）并自动注入，实现组件彻底解耦与极易编写单元测试（轻松替换 Mock Provider）。
3. **完整请求生命周期管道**：
   - `Middleware`（中间件）→ `Guard`（守卫，做认证/鉴权）→ `Interceptor`（拦截器，请求前后日志/缓存/响应包装）→ `Pipe`（管道，参数类型转换与 DTO 校验）→ `Controller` → `Interceptor`（后置）→ `Exception Filter`（异常过滤器）。

**追问点：**
- 什么时候选 Nest.js，什么时候直接用 Koa / Fastify？ → 多人协作的中大型 BFF、独立 Node 微服务、需要长期演进维护选 **Nest.js**；极轻量的代理层、Serverless 函数或追求极致启动速度的小服务用 **Koa / Fastify / Hono** 更合适。

---

### 20. 如何使用 Node.js 编写前端工程化 CLI 工具？

**答案要点：**
1. **可执行入口配置**：
   - 在 `package.json` 中配置 `"bin": { "my-cli": "./bin/cli.js" }`；
   - 入口文件第一行必须加 Shebang `#!/usr/bin/env node`，告诉操作系统用 Node 解释器执行；本地调试用 `npm link` 注册到全局命令。
2. **核心生态工具链**：
   - **参数解析**：`commander`（或 `cac` / Node 内置 `util.parseArgs`）定义子命令、选项与 `--help` 文档；
   - **交互式提问**：`@inquirer/prompts`（新版轻量化 Inquirer）或 `prompts` 实现单选、多选、输入框交互；
   - **终端体验增强**：`picocolors` / `chalk`（彩色输出）、`ora`（加载动画）、`boxen`；
   - **文件与进程操作**：`node:fs/promises`（模板拷贝与 EJS/Handlebars 变量渲染）、`execa`（执行 `git clone` / `pnpm install` 等子进程命令）。
3. **典型脚手架执行链路**：解析命令参数 → 检查目标目录冲突 → 交互收集项目名/框架/TS 选项 → 拉取或拷贝模板并替换变量 → 自动安装依赖与 `git init` → 打印下一步启动提示（同时做好 `SIGINT` 中断清理与优雅报错退出码 `process.exit(1)`）。

**代码：**
```js
#!/usr/bin/env node
import { Command } from 'commander'
import { input, select } from '@inquirer/prompts'
import { mkdir, writeFile } from 'node:fs/promises'
import path from 'node:path'

const program = new Command()
program
  .name('my-cli')
  .description('前端项目脚手架')
  .command('create [projectName]')
  .action(async (projectName) => {
    const name = projectName || await input({ message: '项目名称：', default: 'demo-app' })
    const template = await select({
      message: '选择模板：',
      choices: [{ value: 'vue3-ts' }, { value: 'react-ts' }],
    })
    const targetDir = path.resolve(process.cwd(), name)
    await mkdir(targetDir, { recursive: true })
    await writeFile(path.join(targetDir, 'README.md'), `# ${name} (${template})\n`)
    console.log(`Created ${name} at ${targetDir}`)
  })

program.parse()
```

**追问点：**
- 为什么新写轻量 CLI 时有时会用 `picocolors` + `cac` + `node:util#parseArgs` 替代老套件？ → 体积更小、零依赖、ESM 友好、`npx` 首次冷启动安装执行更快。

---

## 本模块速记清单

1. **Node.js 定位**：JS 单主线程 + libuv 事件驱动非阻塞 I/O，擅长高并发 I/O 密集型（BFF、SSR、网关、CLI），不擅长阻塞主线程的 CPU 密集计算。
2. **Event Loop 与执行顺序**：libuv 六阶段中 `poll` 处理 I/O、`check` 处理 `setImmediate`；微任务优先级 `process.nextTick > Promise.then`；I/O 回调内 `setImmediate` 恒先于 `setTimeout(0)`。
3. **模块机制**：CommonJS 是运行时同步加载、按绝对路径缓存、值拷贝；ESM 是静态分析、实时绑定；Node 22+ 已逐步支持同步 `require` 非顶层 await 的 ESM。
4. **流与背压**：大文件必用 Stream 流式处理，背压靠 `write()` 返回 `false` 暂停读取、`drain` 恢复，生产用 `stream/promises` 的 `pipeline` 替代裸 `pipe`。
5. **Koa 洋葱模型**：核心是 `compose` 递归 `dispatch(i)` 返回 Promise 链，支持请求进入与响应返回双向切面，顶层一个 `try/catch` 兜底全链路异步异常。
6. **BFF 核心实战**：接口聚合用 `Promise.allSettled` 区分核心与非核心做容错降级，配严格超时与字段裁剪，切忌把核心后端事务塞进 BFF。
7. **SSR 避坑**：重点防范 Hydration Mismatch 与服务端单例造成的跨请求状态污染；现代 Next.js/Nuxt 支持 SSR/SSG/ISR 混合与流式渲染。
8. **多进程与稳定性**：HTTP 多核扩展用 `cluster` / PM2 / K8s 多副本，CPU 计算用 `worker_threads`；捕获 `uncaughtException` 后必须日志上报并走优雅关闭重启。
9. **排查内存泄漏**：监控 `heapUsed` 趋势，用 `--inspect` 拍 3 次堆快照对比 Retainers 引用链，警惕无界内存缓存、未解绑监听器和闭包持大对象。
