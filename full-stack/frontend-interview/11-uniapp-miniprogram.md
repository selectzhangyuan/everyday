# 小程序 & uni-app

覆盖微信小程序底层原理（双线程、setData）、生命周期与路由、分包、登录/授权/支付等开放能力、性能与包体积优化，以及 uni-app 原理、条件编译、跨端兼容常见坑与 Taro 对比。

**目录**

- 一、小程序原理与架构
  - ★ 1. 小程序双线程架构是怎样的？为什么这样设计？
  - ★ 2. setData 的原理是什么？如何优化？
  - ★ 3. 小程序 App / Page / Component 的生命周期及执行顺序
  - ★ 4. 页面栈与路由 API 的区别
  - 5. 小程序与 H5 的区别
  - 6. 自定义组件核心能力与 behaviors
- 二、分包、性能与包体积
  - ★ 7. 分包加载与分包预下载
  - 8. 独立分包是什么？有哪些限制？
  - ★ 9. 小程序性能优化思路
  - 10. 包体积优化手段
- 三、开放能力与工程化
  - ★ 11. 小程序登录流程（wx.login、code2Session、unionid）
  - 12. 用户信息授权与手机号获取
  - ★ 13. 小程序支付流程
  - 14. web-view 与小程序如何通信？
  - ★ 15. 请求封装与 token 无感刷新
  - 16. 小程序发布、审核、版本更新（UpdateManager）与灰度
- 四、uni-app 原理
  - ★ 17. uni-app 的原理：Vue 是如何编译运行到各端的？
  - ★ 18. 条件编译怎么用？
  - 19. uni-app 的生命周期（应用 / 页面 / 组件）
  - 20. nvue 与 vue 页面的区别
  - 21. uni-app x 与 UTS 简述
- 五、跨端兼容与选型
  - 22. rpx 与样式单位的坑
  - 23. iOS 时间格式兼容问题
  - 24. 滚动穿透、软键盘遮挡与安全区适配
  - ★ 25. 自定义导航栏如何适配状态栏和胶囊按钮？
  - 26. Taro vs uni-app 怎么选？

---

## 一、小程序原理与架构

### ★ 1. 小程序双线程架构是怎样的？为什么这样设计？

**答案要点：**
1. **逻辑层**：运行开发者 JS，环境是 JSCore（iOS 为 JavaScriptCore，Android 为 V8 系引擎，开发者工具为 NW.js），**没有 DOM/BOM**，没有 `window`、`document`。
2. **渲染层**：WXML + WXSS 渲染在 WebView 中，**每个页面一个 WebView**（多页面即多 WebView，所以页面栈有上限）。
3. **通信**：两层不直接通信，通过 Native（微信客户端，WeixinJSBridge）中转；逻辑层 `setData` 的数据被序列化成字符串，经 Native 传给渲染层，渲染层做虚拟 DOM diff 后更新视图；用户事件反向传回逻辑层。网络请求等 API 也由 Native 代理。
4. **为什么这么设计**：
   - **管控与安全**：开发者 JS 拿不到 DOM，无法随意跳转外链、动态执行脚本、操作页面内容，平台可以审核、保证体验一致；
   - **性能**：JS 执行不阻塞渲染线程，多 WebView 让页面切换更接近原生；
   - **能力扩展**：Native 可以插入原生组件（video、map、camera 等）。
5. **代价**：通信有序列化与跨线程开销，`setData` 数据量大、频繁时会卡顿——这是小程序性能优化的核心矛盾。
6. 补充：微信后来推出了 **Skyline 渲染引擎**（替代 WebView 渲染，配合 Worklet 动画让交互动画在渲染线程执行），可按页面配置启用。

**追问点：**
- 为什么小程序里不能用 jQuery / 操作 DOM？ → 逻辑层没有 DOM API，渲染层与逻辑层隔离。
- 动画为什么容易卡？ → 跟手动画每帧都要 setData 跨线程通信；可用 WXS 响应事件、CSS 动画或 Skyline Worklet 在渲染层完成。
- WXS 是什么？ → 运行在渲染层的脚本，可直接响应事件、修改样式，减少通信，但能力受限（不能调 wx API）。

---

### ★ 2. setData 的原理是什么？如何优化？

**答案要点：**
1. **原理**：`setData` 同步修改逻辑层 `this.data`，同时把变更数据 **JSON 序列化**，通过 Native 中转（`evaluateJavascript`）发到渲染层，渲染层合并数据、生成虚拟 DOM 并 diff，最后更新视图。开销 = 序列化 + 跨线程传输 + 渲染层 diff。
2. **单次数据量限制**：官方要求单次设置数据不超过 1024KB。
3. **优化手段**：
   - **减少数据量**：只传变化字段，用**数据路径**局部更新：`this.setData({ 'list[3].checked': true })`；
   - **减少频率**：合并多次 setData，避免在 `onPageScroll`、`touchmove` 中高频调用（节流）；
   - **不渲染的数据不放 data**：挂到 `this._xxx`，或使用**纯数据字段**（`options.pureDataPattern`）；
   - **长列表**：分页追加用路径方式 `list[${len}]` 只传新增项；使用虚拟列表（`recycle-view`）；
   - **后台页面不要 setData**（如 onHide 后的定时器）；
   - **交互动画**用 WXS / CSS 动画 / Skyline Worklet，不走 setData。
4. setData 的回调在渲染层更新完成后触发，需要等视图更新再操作可放在回调里。

**代码：**
```js
Page({
  data: { list: [] },
  _page: 1, // 不参与渲染，不放 data
  async loadMore() {
    const res = await fetchList(this._page++)
    const start = this.data.list.length
    const patch = {}
    res.forEach((item, i) => { patch[`list[${start + i}]`] = item })
    this.setData(patch) // 只传新增部分，而不是整个 list
  },
})
```

**追问点：**
- 直接改 `this.data.xxx = 1` 会怎样？ → 逻辑层数据变了但视图不更新，还会导致数据不一致。
- uni-app / Taro 里怎么优化 setData？ → 框架在运行时做了 diff 只传差量，但仍需避免巨大响应式对象与高频更新，长列表用分页 + 虚拟列表。

---

### ★ 3. 小程序 App / Page / Component 的生命周期及执行顺序

