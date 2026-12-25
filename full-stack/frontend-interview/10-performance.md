# 性能优化与监控

覆盖性能指标体系、测量手段、首屏优化全链路、渲染优化、内存泄漏排查，以及性能/错误监控 SDK 设计与项目案例表达。

## 目录

**一、性能指标与测量**
- ★ 1. 常见的 Web 性能指标有哪些？Core Web Vitals 是什么？
- ★ 2. INP 是什么？为什么替代了 FID？如何优化 INP？
- 3. LCP 和 CLS 分别如何优化？
- ★ 4. 如何测量页面性能？Lighthouse、Performance API、web-vitals 怎么用？

**二、首屏与加载优化**
- ★ 5. 首屏优化你会从哪些方面入手？（全链路）
- ★ 6. 页面白屏的原因有哪些？如何排查？
- ★ 7. preload、prefetch、preconnect、dns-prefetch 的区别？
- 8. 图片优化有哪些手段？
- ★ 9. 代码分割与路由懒加载如何实现？原理是什么？
- 10. 骨架屏的实现方案有哪些？
- 11. SSR / SSG / ISR 对首屏性能有什么影响？
- 12. HTTP 缓存与 CDN 在性能优化中的作用？

**三、渲染与运行时优化**
- ★ 13. 长列表如何优化？虚拟滚动原理与定高/不定高实现
- ★ 14. 一次性渲染十万条数据，如何不卡顿？（时间分片）
- 15. Web Worker 的使用场景、限制与通信开销（Transferable Objects）
- 16. 防抖和节流在渲染与滚动性能优化中的应用？
- 17. 如何写出高性能的动画？（Composite 层与 FLIP 技巧）
- 18. 重排与重绘如何减少？
- 19. 什么是 Long Task？如何拆分长任务？

**四、内存泄漏**
- ★ 20. 前端常见的内存泄漏场景有哪些？
- 21. 如何用 Chrome DevTools Memory 面板排查内存泄漏？

**五、监控体系**
- ★ 22. 如何设计一个前端性能监控 SDK？
- ★ 23. 前端错误监控如何实现？如何通过 Source Map 还原错误？
- 24. 监控数据上报为什么用 sendBeacon？有哪些上报策略？
- ★ 25. 面试中如何有说服力地讲一个性能优化实战案例？

---

## 一、性能指标与测量

### ★ 1. 常见的 Web 性能指标有哪些？Core Web Vitals 是什么？

**答案要点：**
1. **加载类**：TTFB（首字节时间，反映服务端+网络）、FP（首次绘制任意像素）、FCP（首次绘制文本/图片等内容）、LCP（视口内最大内容元素渲染完成时间）。
2. **交互类**：TBT（FCP 到 TTI 之间所有长任务超出 50ms 部分之和，实验室指标）、INP（页面整个生命周期中交互延迟的代表值，现场指标）。FID 已于 2024 年 3 月被 INP 替代。
3. **稳定性**：CLS（累积布局偏移，取会话窗口内偏移分数之和的最大值）。
4. **Core Web Vitals = LCP + INP + CLS**，Google 用于衡量用户体验和搜索排名，以 75 分位（P75）评估。
5. 实验室数据（Lighthouse，TBT 代替 INP）和现场数据（RUM、CrUX）要区分：前者可复现便于调试，后者反映真实用户。

| 指标 | 良好 | 需改进 | 差 |
| --- | --- | --- | --- |
| LCP | ≤ 2.5s | ≤ 4s | > 4s |
| INP | ≤ 200ms | ≤ 500ms | > 500ms |
| CLS | ≤ 0.1 | ≤ 0.25 | > 0.25 |
| FCP | ≤ 1.8s | ≤ 3s | > 3s |
| TTFB | ≤ 0.8s | ≤ 1.8s | > 1.8s |

**追问点：**
- TTI 为什么不常用了？→ 对网络波动敏感、波动大，Lighthouse 10 起已移除 TTI，以 TBT 衡量主线程阻塞。
- LCP 候选元素有哪些？→ img、svg 内 image、video 封面、CSS background-image（url）、包含文本的块级元素；用户交互后停止上报。
- CLS 如何计算？→ 单次偏移分数 = 影响比例 × 距离比例；用户输入后 500ms 内的偏移不计入。

---

### ★ 2. INP 是什么？为什么替代了 FID？如何优化 INP？

**答案要点：**
1. **INP（Interaction to Next Paint）**：统计页面生命周期内所有点击、触摸、键盘交互，从输入到下一帧绘制的延迟，取近似最差值（交互多时每 50 次忽略一个最大值）。
2. **FID 的缺陷**：只测**第一次**交互的**输入延迟**部分，不包含事件处理时长和渲染时长，大部分页面 FID 都很好，区分度低。
3. **INP 三段组成**：输入延迟（主线程被占用）+ 处理时长（事件回调执行）+ 呈现延迟（样式计算、布局、绘制）。
4. **优化**：
   - 减少输入延迟：拆分长任务、减少启动期脚本、第三方脚本延迟加载；
   - 缩短处理时长：回调只做必要的 UI 更新，非紧急逻辑用 `scheduler.yield()`/`setTimeout` 让出；React 中用 `useTransition`/`useDeferredValue` 标记低优先级更新；
   - 减少呈现延迟：控制 DOM 规模、避免布局抖动、使用 `content-visibility`。

**代码：**
```js
// 让出主线程，先让浏览器绘制交互反馈
function yieldToMain() {
  if (globalThis.scheduler?.yield) return scheduler.yield();
  return new Promise((r) => setTimeout(r, 0));
}

button.addEventListener('click', async () => {
  showLoading();          // 立即更新 UI
  await yieldToMain();    // 让浏览器先绘制
  heavyCompute();         // 再执行重逻辑
});
```

**追问点：**
- 如何定位慢交互？→ web-vitals 的 attribution 构建版本可拿到交互目标元素、各阶段耗时、LoAF（Long Animation Frames）脚本归因。
- 滚动算交互吗？→ 不算，INP 只统计点击、触摸、按键。

---

### 3. LCP 和 CLS 分别如何优化？

**答案要点：**
1. **LCP 拆解为四段**：TTFB → 资源加载延迟 → 资源加载耗时 → 元素渲染延迟，逐段优化。
2. **LCP 优化**：
   - TTFB：CDN、服务端缓存、SSR 流式输出；
   - 加载延迟：LCP 图片不要懒加载，直接写在 HTML 中（不要靠 JS 注入），加 `fetchpriority="high"` 或 `preload`；
   - 加载耗时：图片压缩、现代格式、响应式尺寸；
   - 渲染延迟：减少阻塞渲染的 CSS/JS，内联关键 CSS，字体 `font-display: swap`。
3. **CLS 优化**：
   - 图片/视频设置 `width`/`height` 或 `aspect-ratio` 预留空间；
   - 广告、动态内容预留占位，不在已有内容上方插入；
   - 字体用 `font-display: optional` 或 `size-adjust` 减少字体切换偏移；
   - 动画用 `transform` 而非改变 `top/height`。

**代码：**
```html
<img src="hero.avif" width="1200" height="600" fetchpriority="high" alt="hero" />
<link rel="preload" as="image" href="hero.avif" fetchpriority="high" />
```

**追问点：**
- bfcache 对指标有什么影响？→ 从 bfcache 恢复几乎瞬时展示，可提升 LCP；`unload` 事件、`Cache-Control: no-store` 会阻止 bfcache。

---

### ★ 4. 如何测量页面性能？Lighthouse、Performance API、web-vitals 怎么用？

**答案要点：**
1. **实验室工具**：Lighthouse（综合评分+诊断建议）、DevTools Performance 面板（火焰图、长任务、布局偏移）、WebPageTest（多地域多网络、瀑布图、视频对比）。
2. **现场数据**：CrUX（Chrome 真实用户数据，PageSpeed Insights 展示）、自建 RUM 监控。
3. **Performance API**：
   - `performance.getEntriesByType('navigation')` 获取导航各阶段时间（DNS、TCP、TTFB、DOMContentLoaded、load）；
   - `PerformanceObserver` 监听 `paint`、`largest-contentful-paint`、`layout-shift`、`longtask`、`event`、`resource` 等；
   - `performance.mark/measure` 自定义业务打点。
