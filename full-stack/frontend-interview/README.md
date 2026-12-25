# 前端面试题库（中高级 · 2026）

> **全库统计**：18 个核心模块，共 **459 题**（含 **206 道 `★` 高频必背题**）。
> 每题均包含：**答案要点（口述版，30 秒~2 分钟）+ 精简关键代码 + 面试官追问点**，每个模块文末附**速记清单**。
> 距离面试还有 **4~5 天**，建议优先刷完所有 `★` 高频题，再按薄弱环节补充非 `★` 题。

## 📚 模块目录

| # | 模块 | 文件 | 总题数 | ★ 高频 | 优先级 |
|---|---|---|---:|---:|---|
| 1 | JavaScript 核心与手写题 | [01-javascript.md](./01-javascript.md) | 40 | 17 | 🔥🔥🔥 |
| 2 | TypeScript 面试题库 | [02-typescript.md](./02-typescript.md) | 25 | 12 | 🔥🔥 |
| 3 | CSS 与样式工程化面试题库 | [03-css.md](./03-css.md) | 30 | 12 | 🔥🔥 |
| 4 | Vue 面试题库（Vue 3.4 / 3.5 主线） | [04-vue.md](./04-vue.md) | 35 | 15 | 🔥🔥🔥 |
| 5 | React 面试题库（React 18 / 19） | [05-react.md](./05-react.md) | 35 | 15 | 🔥🔥🔥 |
| 6 | 前端工程化 | [06-engineering.md](./06-engineering.md) | 30 | 16 | 🔥🔥🔥 |
| 7 | 前端安全与认证授权面试题库 | [07-security.md](./07-security.md) | 20 | 8 | 🔥🔥 |
| 8 | 浏览器原理 | [08-browser.md](./08-browser.md) | 30 | 13 | 🔥🔥🔥 |
| 9 | 计算机网络与 HTTP 协议面试题库 | [09-network.md](./09-network.md) | 25 | 10 | 🔥🔥 |
| 10 | 性能优化与监控 | [10-performance.md](./10-performance.md) | 25 | 13 | 🔥🔥🔥 |
| 11 | 小程序 & uni-app | [11-uniapp-miniprogram.md](./11-uniapp-miniprogram.md) | 26 | 12 | 🔥🔥 |
| 12 | 微前端 & qiankun | [12-qiankun.md](./12-qiankun.md) | 20 | 8 | 🔥🔥 |
| 13 | Node.js & BFF | [13-nodejs-bff.md](./13-nodejs-bff.md) | 20 | 9 | 🔥 |
| 14 | AI 与大模型 | [14-ai.md](./14-ai.md) | 26 | 14 | 🔥🔥 |
| 15 | 前端测试 | [15-testing.md](./15-testing.md) | 15 | 6 | 🔥 |
| 16 | 算法与数据结构 | [16-algorithm.md](./16-algorithm.md) | 27 | 12 | 🔥🔥 |
| 17 | 系统设计与高频业务场景 | [17-system-design.md](./17-system-design.md) | 15 | 6 | 🔥🔥🔥 |
| 18 | 项目深挖与软技能面试指南 | [18-project-softskills.md](./18-project-softskills.md) | 15 | 8 | 🔥🔥🔥 |
| — | **合计** | **18 个模块** | **459** | **206** | — |

---

## 🗓️ 5 天冲刺计划

> **原则：先 `★` 后非 `★`；先口述后看答案。** 每题盖住答案先用自己的话讲一遍，再对照要点补漏。每天睡前留 30 分钟复盘当天卡壳的题。

