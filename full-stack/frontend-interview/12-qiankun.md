# 微前端 & qiankun

覆盖微前端核心价值与取舍、主流微前端方案对比、single-spa 与 qiankun 底层原理（HTML Entry、三种 JS 沙箱、CSS 样式隔离）、主子应用通信与改造接入、Vite 子应用适配、路由匹配、预加载与依赖共享、高频实战踩坑及 Nginx 部署方案。

**目录**

- 一、微前端概念与方案选型
  - ★ 1. 什么是微前端？解决了哪些核心痛点？
  - 2. 什么场景不适合使用微前端？（成本与权衡）
  - ★ 3. 主流微前端方案深度对比（iframe / qiankun / Module Federation / wujie / micro-app）
- 二、single-spa 与 qiankun 核心原理
  - 4. single-spa 的核心原理是什么？
  - ★ 5. qiankun 的核心原理与加载渲染流程
  - ★ 6. qiankun 的三种 JS 沙箱（Snapshot / Legacy / Proxy）实现与对比
  - ★ 7. qiankun 的 CSS 样式隔离方案及痛点
- 三、应用接入、通信与路由
  - ★ 8. 主子应用之间有哪些通信方案？
  - ★ 9. 子应用接入 qiankun 需要做哪些改造？
  - ★ 10. Vite 子应用接入 qiankun 有哪些问题？如何解决？
  - 11. 路由模式匹配与 activeRule 配置（主子 Hash / History 组合的坑）
  - 12. 子应用如何兼顾独立运行与嵌入运行？
- 四、性能优化与工程实战
  - 13. qiankun 预加载策略（prefetch）原理与优化
  - 14. 主子应用公共依赖共享怎么做？
  - 15. 弹窗 / Tooltip 挂载到 body 导致样式丢失怎么解决？
  - 16. 子应用字体、图片等静态资源 404 的原因与排查
  - 17. 子应用卸载后内存泄漏与全局副作用未清理怎么处理？
  - 18. 多子应用保活（keep-alive / 多实例共存）如何实现？
  - 19. qiankun 微前端的构建与 Nginx 部署方案
  - 20. 微前端工程演进与现状简述

---

## 一、微前端概念与方案选型

### ★ 1. 什么是微前端？解决了哪些核心痛点？

**答案要点：**
1. **定义**：将后端微服务的理念引入前端，把一个庞大的巨石前端应用拆分为多个**技术栈无关、独立开发、独立构建、独立部署、运行时动态集成**的小型子应用，由一个基座（主应用）统一编排路由、菜单、鉴权与通信。
2. **解决的核心痛点**：
   - **巨石应用构建与维护缓慢**：几十万行代码、几百个页面放在同一个仓库，启动和打包动辄几分钟，牵一发而动全身；
   - **多团队协作冲突**：多个业务线改同一套代码，频繁合并冲突、互相阻塞发版节奏；
   - **历史系统渐进式重构**：老项目（如 Vue 2 / jQuery / Angular）体量太大无法一刀切重写，可通过微前端让新模块用 Vue 3 / React 接入，逐步替换旧模块；
   - **多系统统一工作台整合**：企业中后台（ERP、CRM、OA）原本各自独立域名，需聚合到一个门户里统一登录态、侧边栏和体验。
3. **核心原则**：技术栈无关、独立开发部署、增量升级、状态与运行时隔离。

**追问点：**
- 微前端和 Monorepo 有什么区别？ → Monorepo 是**代码仓库管理方式**（多包同仓、共享依赖与工程配置），不一定拆分运行时部署；微前端是**运行时架构集成方案**，两者经常搭配使用（如基座和部分子应用用 Monorepo 管理，但各自独立构建上线）。

---

### 2. 什么场景不适合使用微前端？（成本与权衡）

**答案要点：**
1. **微前端不是银弹，引入它会带来显著隐性成本**：
   - **复杂度陡增**：沙箱边界、样式污染、弹窗挂载、路由同步、CORS 跨域、构建部署链路排查难度远高于单体应用；
   - **性能损耗**：多个子应用各自携带框架运行时（如同时加载 Vue 2 + Vue 3 + React），首屏和切换子应用时网络下载、JS 解析和内存占用都会上升；
   - **体验割裂风险**：不同团队 UI 组件库版本、设计规范不统一，容易做成“缝合怪”。
2. **不适合使用微前端的典型场景**：
   - **小型团队或中小型项目**：开发人数不到 10 人、模块耦合紧密，用单体 + 路由懒加载 + Monorepo 拆包更高效；
   - **强 C 端极致首屏与 SEO 场景**：如电商首页、内容落地页，对首屏耗时和体积极度敏感，微前端运行时开销得不偿失；
   - **高度耦合的单一业务闭环**：子模块间需要频繁深度共享复杂状态和 DOM 交互，拆分反而增加通信和联调成本；
   - **仅为了“复用几个组件”**：跨项目共享组件更适合发 npm 包或用 Module Federation，没必要上完整的微前端基座。

**追问点：**
- 如果只是构建慢，一定要上微前端吗？ → 不一定。优先考虑升级构建工具（Vite / Rspack / Rolldown）、按需编译、拆 Monorepo 包和 CI 缓存，确认是**组织拆分与独立发布诉求**时再引入微前端。

---

### ★ 3. 主流微前端方案深度对比（iframe / qiankun / Module Federation / wujie / micro-app）

**答案要点：**