4. **web-vitals 库**：Google 官方，封装了 LCP/INP/CLS/FCP/TTFB 的标准计算逻辑（处理 bfcache、后台标签页、会话窗口等边界），推荐直接使用。

**代码：**
```js
import { onLCP, onINP, onCLS, onFCP, onTTFB } from 'web-vitals';

function report(metric) {
  const body = JSON.stringify({ name: metric.name, value: metric.value, rating: metric.rating, id: metric.id });
  navigator.sendBeacon('/analytics', body);
}
[onLCP, onINP, onCLS, onFCP, onTTFB].forEach((fn) => fn(report));

// 原生：导航时序
const [nav] = performance.getEntriesByType('navigation');
const timing = {
  dns: nav.domainLookupEnd - nav.domainLookupStart,
  tcp: nav.connectEnd - nav.connectStart,
  ttfb: nav.responseStart - nav.startTime,
  domReady: nav.domContentLoadedEventEnd - nav.startTime,
  load: nav.loadEventEnd - nav.startTime,
};

// 原生：长任务
new PerformanceObserver((list) => {
  list.getEntries().forEach((e) => console.log('longtask', e.duration));
}).observe({ type: 'longtask', buffered: true });
```

**追问点：**
- `performance.timing` 还能用吗？→ 已废弃，用 Navigation Timing Level 2（`getEntriesByType('navigation')`）。
- SPA 路由切换的性能怎么测？→ 自定义打点：路由开始 mark，页面关键内容渲染后 measure；或使用实验中的 Soft Navigations API。
- 跨域资源拿不到详细时间？→ 资源响应需带 `Timing-Allow-Origin` 头。

---

## 二、首屏与加载优化

### ★ 5. 首屏优化你会从哪些方面入手？（全链路）

**答案要点：**
1. **先度量后优化**：用 Lighthouse/RUM 找到瓶颈（TTFB 高？资源大？JS 执行长？），明确目标指标（如 LCP P75 < 2.5s）。
2. **网络层**：
   - DNS 预解析、preconnect；HTTP/2、HTTP/3 多路复用；
   - CDN 就近分发；Gzip/Brotli 压缩；
   - 强缓存 + 文件名 hash，HTML 协商缓存。
3. **资源层**：
   - 减少体积：Tree Shaking、代码压缩、按需引入组件库、移除冗余 polyfill（按 browserslist 构建）；
   - 代码分割：路由懒加载、第三方库单独 chunk 利用长缓存；
   - 图片：WebP/AVIF、懒加载、响应式；字体子集化。
4. **渲染层**：
   - 关键 CSS 内联，非关键 CSS 异步加载；JS 用 `defer`/`async`；
   - SSR/SSG 直出 HTML，减少白屏；骨架屏提升感知；
   - LCP 资源提升优先级（preload、`fetchpriority`）。
5. **代码/运行时**：减少首屏同步逻辑、接口并行请求或合并（BFF）、数据预取、长任务拆分。
6. **持续保障**：性能预算（bundle size 卡口进 CI）、线上监控告警。

**追问点：**
- 你项目中最有效的一项是什么？→ 用数据回答，如“路由懒加载+vendor 拆分使首屏 JS 从 1.2MB 降到 380KB，LCP 从 3.8s 降到 2.1s”。
- 如何分析打包体积？→ `rollup-plugin-visualizer`、`webpack-bundle-analyzer`。

---

### ★ 6. 页面白屏的原因有哪些？如何排查？

**答案要点：**
1. **加载慢导致的白屏**：
   - 网络慢、TTFB 高；
   - CSR 应用需等待 JS 下载+执行+请求接口后才渲染；
   - head 中同步 JS / 大 CSS 阻塞渲染。
2. **出错导致的白屏**：
   - JS 运行时错误导致根组件渲染失败（React 未加 Error Boundary 会整棵树卸载）；
   - 资源 404 / CDN 故障 / chunk 加载失败（发版后旧 chunk 被删除）；
   - 浏览器兼容性问题（低版本不支持语法，未转译）；
   - 路由配置错误、`publicPath`/`base` 配置错误导致资源路径错误。
3. **排查**：Console 错误 → Network 资源状态与瀑布图 → Performance 看主线程阻塞 → 线上靠监控（错误监控 + 白屏检测）复现环境信息。
4. **白屏检测方案**：页面加载后用 `document.elementsFromPoint` 在视口取若干采样点，若都命中 `html/body/#app` 容器则判定白屏；或用 MutationObserver 检测根节点是否有内容。
5. **解决**：SSR/预渲染、骨架屏、Error Boundary 降级 UI、chunk 加载失败自动重试/刷新、保留旧版本静态资源。

**代码：**
```js
// 采样点白屏检测
function isBlankScreen(containers = ['html', 'body', '#app']) {
  let empty = 0;
  const total = 18;
  for (let i = 1; i <= 9; i++) {
    const pts = [
      [(window.innerWidth * i) / 10, window.innerHeight / 2],
      [window.innerWidth / 2, (window.innerHeight * i) / 10],
    ];
    for (const [x, y] of pts) {
      const el = document.elementsFromPoint(x, y)[0];
      if (!el || containers.some((s) => el.matches(s))) empty++;
    }
  }
  return empty === total;
}
```

**追问点：**
- 动态 import 失败如何处理？→ 捕获 `ChunkLoadError`/Vite 的 `vite:preloadError` 事件，提示刷新或自动 reload 一次。

---

### ★ 7. preload、prefetch、preconnect、dns-prefetch 的区别？

**答案要点：**

| 提示 | 作用 | 优先级 / 时机 | 场景 |
| --- | --- | --- | --- |
| `dns-prefetch` | 只提前做 DNS 解析 | 低成本 | 第三方域名，兼容性好 |
| `preconnect` | DNS + TCP + TLS 提前建连 | 建连占资源，控制在少数关键域名 | 关键 CDN、API 域名 |
| `preload` | 高优先级提前加载**当前页**必需资源，不执行 | 高 | LCP 图片、关键字体、首屏 CSS 中引用的资源 |
| `prefetch` | 空闲时低优先级加载**未来页面**可能用到的资源 | 最低 | 下一路由 chunk |
| `modulepreload` | 预加载 ES module 并解析编译 | 高 | Vite 构建产物中依赖的 chunk |

1. `preload` 必须带 `as`，字体还需 `crossorigin`，否则会重复请求；3 秒内未使用会在控制台告警。
2. 滥用 preload 会挤占带宽，反而拖慢关键资源。
3. Webpack 魔法注释 `/* webpackPrefetch: true */` 生成 prefetch；Vite 自动为动态导入的依赖注入 `modulepreload`。
4. 更进一步：Speculation Rules API（Chromium）可做整页预渲染（prerender）。

**代码：**
```html
<link rel="dns-prefetch" href="//cdn.example.com" />
<link rel="preconnect" href="https://cdn.example.com" crossorigin />
<link rel="preload" href="/fonts/main.woff2" as="font" type="font/woff2" crossorigin />
<link rel="prefetch" href="/assets/detail.js" />
```

**追问点：**
- preload 和 async/defer 区别？→ preload 只下载不执行，执行时机由你控制；defer 下载后等 HTML 解析完按序执行。
- 103 Early Hints？→ 服务端在最终响应前先发送 103 带 Link 头，让浏览器提前 preload/preconnect。

---

### 8. 图片优化有哪些手段？