| 天 | 上午（3h） | 下午（3h） | 晚上（2h） |
|---|---|---|---|
| **Day 1** 基础与手写 | JS ★ 原理（事件循环、闭包、原型、Promise、ESM/CJS、GC） | JS 手写题（亲手敲：防抖节流、深拷贝、Promise.all、并发控制、发布订阅） | TS ★（type/interface、泛型、条件/infer、工具类型）+ 写好自我介绍（18 模块） |
| **Day 2** 核心框架 | Vue ★（Proxy 响应式、diff+LIS、编译优化、通信、Pinia/Router 权限） | React ★（Fiber、Hooks 链表、闭包陷阱、并发、React 19 Actions/use） | Vue vs React 对比 + CSS ★（BFC、Flex、居中、合成层、适配、1px） |
| **Day 3** 底层与工程 | 浏览器 ★（URL 全过程、渲染、强/协商缓存）+ 网络 ★（HTTP2/3、HTTPS、跨域） | 工程化 ★（Webpack 流程、loader/plugin、Tree Shaking、Vite 原理、pnpm） | 安全 ★（XSS/CSRF/CSP/JWT 双 Token 无感刷新） |
| **Day 4** 专项与项目 | 性能优化 ★ + 监控 SDK；场景设计 ★（大文件上传、权限、请求封装、虚拟列表） | uni-app/小程序 ★ + qiankun ★（沙箱、样式隔离、Vite 接入与坑） | AI ★（SSE 流式解析代码、RAG、MCP、AI 提效）+ **打磨 2 个项目 STAR 稿** |
| **Day 5** 查漏与模拟 | 算法 ★ 高频 12 题过思路与代码 + Node/BFF ★ + 测试 ★ | **全真模拟面试**：计时口述自我介绍 + 项目深挖 + 随机抽 20 道 ★ | 只看各模块末尾「本模块速记清单」，早睡保持状态 |

### 面试前一晚 1 小时速览
1. 快速过一遍每个模块末尾的 **本模块速记清单**
2. 默讲一遍 **1 分钟 / 3 分钟自我介绍** 与 **2 个核心项目 STAR 稿**
3. 挑好 **3 个反问面试官的问题**（见 [18-project-softskills.md](./18-project-softskills.md) 第 15 题）

---

## ⭐ 全部 206 道 `★` 高频必背速查清单（可打卡自测）

<details>
<summary><strong>1. JavaScript 核心与手写题（★ 17 题）</strong></summary>

- [ ] 1. JavaScript 有哪些数据类型？如何准确判断数据类型？
- [ ] 3. 谈谈执行上下文、作用域链与词法作用域
- [ ] 4. 什么是闭包？底层原理、应用场景与内存泄漏风险是什么？
- [ ] 7. `this` 的绑定规则与优先级？箭头函数的 `this` 有什么特点？
- [ ] 8. 讲讲原型、原型链与 `constructor` 的关系
- [ ] 12. 详述浏览器与 Node.js 的 Event Loop（含经典输出顺序题）
- [ ] 13. Promise 的底层原理、状态流转与常见坑点
- [ ] 14. `async/await` 的执行原理是什么？如何优雅处理并发与错误？
- [ ] 18. ES Module（ESM）与 CommonJS（CJS）的核心差异及循环依赖处理
- [ ] 21. V8 垃圾回收机制与常见内存泄漏场景
- [ ] 25. 手写防抖（Debounce，支持 `immediate` 与 `cancel`）
- [ ] 26. 手写节流（Throttle，时间戳 + 定时器结合）
- [ ] 27. 手写深拷贝（Deep Clone，支持循环引用/Date/RegExp/Map/Set）
- [ ] 28. 手写 `call`、`apply` 和 `bind`
- [ ] 31. 手写简版 Promise（支持异步与链式 `then`）
- [ ] 32. 手写 `Promise.all`、`Promise.race` 与 `Promise.allSettled`
- [ ] 37. 手写异步并发控制（`Scheduler` / `limitPool`）

👉 [查看完整答案](./01-javascript.md)
</details>
<details>
<summary><strong>2. TypeScript 面试题库（★ 12 题）</strong></summary>

