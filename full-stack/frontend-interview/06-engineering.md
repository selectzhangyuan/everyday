# 前端工程化

覆盖构建工具（Webpack / Vite / Rolldown / Rspack）、编译工具（Babel / SWC / esbuild）、包管理与 monorepo、代码规范、CI/CD 与部署缓存等工程化核心面试题。

**目录**

- 一、工程化概述
  - ★ 1. 谈谈你对前端工程化的理解
  - ★ 2. CommonJS 与 ES Module 的区别
- 二、Webpack
  - ★ 3. Webpack 的构建流程
  - ★ 4. loader 和 plugin 的区别（手写示例）
  - 5. 常用的 loader 和 plugin 有哪些
  - ★ 6. HMR 热更新原理
  - ★ 7. Tree Shaking 原理与失效场景
  - 8. package.json 中 sideEffects 的作用
  - ★ 9. 代码分割与 splitChunks 配置
  - ★ 10. hash、chunkhash、contenthash 的区别
  - ★ 11. 如何优化 Webpack 构建速度
  - 12. 如何优化打包体积
  - 13. Module Federation（模块联邦）是什么
- 三、Vite
  - ★ 14. Vite 的原理：为什么开发环境这么快
  - 15. Vite 的依赖预构建做了什么
  - ★ 16. Vite 与 Webpack 的对比
  - 17. Vite 插件有哪些钩子，如何写一个插件
- 四、编译与转译
  - ★ 18. Babel 的原理，手写一个简单插件
  - 19. polyfill 方案有哪些
  - 20. SWC / esbuild / Rspack / Turbopack / Rolldown 分别是什么
- 五、包管理与 monorepo
  - ★ 21. npm / yarn / pnpm 的区别（幽灵依赖、硬链接）
  - 22. 语义化版本与 lockfile
  - 23. monorepo 方案：pnpm workspace 与 Turborepo
  - 24. 如何开发并发布一个 npm 包
  - 25. 组件库按需加载的实现方式
- 六、代码规范
  - ★ 26. ESLint / Prettier / Stylelint / Husky / lint-staged / commitlint 如何配合
- 七、CI/CD 与部署
  - 27. CI/CD 流程与灰度发布
  - 28. 前端环境变量如何管理
  - ★ 29. 前端部署的缓存策略
  - ★ 30. source map 在线上如何处理

---

## 一、工程化概述

### ★ 1. 谈谈你对前端工程化的理解

**答案要点：**
1. 本质：用**工具 + 规范 + 流程**解决前端项目在规模化、多人协作下的效率、质量、性能和稳定性问题。
2. 四个维度：
   - **模块化 / 组件化**：ESM、组件库，拆分与复用。
   - **规范化**：目录结构、ESLint/Prettier、Git 提交规范、Code Review。
   - **自动化**：构建（Webpack/Vite）、测试、CI/CD、自动发布。
   - **性能与稳定性**：代码分割、缓存策略、监控、灰度与回滚。
3. 贯穿开发生命周期：初始化（脚手架/模板）→ 开发（dev server、HMR、Mock）→ 构建（转译、打包、压缩）→ 测试 → 部署 → 监控。
4. 价值体现：降低心智负担、提升交付速度、减少线上事故；可结合自己项目讲落地数据（如构建从 3 分钟降到 40 秒）。

**追问点：**
- 你在项目里做过哪些工程化建设？→ 用 STAR 讲：脚手架、构建提速、规范落地、监控体系。
- 工程化与架构的关系？→ 架构关注系统划分和技术选型，工程化是让架构可落地、可持续的手段。

---

### ★ 2. CommonJS 与 ES Module 的区别

**答案要点：**

| 维度 | CommonJS | ES Module |
| --- | --- | --- |
| 语法 | `require` / `module.exports` | `import` / `export` |
| 加载时机 | 运行时加载 | 编译时静态分析（`import()` 为动态） |
| 输出 | 值的**拷贝**（导出对象的浅拷贝引用） | 值的**引用**（live binding） |
| 加载方式 | 同步 | 异步（浏览器），可顶层 await |
| this | 当前 module.exports | undefined |
| Tree Shaking | 难以支持 | 天然支持（静态结构） |

1. ESM 静态结构是 Tree Shaking、Vite 按需编译的基础。
2. 循环引用：CJS 返回"已执行部分"的 exports；ESM 因为是引用绑定，访问未初始化的变量会抛 TDZ 错误。
3. Node 中通过 `.mjs`/`.cjs` 或 package.json `"type": "module"` 区分；Node 22+ 已支持 `require()` 同步加载无顶层 await 的 ESM。

**代码：**
```js
// counter.mjs
export let count = 0;
export const inc = () => count++;
// main.mjs
import { count, inc } from './counter.mjs';
inc();
console.log(count); // 1 —— live binding；CJS 中解构得到的会是 0
```

**追问点：**
- 包如何同时支持 CJS 和 ESM？→ package.json `exports` 字段配置 `import` / `require` 条件导出，注意"双包风险"（同一包被加载两份）。
- AMD/UMD？→ AMD 浏览器异步加载（RequireJS），UMD 兼容 CJS/AMD/全局变量，常用于库产物。

---

## 二、Webpack

### ★ 3. Webpack 的构建流程

**答案要点：**
1. **初始化**：合并 CLI 参数与配置文件，创建 `Compiler` 对象，注册所有 plugin（调用 `plugin.apply(compiler)`），触发 `environment` 等钩子。
2. **编译**：调用 `compiler.run()`，创建 `Compilation`，从 `entry` 出发：
   - 对每个模块用匹配的 **loader** 链转换成 JS；
   - 用解析器（acorn）生成 AST，找出 `import/require` 依赖；
   - 递归处理依赖，构建出**模块依赖图**（ModuleGraph）。
3. **生成（seal）**：根据入口和动态导入把模块组合成 **Chunk**，执行 splitChunks、Tree Shaking 标记、压缩等优化，再用模板生成最终代码（含 `__webpack_require__` 运行时）。
4. **输出（emit）**：把 assets 写入 `output.path`，触发 `done` 钩子。
5. 整个流程基于 **Tapable** 事件流，plugin 在各钩子上介入（`compile`、`make`、`seal`、`emit`、`done` 等）。

**代码：**
```js
// 打包产物的极简模型
(() => {
  const modules = {
    './src/a.js': (module, exports, require) => { module.exports = 'a'; },
    './src/index.js': (module, exports, require) => { console.log(require('./src/a.js')); },
  };
  const cache = {};
  function require(id) {
    if (cache[id]) return cache[id].exports;
    const module = (cache[id] = { exports: {} });
    modules[id](module, module.exports, require);
    return module.exports;
  }
  require('./src/index.js');
})();
```

**追问点：**
- Compiler 和 Compilation 的区别？→ Compiler 全局唯一，贯穿整个生命周期；Compilation 代表一次编译，watch 模式下每次变更都会新建。
- Module、Chunk、Bundle 的区别？→ 源文件是 module；按入口/异步拆分的模块组合是 chunk；最终输出文件是 bundle（通常一个 chunk 对应一个 bundle）。

---

### ★ 4. loader 和 plugin 的区别（手写示例）

**答案要点：**

| 维度 | loader | plugin |
| --- | --- | --- |
| 作用 | 转换**单个文件**内容（非 JS → JS 模块） | 扩展**整个构建流程**，做打包优化、资源管理、注入变量等 |
| 本质 | 一个函数，入参源码，返回转换后代码 | 一个带 `apply(compiler)` 方法的类 |
| 配置 | `module.rules` | `plugins` 数组 |
| 执行时机 | 模块构建阶段 | 任意生命周期钩子 |

1. loader 链**从右到左 / 从下到上**执行（compose 方式）；`pitch` 阶段则从左到右，pitch 有返回值会跳过后续 loader（style-loader 就利用了 pitch）。
2. loader 应保持单一职责、无状态；异步 loader 使用 `this.async()`。
3. plugin 通过 Tapable 钩子（`tap` / `tapAsync` / `tapPromise`）介入。

**代码：**
```js
// 手写 loader：移除 console.log
module.exports = function (source) {
  const { enable = true } = this.getOptions() || {};
  if (!enable) return source;
  return source.replace(/console\.log\(.*?\);?/g, '');
};
```