**答案要点：**
1. **格式选择**：WebP（比 JPEG 小约 25-35%）、AVIF（压缩率更高，编码慢，现代浏览器已普遍支持）；图标用 SVG / iconfont；用 `<picture>` 降级。
2. **尺寸适配**：`srcset` + `sizes` 按屏幕宽度和 DPR 加载合适尺寸；CDN 图片服务按参数裁剪（如 `?w=400&format=avif`）。
3. **懒加载**：原生 `loading="lazy"`；或 IntersectionObserver 实现；**首屏 LCP 图片不要懒加载**。
4. **优先级**：`fetchpriority="high"` 提升关键图片；`decoding="async"` 异步解码。
5. **压缩**：构建时压缩（imagemin/sharp），渐进式 JPEG；小图可内联 base64（注意会增加 HTML/CSS 体积且无法单独缓存）。
6. **占位**：设置宽高避免 CLS；低质量模糊占位（LQIP）、主色占位。

**代码：**
```html
<picture>
  <source srcset="a-800.avif 800w, a-1600.avif 1600w" type="image/avif" />
  <source srcset="a-800.webp 800w, a-1600.webp 1600w" type="image/webp" />
  <img src="a-800.jpg" sizes="(max-width: 600px) 100vw, 50vw"
       width="800" height="450" loading="lazy" decoding="async" alt="" />
</picture>
```

```js
// IntersectionObserver 懒加载
const io = new IntersectionObserver((entries) => {
  entries.forEach((e) => {
    if (e.isIntersecting) {
      e.target.src = e.target.dataset.src;
      io.unobserve(e.target);
    }
  });
}, { rootMargin: '200px' });
document.querySelectorAll('img[data-src]').forEach((img) => io.observe(img));
```

**追问点：**
- 为什么不用 scroll + getBoundingClientRect？→ 频繁触发且 getBoundingClientRect 会强制同步布局，IntersectionObserver 异步且由浏览器优化。

---

### ★ 9. 代码分割与路由懒加载如何实现？原理是什么？

**答案要点：**
1. **原理**：动态 `import()` 返回 Promise，构建工具遇到它会将模块拆为独立 chunk，运行时按需通过 `<script>`（Webpack 的 JSONP 机制）或原生 ESM 加载。
2. **路由懒加载**：Vue Router `component: () => import('./Page.vue')`；React `React.lazy(() => import('./Page'))` + `<Suspense>`。
3. **拆包策略**：
   - 第三方库拆 vendor（变动少，长缓存）；大库（echarts、monaco）单独拆；
   - Webpack `splitChunks`，Vite/Rollup `build.rollupOptions.output.manualChunks`（Rolldown 下有 `advancedChunks` 等对应配置）；
   - 避免拆得过碎导致请求过多，也避免公共模块重复打包。
4. **组件级懒加载**：弹窗、图表、富文本编辑器等非首屏重组件按交互/可见时加载。
5. **配合预取**：hover 链接或空闲时预取下一页 chunk，兼顾首屏和切换速度。

**代码：**
```jsx
import { lazy, Suspense } from 'react';
const Dashboard = lazy(() => import('./pages/Dashboard'));

export default function App() {
  return (
    <Suspense fallback={<Skeleton />}>
      <Dashboard />
    </Suspense>
  );
}
```

```js
// vite.config.js
export default {
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules')) {
            if (id.includes('echarts')) return 'echarts';
            return 'vendor';
          }
        },
      },
    },
  },
};
```

**追问点：**
- Tree Shaking 依赖什么？→ ESM 静态结构；`sideEffects: false` 声明无副作用；CommonJS 难以摇树。
- 懒加载 chunk 加载失败？→ 重试封装 `retry(() => import(...))`，失败展示兜底并引导刷新。

---

### 10. 骨架屏的实现方案有哪些？

**答案要点：**
1. **作用**：在内容加载前展示页面大致结构，降低感知等待，减少白屏和布局偏移。
2. **方案**：
   - **手写骨架组件**：灵活、和真实布局一致，成本较高（组件库如 Ant Design `Skeleton`）；
   - **HTML 内联骨架**：直接写入 `index.html` 的 `#app` 中，JS 未加载前就能显示，解决 CSR 白屏；框架挂载时自动替换；
   - **构建时自动生成**：用 Puppeteer 打开页面，遍历 DOM 将文本/图片替换为灰块，导出 HTML 注入模板；
   - **SSR 直出**：直接输出真实内容，无需骨架。
3. 骨架尺寸需与真实内容一致，否则替换时产生 CLS；配合 shimmer 动画使用 `transform`/`background-position`。

**代码：**
```css
.skeleton {
  background: linear-gradient(90deg, #eee 25%, #f5f5f5 37%, #eee 63%);
  background-size: 400% 100%;
  animation: shimmer 1.4s ease infinite;
}
@keyframes shimmer {
  0% { background-position: 100% 50%; }
  100% { background-position: 0 50%; }
}
```

**追问点：**
- 骨架屏和 loading 菊花的区别？→ 骨架屏提供结构预期，感知更快，且占位稳定避免 CLS。

---

### 11. SSR / SSG / ISR 对首屏性能有什么影响？

**答案要点：**

| 方案 | 渲染时机 | FCP/LCP | TTFB | 适用场景 |
| --- | --- | --- | --- | --- |
| CSR | 浏览器 | 慢（需等 JS） | 快 | 后台系统、强交互 |
| SSR | 每次请求服务端 | 快 | 较慢（服务端渲染耗时） | 内容个性化、SEO |
| SSG | 构建时 | 最快（CDN 静态） | 最快 | 文档、博客、营销页 |
| ISR | 构建时 + 按周期/按需后台重新生成 | 快 | 快 | 数据会变但可容忍短暂过期的内容页 |

1. SSR 让用户更早看到内容，但页面需**水合（Hydration）**后才可交互，水合期间 JS 执行会影响 INP/TBT。
2. 优化方向：流式 SSR（React 18+ `renderToPipeableStream` + Suspense）、选择性水合、岛屿架构（Astro）、React Server Components 减少客户端 JS。
3. SSR 增加服务器成本和复杂度，需做缓存（页面级/组件级）和降级（服务端异常回退 CSR）。

**追问点：**
- 什么是水合不匹配？→ 服务端与客户端渲染结果不一致（如使用 `Date.now()`、`window`），会告警或重新渲染。

---

### 12. HTTP 缓存与 CDN 在性能优化中的作用？

**答案要点：**
1. **强缓存**：`Cache-Control: max-age=31536000, immutable`，命中直接读本地，不发请求；用于带 hash 的静态资源。
2. **协商缓存**：`ETag/If-None-Match`、`Last-Modified/If-Modified-Since`，命中返回 304；用于 HTML 入口（`Cache-Control: no-cache`）。
3. **最佳实践**：HTML 不强缓存，静态资源文件名带 contenthash 强缓存一年，发版只需更新 HTML 引用。
4. **CDN**：就近节点降低 RTT、减轻源站压力、支持边缘压缩/图片处理/HTTP3；注意发版时缓存刷新与回源策略。
5. **Service Worker**：可实现离线缓存、stale-while-revalidate 等策略（Workbox）。

**追问点：**
- contenthash 和 chunkhash 区别？→ contenthash 按文件内容生成，CSS 抽离后修改 JS 不影响 CSS 的 hash，更适合长缓存。

---


## 三、渲染与运行时优化

### ★ 13. 长列表如何优化？虚拟滚动原理与定高/不定高实现

**答案要点：**
1. **瓶颈本质**：几万条数据直接渲染会导致 DOM 节点爆炸（内存飙升、样式计算与 Layout 极慢、滚动掉帧）。
2. **常见方案对比**：分页（体验割裂）→ 滚动懒加载（滚多了 DOM 仍累积）→ **虚拟滚动（Virtual List，根本解）** → `content-visibility: auto`（辅助，跳过屏外绘制但 DOM 仍在）。
3. **虚拟滚动核心原理**：只渲染**可视区域 + 上下缓冲区（buffer）**内的少量 DOM（通常 20~30 个），通过撑高容器产生真实滚动条，再用 `transform: translateY(offset)` 将可视区列表精准定位到滚动位置。
4. **定高实现**（O(1) 计算）：
   - 总高度：`totalHeight = list.length * itemHeight`
   - 起始索引：`start = Math.floor(scrollTop / itemHeight)`
   - 结束索引：`end = start + Math.ceil(viewportHeight / itemHeight)`
   - 上下各扩 `buffer` 条防白屏，偏移量：`offset = renderStart * itemHeight`。