| 方案 | 核心原理 | 隔离性（JS / CSS） | 接入改造 | 核心优势 | 主要缺点 |
| --- | --- | --- | --- | --- | --- |
| **iframe** | 浏览器原生文档隔离 | 天然最强（原生沙箱） | 几乎零改造 | 最稳定、兼容性最好、无污染 | 路由刷新丢失、弹窗局限在框内无法全屏居中、内存开销大、通信繁琐 |
| **qiankun** | single-spa + `import-html-entry` + Proxy 沙箱 | JS Proxy 沙箱；CSS 可选 Shadow DOM 或前缀重写 | 中等（需导出生命周期、改 UMD、配 `publicPath`、CORS） | 生态成熟、中后台案例最多、文档完善 | 对 Vite/ESM 原生支持差、严格 CSS 隔离下弹窗挂载 body 坑多、保活弱 |
| **Module Federation** | Webpack 5 / Rspack / Vite 插件级模块联邦，构建期暴露与运行时加载远程模块 | **无内置沙箱**（共享同一执行环境） | 需统一或兼容构建工具配置 | 去中心化、**公共依赖共享最优雅**、粒度可细到组件级 | 无 JS/CSS 隔离、强绑定构建工具能力、跨大版本框架混用需额外处理 |
| **wujie（无界）** | **WebComponent（Shadow DOM）渲染 DOM + 隐藏 iframe 运行 JS** | 极强（iframe 天然隔离 JS，Shadow DOM 隔离 CSS） | 极低（几乎零改造，支持 Vite） | 天然支持保活（keep-alive）、多应用共存、Vite 友好、弹窗问题少 | 依赖浏览器 WebComponent/Proxy；部分 DOM/事件劫持仍有边缘兼容细节 |
| **micro-app** | 类 WebComponent 自定义元素 + HTML 解析 + JS 沙箱 + CSS 作用域重写 | 较强（支持 iframe 沙箱模式与 with 沙箱模式） | 极低（像写 `<micro-app>` 标签一样接入） | 使用直观、对 Vite 支持较好（iframe 沙箱模式）、支持保活 | 仍有一定沙箱代理兼容边界，社区规模略小于 qiankun |

**选型建议**：
1. 传统 Webpack 体系存量项目、追求最稳妥社区经验 → **qiankun**；
2. 大量 **Vite 子应用**、需要**多页签保活**或希望子应用几乎零改造 → **wujie** 或 **micro-app**；
3. 同技术栈（如全是 React 19 / Vue 3）追求**组件级共享与公共依赖极致复用** → **Module Federation**；
4. 集成**第三方不可控外部系统**且只需展示、无需深度融合弹窗/路由 → 直接用 **iframe**。

**追问点：**
- 无界（wujie）为什么把 JS 放 iframe 里却不会有传统 iframe 的弹窗和路由问题？ → 因为无界只在隐藏的同源空 iframe 里运行子应用 JS，同时把 iframe 内对 DOM 的读写劫持代理到主页面的 Shadow DOM 容器里，并同步路由到主应用 URL。

---

## 二、single-spa 与 qiankun 核心原理

### 4. single-spa 的核心原理是什么？

**答案要点：**
1. **定位**：微前端路由劫持与子应用生命周期调度器（qiankun 的底层底座）。
2. **核心三步**：
   - **应用注册（`registerApplication`）**：维护全局应用列表 `apps`，每个应用包含 `name`、`app`（加载函数）、`activeWhen`（路由激活规则）、`customProps`；
   - **路由劫持（`reroute`）**：重写 `window.history.pushState`、`replaceState` 并监听 `popstate`、`hashchange` 事件；每次 URL 变化时触发 `reroute()`，遍历所有应用对比 `activeWhen`，算出哪些需要卸载（`appsToUnmount`）、哪些需要加载（`appsToLoad`）、哪些需要挂载（`appsToMount`）；
   - **生命周期状态机调度**：按顺序串行/并行调用子应用导出的 `bootstrap`（首次初始化，只执行一次）→ `mount`（挂载渲染）→ `unmount`（卸载清理）。
3. **single-spa 的不足（为什么需要 qiankun）**：
   - 采用 **JS Entry**：要求把子应用打成单个 JS 或维护清单 manifest，部署发布时入口文件名带 hash 很难同步；
   - **没有 JS 沙箱和 CSS 样式隔离**，多应用全局变量和样式会互相污染；
   - 缺少开箱即用的预加载与全局通信封装。

**追问点：**
- `single-spa` 监听路由变化时，如何确保子应用自己的路由监听晚于基座调度执行？ → `single-spa` 会劫持 `window.addEventListener`，将子应用注册的 `popstate`/`hashchange` 监听器暂存起来，等自身完成应用卸载/挂载切换后再统一派发触发。

---

### ★ 5. qiankun 的核心原理与加载渲染流程

**答案要点：**
1. **架构组成**：qiankun 在 `single-spa` 的路由调度之上，补齐了微前端生产落地最关键的四块拼图：**HTML Entry、JS 沙箱、CSS 隔离、预加载与通信**。
2. **完整加载渲染流程**：
   - **注册与启动**：主应用调用 `registerMicroApps(apps)` 注册子应用配置并调用 `start(opts)`，内部委托给 `single-spa` 启动路由监听；
   - **HTML Entry 解析（`import-html-entry`）**：路由命中子应用 `activeRule` 后，qiankun 通过 `fetch` 拉取子应用的 `index.html` 字符串；用正则解析出其中的 `<script>`（内联脚本和外链 URL）、`<link rel="stylesheet">` 和 `<style>`，以及去掉脚本/样式后的纯 HTML 模板；
   - **样式与 DOM 挂载**：将外链 CSS 通过 `fetch` 拉取转为内联 `<style>`（按配置决定是否包进 Shadow DOM 或加作用域前缀），连同子应用 HTML 模板一起插入主应用指定的 `container`；
   - **沙箱内执行 JS**：为该子应用创建/激活 JS 沙箱（如 `ProxySandbox`），把拉取到的子应用 JS 代码包裹在 `(function(window, self, globalThis){ ... }).bind(sandbox.proxy)(sandbox.proxy, ...)` 中通过 `eval`/`new Function` 执行；
   - **提取生命周期并渲染**：从执行后的 UMD 导出对象（挂载在沙箱 `proxy` 上的最后一个新增属性或与包名匹配的属性）中拿到 `bootstrap / mount / unmount`，交给 `single-spa` 按序执行，完成子应用挂载；
   - **切走卸载**：路由离开时调用子应用 `unmount`，卸载沙箱并清理动态插入的 `<style>`/`<script>` 等副作用。