- [ ] 1. TypeScript 的核心价值与编译原理是什么？
- [ ] 2. `type` 和 `interface` 的区别是什么？实际项目如何选型？
- [ ] 3. `any`、`unknown`、`never`、`void` 的区别与适用场景？
- [ ] 4. 类型守卫与类型收窄有哪些方式？
- [ ] 7. 泛型与泛型约束（`extends` / `keyof`）的核心用法是什么？
- [ ] 8. 条件类型、`infer` 关键字与分布式条件类型如何工作？
- [ ] 11. TS 常用内置工具类型的原理解析与手写实现
- [ ] 13. 高频类型体操：`DeepPartial` / `DeepReadonly` / `UnionToIntersection` / `PromiseType`
- [ ] 14. TS 的结构化类型系统与类型兼容性（协变、逆变、双变）如何理解？
- [ ] 18. `tsconfig.json` 中最关键的编译配置有哪些？
- [ ] 21. Vue 3（3.5+）中的 TypeScript 最佳实践有哪些？
- [ ] 22. React 18/19 中的 TypeScript 最佳实践有哪些？

👉 [查看完整答案](./02-typescript.md)
</details>
<details>
<summary><strong>3. CSS 与样式工程化面试题库（★ 12 题）</strong></summary>

- [ ] 1. CSS 盒模型是什么？`content-box` 与 `border-box` 有何区别？
- [ ] 2. 什么是 BFC？如何触发？有哪些核心应用场景？
- [ ] 3. CSS 选择器权重（Specificity）如何计算？有哪些优先级陷阱？
- [ ] 4. Flex 布局核心属性有哪些？`flex: 1` / `flex: auto` / `flex: none` 完整含义是什么？
- [ ] 6. 水平垂直居中的 6 种经典方案如何对比？
- [ ] 7. `position` 定位有哪些值？`position: sticky` 失效的常见原因是什么？
- [ ] 8. 什么是层叠上下文与层叠顺序？为什么设了 `z-index: 9999` 还是被遮挡？
- [ ] 13. CSS 动画（`transition` / `animation` / `transform`）与 GPU 合成层优化原理是什么？
- [ ] 14. 重排（Reflow）与重绘（Repaint）的区别？`will-change` 与 `contain` 如何优化性能？
- [ ] 23. 主流 CSS 工程化方案如何对比？（CSS Modules / Vue scoped / CSS-in-JS / Tailwind CSS）
- [ ] 25. 移动端适配有哪些主流方案？（`viewport` / `rem + flexible` / `vw` / 媒体查询）
- [ ] 26. 移动端 1px 细线问题产生的原因是什么？有哪些经典解法？

👉 [查看完整答案](./03-css.md)
</details>
<details>
<summary><strong>4. Vue 面试题库（Vue 3.4 / 3.5 主线）（★ 15 题）</strong></summary>

- [ ] 2. Vue 3（Proxy + Reflect）与 Vue 2（Object.defineProperty）响应式原理有何区别？
- [ ] 3. `ref` 与 `reactive` 的区别？为什么需要 `ref`？如何避免响应式丢失？
- [ ] 6. `computed` 的底层原理与缓存机制是什么？
- [ ] 7. `watch` 与 `watchEffect` 的区别？如何控制执行时机与清理副作用？
- [ ] 8. `nextTick` 的实现原理与 Vue 的异步更新队列机制？
- [ ] 9. 虚拟 DOM 的价值是什么？Vue 2 双端 Diff 与 Vue 3 快速 Diff（含 LIS）有何区别？
- [ ] 11. Vue 3 在编译阶段做了哪些核心优化？（PatchFlag、静态提升、事件缓存、Block Tree）
- [ ] 13. Composition API 与 Options API 的核心区别？`<script setup>` 的编译原理是什么？
- [ ] 14. Vue 3 生命周期全流程是怎样的？（含 Vue 2/3 对应与父子组件执行顺序）
- [ ] 15. Vue 3 组件通信有哪些方式？各自适用什么场景？
- [ ] 16. `v-model` 的实现原理是什么？多 `v-model` 与 Vue 3.4 `defineModel` 如何工作？
- [ ] 19. `<KeepAlive>` 的实现原理是什么？（LRU 缓存策略、生命周期与陷阱）
- [ ] 24. Pinia 与 Vuex 的核心差异是什么？Setup Store 与持久化如何实现？
- [ ] 26. Vue Router 的底层原理是什么？Hash 模式与 History 模式有何区别及部署 404 如何解决？
- [ ] 30. Vue 3 实战中有哪些系统性的性能优化手段？