**答案要点：**
1. **App**：`onLaunch`（初始化，全局一次）、`onShow`（启动或从后台进入前台）、`onHide`（进入后台）、`onError`、`onPageNotFound`、`onUnhandledRejection`、`onThemeChange`。
2. **Page**：`onLoad(query)`（只触发一次，拿路由参数）→ `onShow`（每次显示）→ `onReady`（首次渲染完成，只一次，可操作节点/设置标题）→ `onHide`（navigateTo 或切后台）→ `onUnload`（redirectTo / navigateBack 销毁）。还有页面事件：`onPullDownRefresh`、`onReachBottom`、`onPageScroll`、`onShareAppMessage`、`onResize` 等。
3. **Component**：`lifetimes` 中 `created`（不能 setData）→ `attached`（进入页面节点树，常用于初始化）→ `ready`（布局完成）→ `moved` → `detached`；`pageLifetimes` 可监听所在页面 `show/hide/resize`。
4. **启动顺序**：App onLaunch → App onShow → 组件 created/attached → Page onLoad → Page onShow → 组件 ready → Page onReady。
5. **切换场景**：A navigateTo B：A onHide → B onLoad/onShow/onReady；B navigateBack：B onUnload → A onShow。

**追问点：**
- 冷启动和热启动？ → 冷启动重新加载走 onLaunch；热启动是从后台切回，只走 onShow。小程序在后台一段时间后可能被销毁。
- 获取场景值、分享参数在哪？ → `onLaunch/onShow` 的参数或 `wx.getLaunchOptionsSync()`、`wx.getEnterOptionsSync()`。

---

### ★ 4. 页面栈与路由 API 的区别

**答案要点：**

| API | 页面栈变化 | 说明 |
| --- | --- | --- |
| `wx.navigateTo` | 入栈 | 保留当前页，不能跳 tabBar 页；栈最多 10 层 |
| `wx.redirectTo` | 替换栈顶 | 关闭当前页，不能跳 tabBar 页 |
| `wx.navigateBack` | 出栈 delta 层 | 返回上一页或多级 |
| `wx.switchTab` | 关闭所有非 tabBar 页 | 只能跳 tabBar 页，不能带 query |
| `wx.reLaunch` | 清空栈 | 关闭所有页面打开任意页 |

1. `getCurrentPages()` 获取当前页面栈，数组最后一项是当前页。
2. **超过 10 层**时 navigateTo 会失败，常见做法：封装路由，层级过深时改用 redirectTo，或根据栈中是否已存在目标页改用 navigateBack(delta)。
3. **页面间传参**：URL query（注意 encodeURIComponent，长度有限）、`EventChannel`（navigateTo 的 `events` 与 `res.eventChannel`）、全局 store、本地缓存。
4. switchTab 不能带参数，可借助全局变量或 storage 传递。

**代码：**
```js
// A 页面
wx.navigateTo({
  url: '/pages/b/b?id=1',
  events: { picked: (data) => console.log('B 回传', data) },
  success: (res) => res.eventChannel.emit('init', { from: 'A' }),
})
// B 页面
Page({
  onLoad() {
    const ch = this.getOpenerEventChannel()
    ch.on('init', (d) => console.log(d))
    ch.emit('picked', { value: 42 })
  },
})
```

**追问点：**
- 为什么栈有上限？ → 每个页面一个 WebView，占用内存大。
- 返回上一页刷新数据？ → 在上一页 onShow 中刷新，或通过 EventChannel / `getCurrentPages()` 拿到上一页实例调用方法。

---

### 5. 小程序与 H5 的区别

**答案要点：**

| 维度 | 小程序 | H5 |
| --- | --- | --- |
| 运行环境 | 双线程，逻辑层无 DOM/BOM | 浏览器单线程，完整 DOM/BOM |
| 渲染 | WebView/Skyline + 原生组件 | 浏览器渲染 |
| 能力 | 丰富原生 API（支付、蓝牙、扫码、订阅消息） | 受浏览器限制，微信内需 JS-SDK |
| 路由 | 页面栈，最多 10 层 | History/Hash，无层级限制 |
| 发布 | 需审核，有包体积限制，代码包下载到本地 | 部署即生效，无体积限制 |
| 体验 | 启动后接近原生，可离线缓存包 | 依赖网络，首屏受加载影响 |
| 流量 | 平台内分发（搜索、分享、扫码） | 链接传播，SEO 友好 |

**追问点：**
- 什么场景用 H5 而不是小程序？ → 频繁迭代的营销活动、需要 SEO、跨平台链接传播、不想受审核约束；小程序里可用 web-view 承载。

---

### 6. 自定义组件核心能力与 behaviors

**答案要点：**
1. 组件用 `Component()` 构造，核心字段：`properties`（外部属性，类型 + 默认值 + observer）、`data`、`methods`、`observers`（数据监听器，可监听多个字段/通配符 `**`）、`lifetimes`、`pageLifetimes`、`relations`（组件间父子关系）、`externalClasses`（外部样式类）。
2. **通信**：父→子用 properties；子→父用 `this.triggerEvent('change', detail)`；父可用 `this.selectComponent('#id')` 直接拿实例。
3. **样式隔离**：`options.styleIsolation` 取 `isolated`（默认）、`apply-shared`（页面样式影响组件）、`shared`（双向影响）；多 slot 需 `multipleSlots: true`。
4. **behaviors**：类似 Vue mixins，用于组件间复用代码，包含 properties/data/methods/生命周期；可嵌套引用。
5. **覆盖规则**：同名属性/方法，组件自身覆盖 behavior，后引入的 behavior 覆盖先引入的；**生命周期函数不覆盖，全部执行**，先 behavior 后组件。
6. 内置 behavior：`wx://form-field`（让组件被 form 识别）、`wx://component-export`（配合 `export` 定制 selectComponent 返回值）。

**代码：**
```js
// behaviors/loading.js
module.exports = Behavior({
  data: { loading: false },
  methods: {
    async withLoading(fn) {
      this.setData({ loading: true })
      try { return await fn() } finally { this.setData({ loading: false }) }
    },
  },
})
// components/list/index.js
const loading = require('../../behaviors/loading')
Component({
  behaviors: [loading],
  properties: { url: String },
  lifetimes: { attached() { this.withLoading(() => this.fetch()) } },
  methods: { fetch() { /* ... */ } },
})
```

**追问点：**
- Page 也能用 behaviors 吗？ → 可以用 `Component()` 构造页面，从而使用 behaviors、observers 等组件能力。

---

## 二、分包、性能与包体积

### ★ 7. 分包加载与分包预下载