**追问点：**
- 为什么 HTML Entry 比 JS Entry 更适合真实业务？ → 子应用按正常 Web 项目构建即可，HTML 里天然记录了带内容 hash 的 JS/CSS 入口清单，子应用独立发版后主应用无需改动任何配置就能加载最新资源。
- `import-html-entry` 拿子应用导出生命周期的约定是什么？ → 依赖子应用打包为 UMD 格式并挂载到全局 `window[libraryName]`（实际上落在沙箱 proxy 上），qiankun 按 `libraryName` 或取最后一个新增全局属性来定位导出对象。

---

### ★ 6. qiankun 的三种 JS 沙箱（Snapshot / Legacy / Proxy）实现与对比

**答案要点：**

| 沙箱类型 | 核心原理 | 优点 | 缺点 | 适用场景 |
| --- | --- | --- | --- | --- |
| **SnapshotSandbox**（快照沙箱） | 激活时浅拷贝遍历记录 `window` 所有属性快照；失活时对比差异存入 `modifyPropsMap` 并还原 `window`；再次激活时恢复变更 | 兼容性最好，不依赖 `Proxy` | 每次切换遍历全量 `window` 属性性能差；**污染全局 `window`**，不支持多子应用同时运行 | 仅作不支持 `Proxy` 的老浏览器降级（如 IE） |
| **LegacySandbox**（单例代理沙箱） | 用 `Proxy` 代理 `window`，拦截 `set` 操作，用 3 个 Map 记录：新增属性、修改前的原值、当前修改后的值；卸载时按 Map 精准还原 `window` | 不需遍历全量 `window`，性能优于快照沙箱 | 写入仍直接落在真实 `window` 上，**同样不支持多子应用同时运行** | 单例模式（早期默认，现已基本被 ProxySandbox 替代） |
| **ProxySandbox**（多例代理沙箱） | 为每个子应用创建一个空对象 `fakeWindow`，用 `Proxy` 代理：`set` 只写到 `fakeWindow`，`get` 优先读 `fakeWindow` 再回退到真实 `window` | **完全不污染全局 `window`**，支持多个子应用同时挂载运行 | 需处理 `window` 原生方法 `this` 绑定（如 `alert`/`fetch` 必须绑定真实 `window`） | **现代默认推荐**（多实例与单实例均可用） |

**代码（简化版 ProxySandbox 核心实现）：**
```js
class SimpleProxySandbox {
  constructor() {
    this.active = false
    const fakeWindow = Object.create(null)
    const rawWindow = window

    this.proxy = new Proxy(fakeWindow, {
      set: (target, prop, value) => {
        if (this.active) target[prop] = value // 只写入子应用私有对象，不污染 rawWindow
        return true
      },
      get: (target, prop) => {
        if (prop === 'window' || prop === 'self' || prop === 'globalThis') {
          return this.proxy
        }
        if (prop in target) return target[prop]
        const value = rawWindow[prop]
        // 原生方法（如 fetch、addEventListener）调用时 this 必须指向真实 window
        return typeof value === 'function' && !value.prototype
          ? value.bind(rawWindow)
          : value
      },
    })
  }
  activate() { this.active = true }
  inactive() { this.active = false }
}
```

**追问点：**
- JS 沙箱能拦截哪些操作，拦截不了哪些？ → 通过包裹执行作用域（`with(window)` + 参数注入 `proxy`）能拦截对 `window.xxx` 和全局变量的读写；但像直接修改 `Object.prototype`、`document.body`、或未通过沙箱劫持的 `window.top` 仍可能逃逸。
- 子应用里动态创建 `<script>` 标签插入 `document.head` 怎么保证也在沙箱里跑？ → qiankun 劫持了 `document.head.appendChild` / `insertBefore` 等 DOM 方法，拦截动态脚本请求，拉取后同样放到沙箱环境中执行。

---

### ★ 7. qiankun 的 CSS 样式隔离方案及痛点

**答案要点：**
1. **默认状态（不开启隔离）**：主子应用共享全局样式表，仅靠子应用卸载时移除其 `<style>` 来避免**子应用之间**残留冲突，但**主应用与当前激活子应用之间**样式会互相覆盖。
2. **严格隔离：`sandbox: { strictStyleIsolation: true }`**
   - **原理**：使用浏览器原生 **Shadow DOM** 包裹子应用根节点（`container.attachShadow({ mode: 'open' })`），实现主子样式完全双向隔离。
   - **核心痛点**：UI 组件库（Element Plus / Ant Design）的 Modal、Drawer、Tooltip、Select 下拉框默认会 Teleport / Portal 挂载到主文档 `document.body` 下，**逃离了 Shadow DOM**，导致弹窗完全丢失样式、事件冒泡异常或主题变量失效。
3. **实验性隔离：`sandbox: { experimentalStyleIsolation: true }`**
   - **原理**：运行时解析子应用所有 CSS 规则，自动给选择器加上作用域属性前缀（如 `div[data-qiankun="sub-app"] .btn { ... }`），类似 Vue `scoped`。
   - **核心痛点**：同样对挂载到 `document.body` 的弹窗样式不生效（因为节点不在 `div[data-qiankun="sub-app"]` 内）；且无法阻止主应用的高优先级全局重置样式（如 `* { ... }`、`body { ... }`）向下渗透影响子应用；复杂 `@keyframes` 或 CSS 变量也偶发兼容问题。