5. **不定高（动态高度）实现**：
   - **预估高度**：初始化位置缓存表 `positions[i] = { top, bottom, height: estimatedHeight }`。
   - **二分查找**：滚动时在有序的 `positions` 中按 `scrollTop` 二分查找 `startIndex`（O(log N)）。
   - **渲染后修正**：元素渲染/图片加载后用 `ResizeObserver` 测量真实高度，回填 `positions[i]` 并累加修正后续项的 `top`/`bottom` 和容器总高度。
   - **滚动锚定**：若修正的是当前视口上方的项，需同步调整 `scrollTop += delta`，防止画面跳动。
6. **工程选型**：React 用 `@tanstack/react-virtual`、`react-window`；Vue 用 `vue-virtual-scroller`。

**代码：**
```js
// 定高虚拟列表核心计算（框架无关）
function calcFixedVirtualRange({ scrollTop, viewportHeight, itemHeight, total, buffer = 5 }) {
  const visibleCount = Math.ceil(viewportHeight / itemHeight);
  const rawStart = Math.floor(scrollTop / itemHeight);
  const start = Math.max(0, rawStart - buffer);
  const end = Math.min(total, rawStart + visibleCount + buffer);
  return {
    start,
    end,
    offsetY: start * itemHeight,
    totalHeight: total * itemHeight,
  };
}

// 不定高：二分查找第一个 bottom > scrollTop 的索引
function findStartIndex(positions, scrollTop) {
  let lo = 0, hi = positions.length - 1, ans = hi;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (positions[mid].bottom > scrollTop) {
      ans = mid;
      hi = mid - 1;
    } else {
      lo = mid + 1;
    }
  }
  return ans;
}
```

**追问点：**
- 快速拖动滚动条出现短暂白屏怎么优化？→ 增大上下 `buffer` 缓冲区、用 `rAF` 节流滚动计算、列表项结构尽量轻量化（避免重阴影/复杂嵌套），或展示轻占位骨架。
- 虚拟列表如何支持 `Ctrl+F` 页内搜索和无障碍？→ 浏览器原生 `Ctrl+F` 搜不到未渲染 DOM，通常需要自定义搜索栏过滤数据源并调用 `scrollToIndex(i)` 定位。

---

### ★ 14. 一次性渲染十万条数据，如何不卡顿？（时间分片）

**答案要点：**
1. **为什么会卡死**：一次性创建 10 万个 DOM 节点会形成数秒的超级长任务，阻塞主线程的渲染管线和用户交互，导致页面假死。
2. **第一反应先反问业务**：真需要一次性挂 10 万个 DOM 吗？**优先方案是分页或虚拟滚动**；只有在无法改结构、确需逐步全量挂载（或全量计算）的场景，才用**时间分片（Time Slicing）**。
3. **时间分片原理**：把 10 万条数据拆成每批小块（如每批 20~50 条，或按帧内时间预算 ≤ 8ms 动态控制），利用 **`requestAnimationFrame`** 逐帧插入，每批用 **`DocumentFragment`** 合并减少重排次数，让浏览器在批次之间完成绘制与响应输入。
4. **优化细节**：
   - `rAF` 相比 `setTimeout(fn, 0)` 更贴合屏幕刷新节奏，避免与绘制时机错位导致丢帧闪屏。
   - 切勿每次循环都直接 `appendChild` 到真实 DOM；必须先放入 `DocumentFragment` 再一次性挂载。
   - 若页面卸载或重新搜索，记得用 `cancelAnimationFrame` 中断旧的分片任务，避免竞态与内存浪费。
   - 纯数据加工（如排序/过滤 10 万条记录）应放在 **Web Worker** 中执行，避免占主线程。

**代码：**
```js
function renderInChunks(list, container, chunkSize = 50) {
  let index = 0;
  let rafId = 0;

  function step() {
    const frag = document.createDocumentFragment();
    const end = Math.min(index + chunkSize, list.length);
    for (; index < end; index++) {
      const li = document.createElement('li');
      li.textContent = list[index];
      frag.appendChild(li);
    }
    container.appendChild(frag);
    if (index < list.length) {
      rafId = requestAnimationFrame(step);
    }
  }

  rafId = requestAnimationFrame(step);
  return () => cancelAnimationFrame(rafId); // 返回取消函数
}
```

**追问点：**
- 时间分片的局限性？→ 虽然渲染过程中页面不卡死，但最终 10 万个 DOM 仍全量存在于页面中，内存占用高且后续触发全局重排依然很慢；因此长列表展示**首选虚拟滚动**。
- 如何避免每批数量写死在不同设备上过慢或过快？→ 改用时间预算控制：在 `step` 内循环判断 `performance.now() - start < 8`（每帧留足 8ms 给浏览器样式/布局/绘制）。

---

### 15. Web Worker 的使用场景、限制与通信开销（Transferable Objects）

**答案要点：**
1. **本质**：浏览器提供的独立后台线程（Dedicated Worker / Shared Worker / Service Worker），执行 CPU 密集型 JS 任务而不阻塞主线程渲染与用户交互。
2. **典型场景**：
   - 大文件分片计算哈希（如 SparkMD5 秒传）、前端压缩/解压（ZIP/Gzip）；
   - Canvas 离屏渲染（`OffscreenCanvas`）、图片滤镜/WebAssembly 音视频编解码；
   - 大体量数据解析/导出（Excel/CSV 生成、10 万行表格排序过滤、大 JSON diff）；
   - 代码编辑器语法高亮/Linter、本地向量检索或轻量 AI 推理（ONNX/WebGPU）。
3. **核心限制**：
   - **不能直接操作 DOM**、无法访问 `window`/`document`/`localStorage`；
   - 受同源策略限制（可用 Blob URL 绕过独立脚本文件限制）；
   - 创建 Worker 本身有启动和内存开销（约数 MB、数十 ms），应**复用 Worker 池**而非频繁创建销毁。
4. **通信机制与开销优化**：
   - **默认 `postMessage`（结构化克隆 Structured Clone）**：深拷贝数据，传输几十 MB 的 `ArrayBuffer` 会有明显拷贝耗时与内存翻倍。
   - **Transferable Objects（零拷贝转移）**：对 `ArrayBuffer`、`MessagePort`、`ImageBitmap`、`OffscreenCanvas` 可通过第二参数转移所有权（O(1) 零拷贝），**转移后发送方该 buffer 变为空（detached）不可再读**。
   - **SharedArrayBuffer + Atomics**：多核真正共享同一块内存，零拷贝且双方可读写，但需开启跨源隔离响应头（`COOP: same-origin` + `COEP: require-corp`）。

**代码：**
```js
// main.js：使用 Transferable Objects 零拷贝传输大二进制数据
const worker = new Worker(new URL('./hash.worker.js', import.meta.url), { type: 'module' });

const buffer = new ArrayBuffer(32 * 1024 * 1024); // 32MB
// 第二参数声明转移所有权，几乎零拷贝开销
worker.postMessage({ buffer }, [buffer]);
console.log(buffer.byteLength); // 0（所有权已移交 Worker）

worker.onmessage = (e) => console.log('MD5:', e.data.hash);
```

**追问点：**
- 什么时候**不应该**用 Web Worker？→ 计算量很小（< 几毫秒）却需要传输大量复杂嵌套 JS 对象时，结构化克隆的序列化开销反而大于直接主线程计算。
- Worker 里怎么优雅地像普通异步函数一样调用？→ 使用 **Comlink**（Google 出品），基于 Proxy + MessageChannel 将 Worker 通信封装为透明的 `await workerApi.compute()`。