```js
// 手写 plugin：输出一个文件清单
class FileListPlugin {
  constructor(options = {}) {
    this.filename = options.filename || 'filelist.md';
  }
  apply(compiler) {
    const { RawSource } = compiler.webpack.sources;
    compiler.hooks.thisCompilation.tap('FileListPlugin', (compilation) => {
      compilation.hooks.processAssets.tap(
        { name: 'FileListPlugin', stage: compiler.webpack.Compilation.PROCESS_ASSETS_STAGE_SUMMARIZE },
        (assets) => {
          const list = Object.keys(assets)
            .map((name) => `- ${name}: ${assets[name].size()} bytes`)
            .join('\n');
          compilation.emitAsset(this.filename, new RawSource(list));
        }
      );
    });
  }
}
module.exports = FileListPlugin;
```

**追问点：**
- 为什么 css 要 `['style-loader', 'css-loader']` 这个顺序？→ 先 css-loader 解析 `@import/url()` 转成 JS 模块，再由 style-loader 注入 `<style>`。
- Tapable 有哪些钩子类型？→ Sync/AsyncSeries/AsyncParallel，再配 Bail（返回非 undefined 中断）、Waterfall（结果传递）、Loop。

---

### 5. 常用的 loader 和 plugin 有哪些

**答案要点：**
1. **loader**：
   - `babel-loader` / `swc-loader` / `esbuild-loader`：JS/TS 转译；`ts-loader`：TS 类型检查+转译。
   - `css-loader`、`style-loader`、`postcss-loader`（autoprefixer）、`sass-loader` / `less-loader`。
   - `vue-loader`：解析 SFC。
   - 资源：Webpack 5 用 **Asset Modules**（`asset/resource`、`asset/inline`、`asset`）替代 `file-loader` / `url-loader`。
   - `thread-loader`：多进程。
2. **plugin**：
   - `HtmlWebpackPlugin`：生成 HTML 并注入资源。
   - `MiniCssExtractPlugin`：抽离 CSS 文件；`CssMinimizerPlugin`：压缩 CSS。
   - `TerserPlugin`：压缩 JS（Webpack 5 内置）。
   - `DefinePlugin`：编译时注入常量；`ProvidePlugin`：自动注入模块。
   - `CopyWebpackPlugin`、`webpack-bundle-analyzer`、`CompressionPlugin`（gzip/brotli）。
   - `ModuleFederationPlugin`、`ForkTsCheckerWebpackPlugin`（独立进程类型检查）。

**追问点：**
- `DefinePlugin` 注入字符串为什么要 `JSON.stringify`？→ 它是文本替换，`'production'` 会被替换成标识符 production，需要带引号。
- 开发环境为什么用 style-loader 而生产用 MiniCssExtractPlugin？→ 前者支持 HMR，后者可并行加载与缓存 CSS。

---

### ★ 6. HMR 热更新原理

**答案要点：**
1. **建立连接**：webpack-dev-server 启动本地服务，并与浏览器建立 **WebSocket**；打包产物中注入 HMR runtime 客户端代码。
2. **监听与编译**：webpack 以 watch 模式监听文件，变更后**增量编译**，产物存放在内存（memfs）。
3. **推送通知**：编译完成后通过 WS 向浏览器推送新的 `hash` 和 `ok` 消息。
4. **拉取更新**：客户端根据 hash 请求 `[hash].hot-update.json`（变更 chunk 清单）和 `[chunk].[hash].hot-update.js`（新模块代码，JSONP 加载）。
5. **模块替换**：HMR runtime 替换 `modules` 中旧模块，并沿依赖链向上查找 `module.hot.accept` 处理函数执行；若冒泡到入口都没有 accept，则**整页刷新**。
6. 框架层：`vue-loader`、React Fast Refresh 自动为组件注入 accept 逻辑，从而保持组件状态。
7. Vite HMR 同理用 WS，但基于 ESM：只需让浏览器重新 `import('/src/x.vue?t=时间戳')`，更新速度与项目规模无关。

**代码：**
```js
if (module.hot) {
  module.hot.accept('./math.js', () => {
    // math.js 更新后执行，可重新渲染
    render();
  });
}
// Vite 中对应 import.meta.hot.accept(...)
```

**追问点：**
- 为什么改 CSS 不刷新页面？→ style-loader 实现了 accept，更新时替换 `<style>` 内容。
- HMR 和 live reload 区别？→ live reload 整页刷新丢状态，HMR 只替换模块。

---

### ★ 7. Tree Shaking 原理与失效场景

**答案要点：**
1. **定义**：删除未被使用的代码（Dead Code Elimination 的一种），依赖 **ESM 静态结构**，在编译期就能确定导入导出关系。
2. **Webpack 实现两步**：
   - **标记**：`optimization.usedExports: true`，分析模块导出被使用情况，未用的导出打上 `/* unused harmony export */` 注释且不再导出。
   - **删除**：由 Terser 在压缩阶段删除这些无引用代码。
   - 结合 `sideEffects` 可直接跳过整个无副作用模块；`concatenateModules`（Scope Hoisting）进一步提升效果。
3. 生产模式（`mode: 'production'`）默认开启。
4. **失效场景**：
   - 使用 CommonJS（`require`/`module.exports`），或 Babel 把 ESM 转成了 CJS（`@babel/preset-env` 需 `modules: false`，现在 babel-loader 默认会保留 ESM）。
   - 模块有**副作用**且未声明 `sideEffects`（顶层修改全局、原型扩展、立即执行代码）。
   - `import * as ns` 后动态访问属性 `ns[key]`。
   - 导出对象/类整体：`export default { a, b }`，只用 a 时 b 无法摇掉；类的方法也无法单独摇掉。
   - 动态 `import()` 中未使用的导出（Webpack 5 对部分写法已支持，如解构 `const { a } = await import()`）。
   - 依赖包只提供 CJS 产物（如 lodash，应改用 lodash-es）。

**代码：**
```js
// utils.js
export const used = () => 'used';
export const unused = () => 'unused'; // 将被移除

// 有副作用的写法，打包器不敢删
export const fmt = () => {};
Array.prototype.myFlat = function () {}; // 顶层副作用

// 用 /*#__PURE__*/ 告诉压缩器该调用无副作用
export const instance = /*#__PURE__*/ createInstance();
```

**追问点：**
- Rollup 和 Webpack 的 Tree Shaking 哪个效果好？→ Rollup 更早、基于语句级分析更彻底；Webpack 5 也支持嵌套导出和 CJS 部分摇树。
- CSS 能 Tree Shaking 吗？→ 可以用 PurgeCSS 等基于内容扫描移除未用选择器；Tailwind 原子化方案天然按需生成。

---

### 8. package.json 中 sideEffects 的作用

**答案要点：**
1. 声明包中哪些文件**有副作用**，打包器据此判断：如果某个模块的导出**一个都没被用到**，且它无副作用，就**整个跳过该模块**（连其依赖都不分析）。
2. `"sideEffects": false`：所有文件都无副作用。
3. 数组形式：列出有副作用的文件，常见是 CSS 和 polyfill，否则 `import './style.css'` 会被误删。
4. 与 `usedExports` 的区别：usedExports 依赖 Terser 删除模块**内部**未用代码，需要分析语句副作用；sideEffects 是**模块级**直接跳过，更高效。
5. 业务项目也可在 `module.rules` 中配置 `sideEffects`。

**代码：**
```json
{
  "name": "my-ui",
  "sideEffects": ["*.css", "*.scss", "./src/polyfill.js"]
}
```

**追问点：**
- 声明 `false` 但实际有副作用会怎样？→ 副作用代码（如全局样式、注册组件）被删除导致线上 bug。

---

### ★ 9. 代码分割与 splitChunks 配置

**答案要点：**
1. **目的**：避免单个 bundle 过大；把稳定的第三方库单独打包以利用长期缓存；按需加载提升首屏。
2. **三种分割方式**：
   - 多入口 `entry`；
   - **动态导入** `import()`（路由懒加载、组件懒加载）；
   - `optimization.splitChunks` 抽取公共模块。