4. **工程最佳实践（比运行时隔离更可靠）**：
   - **构建期命名空间前缀**：Ant Design 配置 `ConfigProvider prefixCls` + Less `ant-prefix`；Element Plus 配置 `el-config-provider namespace`；Tailwind 配置 `prefix`；
   - **CSS Modules / Vue Scoped** 约束业务样式；
   - 主应用谨慎写全局标签重置样式。

**追问点：**
- 既然 `strictStyleIsolation` 坑这么多，为什么不直接所有项目都用？ → 正是因为弹窗挂 `body`、字体 `@font-face` 在 Shadow DOM 内部分浏览器不生效等问题改造成本高，生产中更常见的是关闭严格隔离，改为 `experimentalStyleIsolation` + 组件库前缀 + 弹窗挂载容器改造的组合方案。

---

## 三、应用接入、通信与路由

### ★ 8. 主子应用之间有哪些通信方案？

**答案要点：**
1. **`initGlobalState`（qiankun 内置，适合轻量全局状态）**：
   - 主应用调用 `const actions = initGlobalState(initialState)` 创建全局状态池，并通过 `props` 传递给子应用；
   - 子应用在 `mount(props)` 中使用 `props.onGlobalStateChange((state, prev) => ...)` 监听，用 `props.setGlobalState(nextState)` 修改（注意 qiankun 限制只能修改一级属性，新增未声明的 key 会被忽略）。
2. **`props` 透传（最直接，推荐用于初始化与能力下发）**：
   - 注册子应用时通过 `props` 下发用户信息、token、主应用路由跳转方法、公共工具函数、事件总线实例等，单向清晰、耦合可控。
3. **发布订阅 / `CustomEvent`**：
   - 主应用挂载统一 EventBus（如 `mitt`）经 `props` 传给子应用，或利用原生 `window.dispatchEvent(new CustomEvent('app:event', { detail }))` 广播事件（子应用卸载时务必 `removeEventListener` 防泄漏）。
4. **URL 参数 / `localStorage` / Cookie**：
   - 适合跨应用页面跳转传参或持久化登录态（同源下共享存储）。
5. **共享状态库（Pinia / Redux / RxJS）**：
   - 主应用维护核心 Store，把只读 state 和有限 action 方法通过 `props` 暴露给子应用，避免子应用直接任意篡改主应用 Store 造成数据流混乱。

**追问点：**
- 为什么微前端中不建议主子应用深度共享复杂业务状态？ → 违背“高内聚、低耦合、独立部署”初衷；一旦主子强耦合在同一个全局 Store 数据结构上，改一个字段就会导致所有子应用一起联调发版。通信应仅限于**登录态、用户信息、主题/语言、跨应用导航、少量全局事件**。

---

### ★ 9. 子应用接入 qiankun 需要做哪些改造？

**答案要点：**
以最常见的 Webpack（Vue CLI / CRA / Webpack 5）子应用为例，共 **5 项核心改造**：
1. **导出三个生命周期钩子**：入口文件（`main.js`）导出 `bootstrap`、`mount`、`unmount`（均返回 Promise，可通过 `async` 实现）；`mount` 里将应用挂载到 `props.container.querySelector('#app')`（**不能直接写 `document.querySelector('#app')`**，防止与主应用节点冲突），`unmount` 里销毁实例并置空。
2. **动态设置 `publicPath`**：新建 `public-path.js` 放在入口最顶部引入，在嵌入态下将 `__webpack_public_path__ = window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__`，解决异步分包 chunk 和静态资源请求指向主应用域名导致 404 的问题。
3. **修改 Webpack 输出格式为 UMD**：配置 `output.library`、`output.libraryTarget: 'umd'`、`output.chunkLoadingGlobal`（Webpack 5，旧版为 `jsonpFunction`）避免多应用 chunk 加载函数名冲突。
4. **路由 `base` 适配**：History 模式下根据 `window.__POWERED_BY_QIANKUN__` 动态设置路由前缀（与主应用的 `activeRule` 保持一致）。
5. **开启跨域头 CORS**：因为主应用是通过 `fetch` 拉取子应用的 HTML 和静态资源，子应用开发服务器（`devServer.headers`）和生产 Nginx 都必须配置 `Access-Control-Allow-Origin`。

**代码：**
```js
// src/public-path.js（必须在 main.js 第一行导入）
if (window.__POWERED_BY_QIANKUN__) {
  // eslint-disable-next-line no-undef
  __webpack_public_path__ = window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__
}

// webpack.config.js 关键配置
module.exports = {
  output: {
    library: `${packageName}-[name]`,
    libraryTarget: 'umd',
    chunkLoadingGlobal: `webpackJsonp_${packageName}`,
  },
  devServer: {
    headers: { 'Access-Control-Allow-Origin': '*' },
  },
}
```

**追问点：**
- 为什么 `public-path.js` 必须放在入口文件第一行而不是写在 `main.js` 里面直接赋值？ → ES Module 的 `import` 会被静态提升，如果在 `main.js` 里先 import 了其他模块再赋值 `__webpack_public_path__`，部分动态引入逻辑可能已经先于赋值执行；单独抽成首个 import 文件可保证最先执行。

---

### ★ 10. Vite 子应用接入 qiankun 有哪些问题？如何解决？

**答案要点：**
1. **核心冲突原因**：
   - **原生 ESM vs UMD 协议冲突**：qiankun 底层 `import-html-entry` 期望通过 `eval` 在沙箱内执行 UMD 脚本并从 `window` 上读取生命周期；而 Vite 开发模式基于原生 `<script type="module">`（浏览器直接按模块图请求），`import` 语句无法直接在普通 `eval` 沙箱中执行；
   - **动态 `publicPath` 缺失**：Vite 没有 Webpack 的 `__webpack_public_path__`，静态资源与 HMR 路径在嵌入主应用时易解析成主应用域名；
   - **Vite HMR 与热更新脚本**：开发态 `@vite/client` 等模块会被 `import-html-entry` 解析失败。