---

### 16. 防抖和节流在渲染与滚动性能优化中的应用？

**答案要点：**
1. **本质区别**：
   - **防抖（Debounce）**：连续触发时不断重置计时器，**停止触发后 N ms 才执行一次**（可配 `leading` 立即执行）。适合“只要最终结果”的场景。
   - **节流（Throttle）**：高频触发时按固定间隔（每 N ms 最多执行一次）稀释频率。适合“需要持续反馈”的场景。
2. **渲染与交互场景选型**：

| 场景 | 策略 | 原因 |
|---|---|---|
| 搜索框联想 / 表单校验 | 防抖（200~300ms） | 避免每次按键都发请求或重算 |
| `window.resize` 重算布局 / 图表重绘 | 防抖（150~200ms） | 拖拽窗口期间无需高频重排 |
| 滚动加载、吸顶判断、鼠标拖拽位置 | 节流（时间间隔或 **rAF 节流**） | 滚动过程需要平滑连续反馈 |
| 按钮防连点提交 | 立即执行防抖（leading）或状态锁 | 首次立即响应，防重复下单 |

3. **rAF 节流（视觉更新最佳实践）**：
   - 对涉及 DOM 样式/位置更新的 `scroll` / `mousemove` / `pointermove`，用 `requestAnimationFrame` 做节流比固定 `setTimeout(16ms)` 更好：每帧最多执行一次且与显示器刷新率精准对齐，绝不浪费计算在不会显示的中间帧上。
4. **进一步替代方案**：
   - 滚动事件监听器加 `{ passive: true }` 避免阻塞合成线程滚动；
   - 曝光/触底/吸顶尽量用 **`IntersectionObserver`**，尺寸监听用 **`ResizeObserver`**，从根源消除高频事件回调。

**代码：**
```js
// 视觉更新专用的 rAF 节流
function rafThrottle(fn) {
  let ticking = false;
  let lastArgs = null;
  return function (...args) {
    lastArgs = args;
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      ticking = false;
      fn.apply(this, lastArgs);
    });
  };
}

// 滚动时安全更新进度条（passive + rAF 节流）
window.addEventListener('scroll', rafThrottle(() => {
  const ratio = window.scrollY / (document.documentElement.scrollHeight - window.innerHeight);
  progressBar.style.transform = `scaleX(${ratio})`;
}), { passive: true });
```

**追问点：**
- React 中在函数组件里直接写 `debounce(fn, 300)` 有什么坑？→ 每次重渲染都会重新创建防抖函数导致计时器丢失；需用 `useMemo` 缓存（注意处理闭包拿到旧 state，配合 ref 或 `useEffectEvent`），并卸载时 `cancel()`。

---

### 17. 如何写出高性能的动画？（Composite 层与 FLIP 技巧）

**答案要点：**
1. **黄金原则：只触发合成（Composite）阶段**
   - 优先动画 **`transform`**（位移/缩放/旋转）与 **`opacity`**（以及现代浏览器已合成加速的 `clip-path`/`filter` 简单场景），完全跳过 Layout 和 Paint，交给合成线程 + GPU 执行，即使主线程繁忙也能保持 60/120fps。
   - 避免直接动画 `top`/`left`/`width`/`height`/`margin`，它们每帧都会触发全链路重排与重绘。
2. **合理使用合成层与 `will-change`**：
   - 正在运行的 CSS `transform`/`opacity` 动画会自动提升合成层；若起帧掉帧，可在动画开始前临时添加 `will-change: transform`，**动画结束后务必移除**，防止 GPU 内存暴涨（层爆炸）。
3. **FLIP 动画技巧（化“重排动画”为“合成动画”）**：
   - 场景：列表重排、卡片展开、共享元素过渡等必然涉及最终几何位置/尺寸变化的动画。
   - 四步法：
     - **F（First）**：用 `getBoundingClientRect()` 记录元素初始位置；
     - **L（Last）**：直接修改 DOM/class 让元素瞬间到达最终布局状态，再测终点矩形；
     - **I（Invert）**：计算差值 `dx, dy, sx, sy`，立刻给元素加上反向 `transform` 让它视觉上“回到”起点（只触发一次布局）；
     - **P（Play）**：下一帧移除 `transform` 并开启 `transition: transform 300ms`，整个过程**100% 在合成层流畅播放**。
4. **动画引擎选型**：
   - 简单状态过渡用 **CSS Transitions / Animations**；
   - 需要 JS 编排/暂停/倍速/进度控制优先用 **Web Animations API (`el.animate()`)**，可同样运行在合成线程；
   - 复杂物理弹簧动画可用 `rAF` 逐帧计算 `transform`；多页面/DOM 结构切换过渡可用现代原生 **View Transitions API (`document.startViewTransition`)**。

**代码：**
```js
// FLIP 技巧核心实现
function flipAnimate(el, applyFinalLayout) {
  const first = el.getBoundingClientRect(); // First
  applyFinalLayout();                        // 触发最终布局变化
  const last = el.getBoundingClientRect();  // Last

  const dx = first.left - last.left;
  const dy = first.top - last.top;
  const sx = first.width / last.width;
  const sy = first.height / last.height;

  // Invert + Play（使用 Web Animations API，无需手动清理 transition）
  el.animate(
    [
      { transformOrigin: 'top left', transform: `translate(${dx}px, ${dy}px) scale(${sx}, ${sy})` },
      { transformOrigin: 'top left', transform: 'none' },
    ],
    { duration: 300, easing: 'cubic-bezier(0.2, 0, 0, 1)' }
  );
}
```

**追问点：**
- 为什么 CSS `animation` 里同时改 `transform` 和 `width` 还是会卡？→ 只要任意属性触发布局/绘制，该帧就必须回到主线程跑完 Layout/Paint，合成线程独立加速的优势会丧失。
- 粒子/万级元素动画用 DOM 还是 Canvas/WebGL？→ DOM 节点过多时即使走合成层也会层爆炸，应改用 Canvas 2D / WebGL（PixiJS / Three.js）。

---

### 18. 重排与重绘如何减少？

**答案要点：**
1. **CSS 样式层面**：
   - 动画用 `transform`/`opacity` 替代 `left`/`top`/`width`/`height`；
   - 复杂动画元素设为 `position: absolute/fixed` 脱离文档流，缩小重排影响范围；
   - 避免 `table` 布局（局部改动易牵动整表重排）；
   - 使用 **`contain: layout paint`**（建立布局与绘制边界，内部变化不影响外部）和 **`content-visibility: auto`**（配合 `contain-intrinsic-size` 跳过屏外子树渲染）。
2. **JS 与 DOM 操作层面**：
   - **读写分离，杜绝布局抖动（Layout Thrashing）**：不要在循环中交替修改样式和读取 `offsetWidth`/`scrollTop`/`getBoundingClientRect()`/`getComputedStyle()`；先批量读完再统一写（或放进 `rAF`）。
   - **合并样式变更**：通过切换 `className` 或一次性写 `cssText`，避免逐条改 `el.style.xxx`。
   - **离线批量更新 DOM**：使用 `DocumentFragment`、先 `display: none` 修改完再恢复、或克隆节点修改后 `replaceChild`（现代框架如 React/Vue 的批量异步更新已自动合并同类操作）。
   - **控制 DOM 规模**：大列表上虚拟滚动，减少 DOM 节点总数与嵌套深度（单页建议节点数 < 1500）。

**代码：**
```css
/* 屏外长区块跳过布局与绘制，显著降低初始与滚动重排成本 */
.feed-card {
  content-visibility: auto;
  contain-intrinsic-size: auto 240px; /* 预估高度防滚动条跳动 */
}
```