👉 [查看完整答案](./04-vue.md)
</details>
<details>
<summary><strong>5. React 面试题库（React 18 / 19）（★ 15 题）</strong></summary>

- [ ] 2. 什么是 Fiber 架构？为什么需要 Fiber？双缓存机制与节点结构如何设计？
- [ ] 3. React 的 Render 阶段与 Commit 阶段分别做什么？为什么 Commit 阶段不可中断？
- [ ] 4. React Scheduler 调度器如何实现时间切片？为什么用 `MessageChannel`？Lane 优先级模型是什么？
- [ ] 5. React Diff 算法的三大策略是什么？单节点与多节点 Diff 流程及 `key` 的作用？
- [ ] 8. Hooks 的底层原理是什么？为什么不能写在条件判断或循环中？
- [ ] 9. `useState` 的更新是同步还是异步？React 18 自动批处理与 `flushSync` 是什么？
- [ ] 10. `useEffect`、`useLayoutEffect` 与 `useInsertionEffect` 的执行时机与场景区别？
- [ ] 11. 什么是 Hooks 闭包陷阱（Stale Closure）？如何产生以及有哪些解决方案？
- [ ] 13. `React.memo`、`useMemo`、`useCallback` 的原理、正确使用时机与误用代价？
- [ ] 19. React 18 并发渲染的核心思想是什么？`useTransition` 与 `useDeferredValue` 有什么区别？
- [ ] 22. React 19 Actions 是什么？`useActionState`、`useFormStatus`、`useOptimistic` 如何协作？
- [ ] 26. 什么是 RSC（React Server Components）？它与 SSR 有何区别？`'use client'` 边界如何划分？
- [ ] 27. React 状态管理方案如何选型？Redux Toolkit vs Zustand vs Jotai vs TanStack Query 对比。
- [ ] 31. React 性能优化全景清单：如何系统性地定位与解决性能瓶颈？
- [ ] 35. Vue 3.5 vs React 18/19 深度对比：原理、心智模型与技术选型。

👉 [查看完整答案](./05-react.md)
</details>
<details>
<summary><strong>6. 前端工程化（★ 16 题）</strong></summary>

- [ ] 1. 谈谈你对前端工程化的理解
- [ ] 2. CommonJS 与 ES Module 的区别
- [ ] 3. Webpack 的构建流程
- [ ] 4. loader 和 plugin 的区别（手写示例）
- [ ] 6. HMR 热更新原理
- [ ] 7. Tree Shaking 原理与失效场景
- [ ] 9. 代码分割与 splitChunks 配置
- [ ] 10. hash、chunkhash、contenthash 的区别
- [ ] 11. 如何优化 Webpack 构建速度
- [ ] 14. Vite 的原理：为什么开发环境这么快
- [ ] 16. Vite 与 Webpack 的对比
- [ ] 18. Babel 的原理，手写一个简单插件
- [ ] 21. npm / yarn / pnpm 的区别（幽灵依赖、硬链接）
- [ ] 26. ESLint / Prettier / Stylelint / Husky / lint-staged / commitlint 如何配合
- [ ] 29. 前端部署的缓存策略
- [ ] 30. source map 在线上如何处理

👉 [查看完整答案](./06-engineering.md)
</details>
<details>
<summary><strong>7. 前端安全与认证授权面试题库（★ 8 题）</strong></summary>

- [ ] 1. XSS 攻击的原理、分类及全链路防御方案？
- [ ] 2. CSRF 攻击的原理是什么？如何系统防御？
- [ ] 3. 什么是 CSP（内容安全策略）？如何配置及核心作用？
- [ ] 7. Cookie 的安全属性有哪些？SameSite 的三种取值有什么区别？
- [ ] 8. JWT 的结构、原理、优缺点是什么？应该存放在 localStorage 还是 HttpOnly Cookie？
- [ ] 9. 如何设计双 Token 无感刷新机制？并发请求过期时如何处理？
- [ ] 10. OAuth 2.0 授权码模式与 PKCE 的流程是什么？为什么隐式流（Implicit Flow）被废弃？
- [ ] 12. CORS 配置有哪些常见安全陷阱？