2. **主流解决方案**：
   - **方案一（继续用 qiankun）：引入 `vite-plugin-qiankun`**
     - 原理：开发态绕过 qiankun 对 ESM 脚本的直接解析，通过插件改写入口并调用 `renderWithQiankun` 手动把生命周期挂到全局变量；生产构建时将资源路径和导出兼容处理。
     - 局限：开发态下相当于**脱离了 qiankun 的 JS 沙箱**（全局变量会直接污染 `window`），且社区插件维护节奏需关注与新版 Vite（Vite 6/7）的兼容情况。
   - **方案二（推荐，架构选型层面）：改用原生支持 Vite/ESM 的微前端框架**
     - 如 **wujie（无界）** 或 **micro-app（开启 iframe 沙箱模式）**，由于子应用运行在同源 iframe 环境内，浏览器原生支持 `<script type="module">` 和 Vite HMR，几乎零改造即可丝滑接入。

**追问点：**
- 主应用用 Vite、子应用用 Webpack 可以接入 qiankun 吗？ → 可以！qiankun 的限制主要在**子应用**（因为需要被 `import-html-entry` 拉取解析）；主应用本身只负责运行 qiankun 调度器，使用 Vite 完全没有问题。

---

### 11. 路由模式匹配与 activeRule 配置（主子 Hash / History 组合的坑）

**答案要点：**
1. **`activeRule` 匹配原理**：既可以是路径前缀字符串（如 `'/app-vue'`，匹配 `/app-vue` 及 `/app-vue/xxx`），也可以是函数 `(location) => location.hash.startsWith('#/app-vue')`。
2. **四种主子路由组合避坑矩阵**：

| 主应用 | 子应用 | 是否推荐 | 注意事项与坑 |
| --- | --- | --- | --- |
| **History** | **History** | **最推荐** | 子应用路由 `base` 必须与 `activeRule` 一致；子应用静态资源需配完整域名或动态 `publicPath`；Nginx 需配 `try_files` |
| **History** | **Hash** | 可用 | 子应用需在挂载/跳转时注意不要冲掉主应用 pathname；`activeRule` 仍匹配主应用 pathname |
| **Hash** | **Hash** | 可用 | `activeRule` 必须写成函数判断 `location.hash`（如 `location.hash.startsWith('#/sub')`）；子应用路由前缀需包含 `#/sub` |
| **Hash** | **History** | **极不推荐** | 子应用调用 `history.pushState` 会改写主应用 pathname 并破坏 `#` 后内容，极易引发路由错乱和白屏 |

3. **高频坑**：
   - **跨子应用跳转**：子应用 A 内部路由实例只管自己前缀，不能用自己的 `router.push('/app-b/detail')`（会拼成 `/app-a/app-b/detail`）；应直接调 `window.history.pushState(null, '', '/app-b/detail')` 或调用主应用经 `props` 下发的导航方法；
   - **主子同时监听路由冲突**：Vue Router 4 的 `createWebHistory` 在切换子应用时偶尔触发重复匹配或 404，需确保主应用通配符 404 路由不会误吞已注册子应用的 `activeRule` 路径。

**追问点：**
- 如何在主应用里判断当前路由是进入子应用还是跳 404 页面？ → 在主应用路由守卫中检查路径是否命中任一子应用的 `activeRule`，命中则放行渲染微前端容器页，否则才重定向到 404。

---

### 12. 子应用如何兼顾独立运行与嵌入运行？

**答案要点：**
1. **核心判断标识**：qiankun 在加载子应用前会在沙箱全局注入 `window.__POWERED_BY_QIANKUN__ = true`。
2. **四处分支适配**：
   - **渲染入口**：非 qiankun 环境（`!window.__POWERED_BY_QIANKUN__`）直接调用 `render()` 挂载到自身的 `#app`；嵌入态则等 qiankun 触发 `mount(props)` 时再挂载到 `props.container.querySelector('#app')`；
   - **路由 `base`**：嵌入态使用 `/sub-app`，独立运行使用 `/`；
   - **布局壳子（菜单/顶栏）**：独立运行时显示自己的 Header/Sidebar 方便调试，嵌入主应用时隐藏自身壳子避免“双菜单套娃”；
   - **登录鉴权与数据源**：嵌入态优先使用主应用 `props` 下发的 token/用户信息，独立运行时回退到自身的开发登录逻辑或 Mock token。

**代码：**
```js
let app = null
function render(props = {}) {
  const { container } = props
  app = createApp(App)
  app.use(createSubRouter(window.__POWERED_BY_QIANKUN__ ? '/sub-vue' : '/'))
  app.mount(container ? container.querySelector('#app') : '#app')
}

// 独立运行直接渲染
if (!window.__POWERED_BY_QIANKUN__) {
  render()
}

export async function bootstrap() {}
export async function mount(props) { render(props) }
export async function unmount() {
  app?.unmount()
  app = null
}
```

**追问点：**
- 为什么要求子应用必须能独立运行？ → 一是便于各业务团队本地独立开发、调试和单测，不用每次把基座和所有其他子应用全跑起来；二是紧急情况下某个子应用可以脱离基座直接作为独立站点对外提供服务。

---

## 四、性能优化与工程实战

### 13. qiankun 预加载策略（prefetch）原理与优化