**追问点：**
- Vue/React 有了虚拟 DOM 和批量更新，为什么还会发生强制同步布局？→ 如果业务代码在 `useLayoutEffect` / `watch` / 事件回调中直接操作真实 DOM ref 并读写交替（例如逐个测量子元素高度再写 `style.height`），同样会绕过框架触发强制同步布局。

---

### 19. 什么是 Long Task？如何拆分长任务？

**答案要点：**
1. **定义**：主线程中连续执行超过 **50ms** 的任务称为 **Long Task**；连续多个长任务直接拉高 TBT（实验室）与 INP（现场），表现为点击无反应、滚动卡顿。Chrome 还提供更细粒度的 **Long Animation Frames（LoAF）** API 用于追踪超过 50ms 的帧及归因脚本。
2. **拆分长任务的 5 种核心手段**：
   - **`scheduler.yield()`（现代首选）**：将控制权交还主线程让浏览器先处理用户输入和渲染，之后以**高于普通 `setTimeout` 的继承优先级**续跑剩余任务，避免被其他脚本插队；不支持的浏览器降级为 `setTimeout(0)`。
   - **按时间预算分片**：循环处理大数组时，每执行一段检查 `performance.now() - start >= 50`（或 `navigator.scheduling?.isInputPending()` 检测到有待处理的点击/按键），立刻 `await yieldToMain()`。
   - **Web Worker 离线计算**：将纯 CPU 重计算（解析、排序、加密、压缩）彻底移出主线程。
   - **框架并发特性**：React 18/19 用 **`startTransition` / `useTransition` / `useDeferredValue`** 把非紧急状态更新标记为可中断过渡，保证输入框/点击优先响应。
   - **懒执行与按需加载**：非首屏初始化逻辑（埋点 SDK、客服插件、非可视组件）延迟到首屏之后或 `requestIdleCallback` 执行。

**代码：**
```js
function yieldToMain() {
  if (globalThis.scheduler?.yield) return scheduler.yield();
  return new Promise((resolve) => setTimeout(resolve, 0));
}

async function processHugeTasks(tasks) {
  let deadline = performance.now() + 50;
  for (const task of tasks) {
    task();
    // 有用户输入等待，或当前切片超时，则主动让出主线程
    if (navigator.scheduling?.isInputPending?.() || performance.now() >= deadline) {
      await yieldToMain();
      deadline = performance.now() + 50;
    }
  }
}
```

**追问点：**
- 为什么 `Promise.resolve().then()` 不能用来拆分长任务？→ 微任务在当前宏任务末尾立即清空执行，不会把控制权交还给浏览器渲染或事件分发，必须通过宏任务（`scheduler.yield` / `setTimeout` / `MessageChannel`）让出。

---

## 四、内存泄漏

### ★ 20. 前端常见的内存泄漏场景有哪些？

**答案要点：**
1. **未清理的定时器与回调**：组件卸载时忘记 `clearInterval` / `clearTimeout` / `cancelAnimationFrame`，回调闭包会持续保活组件实例及其关联的大数据。
2. **未解绑的事件监听与观察者**：给 `window`/`document`/全局 EventBus 绑定监听器后未 `removeEventListener`（推荐统一用 `AbortController` 管理）；忘记调用 `IntersectionObserver`/`ResizeObserver`/`MutationObserver` 的 `.disconnect()`。
3. **游离 DOM（Detached DOM）**：节点已从页面移除，但 JS 数组、Map、第三方图表实例（如 ECharts 未调用 `chart.dispose()`）或闭包仍持有该 DOM 或其子节点的引用，导致整棵 DOM 子树无法释放。
4. **不当闭包引用**：长生命周期的回调意外捕获了同一词法作用域下的大对象（V8 同一函数内多个闭包共享同一个 Context，哪怕某闭包没用到大对象，只要另一个同级闭包引用了它，都会一起被保活）。
5. **无限增长的全局缓存 / 集合**：模块级 `Map`/`Set`/数组只增不减（如缓存接口结果、日志队列）；未限流时随停留时间线性增长，应改用 **LRU 缓存**或 **`WeakMap`/`WeakSet`**。
6. **意外全局变量与开发残留**：非严格模式下漏写 `let/const` 挂到 `window`；生产环境保留大量 `console.log(largeObj)`（打开 DevTools 时控制台会持有打印对象的强引用）。

**代码：**
```js
// ✅ 推荐：组件/模块统一使用 AbortController 清理全部监听
function setupModule(el) {
  const ac = new AbortController();
  const { signal } = ac;

  window.addEventListener('resize', onResize, { signal });
  document.addEventListener('keydown', onKeydown, { signal });
  const ro = new ResizeObserver(onElResize);
  ro.observe(el);

  return () => {
    ac.abort();      // 一键解绑所有事件
    ro.disconnect(); // 释放观察者与 DOM 引用
  };
}
```

**追问点：**
- SPA 为什么比传统多页应用更容易暴露内存泄漏？→ 传统多页每次跳转都会销毁整个渲染上下文释放内存；SPA 长时间不刷新页面，每次路由切换泄漏一点，几小时后就会明显卡顿甚至标签页崩溃（OOM）。

---

### 21. 如何用 Chrome DevTools Memory 面板排查内存泄漏？

**答案要点：**
1. **前置准备**：尽量在**无痕模式**排查（排除浏览器插件干扰），必要时用生产构建（开发模式 HMR/StrictMode 会额外保活对象）。
2. **第一步：确认是否存在泄漏（Performance 面板）**
   - 勾选 `Memory` 录制，重复执行“进入页面/打开弹窗 → 退出/关闭”3~5 次，每次点击工具栏**垃圾桶图标强制 GC**。
   - 若 JS Heap 曲线、DOM Nodes 数量或 Listeners 数量在 GC 后仍呈**阶梯式上升**无法回到基线，即可确诊泄漏。
3. **第二步：三快照对比法（Memory → Heap snapshot）**
   - **快照 1（基线）**：先点 GC，拍下 S1；
   - **操作一轮**：打开并关闭可疑模块，点 GC，拍下 S2；
   - **再操作一轮**：重复同样动作，点 GC，拍下 S3（对比 S3 与 S2 可排除首次初始化的正常缓存干扰）。
   - 切到 **Comparison（对比）** 视图（对比 S3 vs S2）或选 **Objects allocated between Snapshot 1 and 2**，按 `# Delta` / `Size Delta` 降序排列。
4. **第三步：看懂关键字段与 Retainers 引用链**
   - **`Shallow Size`**：对象自身占用的直接内存；**`Retained Size`**：释放该对象后连带可释放的总内存（排查重点看 Retained Size 大且 Delta > 0 的对象）。
   - 在过滤框搜 **`Detached`** 直接揪出所有游离 DOM。
   - 选中可疑对象，看下方 **Retainers（保留树）**，沿 `Distance` 递增方向逐层上溯到 `Window`/闭包/事件监听，点击右侧源码链接即可定位罪魁祸首。
5. **辅助利器：Allocation instrumentation on timeline**
   - 录制操作过程，时间轴上**蓝色竖条**代表分配后至今未回收的内存，**灰色**代表已回收；框选蓝色竖条即可直接看到分配时的调用栈。

**追问点：**
- 为什么一定要做“三次快照”而不是两次？→ 第一次执行操作往往会触发懒加载模块、字体缓存、组件池等一次性合法内存分配，对比 S2 vs S1 噪音大；对比 S3 vs S2 能精准分离出“每次重复都增长”的真正泄漏。

---

## 五、监控体系

### ★ 22. 如何设计一个前端性能监控 SDK？