👉 [查看完整答案](./07-security.md)
</details>
<details>
<summary><strong>8. 浏览器原理（★ 13 题）</strong></summary>

- [ ] 1. 从输入 URL 到页面展示发生了什么？
- [ ] 3. 浏览器渲染流程（DOM / CSSOM / Layout / Paint / Composite）
- [ ] 4. 重排（Reflow）与重绘（Repaint）的区别与优化
- [ ] 6. JS 和 CSS 是否会阻塞 DOM 解析与渲染？
- [ ] 7. script 的 defer 与 async 区别？preload / prefetch 又是什么？
- [ ] 8. 强缓存与协商缓存的区别
- [ ] 12. 浏览器缓存的完整决策流程
- [ ] 14. 实际项目中如何设计缓存策略？
- [ ] 17. Cookie / localStorage / sessionStorage / IndexedDB / Cache API 对比
- [ ] 19. DOM 事件流：捕获、目标、冒泡与事件阻止
- [ ] 22. 什么是同源策略？Same-Origin 与 Same-Site 有何区别？
- [ ] 24. V8 垃圾回收机制（分代回收）
- [ ] 26. requestAnimationFrame 与 requestIdleCallback 的区别

👉 [查看完整答案](./08-browser.md)
</details>
<details>
<summary><strong>9. 计算机网络与 HTTP 协议面试题库（★ 10 题）</strong></summary>

- [ ] 2. TCP 三次握手与四次挥手的过程是什么？为什么握手是三次、挥手是四次？TIME_WAIT 的作用是什么？
- [ ] 5. 从 HTTP/1.0、1.1 到 HTTP/2、HTTP/3 的核心演进是什么？解决了哪些痛点？
- [ ] 6. HTTPS 的加密原理是什么？TLS 1.2 与 TLS 1.3 握手流程有什么区别？
- [ ] 8. 常见 HTTP 状态码有哪些？301/302/307/308、401/403、502/503/504 有什么区别？
- [ ] 12. 浏览器同源策略与跨域产生的原因是什么？主流跨域解决方案如何选型？
- [ ] 13. CORS 的简单请求与预检请求（OPTIONS）触发条件是什么？如何通过 Access-Control-Max-Age 优化？
- [ ] 15. WebSocket 的协议原理是什么？如何实现稳定的心跳保活与断线重连机制？
- [ ] 16. SSE、WebSocket、短轮询与长轮询有什么区别？AI 流式输出为何多用 SSE？
- [ ] 17. 从输入域名到拿到 IP：DNS 解析的完整流程是什么？如何利用 dns-prefetch 优化？
- [ ] 20. Axios 的核心原理是什么？企业级二次封装通常包含哪些要点？

👉 [查看完整答案](./09-network.md)
</details>
<details>
<summary><strong>10. 性能优化与监控（★ 13 题）</strong></summary>

- [ ] 1. 常见的 Web 性能指标有哪些？Core Web Vitals 是什么？
- [ ] 2. INP 是什么？为什么替代了 FID？如何优化 INP？
- [ ] 4. 如何测量页面性能？Lighthouse、Performance API、web-vitals 怎么用？
- [ ] 5. 首屏优化你会从哪些方面入手？（全链路）
- [ ] 6. 页面白屏的原因有哪些？如何排查？
- [ ] 7. preload、prefetch、preconnect、dns-prefetch 的区别？
- [ ] 9. 代码分割与路由懒加载如何实现？原理是什么？
- [ ] 13. 长列表如何优化？虚拟滚动原理与定高/不定高实现
- [ ] 14. 一次性渲染十万条数据，如何不卡顿？（时间分片）
- [ ] 20. 前端常见的内存泄漏场景有哪些？
- [ ] 22. 如何设计一个前端性能监控 SDK？
- [ ] 23. 前端错误监控如何实现？如何通过 Source Map 还原错误？
- [ ] 25. 面试中如何有说服力地讲一个性能优化实战案例？