3. **splitChunks 关键配置**：
   - `chunks`：`async`（默认，只处理异步 chunk）/ `initial` / `all`（推荐）。
   - `minSize`（默认 20KB）、`maxSize`、`minChunks`（被引用次数）、`maxAsyncRequests` / `maxInitialRequests`。
   - `cacheGroups`：分组规则，`test` 匹配、`priority` 优先级、`reuseExistingChunk` 复用。默认有 `defaultVendors`（node_modules）和 `default`（被引用≥2次）两组。
4. `runtimeChunk: 'single'`：抽离 webpack 运行时（含 chunk 映射表），避免业务改动导致 vendor hash 变化。
5. 实践：框架核心（vue/react）、UI 库、其他 vendor 分组；避免拆得过碎导致请求过多（HTTP/2 下可以适度细分）。

**代码：**
```js
module.exports = {
  optimization: {
    runtimeChunk: 'single',
    splitChunks: {
      chunks: 'all',
      cacheGroups: {
        framework: {
          test: /[\\/]node_modules[\\/](vue|vue-router|pinia)[\\/]/,
          name: 'framework',
          priority: 20,
        },
        vendors: {
          test: /[\\/]node_modules[\\/]/,
          name: 'vendors',
          priority: 10,
          reuseExistingChunk: true,
        },
        common: { minChunks: 2, priority: 5, reuseExistingChunk: true },
      },
    },
  },
};
```

**追问点：**
- 魔法注释有哪些？→ `/* webpackChunkName: "about" */` 命名、`webpackPrefetch: true`（空闲预取）、`webpackPreload: true`（与父 chunk 并行加载）。
- Vite 怎么配？→ `build.rollupOptions.output.manualChunks`（Rolldown 版本中推荐 `advancedChunks` 等新选项，以官方文档为准）。

---

### ★ 10. hash、chunkhash、contenthash 的区别

**答案要点：**

| 类型 | 粒度 | 变化条件 | 适用 |
| --- | --- | --- | --- |
| `[hash]`（Webpack 5 中为 `[fullhash]`） | 整个构建 | 任何文件变更，所有产物 hash 都变 | 基本不用于生产 |
| `[chunkhash]` | chunk | 该 chunk 内任何模块变更 | JS |
| `[contenthash]` | 文件内容 | 仅该文件内容变化 | **CSS 抽离、JS 均推荐** |

1. 用 chunkhash 时，CSS 被 MiniCssExtractPlugin 抽离后与 JS 同属一个 chunk，改 JS 会导致 CSS hash 也变，因此 CSS 必须用 contenthash。
2. Webpack 5 的 `[contenthash]` 对 JS 也是真实内容 hash，生产推荐统一用 `[name].[contenthash:8].js`。
3. 保证 hash 稳定：`optimization.moduleIds: 'deterministic'`、`chunkIds: 'deterministic'`（生产默认）、`runtimeChunk` 抽离运行时。

**追问点：**
- 为什么只改一个模块，vendor hash 也变了？→ 模块 id 按顺序自增或 runtime 内联在 vendor 里，用 deterministic id + runtimeChunk 解决。

---

### ★ 11. 如何优化 Webpack 构建速度

**答案要点：**
1. **分析先行**：`speed-measure-webpack-plugin`（Webpack 5 下兼容性较差）、`--profile`、Rsdoctor 定位耗时 loader/plugin。
2. **缓存**：Webpack 5 **持久化缓存** `cache: { type: 'filesystem' }`，二次构建提速最明显；babel-loader `cacheDirectory`。
3. **缩小范围**：
   - loader 配置 `include/exclude`，不处理 node_modules；
   - `resolve.extensions` 精简、`resolve.alias`、`resolve.modules` 指定目录；
   - `module.noParse` 跳过无依赖的大库。
4. **更快的工具**：用 `swc-loader` / `esbuild-loader` 替换 babel-loader；压缩用 `TerserPlugin({ minify: TerserPlugin.swcMinify })` 或 esbuild；或直接迁移到 **Rspack**（API 兼容，Rust 实现，提速 5~10 倍）。
5. **多进程**：`thread-loader`（只对耗时 loader）、Terser `parallel: true`。
6. **开发环境**：合适的 devtool（`eval-cheap-module-source-map`）、不做压缩和 hash、`lazyCompilation` 按需编译。
7. 类型检查移出主流程：`transpileOnly` + `ForkTsCheckerWebpackPlugin`。
8. DllPlugin 在 Webpack 5 有持久化缓存后已基本不需要。

**代码：**
```js
module.exports = {
  cache: { type: 'filesystem', buildDependencies: { config: [__filename] } },
  module: {
    rules: [
      {
        test: /\.[jt]sx?$/,
        include: path.resolve(__dirname, 'src'),
        use: { loader: 'swc-loader' },
      },
    ],
  },
  resolve: { extensions: ['.ts', '.tsx', '.js'], alias: { '@': path.resolve(__dirname, 'src') } },
};
```

**追问点：**
- 持久化缓存什么时候失效？→ 配置文件、loader/依赖版本变化时，通过 `buildDependencies` 和 `version` 控制。
- thread-loader 一定更快吗？→ 进程启动约 600ms 开销，小项目反而更慢。

---

### 12. 如何优化打包体积

**答案要点：**
1. **分析**：`webpack-bundle-analyzer`、`rollup-plugin-visualizer`、Rsdoctor。
2. **压缩**：JS（Terser/SWC/esbuild）、CSS（CssMinimizerPlugin/Lightning CSS）、HTML；图片压缩（image-minimizer，或转 WebP/AVIF）。
3. **Tree Shaking + sideEffects**；依赖替换：moment → dayjs，lodash → lodash-es 或按需导入。
4. **代码分割**：路由懒加载、大组件异步加载、splitChunks。
5. **externals + CDN**：把 vue/react 等放到 CDN（需评估 CDN 稳定性和缓存命中）。
6. **按需引入组件库**（见第 25 题）；moment 用 `IgnorePlugin` 去掉多余 locale。
7. **Scope Hoisting**（`concatenateModules`）减少函数包裹。
8. **按浏览器目标输出**：现代浏览器产出 ES2017+，减少 polyfill 和语法降级代码；`browserslist` 精确配置。
9. 开启 gzip / brotli（构建时预压缩或 Nginx 动态压缩）。

**追问点：**
- 体积小了但首屏没变快？→ 关注关键路径资源、preload、HTTP 缓存与 CDN，体积只是因素之一。

---

### 13. Module Federation（模块联邦）是什么

**答案要点：**
1. Webpack 5 引入的能力：**允许一个独立构建的应用在运行时加载另一个应用暴露的模块**，实现跨应用代码共享，是微前端方案之一。
2. 角色：
   - **remote**（提供方）：通过 `exposes` 暴露模块，生成 `remoteEntry.js`；
   - **host**（消费方）：通过 `remotes` 声明远程地址，`import('app2/Button')` 使用；
   - **shared**：共享依赖（如 react），配置 `singleton`、`requiredVersion` 避免多份实例。
3. 原理：remoteEntry 暴露 `get` / `init` 接口，host 运行时加载 remoteEntry 并初始化共享作用域（share scope），按版本协商使用哪份依赖。
4. **Module Federation 2.0**（`@module-federation/enhanced`）：独立运行时、类型提示、manifest、Devtools，并支持 Rspack、Vite（社区插件）等多构建工具。
5. 优点：独立部署、运行时共享、粒度到模块；缺点：版本兼容风险、调试复杂、强依赖构建工具。

**代码：**
```js
// remote: webpack.config.js
const { ModuleFederationPlugin } = require('webpack').container;
new ModuleFederationPlugin({
  name: 'app2',
  filename: 'remoteEntry.js',
  exposes: { './Button': './src/Button' },
  shared: { react: { singleton: true, requiredVersion: '^19.0.0' } },
});
// host
new ModuleFederationPlugin({
  name: 'app1',
  remotes: { app2: 'app2@https://cdn.example.com/app2/remoteEntry.js' },
  shared: { react: { singleton: true } },
});
```