**答案要点：**
1. **为什么分包**：主包有 2MB 限制，且启动只下载主包，分包可降低首次启动下载量、突破体积限制。
2. **限制**：主包 ≤ 2MB，单个分包 ≤ 2MB，所有包总和有上限（具体以官方文档为准）。tabBar 页面必须在主包。
3. **规则**：分包可以引用主包资源，**分包之间不能互相引用**（分包异步化除外），主包不能引用分包资源。公共代码放主包，只被某分包用的放该分包。
4. **分包预下载**：`preloadRule` 配置进入某页面时预下载哪些分包，`network` 可选 `all`/`wifi`；同一页面预下载分包总大小不超过 2MB。
5. **分包异步化**：通过 `componentPlaceholder` 跨分包引用自定义组件、`require.async` 跨分包引用 JS，进一步把代码移出主包。

**代码：**
```json
{
  "pages": ["pages/index/index", "pages/mine/mine"],
  "subPackages": [
    { "root": "pkgOrder", "pages": ["list/list", "detail/detail"] },
    { "root": "pkgActivity", "pages": ["index/index"], "independent": true }
  ],
  "preloadRule": {
    "pages/index/index": { "network": "all", "packages": ["pkgOrder"] }
  }
}
```

**追问点：**
- uni-app 怎么配分包？ → `pages.json` 的 `subPackages` + `preloadRule`，manifest 中 `"optimization": { "subPackages": true }` 让分包专属 JS 打进分包。
- 如何判断哪些代码该进分包？ → 用开发者工具"代码依赖分析"，查看哪些模块只被某分包引用。

---

### 8. 独立分包是什么？有哪些限制？

**答案要点：**
1. 配置 `"independent": true` 的分包可以**不下载主包独立运行**，从独立分包页面进入时只下载该分包，启动更快，适合活动页、广告投放落地页。
2. **限制**：
   - 不能依赖主包和其他分包的任何内容（JS、组件、样式、模板）；
   - `app.wxss` 对独立分包无效；
   - 从独立分包启动时 `App` 可能尚未注册，`getApp()` 可能拿不到，可用 `getApp({ allowDefault: true })` 拿默认对象，主包加载后会合并；
   - 独立分包中不能使用插件（以文档为准）。
3. 用户之后跳转到主包页面时，主包才会下载并执行 App 的 onLaunch。

**追问点：**
- 公共工具怎么办？ → 在独立分包内复制一份或打包时注入，不能直接引主包。

---

### ★ 9. 小程序性能优化思路

**答案要点：**
1. **启动性能**：
   - 控制主包体积，合理分包 + 预下载，独立分包承接投放流量；
   - 开启**按需注入**：`"lazyCodeLoading": "requiredComponents"`，只注入当前页面用到的组件代码；
   - **数据预拉取 / 周期性更新**：在小程序冷启动时由微信提前拉取业务数据；
   - 首屏骨架屏、**初始渲染缓存**（`initialRenderingCache`）；
   - 首屏请求提前到 onLoad 之前（如在 App 中并行发起）。
2. **渲染性能**：setData 优化（见第 2 题）；长列表虚拟化；频繁切换用 `hidden`，条件少变用 `wx:if`；图片 `lazy-load`、合适尺寸与 webp；减少节点层级。
3. **交互性能**：滚动、手势动画用 WXS / Skyline Worklet；`onPageScroll` 节流或改用 `IntersectionObserver`。
4. **内存**：页面卸载时清理定时器、事件监听、全局回调；避免超大图片。
5. **度量**：开发者工具 Audits 体验评分、性能面板、真机"性能监控"，以及 `wx.getPerformance()` 上报启动耗时。

**追问点：**
- `wx:if` 与 `hidden` 区别？ → wx:if 是条件渲染（创建/销毁，有切换开销），hidden 只是 display 控制（初始渲染开销）。
- 怎么监控线上性能？ → `wx.getPerformance` + 自定义上报，结合 We 分析的性能数据。

---

### 10. 包体积优化手段

**答案要点：**
1. **静态资源上 CDN**：图片、字体、音视频不打进包，本地只保留极少量必要图标。
2. **分包**：按业务拆分，主包只留 tabBar 页与公共依赖；分包异步化继续下沉组件和 JS。
3. **清理无用代码**：开发者工具"代码依赖分析"找无引用文件；删除未用组件、页面、npm 依赖；开启上传时代码压缩、过滤无依赖文件（`ignore` 配置）。
4. **按需引入组件库**：Vant Weapp、uView 等只引用用到的组件；lodash 用 `lodash-es` 或单函数引入。
5. **uni-app/Taro**：生产构建开启 tree-shaking、压缩；uni-app 开启 `optimization.subPackages`，避免公共 vendor 全打进主包。
6. **图片**：必须本地的图片压缩、雪碧图或 SVG / iconfont（iconfont 字体也建议走 CDN 或 base64 精简）。

**追问点：**
- 为什么 uni-app 主包特别大？ → 常见原因是 `common/vendor.js` 聚合了所有分包共用代码，以及 static 目录全部打进主包；需开启分包优化并把静态资源挪到分包或 CDN。

---

## 三、开放能力与工程化

### ★ 11. 小程序登录流程（wx.login、code2Session、unionid）

**答案要点：**
1. **完整链路**：
   - 前端调用 `wx.login()` 获取临时登录凭证 `code`（有效期 5 分钟，只能使用一次）；
   - 前端把 `code` 发送给**开发者业务服务器**；
   - 业务服务器用 `appid` + `appsecret` + `code` 请求微信服务端接口 `auth.code2Session`，换取 `openid`、`session_key`（以及满足条件时的 `unionid`）；
   - 业务服务器生成**自定义登录态**（如 JWT 或随机 token，将 `openid`/`session_key` 存在服务端 Redis/DB），把 token 返回给小程序前端；
   - 前端将 token 存入 `wx.setStorageSync`，后续业务请求在 Header 中携带该 token。
2. **核心标识区分**：
   - `openid`：用户在**单个小程序**下的唯一标识，同一用户在不同小程序下不同；
   - `unionid`：同一微信开放平台账号下，跨多个小程序、公众号、移动应用的**统一用户标识**；
   - `session_key`：微信用于加解密用户数据的会话密钥，**绝不能下发给前端**，防止被窃取伪造。
3. **登录态续期**：前端可用 `wx.checkSession()` 检查微信侧 `session_key` 是否过期（仅在需要解密微信加密数据时强依赖），业务态过期则重新走 `wx.login()` 静默换取新 token。