**答案要点：**
1. **核心架构分层**：**采集层（Collectors）→ 处理层（Processor：标准化/脱敏/采样/缓存队列）→ 上报层（Transport：sendBeacon/降级）→ 消费端（聚合分析/告警大盘）**。
2. **采集维度全覆盖**：
   - **Web Vitals**：直接集成官方 `web-vitals`（或自研 `PerformanceObserver`），采集 LCP、INP、CLS、FCP、TTFB 及归因信息（attribution）。
   - **页面加载与路由**：`PerformanceNavigationTiming` 拆解 DNS/TCP/TLS/TTFB/DCL/Load；SPA 通过劫持 `history.pushState`/`replaceState` + `popstate` 统计路由切换耗时。
   - **资源与慢接口**：`PerformanceObserver({ type: 'resource' })` 监控慢资源/大体积/缓存命中率（`transferSize === 0`）；AOP 封装 `fetch` 和 `XMLHttpRequest` 采集接口耗时、状态码、业务错误码（注意过滤上报接口自身，防死循环）。
   - **运行时卡顿与白屏**：`longtask` / `long-animation-frame` 统计卡顿；关键采样点 `elementsFromPoint` 检测白屏。
3. **非功能与工程设计（面试加分项）**：
   - **低侵入与零影响**：SDK 自身异步加载、所有内部逻辑包裹 `try/catch` 绝不抛出影响业务；控制包体积（< 10KB gzip）。
   - **公共上下文**：自动附带 `appId`、`release`（版本号）、`userId`/`sessionId`、页面 URL、设备/浏览器 UA、网络类型（`navigator.connection.effectiveType`）。
   - **采样与节流**：大流量业务按 `sessionId` 哈希做**一致采样**（如 10%），保证同一会话的整条链路完整；错误事件通常 100% 采样，性能指标按比例采样。
   - **批量与离场上报**：内存队列攒批（达到条数或空闲 `rIC` 时发送），并在 `visibilitychange (hidden)` / `pagehide` 时用 `navigator.sendBeacon` 兜底刷出。

**代码：**
```js
class PerfSDK {
  constructor({ dsn, sampleRate = 0.2, maxBatch = 10 }) {
    this.dsn = dsn;
    this.enabled = Math.random() < sampleRate;
    this.queue = [];
    this.maxBatch = maxBatch;
    if (this.enabled) this.bindLifecycle();
  }

  push(type, payload) {
    if (!this.enabled) return;
    this.queue.push({ type, payload, url: location.href, ts: Date.now() });
    if (this.queue.length >= this.maxBatch) this.flush();
  }

  flush() {
    if (!this.queue.length) return;
    const data = JSON.stringify(this.queue.splice(0));
    if (!navigator.sendBeacon?.(this.dsn, data)) {
      fetch(this.dsn, { method: 'POST', body: data, keepalive: true }).catch(() => {});
    }
  }

  bindLifecycle() {
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') this.flush();
    });
    window.addEventListener('pagehide', () => this.flush());
  }
}
```

**追问点：**
- 性能指标聚合为什么看 **P75 / P95** 而不是平均值？→ 性能数据呈严重右偏长尾分布，少数极端慢网络用户会大幅拉高平均值掩盖真实体验；P75（Core Web Vitals 标准）能代表绝大多数用户的实际感受，P95/P99 用于排查长尾极端问题。
- 怎么避免第三方脚本耗时污染业务统计？→ 对 `resource` 按域名分类归因（自有 CDN vs 第三方）；开启 `Timing-Allow-Origin` 获取跨域资源详细时序。

---

### ★ 23. 前端错误监控如何实现？如何通过 Source Map 还原错误？

**答案要点：**
1. **五类错误全量捕获方案**：

| 错误类型 | 捕获方式 | 关键注意点 |
|---|---|---|
| 同步 JS 运行时错误 | `window.onerror` 或 `addEventListener('error', fn, false)` | 能拿 message/filename/lineno/colno/error.stack |
| 静态资源加载失败（img/script/css 404） | `window.addEventListener('error', fn, true)`（**必须捕获阶段**） | 资源错不冒泡；通过 `e.target` 是否为 HTMLElement 区分 JS 错 |
| 未捕获 Promise 异常 | `window.addEventListener('unhandledrejection', fn)` | 异步接口/async 函数漏 catch 都在此捕获 |
| 框架内部渲染错误 | React **Error Boundary**（`componentDidCatch`）/ Vue `app.config.errorHandler` | 被框架兜底的错误可能不会冒泡到 `window.onerror`，必须显式上报 |
| 接口/网络异常 | 拦截 `fetch` / `XMLHttpRequest` | 记录 HTTP 4xx/5xx、网络断开、超时与业务失败码 |

2. **跨域脚本 `Script error.` 解决方案**：
   - 浏览器安全机制会隐藏跨域脚本的错误细节，只返回 `"Script error."`。
   - 解决：`<script src="https://cdn.../app.js" crossorigin="anonymous">` + CDN 返回 `Access-Control-Allow-Origin: *`（或白名单）。
3. **行为面包屑（Breadcrumbs）**：维护一个固定长度的环形队列（如最近 20 条），记录用户点击、路由跳转、关键接口与 console，报错时一并上报，极大提升复现效率。
4. **Source Map 安全管理与堆栈还原流程**：
   - **绝不把 `.map` 文件暴露到公网 CDN**（防止源码泄露）。
   - **CI/CD 构建阶段**：Webpack 设置 `devtool: 'hidden-source-map'`（Vite 设置 `build.sourcemap: 'hidden'`），生成不带 `sourceMappingURL` 注释的 `.map` 文件，附带**构建版本号 `release`**上传至内部监控平台存储，并在部署 CDN 前删除本地 `.map`。
   - **服务端/线下还原**：监控平台收到压缩堆栈（如 `app.3f9a.js:1:48210`）+ `release` → 拉取对应 `.map` → 使用 **`source-map`** 库的 `SourceMapConsumer.originalPositionFor({ line, column })` 解析出原始文件、行号、列号与函数名，并截取前后数行源码上下文展示。
   - **聚合去重（Fingerprint）**：按规范化后的错误类型 + 还原后顶层堆栈帧生成指纹，避免同一线上 Bug 刷屏告警。

**代码：**
```js
// 1. 捕获资源加载失败（捕获阶段）
window.addEventListener('error', (e) => {
  const target = e.target;
  if (target && (target.src || target.href)) {
    reportError({ type: 'resource', tag: target.tagName, url: target.src || target.href });
  } else {
    reportError({ type: 'js', msg: e.message, stack: e.error?.stack });
  }
}, true);

// 2. 捕获未处理 Promise 拒绝
window.addEventListener('unhandledrejection', (e) => {
  reportError({ type: 'promise', reason: e.reason?.stack || String(e.reason) });
});

// 3. 服务端 Node.js 使用 source-map 还原压缩堆栈
import { SourceMapConsumer } from 'source-map';
async function resolveStack(rawSourceMap, line, column) {
  return SourceMapConsumer.with(rawSourceMap, null, (consumer) =>
    consumer.originalPositionFor({ line, column })
  );
}
```

**追问点：**
- 如果监控平台上报时网络也断了怎么办？→ 重要错误先暂存到 `localStorage` / `IndexedDB`（设最大条数和过期时间），下次页面打开恢复网络后补发。
- 什么是错误采样与防雪崩？→ 同一错误短时间内按指纹限频（如单用户同错 1 分钟内只报 1 次），服务端也应有熔断限流，防止一次线上故障把日志服务器打挂。

---

### 24. 监控数据上报为什么用 sendBeacon？有哪些上报策略？

**答案要点：**
1. **传统 XHR/Fetch 在页面卸载时的痛点**：
   - 异步 XHR/Fetch 在页面关闭/跳转时会被浏览器**直接取消（cancelled）**，导致丢数严重；
   - 同步 XHR 虽然能发完，但会**严重阻塞页面跳转体验**，且已被现代浏览器在卸载阶段禁用。
2. **为什么选 `navigator.sendBeacon(url, data)`**：
   - **可靠不丢数**：交由浏览器后台异步排队发送，即使当前文档已销毁卸载仍能完成传输。
   - **不阻塞页面**：完全异步，不影响下一个页面的加载速度，也不破坏 **bfcache**。
   - **无响应开销**：默认 POST 且忽略响应体，适合埋点/监控这类“发完即忘”的场景。