**追问点：**
- 和 qiankun 区别？→ qiankun 是应用级（HTML Entry + JS 沙箱 + 样式隔离），MF 是模块级共享，无隔离，可组合使用。
- 为什么 host 入口常写成 `import('./bootstrap')`？→ 给共享依赖协商留出异步时机，否则报 "Shared module is not available for eager consumption"。

---


## 三、Vite

### ★ 14. Vite 的原理：为什么开发环境这么快

**答案要点：**
1. **核心差异**：Webpack 开发环境采用 **Bundle 模式**，启动前必须从入口递归分析所有依赖、编译并打包成一个或多个 bundle 才能启动服务，项目越大启动越慢；Vite 采用 **No-Bundle + 原生 ESM** 模式，直接启动开发服务器，浏览器请求哪个模块再按需编译哪个模块。
2. **双引擎架构（开发期）**：
   - **依赖（Dependencies）**：`node_modules` 中的第三方库几乎不变，且可能包含 CommonJS 或大量零散文件，Vite 启动时用 **esbuild**（Go 编写，比 JS 打包器快 10~100 倍）做**依赖预构建**。
   - **源码（Source Code）**：频繁修改的业务代码（TS/JSX/Vue SFC/CSS）通过原生 `<script type="module">` 按需加载，拦截 HTTP 请求后实时转译返回，路由未访问的页面完全不编译。
3. **高效缓存**：
   - 预构建产物通过强缓存 `Cache-Control: max-age=31536000,immutable` 缓存；
   - 源码模块通过协商缓存 `304 Not Modified`（`ETag`）复用。
4. **O(1) 级 HMR**：文件修改时只需精准失效该模块到最近 HMR 边界的链路，通过 WebSocket 通知浏览器重新请求单个模块（附带 `?t=时间戳`），更新速度与项目体积无关。
5. **生产环境仍需打包**：原生 ESM 在生产环境会产生大量嵌套网络瀑布请求，且不利于 Tree Shaking、代码分割与压缩，因此生产构建基于 **Rollup**（Vite 生态正逐步演进至 Rust 编写的 **Rolldown** 统一开发与生产构建，减少 dev/prod 行为差异）。

**追问点：**
- Vite 开发环境有没有缺点？→ 首次打开大页面时，若存在大量未合并的细碎模块或 barrel file（`index.ts` 重导出），可能出现请求瀑布导致首屏慢；Vite 提供的 `server.warmup` 可预热高频文件。
- 浏览器不认识裸模块导入 `import vue from 'vue'` 怎么办？→ Vite 在返回源码前执行**路径重写**，把 `'vue'` 改写成 `/node_modules/.vite/deps/vue.js?v=xxx` 这种合法相对/绝对 URL。

---

### 15. Vite 的依赖预构建做了什么

**答案要点：**
1. **CommonJS / UMD 转 ESM**：浏览器原生 ESM 无法直接运行 CJS 模块（如 react、lodash），预构建会统一转换成标准 ESM，并正确处理 CJS 的命名导出分析。
2. **合并零散模块，减少 HTTP 请求**：例如 `lodash-es` 内部有 600+ 个独立 ESM 子模块，如果不合并，浏览器一次导入会发出数百个并发请求造成阻塞；预构建会将其合并为单个模块文件。
3. **产物缓存与失效机制**：
   - 预构建结果缓存在 `node_modules/.vite/deps` 下，附带 `_metadata.json` 记录哈希与映射；
   - 触发重新预构建的条件：`package.json` 的 `dependencies` 变化、lockfile 变化、`vite.config.js` 中 `optimizeDeps` 等关键配置变化，或手动执行 `vite --force`。
4. **二次预构建（按需发现）**：Vite 启动时通过静态扫描入口 HTML / JS 发现依赖；如果运行时遇到动态导入或未扫描到的依赖，会触发二次预构建并提示页面重载（可通过 `optimizeDeps.include` 预先声明避免）。

**代码：**
```ts
// vite.config.ts
import { defineConfig } from 'vite';

export default defineConfig({
  optimizeDeps: {
    // 强制预构建未静态扫描到的 CJS 依赖或深层子路径
    include: ['lodash-es', 'my-cjs-pkg/subpath'],
    // 排除无需预构建的本地调试包或纯 ESM 包
    exclude: ['@my-org/local-pkg'],
  },
});
```

**追问点：**
- 为什么开发用 esbuild 预构建，早期生产却用 Rollup？→ esbuild 速度极快，但早期在精细的代码分割（manualChunks）、CSS 产物控制和完整插件生态上不如 Rollup 成熟；如今 **Rolldown**（Rust 实现，兼容 Rollup API）正是为了同时兼顾极致速度与统一构建能力。

---

### ★ 16. Vite 与 Webpack 的对比

**答案要点：**

| 维度 | Vite（Vite 6/7） | Webpack 5 |
| --- | --- | --- |
| 开发模式 | 原生 ESM 按需编译（No-Bundle）+ esbuild 预构建 | 先全量 Bundle 到内存再启动服务 |
| 冷启动速度 | 毫秒~秒级，与项目规模弱相关 | 随模块数线性增长，大项目需数十秒（可用持久化缓存缓解） |
| HMR 速度 | 仅重新请求变更模块，基本恒定 | 需重新构建受影响依赖链与 chunk |
| 生产构建 | Rollup（正演进向 Rolldown） | Webpack 自身打包管线 |
| 开箱即用 | TS、CSS Modules、PostCSS、静态资源、SSR 内置支持 | 需组合大量 loader / plugin，配置较繁琐 |
| 生态与兼容性 | 插件基于 Rollup 体系，现代前端主流默认选择 | 生态最全、历史包袱强，支持 IE/旧浏览器与复杂定制更成熟 |
| 演进方向 | Rolldown + Oxc（VoidZero 统一工具链） | Rspack（Rust 兼容生态）平滑替代 |

1. **选型建议**：
   - 新项目（Vue 3 / React 19 / TS 现代浏览器）：首选 **Vite**，开发体验极佳、配置简洁。
   - 存量大型 Webpack 项目且重度依赖 Webpack 插件/Module Federation：优先迁移至 **Rspack**，低成本获得 5~10 倍提速。
   - 需要强兼容极老旧浏览器（如 IE11）或高度定制编译管线：Webpack（或配合 `@vitejs/plugin-legacy` 兼容旧版浏览器）。

**追问点：**
- Vite 为什么会出现开发环境正常、生产构建报错的情况？→ 开发期走 esbuild + 浏览器原生 ESM，生产期走 Rollup 打包（对循环依赖、CJS 互操作、动态路径解析行为存在细微差异），这也是 Rolldown 试图彻底解决的痛点。

---

### 17. Vite 插件有哪些钩子，如何写一个插件

**答案要点：**
1. Vite 插件扩展自 **Rollup 插件接口**，并补充了 Vite 独有钩子，本质是一个返回插件对象的工厂函数（命名约定 `vite-plugin-xxx`）。
2. **通用钩子（开发与生产均触发）**：
   - 服务器启动 / 构建开始：`options`、`buildStart`；
   - 每个模块请求时：`resolveId`（自定义路径解析）、`load`（自定义模块内容，常用于虚拟模块 `virtual:xxx`）、`transform`（转换源码）；
   - 关闭时：`buildEnd`、`closeBundle`。
3. **Vite 独有钩子**：
   - `config`：解析配置前修改 Vite 配置；
   - `configResolved`：读取最终生效配置；
   - `configureServer`：向 dev server 添加自定义中间件（如 Mock API）；
   - `transformIndexHtml`：转换 `index.html`（注入脚本、修改 title）；
   - `handleHotUpdate`：自定义 HMR 逻辑。
4. **控制执行时机与顺序**：`apply: 'serve' | 'build'` 限定仅在开发或构建生效；`enforce: 'pre' | 'post'` 控制插件在核心插件之前或之后执行。

**代码：**
```ts
// 虚拟模块插件示例：import info from 'virtual:build-info'
import type { Plugin } from 'vite';

export function buildInfoPlugin(): Plugin {
  const virtualId = 'virtual:build-info';
  const resolvedId = '\0' + virtualId; // \0 前缀避免其他插件干扰

  return {
    name: 'vite-plugin-build-info',
    resolveId(id) {
      if (id === virtualId) return resolvedId;
    },
    load(id) {
      if (id === resolvedId) {
        return `export default ${JSON.stringify({ buildTime: new Date().toISOString() })}`;
      }
    },
    transformIndexHtml(html) {
      return html.replace('</head>', `<meta name="build-at" content="${Date.now()}"></head>`);
    },
  };
}
```