**追问点：**
- 为什么不能把 `appid` 和 `appsecret` 放前端直接调 `code2Session`？ → 会暴露 `appsecret` 导致凭证泄露，且微信禁止小程序前端直接请求微信服务端域名。
- `unionid` 什么情况下 `code2Session` 会直接返回？ → 该小程序已绑定到微信开放平台，且用户已关注同主体公众号、或登录过同主体其他应用，或已授权过该小程序。

---

### 12. 用户信息授权与手机号获取

**答案要点：**
1. **头像与昵称获取（最新规范）**：微信已回收 `wx.getUserProfile` 直接返回真实微信头像昵称的能力，现行标准是使用**头像昵称填写能力**：`<button open-type="chooseAvatar">` 的 `bindchooseavatar` 事件拿临时头像路径（需上传自家 CDN），配合 `<input type="nickname">` 触发微信键盘快捷填充昵称。
2. **手机号获取**：必须通过用户主动点击 `<button open-type="getPhoneNumber" bindgetphonenumber="onGetPhone">` 触发，回调拿到**手机号动态令牌 `code`**（注意与 `wx.login` 的 `code` 不同，不可混用），传给后端调微信 `phonenumber.getPhoneNumber` 接口换取手机号（该接口目前按调用量收费）。
3. **隐私保护指引**：调用定位、相册、剪贴板、手机号等隐私能力前，需在小程序后台配置《用户隐私保护指引》，必要时配合 `wx.onNeedPrivacyAuthorization` 弹出隐私协议同意弹窗。
4. **权限拒绝对策**：如地理位置、相册保存被拒，先用 `wx.getSetting` 检查 `authSetting`，已拒绝则引导用户点击打开 `wx.openSetting` 重新开启。

**代码：**
```html
<!-- 头像昵称填写 + 手机号授权 -->
<button open-type="chooseAvatar" bindchooseavatar="onChooseAvatar">选择头像</button>
<input type="nickname" placeholder="请输入昵称" bindblur="onNickname" />
<button open-type="getPhoneNumber" bindgetphonenumber="onGetPhone">授权手机号</button>
```

**追问点：**
- 为什么手机号和隐私能力不能在 `onLoad` 里直接静默调用？ → 微信强制要求由用户主动点击触发授权，防止恶意采集用户隐私。
- 获取的临时头像路径为什么不能直接存数据库？ → `wxfile://` 或 `http://tmp/` 属于本地临时文件，重启或换设备即失效，必须 `wx.uploadFile` 到自家对象存储。

---

### ★ 13. 小程序支付流程

**答案要点：**
1. **前置条件**：小程序需完成微信认证并开通微信支付，绑定商户号（MCHID）并配置 API 密钥/证书。
2. **核心流程**：
   - 前端向业务后端下单（传商品 ID、数量等，**金额必须在后端校验计算**）；
   - 业务后端调用微信支付统一下单接口（V3 为 `/v3/pay/transactions/jsapi`），传入 `openid`、商户订单号、金额、回调地址 `notify_url`，获取 `prepay_id`；
   - 业务后端按规则生成前端调起支付所需参数（`timeStamp`、`nonceStr`、`package: "prepay_id=xxx"`、`signType`、`paySign`）返回给前端；
   - 前端调用 `wx.requestPayment(params)` 拉起微信收银台输入密码完成支付；
   - 微信服务端异步推送支付结果到业务后端的 `notify_url`，后端验签、更新订单状态并做**幂等处理**；
   - 前端 `success` 回调仅作为 UI 提示，**最终支付状态必须向业务后端轮询或查询确认**（后端必要时调微信查单接口兜底）。
3. **虚拟支付限制**：iOS 端微信小程序受苹果政策限制，虚拟商品（会员、课程、打赏等）不允许直接走微信支付，常见规避方案为提示联系客服、引导外部公众号/H5 或接入合规方案。

**代码：**
```js
async function payOrder(orderId) {
  const payParams = await request.post('/api/pay/prepay', { orderId })
  await new Promise((resolve, reject) => {
    wx.requestPayment({
      ...payParams, // timeStamp, nonceStr, package, signType, paySign
      success: resolve,
      fail: reject,
    })
  })
  // 不可直接信任前端 success，需向后端确认最终订单状态
  return request.get(`/api/order/status?orderId=${orderId}`)
}
```

**追问点：**
- 为什么不能仅凭前端 `wx.requestPayment` 的 `success` 回调就认为支付成功？ → 前端回调可能因弱网/闪退丢失，也可能被抓包伪造；必须以微信服务端异步通知（`notify_url`）或后端主动查单为准。
- 支付回调重放或重复通知怎么防？ → 微信会按阶梯重试通知，后端需验签 + 订单状态机校验 + 数据库唯一约束/分布式锁保证幂等。

---

### 14. web-view 与小程序如何通信？

**答案要点：**
1. **web-view 特性**：全屏铺满当前页面（无法与其他组件同屏混排），需要配置业务域名且必须 HTTPS，个人主体小程序不支持 `web-view`。
2. **小程序 → H5 通信**：
   - **URL 参数**：在 `<web-view src="https://example.com?token=xxx&from=mp">` 中通过 query 或 hash 拼接传参；动态修改 `src` 的 hash（不刷新页面）也可让 H5 通过 `hashchange` 感知变更。
3. **H5 → 小程序通信**：
   - H5 引入微信 `JSSDK`（`wx.miniProgram`）；
   - 调用 `wx.miniProgram.postMessage({ data: { ... } })` 发送消息，小程序在 `<web-view bindmessage="onMessage">` 中接收；
   - **核心限制（高频坑）**：`bindmessage` **不是实时触发的**，只会在**小程序后退、组件销毁、分享、复制链接**等特定时机才会把之前所有 `postMessage` 的数据打包成数组一次性回调！
4. **实时双向通信替代方案**：
   - H5 调用 `wx.miniProgram.navigateTo / redirectTo / navigateBack` 跳到小程序中间页并通过 URL 参数把数据实时传给小程序；
   - 或者通过后端 WebSocket / 轮询共享状态。
5. **环境判断**：H5 中通过 `window.__wxjs_environment === 'miniprogram'` 或 `wx.miniProgram.getEnv` 判断是否运行在小程序 `web-view` 内。

**追问点：**
- H5 在 web-view 里如何拉起微信支付？ → web-view 内不能直接调小程序 `wx.requestPayment`，通常做法是 H5 用 `wx.miniProgram.navigateTo` 跳转到小程序原生支付页并带上订单号，由小程序完成支付后再返回。

---

### ★ 15. 请求封装与 token 无感刷新