**答案要点：**
1. **核心原理**：利用浏览器空闲时间（`requestIdleCallback`），提前通过 `import-html-entry` 的 `fetch` 拉取子应用的 HTML、JS、CSS 并缓存到内存/浏览器缓存中，**只下载解析资源文本、不执行 JS 也不挂载 DOM**，从而显著缩短用户首次点击切换子应用时的白屏等待时间。
2. **`start({ prefetch })` 的四种配置**：
   - `true`（默认）：第一个子应用挂载完成后，预加载其余所有子应用的静态资源；
   - `'all'`：主应用 `start` 后立即预加载所有子应用（哪怕还没进入任何子应用）；
   - `string[]`（如 `['app-order', 'app-user']`）：仅预加载指定的高频子应用；
   - `(apps) => ({ criticalAppNames, minorAppsName })`：自定义函数，分优先级加载（核心应用立即预加载，次要应用等首个挂载完再空闲加载）；设为 `false` 则关闭。
3. **优化建议**：
   - 子应用数量多（如 10+ 个）时，切忌无脑用 `'all'` 或默认 `true`，否则会在首屏后占满带宽影响当前页面接口与图片加载；
   - 推荐结合用户权限菜单，用**函数形式只预加载当前角色有权访问且高频使用的前 2~3 个子应用**，并在弱网环境下关闭预加载。

**追问点：**
- 预加载会触发子应用的 `bootstrap` 或接口请求吗？ → 不会，预加载只做静态资源 `fetch` 与 HTML 解析缓存，不会执行子应用代码，直到路由真正命中才执行 JS 和生命周期。

---

### 14. 主子应用公共依赖共享怎么做？

**答案要点：**
1. **问题背景**：主应用和 5 个子应用都用 Vue 3 / React / Element Plus / lodash，如果各自打进 bundle，用户切换应用时会重复下载多份相同框架代码，浪费带宽与内存。
2. **主流共享方案**：
   - **方案一：`externals` + CDN / 主应用统一挂全局（最常用）**：
     - 主应用在 `index.html` 通过 `<script>` 引入公共 UMD 依赖（或将依赖挂载到 `window`），子应用打包配置 `externals`（如 `vue: 'Vue'`、`axios: 'axios'`）不打包这些库；
     - 沙箱查找时，子应用访问 `window.Vue` 会沿 `ProxySandbox` 回退到真实 `window.Vue` 实现复用。
   - **方案二：Webpack 5 Module Federation（最优雅）**：
     - 通过 `shared: { react: { singleton: true, requiredVersion: '^19.0.0' } }` 声明共享依赖，支持语义化版本协商，版本兼容时只加载一份，不兼容时自动回退各自版本。
   - **方案三：浏览器 Import Maps（ESM 生态）**：
     - 在主应用 HTML 定义 `<script type="importmap">`，将公共 ESM 依赖映射到同一 CDN 地址，由浏览器原生缓存复用。
3. **注意事项（别过度共享）**：
   - 公共依赖大版本必须严格对齐（如主应用 Vue 3.5、子应用 Vue 3.2 混用可能触发内部 API 不兼容）；
   - **独立部署权衡**：共享越多，子应用升级依赖时的耦合越重；通常只共享**变化极慢的基础库**（React/Vue 核心、axios、dayjs、echarts），UI 组件库和业务工具库谨慎共享。

**追问点：**
- 使用 `externals` 后，子应用独立运行找不到 `window.Vue` 怎么办？ → 在子应用自己的 `index.html` 中也加上对应的 `<script src="...">`（给标签加 `ignore` 属性，如 `<script src="..." ignore></script>`），`import-html-entry` 会忽略带 `ignore` 的脚本避免重复加载，而独立运行时则正常生效。

---

### 15. 弹窗 / Tooltip 挂载到 body 导致样式丢失怎么解决？

**答案要点：**
1. **根因**：开启 `strictStyleIsolation`（Shadow DOM）或 `experimentalStyleIsolation`（作用域前缀）后，子应用的 CSS 只对子应用根节点内部生效；而 Ant Design、Element Plus 的 Modal / Dialog / Select / Tooltip 默认通过 Portal / Teleport 渲染在主应用的 `document.body` 下，脱离了子应用容器范围，导致样式全部失效。
2. **四大解决方案**：
   - **方案一（组件库官方配置，最推荐）**：修改弹窗挂载点到子应用容器内——Ant Design 在根部包 `<ConfigProvider getPopupContainer={(node) => node?.parentNode || container}>`；Element Plus 给 Dialog/Popover 设置 `:teleported="false"` 或 `append-to` 指向子应用容器；
   - **方案二（放弃运行时强隔离，改用命名空间前缀）**：关闭 Shadow DOM / 实验性隔离，通过组件库 `prefixCls` / `namespace` 区分主子样式类名，这样挂载到 `body` 的弹窗依然能命中带子应用前缀的全局样式；
   - **方案三（动态样式挂载劫持）**：对确实必须挂到 `body` 的第三方弹窗，将其必需样式单独抽离或确保插入到 `document.head` 且带唯一类名；
   - **方案四（规避 `overflow: hidden` 裁剪）**：把弹窗挂回子应用容器内部时，需注意子应用外层不要设置会裁剪弹窗的 `overflow: hidden` 或创建意外的 `transform` 层叠上下文。

**追问点：**
- 为什么有时候把 Tooltip 改挂到父节点后位置偏移或被表格截断了？ → 因为父容器有 `overflow: hidden / auto` 滚动区；此时应把 `getPopupContainer` 统一挂到**子应用最外层根节点**（非滚动容器内部）而不是直接挂 `triggerNode.parentNode`。

---

### 16. 子应用字体、图片等静态资源 404 的原因与排查