**追问点：**
- 为什么虚拟模块解析后的 ID 要加 `\0` 前缀？→ Rollup 约定以 `\0` 开头的 ID 表示虚拟模块，其他插件（如 node-resolve、TS 插件）看到后会直接跳过处理。
- Vite 插件和 Webpack 插件核心区别？→ Webpack 基于 Tapable 事件流面向整个编译管线（偏底层、自由度大）；Vite 复用 Rollup 面向模块生命周期的声明式钩子（上手更轻量）。

---

## 四、编译与转译

### ★ 18. Babel 的原理，手写一个简单插件

**答案要点：**
1. Babel 是 JS 编译器，核心职责是**语法降级**（ES202x/JSX/TS → 目标环境兼容的 JS）与**代码转换**（Polyfill 注入、埋点、按需导入等）。
2. **三个核心阶段**：
   - **Parse（解析）**：由 `@babel/parser` 完成词法分析（生成 Tokens）和语法分析（构建 **AST 抽象语法树**）。
   - **Transform（转换）**：由 `@babel/traverse` 深度优先遍历 AST，调用所有插件注册的 **Visitor（访问者）** 对节点进行增删改（借助 `@babel/types` 构造与校验节点）。
   - **Generate（生成）**：由 `@babel/generator` 将转换后的 AST 重新打印为目标 JS 代码，同时生成 Source Map。
3. **执行顺序**：`plugins` 先于 `presets` 执行；`plugins` 从前往后执行，`presets` 从后往前执行（例如 `['@babel/preset-env', '@babel/preset-typescript']` 会先去 TS 类型再降级 JS）。
4. **AST 作用域（Scope）**：`path.scope` 维护变量绑定关系，可安全做变量重命名、检测未声明变量或判断引用次数。

**代码：**
```js
// 手写 Babel 插件：将生产代码中的 console.log 调用移除
module.exports = function removeConsolePlugin({ types: t }) {
  return {
    name: 'remove-console-log',
    visitor: {
      CallExpression(path) {
        const { callee } = path.node;
        if (
          t.isMemberExpression(callee) &&
          t.isIdentifier(callee.object, { name: 'console' }) &&
          t.isIdentifier(callee.property, { name: 'log' })
        ) {
          path.remove();
        }
      },
    },
  };
};
```

**追问点：**
- Babel 能直接编译 TypeScript 吗？→ `@babel/preset-typescript` 仅做**类型擦除**，不做类型检查（因此不支持 `const enum`、`namespace` 等少数特性），类型检查需配合 `tsc --noEmit`。
- `path` 和 `node` 有什么区别？→ `node` 是纯粹的 AST 节点数据；`path` 是包装对象，包含父子关系、作用域信息及 `replaceWith`、`remove` 等操作方法。

---

### 19. polyfill 方案有哪些

**答案要点：**
1. **语法降级 vs API Polyfill**：
   - 语法（箭头函数、可选链 `?.`、async/await）靠编译器（Babel/SWC）改写语法结构即可；
   - 新增内置对象与实例方法（`Promise`、`Array.prototype.at`、`Object.hasOwn`、`structuredClone`）必须靠 **Polyfill** 在运行时补齐实现。
2. **browserslist 精准定标**：在 `package.json` 或 `.browserslistrc` 统一声明目标浏览器范围（如 `> 0.5%, last 2 versions, not dead`），Babel、PostCSS/Autoprefixer、SWC 均可共享该配置，避免过度降级与冗余 polyfill。
3. **主流 Polyfill 方案**：
   - **`@babel/preset-env` + `core-js@3`（应用级推荐）**：
     - `useBuiltIns: 'entry'`：在入口手写 `import 'core-js/stable'`，按 browserslist 替换成目标浏览器缺失的全部 polyfill（体积较大）。
     - `useBuiltIns: 'usage'`：按文件实际用到的 API + browserslist **自动按需引入**，体积最优，但会修改全局原型（污染全局环境）。
   - **`@babel/plugin-transform-runtime` + `@babel/runtime-corejs3`（组件库/工具包推荐）**：
     - 复用辅助函数（如 `_classCallCheck`）减少重复代码；
     - 通过局部变量/沙箱方式引入 API，**不污染全局原型**。
   - **动态 Polyfill 服务（自建 polyfill 服务）**：服务端根据请求头 `User-Agent` 动态下发仅当前浏览器缺失的补丁（注意：**切勿使用已被恶意接管的第三方 `polyfill.io` 域名**，若采用动态方案必须自建或使用可信 CDN）。
   - **Vite 兼容旧浏览器**：使用 `@vitejs/plugin-legacy`，自动产出 ESM（现代浏览器）+ SystemJS legacy bundle（旧浏览器）双份产物，通过 `<script type="module">` 与 `nomodule` 分流。

**代码：**
```json
{
  "presets": [
    [
      "@babel/preset-env",
      {
        "useBuiltIns": "usage",
        "corejs": { "version": "3.38", "proposals": false },
        "modules": false
      }
    ]
  ]
}
```

**追问点：**
- 业务应用和开源库选哪种 polyfill 方案？→ 业务应用用 `preset-env` + `useBuiltIns: 'usage'` 简单高效；开源库必须用 `transform-runtime` 避免污染宿主全局环境。
- `node_modules` 里的第三方包用了新语法导致低版本浏览器白屏怎么处理？→ 默认 loader 会排除 `node_modules`，需用正则将特定未降级的包放入 `include`（或排除白名单）参与转译。

---

### 20. SWC / esbuild / Rspack / Turbopack / Rolldown 分别是什么

**答案要点：**

| 工具 | 编写语言 | 定位 | 核心特点与代表生态 |
| --- | --- | --- | --- |
| **esbuild** | Go | 极速转译器 + 轻量打包器 | 并行解析/打印，速度极快；用于 Vite 开发预构建、TS/JS 压缩，插件能力相对克制 |
| **SWC** | Rust | Babel 的高性能替代品 | 单文件编译（TS/JSX/ES 降级）+ 压缩，速度比 Babel 快 20 倍+；Next.js、Rspack、Parcel 默认底层编译器 |
| **Rspack** | Rust | Webpack 的高性能替代品 | 高度兼容 Webpack 配置、loader 与 plugin 生态（Rsbuild 为其上层封装），老项目平滑提速 5~10 倍 |
| **Turbopack** | Rust | 增量计算驱动的打包器 | 基于函数级细粒度缓存（Turbo Engine），深度集成于 **Next.js**，专注大规模应用开发与构建提速 |
| **Rolldown** | Rust | Rollup 的高性能替代品 | 兼容 Rollup 插件 API，同时吸收 esbuild 特性与 Oxc 解析/压缩能力，是 **Vite 下一代统一底层打包器** |

1. **演进趋势**：前端工具链已全面从 JS 转向 **Rust / Go 原生语言**（绕过 V8 单线程、GC 停顿与 AST 重复序列化开销）。
2. **分工区分**：SWC / Oxc 偏**编译器**（单文件 AST 转译、压缩、Lint）；esbuild / Rspack / Turbopack / Rolldown 是**打包器（Bundler）**，负责模块图分析、代码分割与产物生成。

**追问点：**
- 为什么 Rust/Go 写的构建工具比 JS 快一个数量级？→ 编译为原生机器码无 JIT 预热开销、真正的多核多线程并行（共享内存无需序列化）、紧凑内存布局与极低 GC 开销，且在单工具内共享同一份 AST 避免反复 parse/print。

---

## 五、包管理与 monorepo

### ★ 21. npm / yarn / pnpm 的区别（幽灵依赖、硬链接）

**答案要点：**