**答案要点：**
1. **基础封装能力**：将回调式的 `wx.request` 封装为 `Promise`，统一处理 `baseURL`、超时时间、全局 `loading`（带引用计数防闪烁）、请求拦截（注入 `Authorization` token）、响应拦截（统一 HTTP 状态码与业务 `code` 错误提示）、重复请求取消（`RequestTask.abort()`）。
2. **无感刷新核心思路（双 Token 或静默重登）**：
   - 当接口返回 `401`（token 过期）时，不直接跳登录页；
   - 用一个**全局刷新锁 `isRefreshing`** 标记正在刷新，同时把并发失败的请求缓存在**待重试队列 `pendingQueue`** 中；
   - 发起一次刷新请求（用 `refreshToken` 换新 `accessToken`，或小程序直接重新 `wx.login()` 拿 `code` 静默换取新 token）；
   - 刷新成功后更新本地 token，遍历 `pendingQueue` 重新发起所有挂起的请求并 `resolve` 给原始调用方；
   - 若刷新也失败（如 `refreshToken` 过期），清空队列与本地态，引导重新登录。
3. **并发限制注意**：微信小程序早期对并发请求数有限制（默认 10 个），批量请求场景可做简单并发队列控制。

**代码：**
```js
let isRefreshing = false
let queue = []

async function request(options) {
  const token = wx.getStorageSync('token')
  const res = await rawRequest({
    ...options,
    header: { ...options.header, Authorization: token ? `Bearer ${token}` : '' },
  })
  if (res.statusCode !== 401) return res.data

  // 401 无感刷新：并发请求入队等待
  if (!isRefreshing) {
    isRefreshing = true
    refreshTokenByWxLogin()
      .then((newToken) => {
        wx.setStorageSync('token', newToken)
        queue.forEach((cb) => cb(null, newToken))
      })
      .catch((err) => {
        queue.forEach((cb) => cb(err))
      })
      .finally(() => {
        isRefreshing = false
        queue = []
      })
  }
  return new Promise((resolve, reject) => {
    queue.push((err) => (err ? reject(err) : resolve(request(options))))
  })
}
```

**追问点：**
- 如果刷新 token 的接口自己也返回 401 怎么办？ → 给刷新请求加跳过重试标记（如 `skipAuthRefresh: true`），避免无限递归死循环。
- 如何防止短时间内重复点击提交表单？ → 请求封装层按 `method + url + params` 维护 pending Map，或业务按钮加防抖/loading 锁。

---

### 16. 小程序发布、审核、版本更新（UpdateManager）与灰度

**答案要点：**
1. **版本流转**：开发版（开发者工具预览）→ 体验版（内部测试/QA 扫码）→ 审核版（提交微信审核，关注类目资质、隐私合规、诱导分享、虚拟支付）→ 线上版（审核通过后手动全量或分阶段发布）。支持 `miniprogram-ci` 接入 CI/CD 自动上传代码。
2. **灰度发布（分阶段发布）**：微信后台支持按比例（如 5% → 20% → 50% → 100%）逐步放量，发现异常可随时暂停或**版本回退**到上一个线上版本。
3. **客户端版本更新机制**：小程序冷启动时**异步**检测并下载新版本，默认**下一次冷启动**才会生效（可能出现老版本线上留存）。
4. **强制/引导更新（`wx.getUpdateManager`）**：
   - 在 `App.onLaunch` / `onShow` 中调用 `wx.getUpdateManager()`；
   - 监听 `onCheckForUpdate`、`onUpdateReady`（新包下载完成，弹窗提示用户并调用 `updateManager.applyUpdate()` 立刻重启生效）、`onUpdateFailed`（下载失败提示用户删除重进）。

**代码：**
```js
function checkAppUpdate() {
  if (!wx.canIUse('getUpdateManager')) return
  const um = wx.getUpdateManager()
  um.onUpdateReady(() => {
    wx.showModal({
      title: '更新提示',
      content: '新版本已准备好，是否立即重启应用？',
      success: (res) => res.confirm && um.applyUpdate(),
    })
  })
}
```

**追问点：**
- 如果紧急修复了一个线上重大 Bug，怎么让用户尽快用上？ → 使用微信提供的“加急审核”额度，上线后配合 `UpdateManager` 强制重启，或针对老版本接口做后端兼容/拦截提示。
- `UpdateManager` 在开发版和体验版能测吗？ → 可以，在微信开发者工具的“编译模式”中勾选“下次编译模拟更新”进行验证。

---

## 四、uni-app 原理

### ★ 17. uni-app 的原理：Vue 是如何编译运行到各端的？

**答案要点：**
1. **核心架构 = 编译时转换 + 运行时适配**，做到“一套 Vue 代码，多端原生运行”。
2. **编译时（静态模板转换）**：
   - 基于 Vue 编译器（Vue 3 版本基于 Vite + `@vue/compiler-sfc` 定制插件），将 `.vue` 单文件拆解编译为各端目标文件：
   - `<template>` 解析为 AST 后，按平台映射转换为微信小程序的 `.wxml`、支付宝的 `.axml`、H5 的标准 Vue 渲染函数等（如 `v-if` → `wx:if`，`v-for` → `wx:for`，`@click` → `bindtap`）；
   - `<style>` 转换为 `.wxss` / `.acss` 并处理 scoped 样式；
   - `pages.json` / `manifest.json` 编译为小程序的 `app.json` 与各页面 `.json`。
3. **运行时（数据驱动与 API 抹平）**：
   - **响应式桥接**：小程序端运行裁剪后的 Vue 运行时，当响应式数据变化时，在组件更新钩子中做**数据 diff**，提取最小变更路径并自动批量调用底层 `this.setData(patch)`；
   - **事件代理**：模板上的事件统一绑定到运行时代理函数（如 `__e`），按编译时生成的事件映射表分发回 Vue 组件方法；
   - **API 抹平**：提供统一的 `uni.*` API（如 `uni.request`、`uni.navigateTo`），内部按平台适配为 `wx.*`、`my.*`、H5 API 或 App 原生桥接。

**追问点：**
- 为什么 uni-app 在小程序端不支持所有 Vue 动态语法（如 `render` 函数、动态组件 `<component :is>`、复杂表达式）？ → 小程序没有 `eval`/`new Function` 且模板是静态预编译的，无法在运行时动态生成任意 WXML 结构。
- uni-app（编译型）和 Taro 3（运行时模拟 DOM）路线有什么本质区别？ → uni-app 偏重编译时静态转模板，运行时包更小、渲染链路更短；Taro 3 偏重运行时维护轻量 DOM 树再通过递归模板渲染，灵活性高（完美支持 React/Vue 全特性）但极端复杂列表需注意性能。