**答案要点：**
1. **根本原因**：子应用运行在主应用的域名和路径下，如果子应用内的图片、字体、异步 chunk 使用了**相对路径**（如 `/assets/logo.png` 或 `./fonts/iconfont.woff2`），浏览器会按**主应用的当前 URL** 去拼接请求，导致 404。
2. **四大排查与解决手段**：
   - **Webpack `publicPath` 补齐**：确保入口第一行设置了 `__webpack_public_path__ = window.__INJECTED_PUBLIC_PATH_BY_QIANKUN__`，并在打包配置中为开发环境/生产环境指定带协议域名的完整 `publicPath`（如 `https://sub.example.com/`）；
   - **CSS 内的字体与背景图**：`__webpack_public_path__` 只对 JS 动态加载的 chunk 生效，**对已编译好的 CSS 里的 `url(...)` 无效**！解决方式：构建时把 CSS `publicPath` 写死为子应用线上绝对 URL/CDN 地址，或小图标/字体通过 Webpack 5 `asset/inline` 转 base64 内联；
   - **字体跨域（CORS）**：浏览器对 `@font-face` 强制校验跨域，即使地址对了，若子应用/CDN 服务器没返回 `Access-Control-Allow-Origin`，字体依然会加载失败；
   - **public 目录静态图片**：写在模板里硬编码 `<img src="/img/a.png">` 不经过打包器处理，需改为 `import` 引入或拼接子应用环境变量域名。

**追问点：**
- 为什么图片在开发环境正常，上线到生产环境就 404 了？ → 开发环境常把 `publicPath` 配成 `http://localhost:8081/`，而生产环境配成了相对路径 `/` 或 `./`，部署到独立域名或子路径后就被主应用域名吞掉了。

---

### 17. 子应用卸载后内存泄漏与全局副作用未清理怎么处理？

**答案要点：**
1. **常见泄漏源**：
   - 组件或工具中创建的 `setInterval` / `setTimeout` 未清除；
   - 手动在 `window` / `document` 上绑定的 `resize`、`scroll`、`keydown` 事件未移除；
   - WebSocket 连接、EventSource、MutationObserver / IntersectionObserver 未断开；
   - 主应用 `props` 传入的全局事件总线监听未解绑；
   - 第三方库（如 ECharts 实例、富文本编辑器、地图 SDK）未调用 `.dispose()` / `.destroy()`；
   - DOM 引用残留在模块级全局变量（闭包）中导致整棵子应用 DOM 树无法被 GC 回收。
2. **系统治理方案**：
   - **框架侧**：qiankun 会在沙箱层劫持 `window.addEventListener` 和 `setInterval` 在卸载时自动兜底清理，但不能完全依赖它（如绕过代理的 `document` 事件、WebSocket、第三方库闭包）；
   - **业务侧规范**：子应用 `unmount` 钩子中必须完整执行 `app.unmount()`（Vue）或 `root.unmount()`（React）触发生命周期清理，同时释放全局 Store、销毁图表/WS 连接、把模块级 `app` / `router` 引用置为 `null`；
   - **验证手段**：在 Chrome DevTools Memory 面板反复切换子应用 5~10 次后手动触发 GC 并拍 Heap Snapshot，对比查 Detached DOM nodes 和残留闭包对象。

**追问点：**
- `qiankun` 的 `unmount` 里不把 `router` 和 `instance` 置空会怎样？ → 模块闭包一直持有对组件树和 DOM 容器的引用，下次切回来虽然重新挂载了，但旧实例和旧 Detached DOM 永远无法被垃圾回收，切几次页面内存就会持续暴涨。

---

### 18. 多子应用保活（keep-alive / 多实例共存）如何实现？

**答案要点：**
1. **为什么 qiankun 原生不擅长保活**：qiankun 默认基于路由单实例模式（`registerMicroApps`），路由切走即触发 `unmount` 销毁子应用 DOM 和状态，难以像企业中后台多页签（Tab）那样切换回来保留表单输入和滚动位置。
2. **在 qiankun 中实现保活/多实例的方案**：
   - **方案一：手动模式 `loadMicroApp` + 显隐切换（官方推荐变通方案）**：
     - 不走 `registerMicroApps` 自动卸载，改为在主应用 Tab 页签管理器中手动调用 `loadMicroApp(app, { sandbox: { experimentalStyleIsolation: true } })`（必须确保启用 `ProxySandbox` 支持多实例）；
     - 切换 Tab 时仅用 CSS `display: none` 隐藏对应子应用容器，不调用 `microApp.unmount()`，只有用户真正点击关闭 Tab 时才执行卸载；
     - **注意坑**：多个子应用同时存活时，如果各自使用浏览器 History 路由，会出现**路由抢占冲突**——需让保活子应用改用 **Memory Router（抽象路由 `createMemoryHistory`）**，由主应用统一同步 URL。
   - **方案二：状态持久化伪保活**：
     - 正常卸载子应用，但在切走前把表单草稿、筛选条件、滚动条位置存入主应用状态池或 `sessionStorage`，下次挂载时恢复。
   - **方案三：选型无界（wujie）或 micro-app**：
     - 无界内置 `alive: true` 保活模式，子应用 JS 持续运行在隐藏 iframe 中，切走只卸载 Shadow DOM 视图，切回瞬间还原状态和路由，体验最好。

**追问点：**
- 多子应用同时保活开 20 个 Tab 会有什么问题？ → 内存占用飙升、后台定时器和长连接持续耗费 CPU/网络；生产中需配合 **LRU 缓存淘汰策略**（如最多保活 5~8 个活跃子应用），超出时自动卸载最久未访问的实例。

---

### 19. qiankun 微前端的构建与 Nginx 部署方案