| 维度 | npm（v7+） | Yarn（Classic v1 / Berry） | pnpm |
| --- | --- | --- | --- |
| 依赖结构 | 扁平化提升（hoisting） | Classic 扁平化；Berry 默认 PnP（无 `node_modules`） | 内容寻址全局仓库 + **硬链接 + 符号链接**（非扁平严格结构） |
| 幽灵依赖 | 存在 | Classic 存在；Berry PnP 彻底解决 | **彻底解决** |
| 磁盘占用 | 每个项目独立拷贝，高 | 较高（PnP 极低，zip 压缩） | **极低**（全机共享同一份 store） |
| 安装速度 | 较慢（近年有所改进） | 较快（并行安装 + 本地缓存） | **最快** |
| 生态兼容性 | 最好 | Classic 好；PnP 对老工具偶有兼容问题 | 极好（仍是标准 `node_modules`，兼容绝大多数工具） |

1. **幽灵依赖（Phantom Dependency）**：npm/yarn v1 将间接依赖扁平化提升到顶层 `node_modules`，导致项目代码可以 `import` 未写入 `package.json` 的包；一旦上游依赖升级或移除该子包，项目直接崩溃。
2. **依赖分身（Doppelgangers）**：扁平化无法解决同一包多版本共存，只能把冲突版本嵌套在子目录中重复安装，导致体积膨胀甚至单例失效。
3. **pnpm 核心原理**：
   - 所有下载的包按文件哈希存入全局 **Content-Addressable Store**（如 `~/.local/share/pnpm/store`）；
   - 项目内 `node_modules/.pnpm/` 中的文件通过**硬链接（Hard Link）**指向全局 Store（多个项目共享同一块磁盘 inode，连同一包不同版本间未改动的文件也能复用）；
   - 项目顶层 `node_modules/` 只通过**符号链接（Symlink）**暴露 `package.json` 明确声明的直接依赖，代码无法越权访问间接依赖，天然杜绝幽灵依赖。

**追问点：**
- 硬链接和软链接（符号链接）的区别？→ 硬链接指向同一磁盘 inode，删掉源文件数据仍在，不能跨分区/目录；软链接是指向目标路径的快捷方式，类似指针，可跨分区和指向目录。
- 老项目迁移到 pnpm 报找不到模块怎么办？→ 说明存在幽灵依赖，最佳做法是把依赖显式写入 `package.json`；过渡期可临时配置 `shamefully-hoist=true` 或 `public-hoist-pattern`。

---

### 22. 语义化版本与 lockfile

**答案要点：**
1. **SemVer（Semantic Versioning）**：格式 `MAJOR.MINOR.PATCH`（如 `3.5.12`）：
   - `MAJOR`（主版本）：破坏性变更（Breaking Change）；
   - `MINOR`（次版本）：向下兼容的新功能；
   - `PATCH`（修订号）：向下兼容的 Bug 修复；
   - 预发布标识：`-alpha.1`、`-beta.2`、`-rc.0`。
2. **版本范围符号**：
   - `^1.2.3`：锁定最左非零位，允许次版本和补丁更新（`>=1.2.3 <2.0.0`；注意 `^0.2.3` 等价 `>=0.2.3 <0.3.0`，`^0.0.3` 锁定精确版本）；
   - `~1.2.3`：只允许补丁更新（`>=1.2.3 <1.3.0`）；
   - 无前缀 `1.2.3`：精确锁定。
3. **lockfile（`package-lock.json` / `yarn.lock` / `pnpm-lock.yaml`）**：
   - 记录整个依赖树每一个包的**精确版本、下载地址与完整性校验哈希（integrity SHA-512）**，确保本地开发、同事电脑和 CI 环境安装结果完全一致（可复现构建）。
   - **核心实践**：
     - 业务应用和 Monorepo **必须提交 lockfile 到 Git**；
     - CI 环境必须用严格锁定命令安装（`npm ci`、`pnpm install --frozen-lockfile`、`yarn --frozen-lockfile`），防止 CI 自动改写版本；
     - 纯 npm 库发布时 lockfile 不会打进产物（消费方按库的 `package.json` 解析），但仓库本身仍建议提交以保证开发与 CI 稳定。

**追问点：**
- `dependencies`、`devDependencies`、`peerDependencies` 的区别？→ `dependencies` 运行时必需；`devDependencies` 仅开发构建需要（打包或安装下游时不传递）；`peerDependencies` 声明宿主环境必须提供的依赖（如组件库声明 `react: ">=18"`），避免多份实例冲突。

---

### 23. monorepo 方案：pnpm workspace 与 Turborepo

**答案要点：**
1. **Monorepo 是什么**：在单个 Git 仓库中管理多个关联项目/包（如 `apps/web`、`apps/admin`、`packages/ui`、`packages/utils`），与 Multirepo 相对。
2. **适用价值**：
   - 代码复用与类型共享无需反复发 npm 包，跨包修改可在一个 PR 内原子化提交与联调；
   - 统一 ESLint / TS / 构建配置与依赖版本，降低多仓库维护成本。
3. **pnpm workspace（依赖与包管理层）**：
   - 通过 `pnpm-workspace.yaml` 声明工作区目录；
   - 内部包通过 `"@my-org/utils": "workspace:*"` 协议互相引用（本地直接软链实时生效，发布时 `pnpm publish` 自动替换为真实版本号）；
   - 支持 `--filter` 按包名或依赖拓扑筛选执行命令（如 `pnpm --filter web... build`）。
4. **Turborepo（任务编排与缓存层）**：
   - 解决 Monorepo 包变多后全量 build/test/lint 极慢的问题；
   - **拓扑并行调度**：通过 `turbo.json` 的 `dependsOn: ["^build"]` 先构建上游依赖包，再并行构建下游应用；
   - **计算缓存与远程缓存**：根据输入源码、环境变量和依赖哈希缓存任务产物与日志，未变更的包直接毫秒级命中缓存（**Remote Cache** 可让团队成员和 CI 共享缓存）；
   - 支持增量执行（如 `--affected` 或 `--filter=...[origin/main]` 只跑受变更影响的包）。

**代码：**
```yaml
# pnpm-workspace.yaml
packages:
  - 'apps/*'
  - 'packages/*'
```

```json
// turbo.json
{
  "$schema": "https://turbo.build/schema.json",
  "tasks": {
    "build": {
      "dependsOn": ["^build"],
      "outputs": ["dist/**"]
    },
    "test": {
      "dependsOn": ["build"]
    },
    "lint": {}
  }
}
```

**追问点：**
- Monorepo 有什么痛点？→ 仓库体积变大（Git 性能下降，需配浅克隆/sparse-checkout）、权限难以按目录精细隔离、CI 若不做增量过滤会导致构建雪崩。
- Turborepo 和 Nx 的区别？→ Turborepo 轻量、零侵入，专注任务调度与缓存；Nx 是全功能平台，额外提供代码生成器、模块边界约束（tag lint）与丰富的官方插件，适合超大型团队。

---

### 24. 如何开发并发布一个 npm 包

**答案要点：**
1. **构建选型**：应用构建常用 Vite/Webpack，而**库构建**更关注多格式输出、体积纯净与不打包第三方依赖，主流用 **tsup / tsdown（基于 Rolldown）/ unbuild / Vite Library Mode**。
2. **产物格式与 `package.json` 规范**：
   - 同时产出 **ESM（`.mjs` / `.js`）**、**CJS（`.cjs`）** 与 **TypeScript 类型声明（`.d.ts`）**；
   - 使用 **`exports` 条件导出**精确控制模块入口，防止外部引用内部私有文件（注意 `types` 字段必须放在条件对象最前面）；
   - 配置 `files` 字段白名单（如 `["dist"]`），避免把源码、测试和临时文件发上去；
   - 合理设置 `sideEffects` 支持消费方 Tree Shaking；框架类依赖放 `peerDependencies` 并设为 `external`。
3. **本地联调**：使用 `pnpm link`、Monorepo `workspace:*` 或 `npm pack` 生成 `.tgz` 模拟真实安装环境测试（重点验证 ESM/CJS 导入和 TS 类型解析，可用 `publint` / `attw` 检查导出规范）。
4. **版本管理与发布**：
   - 用 **Changesets** 管理版本变更与自动生成 `CHANGELOG.md`（非常适合 Monorepo 多包发版）；
   - 配置 CI 自动发布，开启 **npm Provenance**（`npm publish --provenance`）提供供应链溯源安全认证，避免人工本地误操作发版。