---

### ★ 18. 条件编译怎么用？

**答案要点：**
1. **本质**：编译期的**静态代码裁剪**（类似 C 语言的宏），只把当前目标平台需要的代码打进最终产物，其他平台的代码会被完全剔除，**不会增加包体积**，也不会在运行时做无谓判断。
2. **语法**：使用特定注释包裹，`#ifdef`（仅在某平台存在）、`#ifndef`（除某平台外都存在）、`#endif`（结束），支持 `||` 或运算组合多个平台（如 `H5 || MP-WEIXIN`）。
3. **不同文件的注释写法**：
   - JS / TS：`// #ifdef MP-WEIXIN` ... `// #endif`
   - HTML / Vue Template：`<!-- #ifdef H5 -->` ... `<!-- #endif -->`
   - CSS / SCSS：`/* #ifdef APP-PLUS */` ... `/* #endif */`
   - `pages.json`：`// #ifdef MP-WEIXIN`（uni-app 编译器支持 JSON 中写注释条件编译）。
4. **常见平台标识**：`H5`、`MP-WEIXIN`（微信）、`MP-ALIPAY`（支付宝）、`MP`（所有小程序）、`APP-PLUS` / `APP`、`APP-IOS`、`APP-ANDROID`。
5. **最佳实践**：把平台差异封装在独立适配层（如 `utils/platform.js`）里集中用条件编译，避免业务组件里散落大量 `#ifdef` 降低可读性。

**代码：**
```js
export function copyText(text) {
  // #ifdef H5
  return navigator.clipboard.writeText(text)
  // #endif
  // #ifndef H5
  return uni.setClipboardData({ data: text })
  // #endif
}
```

**追问点：**
- 条件编译和 `uni.getSystemInfoSync().platform` 运行时判断有什么区别？ → 条件编译在构建时裁剪无用代码和依赖，减小包体积且可隔离端专属 API/语法；运行时判断代码会全部打进包，适合判断 iOS/Android 设备差异或动态能力检测。

---

### 19. uni-app 的生命周期（应用 / 页面 / 组件）

**答案要点：**
1. **应用生命周期（仅在 `App.vue` 有效）**：`onLaunch`、`onShow`、`onHide`、`onError`、`onPageNotFound`、`onUnhandledRejection`。
2. **页面生命周期**：除支持小程序页面钩子 `onLoad`、`onShow`、`onReady`、`onHide`、`onUnload`、`onPullDownRefresh`、`onReachBottom`、`onPageScroll`、`onShareAppMessage` 外，在 Vue 3 `<script setup>` 中需从 `@dcloudio/uni-app` 显式导入（如 `import { onLoad, onShow } from '@dcloudio/uni-app'`）。
3. **组件生命周期**：遵循标准 Vue 生命周期（Vue 3：`setup` → `onBeforeMount` → `onMounted` → `onBeforeUpdate` → `onUpdated` → `onBeforeUnmount` → `onUnmounted`）。注意**普通组件里不要使用 `onLoad`/`onShow` 等页面钩子**，不会触发。
4. **典型页面启动执行顺序（Vue 3）**：
   - `App onLaunch` → `App onShow` → `Page setup` → `Page onLoad` → `Page onShow` → `Page onBeforeMount` → `Child setup/onBeforeMount/onMounted` → `Page onReady` / `Page onMounted`。
5. **实战建议**：拿路由参数在 `onLoad(options)`；每次返回页面要刷新数据放 `onShow`；操作节点（`uni.createSelectorQuery`）放 `onReady` 或 `onMounted`。

**追问点：**
- Vue 3 `<script setup>` 里 `onLoad` 和 `onMounted` 谁先执行？ → `onLoad` 先于 `onMounted` 执行；且页面还没渲染完成时 `onLoad` 就已触发，适合尽早发起接口请求。

---

### 20. nvue 与 vue 页面的区别

**答案要点：**
1. **定位**：`nvue`（native vue）是 uni-app 在 **App 端**提供的原生渲染页面，基于 Weex 引擎将模板直接渲染为 iOS/Android 原生控件；普通 `vue` 页面在 App 端走 WebView 渲染（H5 和小程序端编译时 `nvue` 仍会退化为普通 WebView/小程序渲染）。
2. **核心区别对比**：

| 维度 | vue 页面（App 端） | nvue 页面（App 端） |
| --- | --- | --- |
| 渲染引擎 | WebView 渲染 | 原生引擎（Weex）渲染 |
| 性能表现 | 常规页面流畅，超长列表/复杂动画易掉帧 | 启动更快、长列表/瀑布流/动画更接近原生 |
| CSS 支持 | 完整 Web CSS | **仅支持 Flex 布局**（默认 `flex-direction: column`），不支持百分比宽高等大量 Web CSS |
| 层级覆盖 | video/map 等原生组件层级问题 | 原生渲染，天然解决弹窗覆盖地图/视频的层级痛点（如 `subNVue`） |
| 样式作用域 | 支持全局样式继承 | 样式不继承（文字样式必须写在 `<text>` 上） |

3. **性能考量与选型**：不要全项目无脑用 `nvue`（CSS 限制多、开发和跨端成本高），典型用法是**主体用 `vue` 页面，仅在首页长列表、直播推流、地图浮层（`subNVue`）等高频性能或层级痛点页面局部使用 `nvue`**。

**追问点：**
- `nvue` 页面里为什么直接写 `<div>文字</div>` 或 `<view>文字</view>` 改字体颜色不生效？ → `nvue` 原生渲染下文本必须包裹在 `<text>` 标签中，且字体颜色、大小样式不能从父节点继承，必须直接设在 `<text>` 上。

---

### 21. uni-app x 与 UTS 简述

**答案要点：**
1. **定位**：`uni-app x` 是 DCloud 推出的下一代跨端框架，核心目标是在 App 端彻底脱离 JS 引擎与 WebView 桥接开销，实现**纯原生编译渲染**。
2. **UTS（Uni TypeScript）**：一门类 TypeScript 的强类型跨平台语言，编译时按目标端直接转译为各平台原生语言——Android 端编译为 **Kotlin**，iOS 端编译为 **Swift**，鸿蒙端编译为 **ArkTS**，Web/小程序端编译为 **JS/TS**。
3. **与传统 uni-app 的核心区别**：
   - 传统 uni-app（App 端）依赖 JS 引擎通过 Bridge 与原生通信，存在序列化和跨线程损耗；
   - `uni-app x`（`.uvue` 文件）直接把逻辑和 UI 编译为原生代码运行，无 JS 桥接瓶颈，启动速度和动画帧率大幅提升；
   - 生态上提供 **UTS 插件**（替代旧版原生插件机制），前端开发者可用类 TS 语法直接调用系统原生 SDK。