3. **`sendBeacon` 的局限与兜底**：
   - 载荷大小受限（通常约 **64KB**，超出时直接返回 `false`）；
   - 不能自定义任意请求头（如 `Authorization`），且需注意 CORS 预检问题（传 `Blob({ type: 'text/plain' })` 或 `URLSearchParams` 保持简单请求）。
   - **降级链路**：`sendBeacon` 返回 `false` 或不支持 → 降级 **`fetch(url, { method: 'POST', body, keepalive: true })`**（同样支持离场保活且可自定义 Header，也受 ~64KB 限制）→ 极老环境兜底 `new Image().src = url + '?d=...'`（1×1 GIF，无跨域限制但 GET 长度受限）。
4. **成熟的上报策略组合**：
   - **合并批量（Batching）**：内存队列满 N 条或定时器/空闲（`rIC`）时合并成一条请求发，降低连接和服务端 QPS 压力；
   - **时机分级**：致命错误/白屏立即上报，普通性能/行为埋点攒批 + 离场（`visibilitychange` + `pagehide`）刷出；
   - **抽样与限频**：性能日志按会话抽样、同错误去重限频；大载荷可做字段精简或用 `CompressionStream('gzip')` 压缩。

**代码：**
```js
function sendLog(url, payload) {
  const body = JSON.stringify(payload);
  // 1. 优先 sendBeacon（用 text/plain 避免触发 CORS 预检）
  const blob = new Blob([body], { type: 'text/plain;charset=UTF-8' });
  if (navigator.sendBeacon && navigator.sendBeacon(url, blob)) return;

  // 2. 降级 fetch keepalive
  fetch(url, { method: 'POST', body, keepalive: true }).catch(() => {});
}
```

**追问点：**
- 为什么历史上的埋点喜欢返回 1×1 的透明 GIF？→ `<img>` 天然无跨域限制、无需执行脚本不阻塞渲染；GIF 最小合法体积仅 43 字节（比 PNG/BMP 更小），且返回 204/小图开销极低。
- `sendBeacon` 发 `application/json` 的 Blob 会有什么坑？→ 会触发 CORS 预检（OPTIONS），在页面卸载阶段预检容易失败或被拦截，因此常用 `text/plain` 或 `FormData` 走简单请求。

---

### ★ 25. 面试中如何有说服力地讲一个性能优化实战案例？

**答案要点：**
1. **高分表达公式（STAR + 数据闭环）**：**业务背景与基线指标 → 工具定位瓶颈（有证据）→ 拆解优先级与核心措施（有取舍）→ 量化收益（前后对比 + 业务转化）→ 沉淀防劣化机制**。
2. **每一步具体怎么讲（以“中后台/电商详情页首屏与交互优化”为例）**：
   - **① 背景与基线（量化痛点）**：不要只说“页面很慢”，要说清真实指标——例如“核心落地页 RUM 监控显示 **LCP P75 达 4.2s、INP 360ms**，弱网跳出率偏高，目标将 LCP 压到 2.2s 内、INP 压到 180ms 内”。
   - **② 定位工具与根因归类（展现专业度）**：
     - 用 `rollup-plugin-visualizer` 发现首屏加载了 1.6MB 未拆分的 vendor（含全量 ECharts、Moment 多语言包与非首屏弹窗）；
     - 用 Lighthouse / Network 瀑布图发现 LCP 主图被 JS 渲染后才请求，且未走 WebP/CDN 裁剪，还存在串行接口瀑布（先拉用户信息再拉详情）；
     - 用 Performance 火焰图发现筛选切换时一次性渲染 2000 条列表产生 280ms Long Task。
   - **③ 分层治理与关键取舍（切忌只堆清单）**：
     - *加载层*：替换 dayjs + ECharts 按需引入 + 路由/弹窗懒加载，首屏 JS 从 1.6MB 降到 420KB（gzip）；LCP 主图改为 HTML 直出 + `fetchpriority="high"` + AVIF/WebP；合并串行请求为并行预取。
     - *渲染层*：长列表改虚拟滚动，筛选重计算用 `useTransition` 降优拆分长任务；列表图片定宽高消除 CLS。
     - *缓存层*：HTML 设 `no-cache`，带 hash 静态资源设一年 `immutable`，静态资源上 CDN + Brotli。
   - **④ 量化结果（真实、可自洽）**：
     - 技术指标：LCP P75 **4.2s → 1.9s（-55%）**，FCP **2.4s → 1.0s**，INP **360ms → 130ms**，CLS **0.22 → 0.03**；
     - 业务价值：页面首屏跳出率下降 X%，核心转化提升 Y%（没有业务数据时诚实说技术指标即可，切忌编造）。
   - **⑤ 长效机制（中高级区分度所在）**：
     - CI 接入 **Bundle Size 预算卡口**（PR 体积增幅超阈值阻断合入）与 Lighthouse CI；
     - 线上接入 `web-vitals` RUM 监控，按发版版本号对比趋势，超阈值自动飞书/钉钉告警。
3. **面试避坑**：
   - 每个数据都要经得起追问（比如“你是怎么测出从 4.2s 降到 1.9s 的？实验室还是线上 P75？”）；
   - 讲清楚**为什么没选某个方案**（例如“没有上全站 SSR 是因为团队无 Node 运维人力且登录态个性化强，评估 ROI 后选择预渲染外壳 + 接口并行 + 拆包”）。

**追问点：**
- 优化措施那么多，你怎么证明哪一项贡献最大？→ 分阶段灰度发版，或用 WebPageTest / Lighthouse 单变量对比（如先上线拆包看指标变化，再上线图片与预加载），并用 RUM 按版本打标对照。
- 怎么防止后面新人加需求又把性能搞劣化？→ 靠工程化卡口而非人工自觉：CI 包体积门禁 + 禁用大依赖 ESLint 规则 + 线上 Core Web Vitals 版本趋势告警。

---

## 本模块速记清单

1. **指标体系**：Core Web Vitals = **LCP（≤2.5s）+ INP（≤200ms，已替代 FID）+ CLS（≤0.1）**，线上以 **P75** 衡量，实验室用 Lighthouse/TBT 复现、线上用 `web-vitals` RUM 观测。
2. **首屏全链路**：网络（CDN/HTTP2-3/Brotli/缓存）→ 体积（Tree Shaking/拆包/懒加载/WebP-AVIF）→ 渲染（关键 CSS 内联/LCP `fetchpriority="high"`/SSR 或骨架屏）→ 避免串行请求瀑布。
3. **大数据与长列表**：能分页/虚拟滚动就不全量挂 DOM；不定高虚拟滚动靠“预估高度 + 二分查找 + `ResizeObserver` 动态修正 + 滚动锚定”；纯计算密集任务进 Web Worker，大二进制用 Transferable Objects 零拷贝。
4. **流畅交互与动画**：主线程 >50ms 即长任务，用 `scheduler.yield()` / `useTransition` 拆分；高性能动画坚持只改 `transform`/`opacity` 走合成层，布局变化用 **FLIP** 技巧转换。
5. **内存泄漏排查**：严防定时器、全局监听（用 `AbortController` 统一解绑）、游离 DOM 与无上限缓存；DevTools 用 Performance Memory 确认趋势，用 Memory **三次快照对比（S3 vs S2）**查 `Detached` 与 Retainers 引用链。
6. **性能与错误监控**：采集（web-vitals / PerformanceObserver / `onerror` + 捕获阶段资源错 + `unhandledrejection` + 框架 errorHandler）→ 队列攒批 + 会话抽样 → 离场靠 `visibilitychange` + `pagehide` + **`sendBeacon`**（兜底 `fetch keepalive`）；Source Map 仅 CI 上传内部平台还原，绝不暴露公网。
7. **项目案例表达**：紧扣“基线数据 → 工具定位 → 方案与权衡 → 量化收益 → CI 预算与监控防劣化”五段闭环，所有数字与测试口径要自洽。