**代码：**
```json
{
  "name": "@my-org/utils",
  "version": "1.0.0",
  "type": "module",
  "sideEffects": false,
  "files": ["dist"],
  "main": "./dist/index.cjs",
  "module": "./dist/index.js",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "import": "./dist/index.js",
      "require": "./dist/index.cjs"
    }
  }
}
```

**追问点：**
- 什么是双包风险（Dual Package Hazard）？→ 同一个包在同一个进程里同时被 ESM 和 CJS 加载，产生两份独立实例导致 `instanceof` 或全局单例状态失效；解法是保持包无状态，或将核心状态抽离到单一 CJS 入口再由 ESM 轻量封装。

---

### 25. 组件库按需加载的实现方式

**答案要点：**
1. **ESM 原生 Tree Shaking（现代主流，最优雅）**：
   - 组件库构建时保留目录结构（如 Rollup `preserveModules: true`），输出 ESM 产物并在 `package.json` 正确配置 `sideEffects`（如 `["**/*.css"]`）；
   - 业务代码直接写 `import { Button } from 'my-ui'`，打包器自动摇掉未使用的组件 JS。
2. **样式按需加载的痛点与方案**：
   - 仅靠 JS Tree Shaking 不会自动引入对应组件样式；
   - **方案 A（组件内直接引入样式）**：在每个组件 ESM 文件里 `import './style.css'`，配合 `sideEffects: ["**/*.css"]`，用哪个组件就自动带入哪份 CSS（消费方打包器需支持解析 CSS）；
   - **方案 B（CSS-in-JS / 零运行时原子 CSS）**：如 Ant Design v5 采用 `@ant-design/cssinjs`，样式随组件渲染动态注入，天然按需，不再需要任何构建插件；
   - **方案 C（编译期插件改写）**：
     - Vue 生态常用 `unplugin-vue-components` + `unplugin-auto-import`，扫描模板自动注入组件及其样式导入；
     - 传统 Webpack/Babel 生态用 `babel-plugin-import`，把 `import { Button } from 'lib'` AST 改写为 `import Button from 'lib/es/button'; import 'lib/es/button/style';`。

**追问点：**
- 为什么 Ant Design v5 不再需要 `babel-plugin-import`？→ JS 层面已默认支持 ESM Tree Shaking，CSS 层面改用 CSS-in-JS 随组件动态生成样式，彻底省去编译插件配置。

---

## 六、代码规范

### ★ 26. ESLint / Prettier / Stylelint / Husky / lint-staged / commitlint 如何配合

**答案要点：**
1. **各工具职责边界（各司其职，避免冲突）**：
   - **ESLint**：JS/TS 代码**质量检查**（潜在 Bug、未用变量、React Hooks 规则、类型安全规则）；ESLint 9+ 全面采用 **Flat Config（`eslint.config.mjs`）** 替代 `.eslintrc`。
   - **Prettier**：专注**代码风格格式化**（缩进、引号、分号、换行），不管逻辑对错；通过 `eslint-config-prettier` 关闭 ESLint 中与格式冲突的规则。
   - **Stylelint**：CSS/SCSS/Less 样式规范检查（属性顺序、非法颜色、选择器嵌套深度）。
   - **Husky**：管理 **Git Hooks**（如 `pre-commit`、`commit-msg`），让规范在提交阶段强制执行。
   - **lint-staged**：只对**暂存区（staged）的变更文件**运行检查与自动修复，避免每次提交全量扫描耗时过长。
   - **commitlint**：在 `commit-msg` 钩子校验提交信息是否符合 **Conventional Commits**（如 `feat(auth): 支持扫码登录`），支撑自动生成 CHANGELOG 与版本递增。
2. **完整串联链路**：
   - **编码期**：IDE 插件保存自动格式化（Prettier）+ 实时红线告警（ESLint/Stylelint）；
   - **提交期（`git commit`）**：`Husky pre-commit` → 触发 `lint-staged` → 增量执行 ESLint/Stylelint/Prettier；`Husky commit-msg` → 触发 `commitlint` 校验提交信息；
   - **合并期（CI 兜底）**：在 PR 流水线重新跑全量 lint 与类型检查（防本地 `--no-verify` 绕过）。
3. **2026 新趋势**：**Biome / Oxlint** 等 Rust 编写的一体化工具速度比 ESLint + Prettier 快数十倍，越来越多团队用 Oxlint 做前置快速检查或直接用 Biome 替代 ESLint + Prettier。

**代码：**
```json
// package.json 片段
{
  "scripts": {
    "prepare": "husky"
  },
  "lint-staged": {
    "*.{js,ts,tsx,vue}": ["eslint --fix", "prettier --write"],
    "*.{css,scss}": ["stylelint --fix", "prettier --write"]
  }
}
```

**追问点：**
- 为什么不直接用 `eslint-plugin-prettier` 把 Prettier 当 ESLint 规则跑？→ 性能较差且报错冗余；官方推荐分开执行，并用 `eslint-config-prettier` 关闭冲突规则即可。
- 有人用 `git commit --no-verify` 跳过检查怎么办？→ 本地 Git Hook 是效率工具，真正的质量门禁必须在 **CI/CD PR Check** 中强制拦截合并。

---

## 七、CI/CD 与部署

### 27. CI/CD 流程与灰度发布

**答案要点：**
1. **标准前端 CI/CD 流水线**：
   - **代码合入触发（CI）**：拉取代码 → 冻结版本安装依赖（`pnpm install --frozen-lockfile` + 缓存 store）→ 静态检查（Lint + `tsc --noEmit`）→ 自动化测试（单测/关键 E2E）→ 生产构建 → 生成带版本标识的制品（Docker 镜像或产物压缩包）。
   - **持续部署（CD）**：先部署测试/预发（Staging）环境验证 → 生产环境发布 → 冒烟测试 + 监控告警观察。
2. **核心发布原则**：**一次构建，多环境部署**（不要在测试和生产各 build 一次，确保产物一致性）；静态资源先上传 CDN，再更新入口 HTML/网关路由，避免新 HTML 引用尚未上传的 JS 导致 404 白屏。
3. **灰度发布（Canary Release）策略**：
   - **流量比例灰度**：Nginx / 网关 / 边缘函数按比例（如 5% → 20% → 100%）分发到新版本 `index.html`；
   - **特征定向灰度**：按 Cookie、UserId 白名单、内部员工账号、地域路由到新版本，配合 **Feature Flag** 实现功能级动态开关；
   - 配合监控大盘（JS 报错率、接口成功率、白屏监控、Web Vitals）验证无异常再全量放量。
4. **快速回滚**：
   - 静态资源因带 contenthash 长期保留旧版本，**前端回滚只需把入口 `index.html`（或网关指向的版本指针/Docker 镜像标签）切回上一版本**，秒级完成，绝不要重新编译回滚。

**追问点：**
- 发布新版本后，正在浏览页面的老用户点击路由懒加载报 `ChunkLoadError` 怎么办？→ 两个层面配合：① CDN/对象存储不要立即删除旧版本静态资源（保留 N 个历史版本）；② 前端监听 `vite:preloadError` 或捕获动态导入失败，提示用户或做有次数限制的自动刷新。

---

### 28. 前端环境变量如何管理

**答案要点：**
1. **注入原理**：前端代码运行在用户浏览器，无法读取服务器 `process.env`；环境变量本质是构建工具在**编译期静态文本替换**（Webpack `DefinePlugin`、Vite `import.meta.env`）。
2. **文件分层与优先级（以 Vite 为例）**：
   - `.env`（所有环境默认）< `.env.local`（本地覆盖，不提交 Git）< `.env.[mode]`（如 `.env.production`）< `.env.[mode].local`；
   - 通过 `vite build --mode staging` 切换模式，避免将 `NODE_ENV` 与业务部署环境（dev/qa/staging/prod）混为一谈。
3. **安全红线**：
   - 构建工具通过前缀白名单防止敏感变量泄露（Vite 仅暴露 `VITE_` 开头，Next.js 仅暴露 `NEXT_PUBLIC_` 开头）；
   - **前端打包进去的任何变量都是公开明文**，绝不能把数据库密码、第三方 API Secret 放入前端环境变量，敏感调用必须走 BFF / 后端接口。