4. **取舍**：UTS 对类型严格（不支持弱类型隐式转换、部分动态 JS 特性受限），迁移老项目成本高于传统 uni-app，新开重性能 App 项目可重点评估。

**追问点：**
- 传统 uni-app 项目能用 UTS 插件吗？ → 可以，传统 uni-app 已支持引入 UTS 插件来封装原生能力，无需单独写 Java/OC 桥接。

---

## 五、跨端兼容与选型

### 22. rpx 与样式单位的坑

**答案要点：**
1. **rpx 原理**：微信小程序规定屏幕宽度恒为 `750rpx`（以 375px 物理逻辑宽度的设计稿为基准，`1px = 2rpx`），框架按设备屏幕宽度线性等比缩放。
2. **高频踩坑点**：
   - **大屏/平板/折叠屏灾难**：`rpx` 严格按屏宽等比放大，在 iPad 或折叠屏展开态下字体和按钮会变得极其巨大；需用媒体查询、限制容器最大宽度，或对文字/边框适当使用 `px`（uni-app 可配 `rpxMaxDeviceWidth`）；
   - **1px 细线发虚或消失**：`1rpx` 在 2x 屏上为 `0.5px`，部分低端 Android 机型会四舍五入为 `0px` 导致边框消失；细边框建议用 `1px` 配合 `transform: scaleY(0.5)` 伪元素方案；
   - **JS 动态计算混用单位**：`getSystemInfoSync()`、`getMenuButtonBoundingClientRect()`、Canvas 绘图返回的都是 **`px`**，切忌直接把数值拼上 `rpx` 单位；
   - **小程序样式隔离与标签选择器**：组件内避免直接写标签选择器或 `*` 通配符（小程序 WXSS 不支持 `*`）。

**追问点：**
- 如何在 JS 中做 `rpx` 和 `px` 的精准换算？ → `px = rpx * (windowWidth / 750)`，uni-app 直接提供了 `uni.upx2px(rpx)` 工具函数。

---

### 23. iOS 时间格式兼容问题

**答案要点：**
1. **坑的表现**：后端接口常返回 `'2026-05-01 12:00:00'` 或 `'2026-05-01'` 格式字符串，在 Chrome / Android V8 下 `new Date('2026-05-01 12:00:00')` 解析正常，但在 **iOS Safari / JSCore（微信 iOS 小程序、uni-app iOS）中直接返回 `Invalid Date`（时间戳为 `NaN`）**。
2. **原因**：ECMAScript 规范中 ISO 8601 格式要求日期与时间之间用 `T` 分隔（`YYYY-MM-DDTHH:mm:ss`），空格分隔属于非标准扩展；iOS 的 JavaScriptCore 对非标准日期字符串严格拒绝，且更兼容斜杠格式 `YYYY/MM/DD HH:mm:ss`。
3. **解决方案**：
   - 统一封装日期解析工具：将 `-` 替换为 `/`（注意仅替换日期分隔符，且若带时区后缀如 `+08:00` 或 `Z` 则应保留标准 ISO 8601 `T` 格式，不盲目替换）；
   - 最佳方案：**前后端约定直接传毫秒级时间戳**（`number`），或统一使用 `dayjs` 并显式传入格式化解析模板。

**代码：**
```js
export function parseSafeDate(input) {
  if (input instanceof Date) return input
  if (typeof input === 'number') return new Date(input)
  // 若已符合 ISO 8601（含 T 或 Z）直接解析，否则将 '-' 转为 '/'
  const normalized = /[TZ]/.test(input) ? input : input.replace(/-/g, '/')
  return new Date(normalized)
}
```

**追问点：**
- 为什么 `new Date('2026-05-01')` 和 `new Date('2026/05/01')` 在不同时区结果差 8 小时？ → 规范规定无时间部分的 `YYYY-MM-DD` 按 **UTC 零点**解析（东八区为早上 8 点），而 `YYYY/MM/DD` 按**本地时区零点**解析。

---

### 24. 滚动穿透、软键盘遮挡与安全区适配

**答案要点：**
1. **滚动穿透（弹窗打开时底层页面跟着滚动）**：
   - 小程序原生方案：在弹窗遮罩层加 `catchtouchmove="noop"` 阻止触摸事件冒泡；若弹窗内部本身需要滚动，内部改用 `<scroll-view scroll-y>`，或使用官方 `<page-meta page-style="overflow: hidden">` 动态锁住页面滚动；
   - H5 端：弹窗打开时给 `body` 加 `overflow: hidden` 或记录 `scrollTop` 配合 `position: fixed`。
2. **软键盘遮挡输入框与页面顶起错位**：
   - 小程序 `<input>` / `<textarea>` 默认 `adjust-position="true"` 会整体上推页面，可能把顶部自定义导航栏顶出视口；
   - 聊天/评论底栏等精准布局场景：设 `adjust-position="false"`，监听 `bindkeyboardheightchange`（或 `uni.onKeyboardHeightChange`）获取实时键盘高度，动态设置底部输入栏的 `bottom` / `padding-bottom`；
   - iOS H5 软键盘收起后页面留白/点击区域错位：在 `blur` 时轻微触发 `window.scrollTo(0, 0)` 复位。
3. **底部安全区适配（iPhone 刘海屏 / 灵动岛 Home Indicator）**：
   - CSS 原生方案：利用环境变量 `env(safe-area-inset-bottom)`（配合旧版兼容 `constant(safe-area-inset-bottom)`），给底部固定操作栏增加 `padding-bottom`；
   - JS 方案：通过 `wx.getWindowInfo().safeArea` 计算 `screenHeight - safeArea.bottom`。

**代码：**
```css
.fixed-footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  padding-bottom: constant(safe-area-inset-bottom); /* 兼容旧版 iOS */
  padding-bottom: env(safe-area-inset-bottom);
}
```

**追问点：**
- 为什么有时候加了 `catchtouchmove` 后，弹窗内部的 `<scroll-view>` 也滑不动了？ → 不能把 `catchtouchmove` 加在包裹 `scroll-view` 的外层节点上拦截内部手势，应该只加在遮罩层和弹窗非滚动头部区域，或用 `<page-meta>` 锁定底层页面。

---