👉 [查看完整答案](./10-performance.md)
</details>
<details>
<summary><strong>11. 小程序 & uni-app（★ 12 题）</strong></summary>

- [ ] 1. 小程序双线程架构是怎样的？为什么这样设计？
- [ ] 2. setData 的原理是什么？如何优化？
- [ ] 3. 小程序 App / Page / Component 的生命周期及执行顺序
- [ ] 4. 页面栈与路由 API 的区别
- [ ] 7. 分包加载与分包预下载
- [ ] 9. 小程序性能优化思路
- [ ] 11. 小程序登录流程（wx.login、code2Session、unionid）
- [ ] 13. 小程序支付流程
- [ ] 15. 请求封装与 token 无感刷新
- [ ] 17. uni-app 的原理：Vue 是如何编译运行到各端的？
- [ ] 18. 条件编译怎么用？
- [ ] 25. 自定义导航栏如何适配状态栏和胶囊按钮？

👉 [查看完整答案](./11-uniapp-miniprogram.md)
</details>
<details>
<summary><strong>12. 微前端 & qiankun（★ 8 题）</strong></summary>

- [ ] 1. 什么是微前端？解决了哪些核心痛点？
- [ ] 3. 主流微前端方案深度对比（iframe / qiankun / Module Federation / wujie / micro-app）
- [ ] 5. qiankun 的核心原理与加载渲染流程
- [ ] 6. qiankun 的三种 JS 沙箱（Snapshot / Legacy / Proxy）实现与对比
- [ ] 7. qiankun 的 CSS 样式隔离方案及痛点
- [ ] 8. 主子应用之间有哪些通信方案？
- [ ] 9. 子应用接入 qiankun 需要做哪些改造？
- [ ] 10. Vite 子应用接入 qiankun 有哪些问题？如何解决？

👉 [查看完整答案](./12-qiankun.md)
</details>
<details>
<summary><strong>13. Node.js & BFF（★ 9 题）</strong></summary>

- [ ] 1. Node.js 的核心特点是什么？适用和不适用的场景有哪些？
- [ ] 2. Node.js 事件循环（Event Loop）六个阶段及与浏览器的核心差异
- [ ] 3. `process.nextTick`、`setImmediate` 与 `setTimeout(fn, 0)` 的执行顺序
- [ ] 4. CommonJS 模块加载机制、require 缓存与循环依赖处理
- [ ] 6. Buffer 与 Stream 流是什么？背压（Backpressure）与 `pipe` 的原理
- [ ] 8. Express vs Koa 深度对比
- [ ] 9. Koa 洋葱模型原理（附手写 `compose` 完整代码）
- [ ] 11. 什么是 BFF（Backend for Frontend）？在前端架构中的价值与弊端
- [ ] 13. SSR 服务端渲染原理与 Next.js / Nuxt 架构要点

👉 [查看完整答案](./13-nodejs-bff.md)
</details>
<details>
<summary><strong>14. AI 与大模型（★ 14 题）</strong></summary>

- [ ] 1. 用通俗的话解释大模型（LLM）的工作原理
- [ ] 2. 什么是 Token？上下文窗口是什么？
- [ ] 4. Prompt 工程有哪些常用技巧？
- [ ] 5. 什么是幻觉？如何缓解？
- [ ] 7. 讲一下 RAG 的完整流程（切片、召回、重排）
- [ ] 8. Function Calling / Tool Use 的原理是什么？
- [ ] 10. MCP 协议是什么？和 Function Calling 有什么区别？
- [ ] 12. 如何用 fetch + ReadableStream 解析 SSE 流式响应？
- [ ] 13. 为什么 AI 对话常用 fetch 而不是 EventSource？
- [ ] 15. 流式 Markdown 增量渲染与代码高亮如何做？如何防 XSS？
- [ ] 16. 如何实现请求中断（停止生成）与重新生成？
- [ ] 19. 前端如何安全调用大模型？为什么 API Key 不能放前端？
- [ ] 22. 你如何在研发中使用 Cursor / Copilot / Claude Code 等 AI 工具？
- [ ] 24. AI 生成的代码如何 review 与把控质量？