**答案要点：**
1. **常见两种部署拓扑**：
   - **同域名不同目录（最常见，天然规避部分跨域与 Cookie 问题）**：
     - 主应用部署在根路径 `/`（目录 `/var/www/main`）；
     - 子应用 A 部署在 `/sub-a/`（目录 `/var/www/sub-a`），打包时 `publicPath` 设为 `/sub-a/`；
     - 注意：**子应用的静态资源目录名（如 `/sub-a/`）切忌与主应用给它配的 `activeRule`（如 `/app-a`）完全重名**！否则用户直接刷新 `/app-a` 时，Nginx 会直接返回子应用的 `index.html` 而不是主应用基座。
   - **独立域名部署（最彻底解耦）**：
     - 主应用 `https://portal.example.com`，子应用 `https://order.example.com`；
     - 子应用 Nginx 必须配置 `Access-Control-Allow-Origin` 放行主应用域名（带 Cookie 鉴权时不可写 `*`，需写具体域名并配 `Access-Control-Allow-Credentials: true`）。
2. **缓存策略**：
   - 所有主子应用的 `index.html` 必须设置 `Cache-Control: no-cache, no-store, must-revalidate`（保证子应用独立发版后主应用立刻拉到最新入口）；
   - 带内容 hash 的 JS/CSS/图片设置长缓存 `Cache-Control: public, max-age=31536000, immutable`。

**代码（同域名目录部署 Nginx 核心配置）：**
```nginx
server {
  listen 80;
  server_name portal.example.com;

  # 主应用（activeRule 为 /app-order，刷新时交由主应用处理）
  location / {
    root /var/www/main;
    try_files $uri $uri/ /index.html;
    if ($request_filename ~* \.html$) {
      add_header Cache-Control "no-cache, no-store, must-revalidate";
    }
  }

  # 子应用静态资源目录（与 activeRule 区分，避免刷新直出子应用）
  location ^~ /sub-order/ {
    alias /var/www/sub-order/;
    add_header Access-Control-Allow-Origin *;
    try_files $uri $uri/ /sub-order/index.html;
    if ($request_filename ~* \.html$) {
      add_header Cache-Control "no-cache, no-store, must-revalidate";
    }
  }
}
```

**追问点：**
- 为什么主子应用同域部署时，子应用目录和 `activeRule` 一定不能同名？ → 假如都叫 `/order`，用户在 `/order/list` 按 F5 刷新，Nginx 命中 `location /order/` 返回了子应用自己的 `index.html`，基座的菜单、登录态和微前端容器全部丢失。

---

### 20. 微前端工程演进与现状简述

**答案要点：**
1. **演进脉络**：
   - **1.0 时代（iframe）**：零改造、强隔离，但路由/弹窗/通信体验硬伤明显；
   - **2.0 时代（single-spa / qiankun）**：HTML Entry + Proxy 沙箱 + CSS 隔离，奠定中后台微前端标准范式，但深度绑定 Webpack/UMD 时代假设；
   - **3.0 时代（浏览器原生能力 + 模块级联邦）**：
     - **WebComponent + iframe 沙箱融合（wujie / micro-app）**：顺应 Vite 原生 ESM 浪潮，大幅降低接入改造成本，解决保活和沙箱逃逸痛点；
     - **Module Federation 2.0（配合 Rspack / Webpack / Vite 插件）**：从“整页级路由拆分”走向“跨应用组件与逻辑动态联邦”，并补齐了 TypeScript 类型提示、运行时插件与清单协议；
     - **原生标准探索**：Import Maps 已被主流浏览器广泛支持，配合 ESM 进一步简化跨应用共享模块。
2. **当前理性趋势（去盲目化）**：
   - 越来越多团队回归务实：不再把微前端当“标配架构”，而是先评估**Monorepo + 构建提速（Vite / Rspack）**能否解决问题；只有在明确存在**跨团队独立发布、异构技术栈并存、巨石系统渐进迁移**时才落地微前端。

**追问点：**
- 面试被问“你们项目为什么选 qiankun 而不是自己写或换其他方案”怎么答？ → 从**团队现状（存量 Webpack 还是新起 Vite）、隔离与保活诉求、改造成本、社区排坑成本**四个维度有理有据地对比，体现架构权衡思维而非背书。

---

## 本模块速记清单

1. **微前端核心价值是解耦组织与发布**，不是为了炫技；小团队或强 C 端首屏项目优先单体 + Monorepo。
2. **方案选型口诀**：存量 Webpack 稳妥选 qiankun，Vite/多页签保活选 wujie 或 micro-app，同栈组件与依赖共享选 Module Federation，第三方系统直接 iframe。
3. **qiankun 原理四件套**：single-spa 路由调度 + `import-html-entry` 解析 HTML + ProxySandbox 隔离 JS + Shadow DOM/前缀隔离 CSS。
4. **三种沙箱差异**：Snapshot 拷贝全量 window（兼容降级），Legacy 改写真实 window（仅单例），ProxySandbox 写入私有 `fakeWindow`（支持多实例、默认首选）。
5. **CSS 隔离与弹窗坑**：开启严格/实验性隔离后，挂载到 `body` 的弹窗会丢样式；最稳方案是组件库配置 `prefixCls/namespace` + 调整 `getPopupContainer` 到子应用容器。
6. **子应用改造五件事**：导出 `bootstrap/mount/unmount`、首行设置 `__webpack_public_path__`、打包输出 UMD、路由 `base` 适配、服务端开启 CORS。
7. **Vite 接入难点**：原生 ESM 与 qiankun 的 `eval` UMD 沙箱模型天然冲突，可用 `vite-plugin-qiankun` 折中，或直接换 wujie / micro-app。
8. **部署高频雷区**：同域部署时子应用静态资源路径绝不能与 `activeRule` 重名；所有 `index.html` 必须禁用缓存，静态字体需配 CORS。
9. **通信克制原则**：优先 `props` 下发与轻量事件/全局态，只共享登录态、用户信息、主题和路由能力，避免把主子应用重新耦合成分布式单体。