### ★ 25. 自定义导航栏如何适配状态栏和胶囊按钮？

**答案要点：**
1. **开启自定义导航栏**：在页面配置中设置 `"navigationStyle": "custom"`（隐藏系统默认标题栏，页面内容将从屏幕最顶端 0px 开始渲染）。
2. **核心计算公式（必须精准对齐胶囊按钮）**：
   - 获取状态栏高度：`statusBarHeight`（新版微信推荐 `wx.getWindowInfo().statusBarHeight`，uni-app 可用 `uni.getSystemInfoSync().statusBarHeight`）；
   - 获取右上角胶囊按钮几何信息：`menu = wx.getMenuButtonBoundingClientRect()`（返回 `top`、`height`、`right`、`width`、`left`，单位均为 `px`）；
   - **导航栏内容区高度**：`navBarHeight = (menu.top - statusBarHeight) * 2 + menu.height`（上下留白对称，确保标题与胶囊垂直居中对齐）；
   - **自定义导航栏总高度**：`totalHeight = statusBarHeight + navBarHeight`；
   - **右侧避让宽度**：`rightGap = windowWidth - menu.left`（放置搜索框或操作按钮时避开胶囊）。
3. **跨端兼容细节**：
   - H5 端没有胶囊按钮（调用 `getMenuButtonBoundingClientRect` 会报错或无此 API），需用条件编译给出默认值（如 `statusBarHeight = 0`、`navBarHeight = 44`）；
   - 页面主体内容顶部需预留 `totalHeight` 的占位（或 `padding-top`），避免被 `position: fixed` 的自定义导航栏遮挡；
   - 部分 Android 机型冷启动瞬间胶囊位置可能异常，可做兜底值（`navBarHeight || 44`）。

**代码：**
```js
export function getNavBarMetrics() {
  const { statusBarHeight = 20, windowWidth = 375 } = wx.getWindowInfo()
  const menu = wx.getMenuButtonBoundingClientRect()
  const gap = Math.max(menu.top - statusBarHeight, 4)
  const navBarHeight = gap * 2 + menu.height
  return {
    statusBarHeight,
    navBarHeight,
    totalHeight: statusBarHeight + navBarHeight,
    capsuleWidth: menu.width,
    rightSafeWidth: windowWidth - menu.left,
  }
}
```

**追问点：**
- 为什么自定义导航栏要用 `px` 而不用 `rpx`？ → `statusBarHeight` 和胶囊按钮尺寸在不同机型上是固定的物理逻辑 `px`，与屏幕宽度不成线性比例，用 `rpx` 会导致标题与胶囊垂直错位。

---

### 26. Taro vs uni-app 怎么选？

**答案要点：**

| 维度 | uni-app | Taro（Taro 3/4） |
| --- | --- | --- |
| 技术栈 | **Vue 生态**（Vue 2 / Vue 3） | **多框架**（React 为主，也支持 Vue 3 / Solid） |
| 底层原理 | 偏**编译时**静态模板转换 + 轻量运行时 | 偏**运行时**模拟 DOM/BOM + 递归模板渲染 |
| 性能与包体积 | 编译产物更接近原生小程序，包体积通常更小 | 运行时模拟层有一定体积与递归更新开销，需注意长列表优化 |
| 语法灵活性 | 受静态编译约束，部分动态 Vue 语法（如 render 函数）受限 | 几乎完整支持 React JSX / Hooks / 动态渲染特性 |
| 多端覆盖 | 微信/各端小程序 + H5 + **App（5+ / nvue / uni-app x）** + 鸿蒙 | 各端小程序 + H5 + React Native / 鸿蒙（App 端偏 RN 路线） |
| 开发工具与生态 | 深度集成 HBuilderX（也支持 CLI + VSCode），插件市场丰富（uView 等） | 纯 CLI + VSCode 标准前端工程流，契合 React/TS/Webpack/Vite 体系 |

**选型结论**：
1. 团队主力是 **Vue 技术栈**，或有**一套代码同时覆盖小程序 + App + H5** 的强诉求 → 优先选 **uni-app**；
2. 团队主力是 **React + TypeScript 工程化体系**，希望复用 Web 端 React 组件与状态管理（Zustand/Redux），且核心目标以**各端小程序 + H5** 为主 → 优先选 **Taro**；
3. 如果只做**单一微信小程序**且对启动速度、包体积、Skyline 新特性要求极致 → 直接用**微信原生小程序**，少一层框架抽象和排坑成本。

**追问点：**
- 跨端框架到底能做到多少代码复用？ → 业务逻辑、接口层、状态管理通常可复用 85%+；但涉及支付、分享、导航栏、原生控件和平台审核规范时，仍需预留 10%~20% 的端差异适配成本。

---

## 本模块速记清单

1. **双线程是根源**：逻辑层（无 DOM）与渲染层（WebView/Skyline）经 Native 序列化通信，小程序 80% 的性能问题归根结底都在优化 `setData` 频次与数据量。
2. **生命周期记顺序**：`App.onLaunch → onShow → Page.onLoad → onShow → onReady`；路由栈上限 10 层，`switchTab` 清空非 tab 页且不能带 query。
3. **分包与瘦身**：主包/单分包 ≤ 2MB，图片字体放 CDN，配合 `preloadRule` 预下载、`lazyCodeLoading` 按需注入和分包异步化降启动耗时。
4. **登录与支付安全底线**：`session_key` 绝不下发前端，支付成功绝不单信前端回调，必须以微信服务端异步通知（验签 + 幂等）或后端查单为准。
5. **web-view 通信坑**：`wx.miniProgram.postMessage` 不是实时触发的，只在后退、分享、销毁等时机批量触发，实时传值需借助跳原生中间页或后端通道。
6. **无感刷新核心**：`401` 时靠全局刷新锁 `isRefreshing` + 待重试队列 `pendingQueue` 合并并发刷新，刷新后重放挂起请求。
7. **uni-app 本质**：编译时将 Vue 模板转为各端静态模板，运行时做数据 diff 调 `setData` 并抹平 `uni.*` API；条件编译 `#ifdef` 在构建期裁剪代码不占体积。
8. **跨端高频三坑**：iOS `new Date('YYYY-MM-DD HH:mm:ss')` 报 `NaN`（改 `/` 或时间戳）；`rpx` 在大屏易失真；自定义导航栏必须按 `statusBarHeight + 胶囊位置` 用 `px` 计算。
9. **选型一句话**：Vue 栈或重 App 选 uni-app，React 栈重工程化选 Taro，纯单端极致性能直接用原生小程序。