4. **实现"一次构建，多环境部署"（运行时注入）**：
   - 编译期注入会导致测试环境、预发环境、生产环境必须分别打包；
   - 若要真正复用同一份构建产物，可在容器启动时由 Nginx/Entrypoint 脚本动态生成一份不缓存的 `/env-config.js` 挂载到 `window.__APP_CONFIG__`，或在服务端渲染/网关层注入 `<meta>` 标签。

**代码：**
```ts
// 编译期访问（Vite）
const apiBase = import.meta.env.VITE_API_BASE;

// 运行时注入回退（支持一包多环境）
export const getConfig = () => ({
  apiBase: window.__APP_CONFIG__?.apiBase ?? import.meta.env.VITE_API_BASE,
});
```

**追问点：**
- 为什么 Vite 中动态访问 `import.meta.env[key]` 在生产构建会失效？→ 生产构建时 Vite 做的是静态字符串替换，只识别字面量 `import.meta.env.VITE_XXX`，动态索引无法在编译期匹配。

---

### ★ 29. 前端部署的缓存策略

**答案要点：**
1. **核心原则**：**入口 HTML 协商缓存（不强缓存）+ 带指纹（Content Hash）静态资源永久强缓存**。
2. **具体配置**：
   - **`index.html`**：设置 `Cache-Control: no-cache`（注意：`no-cache` 不是不缓存，而是每次使用前向服务器发请求做 `ETag` / `Last-Modified` 协商验证；未变返回 `304`，发版变更返回 `200` 新 HTML）。也可用 `no-store` 彻底不存，但会损失 304 节省的流量。
   - **带 contenthash 的 JS / CSS / 图片 / 字体**：设置 `Cache-Control: public, max-age=31536000, immutable`（1 年强缓存；`immutable` 告诉浏览器即使刷新也不发校验请求）；文件内容变了文件名就变，天然绕过旧缓存。
   - **无 hash 的静态资源（如 `favicon.ico`、第三方固定路径配置）**：配置较短的 `max-age` + `stale-while-revalidate` 或协商缓存。
3. **CDN 缓存配合**：
   - 静态资源回源到对象存储（OSS/S3）并配 CDN 加速；
   - 发版时若 `index.html` 也经过 CDN，需配置较短 TTL 或发布脚本自动触发 **CDN 刷新（Purge）**；
   - 开启 **Brotli / Gzip** 压缩与 **HTTP/2 或 HTTP/3** 多路复用。

**代码：**
```nginx
server {
  root /usr/share/nginx/html;

  # 入口 HTML：协商缓存，确保发版立即生效
  location = /index.html {
    add_header Cache-Control "no-cache";
  }

  # SPA history 模式路由回退
  location / {
    try_files $uri $uri/ /index.html;
    add_header Cache-Control "no-cache";
  }

  # 带 hash 的静态资源：一年强缓存
  location /assets/ {
    add_header Cache-Control "public, max-age=31536000, immutable";
  }
}
```

**追问点：**
- `no-cache` 和 `no-store` 有什么区别？→ `no-cache` 允许本地缓存，但每次使用必须向服务端验证新鲜度（304 复用）；`no-store` 禁止浏览器和中间代理存储任何副本，每次完整下载。
- 为什么浏览器强缓存命中时，有时按 F5 还是会发请求？→ F5 普通刷新会给请求加上 `Cache-Control: max-age=0` 触发协商校验；加上 `immutable` 后，普通刷新也不会重校验（Ctrl+F5 硬刷新才会忽略）。

---

### ★ 30. source map 在线上如何处理

**答案要点：**
1. **核心矛盾**：线上代码经过混淆压缩，报错堆栈（如 `app.a1b2c3.js:1:48291`）无法定位源码；但如果把 `.map` 文件直接部署到公网静态服务器，任何人都能通过 DevTools 完整还原业务源码，存在严重**源码泄露风险**。
2. **线上标准方案（`hidden-source-map` + 监控平台私有上传）**：
   - 构建时生成完整的 `.map` 文件，但不在 JS 末尾添加 `//# sourceMappingURL=...` 注释（Webpack 用 `devtool: 'hidden-source-map'`，Vite 用 `build.sourcemap: 'hidden'`）；
   - 在 CI 构建阶段，通过插件（如 `@sentry/webpack-plugin`、`@sentry/vite-plugin`）把 `.map` 文件与版本号（`release`）上传至内部错误监控平台（Sentry / 自研监控）；
   - 上传完成后**立即从部署产物目录删除所有 `.map` 文件**，绝不发布到公网 CDN。
   - 线上发生异常时，客户端上报压缩后的错误堆栈与 `release`，监控平台服务端利用 `source-map` 库结合私有 `.map` 反解出精确的源码文件与行列号。
3. **备选方案（内网/白名单隔离）**：
   - 使用 `nosources-source-map`：能看到报错行列和文件名，但不包含源码内容（安全性高于普通 map，但仍暴露目录结构与符号名）；
   - Nginx 限制 `.map` 文件仅允许公司内网 IP / VPN 或带鉴权 Cookie 访问，方便工程师直接在线上 DevTools 调试。
4. **开发 vs 生产 `devtool` 选型**：
   - 开发环境：`eval-cheap-module-source-map`（构建快、能看到 loader 转换前的源码行号）；
   - 生产环境：`hidden-source-map`（配合上传监控并删除）或直接关闭 `false`。

**代码：**
```ts
// vite.config.ts（配合 Sentry 上传并删除本地 .map）
import { defineConfig } from 'vite';
import { sentryVitePlugin } from '@sentry/vite-plugin';

export default defineConfig({
  build: {
    sourcemap: 'hidden',
  },
  plugins: [
    sentryVitePlugin({
      org: 'my-org',
      project: 'web-app',
      authToken: process.env.SENTRY_AUTH_TOKEN,
      sourcemaps: {
        filesToDeleteAfterUpload: ['dist/**/*.map'],
      },
    }),
  ],
});
```

**追问点：**
- Source Map 的底层映射原理是什么？→ `.map` 是 JSON 文件，核心是 `mappings` 字段，使用 **Base64 VLQ 编码**紧凑记录"压缩后行列 → 源文件索引 → 源码行列 → 原始变量名索引"的相对偏移量，大幅减小文件体积。

---

## 本模块速记清单

1. **ESM 静态结构**是现代工程化的基石，支撑了 Tree Shaking、代码分割与 Vite 按需编译。
2. **Webpack 流程**四步走：初始化 → 编译（Loader 转译 + AST 依赖图）→ 生成 Chunk（优化/压缩）→ 输出，全程由 Tapable 驱动 Plugin 扩展。
3. **构建提速三板斧**：持久化缓存（`filesystem`）、缩小处理范围（`include`）、换 Rust/Go 工具（SWC / esbuild / Rspack / Rolldown）。
4. **Vite 快在开发期 No-Bundle**：esbuild 预构建依赖（CJS 转 ESM + 合并模块），业务源码走原生 ESM 按需编译 + O(1) HMR；生产走 Rollup/Rolldown 打包。
5. **Babel 三阶段**：Parse（生成 AST）→ Transform（Visitor 遍历修改）→ Generate（打印代码 + Source Map）；应用 polyfill 选 `preset-env` + `usage`，库选 `transform-runtime`。
6. **pnpm 核心**：全局内容寻址 Store + 硬链接省空间 + 符号链接严控顶层 `node_modules`，彻底根治幽灵依赖；配 Turborepo 实现 Monorepo 任务编排与远程缓存。
7. **代码规范闭环**：ESLint 管质量、Prettier 管格式、Husky + lint-staged + commitlint 管提交前增量门禁，CI 做最终强制兜底。
8. **部署缓存黄金法则**：`index.html` 配 `Cache-Control: no-cache`（协商缓存保证发版即生效），带 contenthash 静态资源配 `max-age=31536000, immutable`；回滚只需切入口版本指针。
9. **线上安全底线**：环境变量不可放后端密钥；Source Map 用 `hidden` 模式在 CI 上传监控平台后立即删除，严禁暴露到公网。