👉 [查看完整答案](./14-ai.md)
</details>
<details>
<summary><strong>15. 前端测试（★ 6 题）</strong></summary>

- [ ] 1. 测试金字塔与前端测试分类（单元测试、集成测试、E2E 测试）
- [ ] 3. 测试覆盖率指标有哪些？如何理性看待覆盖率？
- [ ] 5. Vitest 与 Jest 的核心差异与选型
- [ ] 6. 单元测试中的 Mock 技巧（Spy / Mock / Fake Timers / 模块 Mock）
- [ ] 8. Testing Library 的核心理念，React Testing Library 与 Vue Test Utils 实践
- [ ] 11. Playwright 与 Cypress 的原理对比与选型

👉 [查看完整答案](./15-testing.md)
</details>
<details>
<summary><strong>16. 算法与数据结构（★ 12 题）</strong></summary>

- [ ] 1. 两数之和（Two Sum）
- [ ] 2. 三数之和（3Sum）
- [ ] 4. 无重复字符的最长子串（滑动窗口）
- [ ] 6. 有效的括号（Valid Parentheses）
- [ ] 8. 反转链表（迭代 + 递归）
- [ ] 9. 环形链表与入环节点（快慢指针）
- [ ] 11. LRU 缓存（双向链表 + 哈希表 / Map 解法）
- [ ] 13. 二叉树层序遍历（BFS）
- [ ] 19. 最大子数组和（Kadane 算法）
- [ ] 21. 最长递增子序列（LIS，附 O(n log n) 二分贪心优化）
- [ ] 23. 二分查找（基础版 + 左右边界）
- [ ] 25. 扁平数组转树（O(n) Map 解法）

👉 [查看完整答案](./16-algorithm.md)
</details>
<details>
<summary><strong>17. 系统设计与高频业务场景（★ 6 题）</strong></summary>

- [ ] 1. 大文件分片上传、断点续传与秒传
- [ ] 2. 前端权限系统设计
- [ ] 3. 通用请求层封装设计
- [ ] 4. 企业级组件库设计
- [ ] 5. 长列表无限滚动与不定高虚拟列表设计
- [ ] 6. 前端埋点与全链路监控系统

👉 [查看完整答案](./17-system-design.md)
</details>
<details>
<summary><strong>18. 项目深挖与软技能面试指南（★ 8 题）</strong></summary>

- [ ] 1. 自我介绍模板（1 分钟简洁版 & 3 分钟重点版）
- [ ] 2. 项目介绍 STAR 法则模板与高分示例
- [ ] 3. 如何提炼项目亮点与量化指标
- [ ] 4. 「你项目中遇到的最大难点是什么？」回答框架与 3 个高频方向
- [ ] 5. 「你遇到的最棘手的线上 Bug 是怎么排查解决的？」排查方法论与示例
- [ ] 6. 「你做过最有成就感的事 / 推动过什么技术改进？」
- [ ] 7. 技术选型怎么讲（如何体现架构思维而非随大流）
- [ ] 15. 反问环节高分问题清单

👉 [查看完整答案](./18-project-softskills.md)
</details>

---

## 💡 面试高分答题技巧
- **总-分-总结构**：先给一句话结论，再分 2~4 点讲原理，最后补一句实战经验或权衡取舍。
- **主动埋钩子**：答完八股顺带提一句“我在 XX 项目中用这个解决了 YY 问题”，把面试官引导到你最擅长的领域。
- **不会不硬编**：遇到盲区可以答“这块我没在生产深入踩过，但从原理上推测可能是……，面试后我再去验证下”。
- **项目带数据**：性能与工程化优化尽量量化（如 LCP 3.2s → 1.4s、主包体积减少 42%、构建耗时从 90s 降到 18s）。
