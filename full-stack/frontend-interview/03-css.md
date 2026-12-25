# CSS 与样式工程化面试题库

全面覆盖 CSS 布局原理、渲染性能优化、现代 CSS 新特性、SCSS 预处理器、工程化方案及移动端全套适配实战（共 30 题）。

## 目录

- **一、基础布局与盒模型**
  1. [★ CSS 盒模型是什么？`content-box` 与 `border-box` 有何区别？](#1-css-盒模型是什么content-box-与-border-box-有何区别)
  2. [★ 什么是 BFC？如何触发？有哪些核心应用场景？](#2-什么是-bfc如何触发有哪些核心应用场景)
  3. [★ CSS 选择器权重（Specificity）如何计算？有哪些优先级陷阱？](#3-css-选择器权重specificity如何计算有哪些优先级陷阱)
  4. [★ Flex 布局核心属性有哪些？`flex: 1` / `flex: auto` / `flex: none` 完整含义是什么？](#4-flex-布局核心属性有哪些flex-1--flex-auto--flex-none-完整含义是什么)
  5. [Grid 网格布局的核心概念与适用场景？与 Flex 如何配合选型？](#5-grid-网格布局的核心概念与适用场景与-flex-如何配合选型)
  6. [★ 水平垂直居中的 6 种经典方案如何对比？](#6-水平垂直居中的-6-种经典方案如何对比)
  7. [★ `position` 定位有哪些值？`position: sticky` 失效的常见原因是什么？](#7-position-定位有哪些值position-sticky-失效的常见原因是什么)
  8. [★ 什么是层叠上下文与层叠顺序？为什么设了 `z-index: 9999` 还是被遮挡？](#8-什么是层叠上下文与层叠顺序为什么设了-z-index-9999-还是被遮挡)
  9. [浮动（`float`）会造成什么问题？清除浮动有哪些方案？](#9-浮动float会造成什么问题清除浮动有哪些方案)
- **二、视觉样式、动画与渲染性能**
  10. [隐藏元素的多种方式有哪些？（`display` / `visibility` / `opacity` / `clip-path` / `aria`）](#10-隐藏元素的多种方式有哪些display--visibility--opacity--clip-path--aria)
  11. [单行与多行文本溢出省略（`...`）如何实现？有哪些细节坑？](#11-单行与多行文本溢出省略如何实现有哪些细节坑)
  12. [经典三栏布局（圣杯、双飞翼、Flex、Grid）如何实现与对比？](#12-经典三栏布局圣杯双飞翼flexgrid如何实现与对比)
  13. [★ CSS 动画（`transition` / `animation` / `transform`）与 GPU 合成层优化原理是什么？](#13-css-动画transition--animation--transform与-gpu-合成层优化原理是什么)
  14. [★ 重排（Reflow）与重绘（Repaint）的区别？`will-change` 与 `contain` 如何优化性能？](#14-重排reflow与重绘repaint的区别will-change-与-contain-如何优化性能)
  15. [CSS 变量（Custom Properties）的工作机制是什么？如何实现动态换肤？](#15-css-变量custom-properties的工作机制是什么如何实现动态换肤)
  16. [如何实现暗黑模式（Dark Mode）？`prefers-color-scheme` 与手动切换如何协同？](#16-如何实现暗黑模式dark-modeprefers-color-scheme-与手动切换如何协同)
- **三、现代 CSS 新特性与预处理器 SCSS**
  17. [现代 CSS 有哪些提升开发效率的新特性？（`:has()`、Container Queries、`@layer`、原生嵌套、`aspect-ratio`）](#17-现代-css-有哪些提升开发效率的新特性hascontainer-querieslayer原生嵌套aspect-ratio)
  18. [`@layer` 级联层如何影响 CSS 优先级？在组件库覆盖场景有什么价值？](#18-layer-级联层如何影响-css-优先级在组件库覆盖场景有什么价值)
  19. [SCSS 的核心语法有哪些？（变量、嵌套、`@mixin`、`@function`）](#19-scss-的核心语法有哪些变量嵌套mixinfunction)
  20. [SCSS 中 `@extend` 和 `@mixin` 有什么区别？如何选型？](#20-scss-中-extend-和-mixin-有什么区别如何选型)
  21. [SCSS 模块系统中 `@use` / `@forward` 与 `@import` 有什么区别？](#21-scss-模块系统中-use--forward-与-import-有什么区别)
  22. [如何基于 SCSS（配合 CSS 变量）实现可维护的多主题切换？](#22-如何基于-scss配合-css-变量实现可维护的多主题切换)
- **四、CSS 工程化与移动端适配**
  23. [★ 主流 CSS 工程化方案如何对比？（CSS Modules / Vue scoped / CSS-in-JS / Tailwind CSS）](#23-主流-css-工程化方案如何对比css-modules--vue-scoped--css-in-js--tailwind-css)
  24. [Vue `<style scoped>` 的底层实现原理是什么？`:deep()` 为什么能穿透样式？](#24-vue-style-scoped-的底层实现原理是什么deep-为什么能穿透样式)
  25. [★ 移动端适配有哪些主流方案？（`viewport` / `rem + flexible` / `vw` / 媒体查询）](#25-移动端适配有哪些主流方案viewport--rem--flexible--vw--媒体查询)
  26. [★ 移动端 1px 细线问题产生的原因是什么？有哪些经典解法？](#26-移动端-1px-细线问题产生的原因是什么有哪些经典解法)
  27. [iPhone 刘海屏与底部安全区（Safe Area）如何适配？](#27-iphone-刘海屏与底部安全区safe-area如何适配)
  28. [什么是 `dpr`（设备像素比）？如何做好高清图 / 多倍图适配？](#28-什么是-dpr设备像素比如何做好高清图--多倍图适配)
  29. [移动端 H5 开发中还有哪些常见样式与交互坑？](#29-移动端-h5-开发中还有哪些常见样式与交互坑)
  30. [Tailwind CSS 原子化的优缺点是什么？Tailwind v4 在架构上有哪些核心演进？](#30-tailwind-css-原子化的优缺点是什么tailwind-v4-在架构上有哪些核心演进)

---

## 一、基础布局与盒模型

### ★ 1. CSS 盒模型是什么？`content-box` 与 `border-box` 有何区别？

**答案要点：**
1. **盒模型组成**：浏览器渲染时将每个 HTML 元素视为一个矩形盒子，由内向外依次包含 **Content（内容区）**、**Padding（内边距）**、**Border（边框）**、**Margin（外边距）**四部分。
2. **两种盒模型对比**（由 `box-sizing` 控制）：

| 维度 | 标准盒模型（`box-sizing: content-box`，默认） | 怪异 / IE 盒模型（`box-sizing: border-box`） |
| --- | --- | --- |
| `width` / `height` 涵盖范围 | 仅包含 `content` | 包含 `content + padding + border` |
| 盒子总占用宽度 | `width + padding + border + margin` | `width + margin` |
| 加 `padding`/`border` 的影响 | 会**撑大**盒子总尺寸，容易破坏栅格/百分比布局 | 向内压缩 `content`，**总宽不变**，布局稳定 |

3. **工程实践**：现代项目（包括 Tailwind / Bootstrap Reset）普遍在全局重置中设置 `*, *::before, *::after { box-sizing: border-box; }`，让尺寸计算符合直觉。

**追问点：**
- JS 中如何获取盒子的真实宽高？ → `offsetWidth` 返回 `content + padding + border`（含滚动条，四舍五入整数）；`clientWidth` 返回 `content + padding`（不含边框和滚动条）；`getBoundingClientRect().width` 返回精确浮点渲染宽度（受 `transform` 缩放影响）。

---

### ★ 2. 什么是 BFC？如何触发？有哪些核心应用场景？

**答案要点：**
1. **定义**：BFC（Block Formatting Context，块级格式化上下文）是页面中一块**独立隔离的渲染区域**，内部元素的布局不会影响外部，外部元素也不会影响内部。
2. **BFC 内部核心渲染规则**：
   - 内部块级盒子在垂直方向依次排列，相邻块级盒子的垂直 `margin` 会发生重叠（塌陷）。
   - 计算 BFC 容器高度时，**浮动子元素也参与计算**。
   - BFC 区域**不会与外部浮动元素重叠**。
3. **常见触发条件**：
   - 根元素 `<html>`。
   - `display: flow-root`（**现代最推荐**：无副作用、专门用于创建 BFC）。
   - `overflow` 为非 `visible` 值（`hidden`、`auto`、`scroll`、`clip` 除外——注意 `overflow: clip` 不触发 BFC）。
   - `position` 为 `absolute` 或 `fixed`。
   - `float` 不为 `none`。
   - `display` 为 `inline-block`、`table-cell`、`flex` / `inline-flex` / `grid` / `inline-grid` 的**直接子项**（Flex/Grid 容器本身建立的是 FFC/GFC，其直接子项会形成独立格式化上下文）。
   - `contain: layout` / `content` / `paint`。
4. **三大核心应用场景**：
   - **清除内部浮动（防止父容器高度塌陷）**：给父容器加 `display: flow-root`（替代容易截断阴影的 `overflow: hidden`）。
   - **解决垂直 `margin` 重叠/塌陷**：将其中一个兄弟包裹在新 BFC 中，或给父元素触发 BFC 防止首尾子元素 `margin` 穿透父级。
   - **实现自适应两栏布局（阻止文字环绕浮动）**：左侧 `float: left`，右侧开启 BFC，右侧会自动避开左侧浮动区并占满剩余宽度。

**追问点：**
- 为什么推荐用 `display: flow-root` 而不是 `overflow: hidden` 触发 BFC？ → `overflow: hidden` 会意外裁剪 `box-shadow`、下拉弹出层，还会让内部 `position: sticky` 失效；`display: flow-root` 没有任何视觉和滚动副作用。

---

### ★ 3. CSS 选择器权重（Specificity）如何计算？有哪些优先级陷阱？

**答案要点：**
1. **层叠与权重计算规则**（从高到低，常用三元组 `(A, B, C)` 表示，再叠加来源与 `!important`）：
   - **`!important`**：打破常规来源权重（开发者 `!important` > 普通行内样式 > 普通选择器；不推荐滥用）。
   - **行内样式（`style="..."`）**：`(1, 0, 0, 0)`，高于一切外部选择器。
   - **A（ID 选择器）**：如 `#app` → `(1, 0, 0)`。
   - **B（类 / 属性 / 伪类选择器）**：如 `.btn`、`[type="text"]`、`:hover` → `(0, 1, 0)`。
   - **C（元素 / 伪元素选择器）**：如 `div`、`::before` → `(0, 0, 1)`。
   - **零权重**：通配符 `*`、组合符（`>`、`+`、`~`、空格）、以及 `:where()` 内部选择器均计为 `(0, 0, 0)`。
2. **关键细节与陷阱**：
   - **不进位**：权重按位逐级比较，11 个类选择器 `(0, 11, 0)` 依然**小于** 1 个 ID 选择器 `(1, 0, 0)`。
   - **伪类函数权重**：
     - `:is()`、`:not()`、`:has()` 本身不计权，**取其参数列表中权重最高的那一项**（如 `:is(#id, .cls)` 权重为 `(1, 0, 0)`）。
     - **`:where()` 权重永远为 `0`**，非常适合组件库/基础 Reset 写默认样式，方便业务代码无痛覆盖。
   - **`@layer` 级联层优先于权重**：非 `@layer` 的普通样式永远高于 `@layer` 内样式，即使 `@layer` 里写了 `#id`！
   - **继承样式**：没有权重（甚至低于通配符 `*` 直接命中的规则）。

**追问点：**
- 同等权重下谁生效？ → 后声明的覆盖先声明的（注意看 **CSS 文件中的声明顺序**，而不是 HTML 元素 `class="a b"` 里的书写顺序！）。

---

### ★ 4. Flex 布局核心属性有哪些？`flex: 1` / `flex: auto` / `flex: none` 完整含义是什么？

**答案要点：**
1. **核心属性速览**：
   - **容器属性**：`flex-direction`（主轴方向）、`flex-wrap`（是否换行）、`justify-content`（主轴对齐）、`align-items`（单行交叉轴对齐）、`align-content`（多行交叉轴对齐）、`gap`（行列间距）。
   - **子项属性**：`order`（排列顺序）、`align-self`（单独覆盖交叉轴对齐）、`flex`（`flex-grow` / `flex-shrink` / `flex-basis` 简写）。
2. **`flex` 简写三值的核心含义**：
   - `flex-grow`：有**剩余空间**时的放大比例（默认 `0` 不放大）。
   - `flex-shrink`：空间**不足**时的缩小比例（默认 `1` 等比压缩）。
   - `flex-basis`：分配多余空间前子项的**主轴初始基准尺寸**（默认 `auto`，即看元素自身 `width`/`height` 或内容宽度）。
3. **高频简写完整展开对照表（必背）**：

| 写法 | 完整展开（`grow shrink basis`） | 实际效果 | 典型场景 |
| --- | --- | --- | --- |
| 默认值（`flex: initial`） | `0 1 auto` | 不放大、空间不够会缩小、按自身宽度 | 普通子项 |
| **`flex: 1`** | **`1 1 0%`** | 忽略内容初始宽度，**严格按比例均分**剩余/全部空间 | 等宽分栏、自适应主区域 |
| **`flex: auto`** | **`1 1 auto`** | 先满足各自内容尺寸，再把剩余空间按比例分配 | 导航标签（长文字占宽点、短文字占窄点但整体撑满） |
| **`flex: none`** | **`0 0 auto`** | **既不放大也不缩小**，严格保持自身尺寸 | 固定宽度的图标、按钮、侧边栏 |

**代码：**
```css
/* 常见坑：flex: 1 的子项内有长文本或表格时，默认 min-width: auto 会导致撑破容器 */
.flex-main {
  flex: 1;
  min-width: 0; /* 关键：允许收缩到小于内容最小宽度，让内部 text-overflow: ellipsis 生效 */
}
```

**追问点：**
- 为什么 `flex: 1` 子元素里的单行省略 `text-overflow: ellipsis` 有时不生效甚至把父容器撑破？ → 因为 Flex 子项默认 `min-width: auto`（即内容最小宽度），加上 `min-width: 0`（纵向布局加 `min-height: 0`）或 `overflow: hidden` 即可解决。

---

### 5. Grid 网格布局的核心概念与适用场景？与 Flex 如何配合选型？

**答案要点：**
1. **本质区别**：**Flex 是一维布局**（一次只擅长管行或列其中一根轴，内容驱动尺寸）；**Grid 是二维布局**（同时精准控制行和列，布局轨道驱动内容）。
2. **Grid 核心语法与概念**：
   - **轨道定义**：`grid-template-columns` / `grid-template-rows`，配合弹性单位 `fr`、`repeat()`、`minmax()`。
   - **无媒体查询响应式卡片（经典神技）**：`grid-template-columns: repeat(auto-fit, minmax(260px, 1fr))`。
   - **区域命名与跨格**：`grid-template-areas` 可视化排版，或 `grid-column: 1 / -1` 让子项跨整行。
   - **对齐与子网格**：`place-items: center` 一键居中；现代浏览器已广泛支持 `grid-template-rows: subgrid`，让嵌套卡片内部的标题/底部按钮跨卡片精准对齐。
3. **配合选型原则**：**外层宏观页面骨架、仪表盘、相册、等高对齐卡片网格用 Grid**；**局部导航栏、按钮组、表单行内排列、不规则流式标签用 Flex**，两者嵌套互补效果最好。

**代码：**
```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
}
```

**追问点：**
- `repeat(auto-fill, ...)` 和 `repeat(auto-fit, ...)` 的区别是什么？ → 当子元素数量不足一行时，`auto-fill` 会保留空轨道占位（已有卡片不会拉伸）；`auto-fit` 会把空轨道折叠为 `0`，让已有卡片拉伸填满整行。

---

### ★ 6. 水平垂直居中的 6 种经典方案如何对比？

**答案要点：**
按**是否需要知道子元素宽高**和**现代推荐度**归类对比：

| 方案 | 核心 CSS | 是否需已知子元素宽高 | 优缺点与适用场景 |
| --- | --- | --- | --- |
| **1. Flex 居中（最常用）** | 父：`display: flex; justify-content: center; align-items: center;` | 否 | 语义直观、兼容性极佳，移动端和 PC 通用首选 |
| **2. Grid 居中（最简洁）** | 父：`display: grid; place-items: center;` | 否 | 代码最少（2 行），现代浏览器全支持 |
| **3. Flex + `margin: auto`** | 父：`display: flex;` 子：`margin: auto;` | 否 | 当子元素尺寸**超过父容器**时不会像 `align-items: center` 那样顶部被截断无法滚动 |
| **4. 绝对定位 + `transform`** | 父：`relative`；子：`position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);` | 否 | 脱离文档流（适合弹窗/悬浮层）；注意 `translate` 可能产生亚像素模糊或与动画 `transform` 冲突 |
| **5. 绝对定位 + `margin: auto`** | 父：`relative`；子：`position: absolute; inset: 0; margin: auto;` | **是**（需有明确 `width`/`height` 或固有尺寸如 `<img>`） | 不依赖 `transform`，适合固定尺寸弹窗或图片 |
| **6. 行内/表格居中** | 父：`display: table-cell; vertical-align: middle; text-align: center;` | 否 | 兼容极老浏览器，现代开发基本被 Flex/Grid 取代 |

**追问点：**
- 在弹窗（Modal）很长、可能超出屏幕高度的场景下，用 `align-items: center` 有什么坑？ → 子项高度超出滚动容器时，顶部会被挤出视口且**滚动条拉不到最顶部**；改用 `margin: auto`（配合父容器 `display: flex; overflow: auto`）或现代 CSS `align-items: safe center` 即可避免截断。

---

### ★ 7. `position` 定位有哪些值？`position: sticky` 失效的常见原因是什么？

**答案要点：**
1. **`position` 的 5 个取值**：
   - `static`：默认正常文档流，忽略 `top`/`left`/`z-index`。
   - `relative`：相对自身原位置偏移，**不脱离文档流**（原位置保留），常作为 `absolute` 的定位基准。
   - `absolute`：脱离文档流，相对最近的**非 `static` 定位祖先**定位。
   - `fixed`：脱离文档流，默认相对**浏览器视口（Viewport）**定位（注意：若祖先元素设置了 `transform` / `perspective` / `filter` / `backdrop-filter` / `will-change: transform` / `contain: paint`，会降级为相对该祖先定位！）。
   - `sticky`：粘性定位，在阈值前表现为 `relative`，滚动超过阈值（如 `top: 0`）后表现为相对最近滚动祖先的 `fixed`，直到离开其父容器边界。
2. **`position: sticky` 失效的 6 大常见原因（面试必考）**：
   - **未指定阈值**：必须至少设置 `top`、`right`、`bottom`、`left` 之一（如 `top: 0`）。
   - **任意祖先设置了 `overflow: hidden / scroll / auto`**：`sticky` 只会在最近的滚动容器内吸顶；若外层只是为了清浮动/裁剪圆角写了 `overflow: hidden`，吸顶就会失效。**解法：改为 `overflow: clip`**（仅视觉裁剪、不创建滚动容器）。
   - **父容器高度与 sticky 元素高度相同**（或父容器没有足够的滚动活动空间）：sticky 无法越过父容器边界，刚吸住就被父容器带走了。
   - **Flex / Grid 子项默认 `align-items: stretch`**：导致 sticky 子项被拉伸到和父容器一样高，没有移动余地。**解法：给 sticky 元素加 `align-self: flex-start`**。
   - 阈值总和超过容器高度，或在旧版 `<table>` 的 `<thead>`/`<tr>` 上直接写（应写在 `<th>` 上）。

**追问点：**
- 为什么加了 `transform: translateZ(0)` 的父元素会导致内部 `position: fixed` 弹窗位置错乱？ → 因为 CSS Transforms 规范规定：任何 `transform` 不为 `none` 的元素都会为后代的 `fixed` 定位元素建立新的包含块（Containing Block），不再相对视口定位。解决方案是用 Vue `<Teleport to="body">` 或 React `createPortal(..., document.body)` 挂载到顶层。

---

### ★ 8. 什么是层叠上下文与层叠顺序？为什么设了 `z-index: 9999` 还是被遮挡？

**答案要点：**
1. **层叠上下文（Stacking Context）**：浏览器在 Z 轴上的三维层级隔离单元。同一个层叠上下文里的元素按规则比拼前后；**跨层叠上下文时，先比较它们各自所属层叠上下文（父级）的层级，子元素 `z-index` 再大也突破不了父级天花板**（俗称“拼爹”原则）。
2. **同一层叠上下文内的 7 层绘制顺序（从底到顶）**：
   1. 层叠上下文根元素的 `background` 和 `border`
   2. 负 `z-index` 的子层叠上下文
   3. 常规流块级盒子（Block）
   4. 浮动盒子（Float）
   5. 行内盒子（Inline / Inline-block）
   6. `z-index: auto` 或 `z-index: 0` 的定位元素及无 `z-index` 的新层叠上下文
   7. 正 `z-index` 的子层叠上下文（按数值从小到大，相等按 DOM 顺序后来居上）
3. **常见的触发新层叠上下文的属性（不止 `z-index`！）**：
   - 定位元素（`relative`/`absolute`/`fixed`/`sticky`）且 `z-index` 不为 `auto`（注意 `fixed` 和 `sticky` 本身就会创建）。
   - Flex / Grid 子项且 `z-index` 不为 `auto`。
   - **`opacity < 1`**、**`transform` 不为 `none`**、**`filter` / `backdrop-filter` 不为 `none`**、**`isolation: isolate`**、`mix-blend-mode`、`will-change` 指定上述属性、`contain: layout / paint`。
4. **为什么 `z-index: 9999` 还被遮挡？**：
   - 最常见原因①：**拼爹输了**——你的元素处于某个低层级（如 `z-index: 1` 或写了 `transform`/`opacity` 隐式创建了层叠上下文）的父容器内，而遮挡物处于更高层级的兄弟层叠上下文中。
   - 原因②：元素本身是 `position: static`（非 Flex/Grid 子项），`z-index` 根本无效。
   - **工程解法**：将弹窗/Tooltip/Drawer 通过 Portal / Teleport 渲染到 `body` 末尾，或用原生 HTML **`<dialog>` + Top Layer（Popover API）**彻底绕开 `z-index` 战争。

**追问点：**
- `isolation: isolate` 有什么实际用途？ → 专门用来创建一个干净的独立层叠上下文，且不像 `opacity`/`transform` 那样带来视觉或 `fixed` 副作用，常用于把组件内部的负 `z-index` 背景装饰锁定在组件自身之内。

---

### 9. 浮动（`float`）会造成什么问题？清除浮动有哪些方案？

**答案要点：**
1. **浮动产生的问题**：浮动元素会脱离标准文档流（但仍影响行内文字环绕），如果父容器没有设置固定高度且内部全是浮动元素，父容器就会发生**高度塌陷（高度变为 0）**，导致背景、边框丢失以及后续兄弟元素错位上移。
2. **4 种经典清除浮动方案**：
   - **方案 1（现代首选）：父元素 `display: flow-root`** —— 无任何副作用触发 BFC，将浮动子项计入父容器高度。
   - **方案 2（最经典兼容）：伪元素 `clearfix`** —— 给父元素添加 `::after { content: ''; display: block; clear: both; }`，不污染 HTML 结构。
   - **方案 3：父元素触发 BFC（如 `overflow: hidden`）** —— 简单但可能裁剪阴影和弹出层。
   - **方案 4（已淘汰）**：在末尾添加空标签 `<div style="clear: both"></div>`，增加无语义 DOM 节点。

**代码：**
```css
/* 现代无副作用方案 */
.container {
  display: flow-root;
}

/* 传统 clearfix 方案 */
.clearfix::after {
  content: "";
  display: table;
  clear: both;
}
```

**追问点：**
- 现代布局都用 Flex/Grid 了，`float` 还有什么使用场景？ → 回归它最初的设计本意：**图文混排（文字环绕图片）**，配合 `shape-outside` 甚至可以实现文字沿圆形/不规则图形环绕。

---

## 二、视觉样式、动画与渲染性能

### 10. 隐藏元素的多种方式有哪些？（`display` / `visibility` / `opacity` / `clip-path` / `aria`）

**答案要点：**
不同隐藏方案在**占位、事件响应、重排开销、子元素继承、过渡动画及无障碍（A11y）**上有显著差异：

| 隐藏方式 | 是否占据空间 | 能否触发点击事件 | 是否触发重排 | 子元素能否重新显示 | 屏幕阅读器能否读出 | 支持 `transition` |
| --- | --- | --- | --- | --- | --- | --- |
| `display: none` | 否（移出渲染树） | 否 | **是** | 否 | 否 | 否（需配合 `@starting-style` / `transition-behavior`） |
| `visibility: hidden` | **是** | 否 | 否（仅重绘） | **是**（子元素设 `visibility: visible`） | 否 | 仅离散切换 |
| `opacity: 0` | **是** | **是**（需配合 `pointer-events: none` 禁用） | 否（合成层优化） | 否（跟随父级透明） | **是** | **是**（性能极佳） |
| `clip-path: inset(50%)` | **是** | 否（裁剪区域外不响应） | 否（合成/绘制） | 否 | **是** | **是** |
| `.sr-only`（视觉隐藏） | 1px 绝对定位裁剪 | 否 | 是 | 否 | **是**（专为无障碍设计） | 否 |
| `aria-hidden="true"` | **视觉完全可见！** | 正常响应 | 否 | — | **否**（仅对辅助技术隐藏） | — |

**代码：**
```css
/* 行业标准无障碍隐藏（视觉不可见，屏幕阅读器可读，如表单 label、图标按钮说明） */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
  border: 0;
}
```

**追问点：**
- HTML5 原生的 `hidden` 属性和 `content-visibility: hidden` 有什么区别？ → HTML `hidden` 等价于 `display: none`；`content-visibility: hidden` 会跳过子树渲染但**保留渲染状态缓存**，频繁切换大型 Tab 面板时二次显示性能远优于 `display: none`。

---

### 11. 单行与多行文本溢出省略（`...`）如何实现？有哪些细节坑？

**答案要点：**
1. **单行文本省略（三件套 + 宽度约束）**：必须给块级/行内块元素明确宽度限制，再加 `white-space: nowrap`、`overflow: hidden`、`text-overflow: ellipsis`。
2. **多行文本省略（`-webkit-line-clamp`）**：目前所有主流现代浏览器（Chrome / Safari / Firefox / Edge）均已原生支持该组合。
3. **常见踩坑与解法**：
   - **Flex 子项内失效**：给 Flex 子项加 `min-width: 0`。
   - **`padding-bottom` 露出下一行半截文字**：多行省略容器不要在带 `-webkit-line-clamp` 的元素自身上加 `padding-bottom`（文字会在 padding 区域继续露头），应把 padding 放在外层包装容器上。
   - **纯英文/数字连续长串不换行**：配合 `overflow-wrap: break-word` 或 `word-break: break-all`。

**代码：**
```css
/* 单行省略 */
.ellipsis-1 {
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

/* 多行省略（如 3 行） */
.ellipsis-3 {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  overflow: hidden;
  overflow-wrap: break-word;
}
```

**追问点：**
- 如果需求是在多行省略末尾加一个“展开”按钮怎么办？ → 纯 CSS 难以在省略号右侧精确嵌入可点击按钮，主流方案是用浮动占位技巧（`float: right` + 负 `margin`）或结合 JS（如 `ResizeObserver` / `Range` 测量行高）判断文本是否溢出再动态渲染展开按钮。

---

### 12. 经典三栏布局（圣杯、双飞翼、Flex、Grid）如何实现与对比？

**答案要点：**
1. **需求定义**：左右两栏固定宽度（如 200px），中间主栏自适应剩余宽度（历史要求：HTML 中主栏 DOM 靠前以优先加载渲染）。
2. **四种方案核心原理与对比**：

| 方案 | 核心实现机制 | 优点 | 缺点 |
| --- | --- | --- | --- |
| **圣杯布局** | 三栏全部 `float: left`，主栏 `width: 100%` 放最前；父容器加左右 `padding` 腾位；左右栏用负 `margin` 拉到同行，再用 `position: relative` 移回两侧 | 无额外包装 DOM，主栏优先渲染 | 屏幕缩小时（主栏宽度 < 左栏宽度）布局崩塌，需设 `min-width` |
| **双飞翼布局** | 同样三栏浮动 + 负 `margin`，但主栏外包一层容器，通过给**内层 `main-inner` 加左右 `margin`** 避开左右栏，无需 `relative` 偏移 | 窄屏不易崩塌，计算更简单 | 主栏多了一层嵌套 DOM |
| **Flex 布局（现代推荐）** | 父容器 `display: flex`，左右栏 `flex: 0 0 200px`，中间 `flex: 1; min-width: 0;`；若需主栏 HTML 靠前，用 `order: -1` 把左栏排到前面 | 代码极简、三栏天然等高、易于响应式切换 | 需注意长内容撑破加 `min-width: 0` |
| **Grid 布局（现代推荐）** | 父容器 `display: grid; grid-template-columns: 200px minmax(0, 1fr) 200px;` | 语义最清晰，2 行搞定，配合 `grid-template-areas` 极易重构 | 无需兼容 IE 时几乎无缺点 |

**代码：**
```css
/* 现代 Grid 三栏布局 */
.layout {
  display: grid;
  grid-template-columns: 200px minmax(0, 1fr) 200px;
  min-height: 100vh;
}
```

**追问点：**
- Grid 里为什么写 `minmax(0, 1fr)` 而不是直接写 `1fr`？ → 因为 `1fr` 等价于 `minmax(auto, 1fr)`，遇到超宽代码块或不可换行文本时会撑宽轨道；`minmax(0, 1fr)` 相当于给 Flex 子项加 `min-width: 0`。

---

### ★ 13. CSS 动画（`transition` / `animation` / `transform`）与 GPU 合成层优化原理是什么？

**答案要点：**
1. **三者分工**：
   - **`transition`（过渡）**：关注**两个状态之间**的平滑插值，必须由状态变化触发（`:hover`、增删 class），只能单次往返。
   - **`animation` + `@keyframes`（关键帧动画）**：支持多阶段关键帧、自动播放、循环次数（`infinite`）、播放暂停控制（`animation-play-state`）与填充模式（`animation-fill-mode: forwards`）。
   - **`transform`（几何变换）**：本身不是动画属性，而是平移/缩放/旋转/倾斜的视觉变换手段，常作为 `transition` 或 `animation` 的**目标属性**。
2. **浏览器渲染流水线与 GPU 合成层优化**：
   - 完整渲染管线：**Style（样式计算）→ Layout（重排）→ Paint（重绘）→ Composite（合成）**。
   - 修改 `top` / `left` / `width` 会每帧触发 Layout + Paint + Composite，主线程极易掉帧（低于 60fps）。
   - 修改 **`transform`** 和 **`opacity`**（以及部分 `filter` / `clip-path`）时，浏览器可将元素提升为独立的**合成层（Compositor Layer）**，直接交由 **GPU 合成线程**完成位图变换与混合，**完全跳过 Layout 和 Paint**，即使主线程正在执行 JS 也能保持丝滑流畅。
3. **警惕“层爆炸（Layer Explosion）”**：
   - 每个合成层都需要消耗独立 GPU 显存做纹理上传；不要滥用 `transform: translateZ(0)` 给全站元素强制提层，尤其在低端移动设备上会导致内存飙升甚至页面白屏崩溃。
   - 合理控制：仅对**正在做高频动画的局部元素**提层，并用 Chrome DevTools 的 **Layers** 面板检查合成层数量与显存占用。

**追问点：**
- 什么时候 CSS 动画也会卡顿？ → 一是动画修改了触发 Layout/Paint 的属性（如 `height`、`box-shadow`、`background-position`）；二是隐式层叠提升导致大量覆盖元素被迫提层，显存带宽打满；三是 `steps()` 或大尺寸模糊滤镜（`backdrop-filter: blur()`）消耗过高 GPU 像素填充率。

---

### ★ 14. 重排（Reflow）与重绘（Repaint）的区别？`will-change` 与 `contain` 如何优化性能？

**答案要点：**
1. **重排（Reflow / Layout）与重绘（Repaint）的区别**：
   - **重排**：元素的**几何尺寸、位置或文档流结构**发生变化（如增删 DOM、修改 `width`/`margin`/`font-size`、窗口缩放），浏览器必须重新计算布局树，**重排必然触发重绘**，开销最大。
   - **重绘**：元素几何位置不变，仅**外观视觉属性**变化（如 `color`、`background-color`、`visibility`），只需重新光栅化像素，不触发 Layout。
   - **注意强制同步布局（Layout Thrashing）**：在 JS 循环中交替“写样式”与“读几何属性（`offsetHeight`、`scrollTop`、`getComputedStyle`）”，会迫使浏览器提前刷新渲染队列，造成严重卡顿。
2. **`will-change` 性能优化与正确用法**：
   - 作用：提前告知浏览器某属性即将变化（如 `will-change: transform, opacity`），让浏览器提前分配合成层，避免动画第一帧卡顿。
   - **铁律**：不要长期常驻写在大量静态元素上；最好在动画即将开始前（如父级 `:hover` 或 JS 动画前）添加，结束后移除（`will-change: auto`）。
3. **`contain` 与 `content-visibility`（现代 CSS 渲染隔离利器）**：
   - **`contain: layout style paint`**（简写 `contain: content` / `strict`）：向浏览器承诺该子树内部的布局、样式、绘制完全不会影响外部，浏览器只需局部重排重绘该子树，不必扫描整棵 DOM 树。
   - **`content-visibility: auto`**（配合 `contain-intrinsic-size` 占位高度）：让视口外的长列表/长文章卡片**自动跳过 Layout 和 Paint**，大幅降低首屏渲染时间（可节省数倍渲染耗时）。

**代码：**
```css
/* 长列表卡片优化：视口外跳过渲染，且布局隔离不波及外部 */
.feed-card {
  content-visibility: auto;
  contain-intrinsic-size: auto 240px;
}
```

**追问点：**
- 除了 CSS 属性，JS 层面怎么减少重排？ → 读写分离（先批量读完所有 `offsetHeight` 再批量写）；批量修改样式改为切换单个 `class`；多次 DOM 插入用 `DocumentFragment` 或在 `requestAnimationFrame` 中合并提交。

---

### 15. CSS 变量（Custom Properties）的工作机制是什么？如何实现动态换肤？

**答案要点：**
1. **CSS 变量核心特性（与 SCSS 变量的本质区别）**：
   - 语法：声明 `--color-primary: #1677ff;`，读取 `var(--color-primary, #000)`（第二个参数为兜底值）。
   - **运行时动态生效 + 遵循级联继承**：不像 SCSS 变量在编译期被替换成死值，CSS 变量活在浏览器 DOM 树中，支持按作用域覆盖、响应媒体查询，并可通过 JS `element.style.setProperty('--color-primary', '#ff4d4f')` 实时修改，无需重新加载 CSS 文件。
   - **进阶 `@property`（CSS Houdini）**：可为自定义属性声明类型（如 `<color>`、`<angle>`）与初始值，从而让浏览器能够对原本无法插值的 CSS 变量（如渐变色背景中的颜色停止点）执行平滑 `transition` 动画！
2. **动态换肤标准架构（两层 Token 体系）**：
   - **基础色板（Primitive Tokens）** → **语义化变量（Semantic Tokens，如 `--bg-page`、`--text-primary`、`--border-default`）**。
   - 通过在 `<html>` 上切换属性（如 `data-theme="dark"` / `data-theme="brand-b"`），仅覆写语义变量值，全站组件零 JS 重渲染即可瞬时换肤；支持用户自定义主题色时，通过 JS 动态写入根元素内联变量并持久化到 `localStorage`。

**代码：**
```css
:root {
  --bg-page: #ffffff;
  --text-primary: #111827;
  --brand: #2563eb;
}

:root[data-theme="dark"] {
  --bg-page: #0f172a;
  --text-primary: #f8fafc;
  --brand: #60a5fa;
}

body {
  background: var(--bg-page);
  color: var(--text-primary);
}
```

**追问点：**
- CSS 变量的值在什么时候做合法性校验（IACVT 陷阱）？ → 在 `var()` 代入**计算值阶段**才校验！如果 `--size: 20px; color: var(--size);`，浏览器不会回退到上一条声明的 `color: red`，而是直接把 `color` 置为**初始值或继承值（unset）**，这是面试很爱考的深层细节。

---

### 16. 如何实现暗黑模式（Dark Mode）？`prefers-color-scheme` 与手动切换如何协同？

**答案要点：**
1. **三种状态协同设计**：现代产品通常支持 **跟随系统（system） / 浅色（light） / 深色（dark）** 三态：
   - **系统感知**：CSS 端使用 `@media (prefers-color-scheme: dark)`，JS 端用 `window.matchMedia('(prefers-color-scheme: dark)')` 监听 `change` 事件实时响应系统切换。
   - **优先级覆盖**：默认写浅色变量；在 `@media (prefers-color-scheme: dark)` 中针对 `:root:not([data-theme="light"])` 生效暗色变量；用户手动选定主题时，直接给 `<html>` 写入 `data-theme="dark"` 或 `data-theme="light"` 并存入 `localStorage`。
2. **两个高频工程细节（拉开差距）**：
   - **防止首屏白屏闪烁（FOUC）**：不要等 Vue/React 挂载后才读 `localStorage` 切主题，应在 HTML `<head>` 中放一段极短的**同步内联 `<script>`**，在首次绘制前就同步给 `document.documentElement` 设置好 `data-theme`（或 `class="dark"`）。
   - **原生控件同步暗黑**：在 `:root` 中声明 `color-scheme: light dark;`（或在暗黑态设 `color-scheme: dark`），让浏览器自动把滚动条、原生 `<input>`、日期选择器和默认画布背景切换为暗色；现代 CSS 还可配合 **`light-dark(#fff, #111)`** 函数一行写双色值。

**代码：**
```css
:root {
  color-scheme: light dark;
  --surface: light-dark(#ffffff, #121212);
  --text: light-dark(#1a1a1a, #f3f4f6);
}
:root[data-theme="light"] { color-scheme: light; }
:root[data-theme="dark"]  { color-scheme: dark; }
```

**追问点：**
- 暗黑模式下图片太亮刺眼怎么处理？ → 可在暗黑态给非关键配图加微弱降亮滤镜 `filter: brightness(0.85) contrast(1.05)`，或通过 `<picture><source srcset="dark.png" media="(prefers-color-scheme: dark)"></picture>` 按主题加载不同素材。

---

## 三、现代 CSS 新特性与预处理器 SCSS

### 17. 现代 CSS 有哪些提升开发效率的新特性？（`:has()`、Container Queries、`@layer`、原生嵌套、`aspect-ratio`）

**答案要点：**
以下 5 项均已成为主流现代浏览器全量支持的 Baseline 特性，极大减少了对 JS 和预处理器的依赖：
1. **`:has()` 父选择器 / 关系选择器**：首次支持“根据后代或后续兄弟状态反选父元素”，例如 `.card:has(img)`（包含图片时改布局）、`form:has(:invalid) button[type="submit"]`（表单校验未通过时自动置灰提交按钮）。
2. **Container Queries（容器查询 `@container`）**：让组件不再根据整个浏览器视口宽度（`@media`），而是根据**父容器自身尺寸**做响应式布局！组件无论是放进主内容区还是放进窄侧边栏，都能自动切换横/竖排版（配合容器单位 `cqw` / `cqi`）。
3. **`@layer`（CSS 级联层）**：显式规划样式表分层顺序（如 `reset < base < components < utilities`），彻底解决组件库样式难覆盖和 `!important` 泛滥问题。
4. **原生 CSS 嵌套（CSS Nesting）**：无需 SCSS/Less 即可在原生 CSS 中写嵌套与 `&` 伪类/媒体查询，降低构建依赖。
5. **`aspect-ratio`（宽高比）**：直接声明 `aspect-ratio: 16 / 9`，告别传统的 `padding-top: 56.25%` 占位黑魔法，且自动防止图片/视频加载前的布局偏移（CLS）。

**代码：**
```css
/* 1. 容器查询：父容器声明 container-type */
.card-wrapper {
  container-type: inline-size;
}
@container (min-width: 480px) {
  .card { display: flex; gap: 16px; }
}

/* 2. :has() + 原生嵌套 + aspect-ratio */
.card {
  &:has(> .cover) {
    padding-top: 0;
  }
  & .cover {
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
  }
}
```

**追问点：**
- 使用 `container-type: inline-size` 时需要注意什么副作用？ → 它会隐式开启 `layout` 和 `inline-size` containment（类似 BFC，且容器宽度不能由子内容反向撑开，否则会死循环），因此容器自身必须有明确的外在宽度约束（如 `width: 100%` 或 Grid/Flex 轨道宽度）。
- 原生 CSS 嵌套和 SCSS 嵌套有什么小区别？ → SCSS 支持字符串拼接类名（如 `.btn { &-primary {} }` 编译成 `.btn-primary`），而原生 CSS 嵌套的 `&` 代表被包裹的选择器对象，**不支持拼接 BEM 后缀字符串**。

---

### 18. `@layer` 级联层如何影响 CSS 优先级？在组件库覆盖场景有什么价值？

**答案要点：**
1. **核心规则（面试重点）**：在浏览器层叠计算中，**级联层的顺序优先于选择器权重（Specificity）**！
   - 先声明的层优先级**低于**后声明的层（可在入口顶部一行锁定顺序：`@layer reset, third-party, components, utilities;`）。
   - **未放入任何 `@layer` 的普通样式（Unlayered Styles），优先级永远高于所有 `@layer` 内的样式**。
   - **反转陷阱（`!important`）**：一旦加了 `!important`，层的优先级会**完全倒置**——越早声明的层（如 `reset`）的 `!important` 反而高于后声明的层和普通样式，以此保护底层保护性规则。
2. **工程价值**：
   - 引入第三方 UI 库（如 Element Plus / Ant Design）时，用 `@import "ui-lib.css" layer(vendor);` 把它装进低优先级层，业务代码哪怕只写一个单类选择器 `.my-btn`，也能轻松覆盖组件库里多层嵌套的高权重选择器，彻底告别 `!important` 军备竞赛。

**代码：**
```css
/* 顶部显式规定层顺序：越靠后优先级越高 */
@layer reset, vendor, app;

@layer vendor {
  #app .el-button.is-primary { background: blue; } /* 权重虽高，但在低层 */
}

@layer app {
  .btn-custom { background: green; } /* 权重低，但在更高层 -> 胜出！ */
}
```

**追问点：**
- 如果匿名 `@layer { ... }` 多次出现怎么排序？ → 按在 CSS 中首次声明的先后顺序依次递增；同名 `@layer foo` 再次出现时，会合并回它**首次声明**时的层位置。

---

### 19. SCSS 的核心语法有哪些？（变量、嵌套、`@mixin`、`@function`）

**答案要点：**
1. **变量（`$var`）**：支持标量、列表（List）、映射表（Map），可用 `!default` 声明可被外部覆盖的默认值（组件库主题配置核心），支持作用域块级隔离。
2. **选择器嵌套与父引用 `&`**：减少重复前缀，支持 BEM 拼接（`&__item`、`&--active`）及属性嵌套；工程规范建议嵌套**不超过 3~4 层**，避免编译出超长高权重选择器拖慢匹配与难覆盖。
3. **混入（`@mixin` + `@include`）**：用于封装**一组可复用的 CSS 声明块**，支持参数、默认值与 `@content` 插槽（典型场景：响应式断点封装、多行省略、清除浮动、动画模板）。
4. **函数（`@function` + `@return`）**：用于**计算并返回一个值**（而非输出样式规则），如 `px` 转 `rem`、颜色明暗阶梯计算、从嵌套 Map 读取 Design Token。
5. **流程控制**：`@if / @else`、`@each $key, $val in $map`、`@for $i from 1 through 12`（批量生成栅格或间距工具类）。

**代码：**
```scss
@use "sass:math";

// @function：计算并返回单个值
@function rem($px, $base: 16) {
  @return math.div($px, $base) * 1rem;
}

// @mixin + @content：封装响应式断点
@mixin respond-to($min-width) {
  @media (min-width: $min-width) {
    @content;
  }
}

.title {
  font-size: rem(24);
  @include respond-to(768px) {
    font-size: rem(32);
  }
}
```

**追问点：**
- SCSS 里的 `/` 除法为什么在 Dart Sass 新版中报弃用警告？ → 因为原生 CSS 越来越多地把 `/` 作为分隔符（如 `rgb(0 0 0 / 50%)`、`aspect-ratio: 16 / 9`、`grid-column: 1 / 3`），Dart Sass 规范改用 `@use "sass:math"; math.div($a, $b)` 或 CSS 原生 `calc()`。

---

### 20. SCSS 中 `@extend` 和 `@mixin` 有什么区别？如何选型？

**答案要点：**
1. **编译产物本质不同**：
   - **`@mixin`（复制声明）**：把混入的 CSS 属性**原样拷贝**到每个调用它的选择器内部；支持传参和 `@content` 逻辑动态生成。
   - **`@extend`（合并选择器）**：把调用方选择器追加到被继承选择器的**群组选择器列表**中（如 `.base, .btn-a, .btn-b { ... }`），搭配**占位符选择器 `%base`**（本身不会输出到最终 CSS，只有被 `@extend` 时才产出）避免冗余类。
2. **核心对比与踩坑点**：

| 维度 | `@mixin` | `@extend`（配合 `%placeholder`） |
| --- | --- | --- |
| 传参与动态逻辑 | **支持**参数与 `@content` | **不支持**传参 |
| 跨 `@media` 使用 | 任意使用 | **受限**（不能在 `@media` 内 `@extend` 外部选择器） |
| CSS 体积与 Gzip | 未压缩略大，但 **Gzip/Brotli 重复文本压缩率极高**，传输体积差距极小 | 合并选择器看似短，但滥用交叉继承会导致**选择器组合爆炸**且打乱源码级联顺序 |
| 样式顺序可控性 | 就地展开，级联顺序完全可预测 | 样式被提升到基类定义处，容易引发意料之外的覆盖 bug |

3. **现代工程选型**：**绝大多数场景优先使用 `@mixin`（或直接用公共原子类/CSS 变量）**；仅在极少数无参数、严格“is-a”语义且不跨媒体查询的场景下谨慎使用 `%placeholder` + `@extend`。

**追问点：**
- 为什么说 `@mixin` 产生的重复属性在网络传输中并不像看起来那么费流量？ → Gzip/Brotli 基于 LZ77 滑动窗口压缩重复字符串，重复的 CSS 属性块会被高度压缩；反而是 `@extend` 产生的一长串不规则组合选择器压缩效率更差且增加浏览器选择器匹配与样式排查成本。

---

### 21. SCSS 模块系统中 `@use` / `@forward` 与 `@import` 有什么区别？

**答案要点：**
1. **背景**：Dart Sass 已正式弃用 `@import`（并在新版本中逐步移除），全面推行现代化模块系统 **`@use` 和 `@forward`**。
2. **核心区别对比**：

| 维度 | 废弃的 `@import` | 现代 `@use` / `@forward` |
| --- | --- | --- |
| 作用域与命名空间 | **全局污染**：所有变量、mixin 混入全局，极易同名冲突且看不出来源 | **强制命名空间**：默认以文件名作前缀（如 `vars.$primary`），来源清晰（支持 `as *` 或 `as v` 别名） |
| 重复加载问题 | 多次 `@import` 同一文件会导致**CSS 规则被重复编译输出多份**，包体积膨胀 | **单例加载**：无论被 `@use` 多少次，该模块的 CSS 只编译输出一次 |
| 私有成员封装 | 不支持 | 支持用下划线 `_` 或 `-` 开头声明私有变量/mixin，外部不可访问 |
| 依赖传递性 | 链式传递，牵一发动全身 | `@use` 仅在当前文件可见；若要做统一出口文件（barrel），用 **`@forward`** 显式转发并支持 `show`/`hide` 和 `with` 配置默认值 |

**代码：**
```scss
// tokens/_index.scss（统一转发出口）
@forward "colors" as color-*;
@forward "spacing";

// button.scss（按需引入，带命名空间，无重复编译）
@use "tokens" as t;

.btn {
  background: t.$color-primary;
  padding: t.$space-md;
}
```

**追问点：**
- 在 Vite 项目中配置全局 SCSS 变量（`css.preprocessorOptions.scss.additionalData`）时，用 `@use` 需要注意什么？ → `@use` 必须位于文件最顶部（除 `@charset` 外），因此在 `additionalData` 中注入 `@use "@/styles/vars.scss" as *;` 时，业务组件里的 `<style lang="scss">` 内部若也写了 `@use`，需避免语法顺序或命名冲突，推荐统一注入带命名空间的 `@use "@/styles/tokens.scss" as tokens;`。

---

### 22. 如何基于 SCSS（配合 CSS 变量）实现可维护的多主题切换？

**答案要点：**
1. **为什么不要纯靠 SCSS 编译多套静态 CSS 文件？**：纯 SCSS 变量在构建期就被编译写死，每加一套主题就得整站样式翻倍打包或动态切换 `<link>`（有网络加载延迟与闪烁）；**最佳架构是“SCSS 管结构与生成 + CSS 变量管运行时动态值”**。
2. **标准实现步骤**：
   - **Step 1（定义主题 Map）**：在 SCSS 中用一个嵌套 `$themes` Map 统一维护 `light`、`dark`、`brand` 等主题的所有语义化 Token。
   - **Step 2（批量生成 CSS 变量）**：通过 `@each` 循环自动把 Map 编译成 `:root[data-theme="..."]` 下的 CSS 自定义属性（无需手写重复的 `--xxx` 声明）。
   - **Step 3（封装读取工具）**：组件样式统一使用 `var(--bg-card)` 或封装 `@function token($name)` 提供编译期键名校验（防止拼写错误）。
   - **Step 4（支持透明度混合）**：若主题色需要动态加透明度，可利用现代 CSS **`color-mix(in srgb, var(--brand) 20%, transparent)`** 或把颜色拆成 RGB 三通道变量（如 `--brand-rgb: 37, 99, 235` → `rgb(var(--brand-rgb) / 0.2)`）。

**代码：**
```scss
@use "sass:map";

$themes: (
  light: (bg: #ffffff, text: #111827, brand: #2563eb),
  dark:  (bg: #0f172a, text: #f8fafc, brand: #60a5fa),
);

// 自动批量生成各主题 CSS 变量块
@each $theme-name, $tokens in $themes {
  :root[data-theme="#{$theme-name}"] {
    @each $key, $val in $tokens {
      --color-#{$key}: #{$val};
    }
  }
}

.card {
  background: var(--color-bg);
  color: var(--color-text);
  border: 1px solid color-mix(in srgb, var(--color-brand) 30%, transparent);
}
```

**追问点：**
- 组件库（如 Element Plus）需要支持用户在编译期覆写 SCSS 变量的同时又支持运行时换肤，它是怎么兼顾的？ → 通过 SCSS `!default` 变量先生成一套默认主题 Map，再在编译产物中输出为 CSS 变量，这样既允许开发者在构建期用 `@use ... with ($colors: ...)` 定制默认主题，也支持运行时通过修改 CSS 变量实时换肤。

---

## 四、CSS 工程化与移动端适配

### ★ 23. 主流 CSS 工程化方案如何对比？（CSS Modules / Vue scoped / CSS-in-JS / Tailwind CSS）

**答案要点：**
CSS 工程化主要解决四大痛点：**全局命名冲突、样式依赖管理与死代码剔除、动态主题与状态、以及构建/运行时性能**。四种主流方案深度对比如下：

| 方案 | 隔离机制 | 运行时开销 | 生态与代表 | 核心优点 | 主要缺点 |
| --- | --- | --- | --- | --- | --- |
| **CSS Modules** | 构建期把类名哈希化（`btn_x8f2a`） | **零运行时** | Vite / Webpack 原生支持 | 标准 CSS 写法、学习成本低、隔离彻底、支持 Tree-shaking | 动态样式需拼类名、跨组件样式覆盖略繁琐 |
| **Vue `scoped`** | 编译期加属性哈希 `[data-v-xxx]` | **零运行时** | Vue 3 SFC 内置 | 写法自然零心智负担、与模板强绑定 | 属性选择器略增权重、修改第三方子组件需 `:deep()` |
| **CSS-in-JS（运行时 vs 零运行时）** | JS 生成唯一哈希类名 | 运行时方案（styled-components / Emotion）有**序列化与注入开销**；零运行时方案（Vanilla Extract / Panda CSS / StyleX）构建期提取 | React 生态常见 | 完美共享 JS/TS 类型与主题状态、组件级强内聚 | 运行时方案与 **React 19 RSC（服务端组件）不兼容**且拖慢渲染，目前正加速向零运行时或 Tailwind 迁移 |
| **Tailwind CSS（原子化）** | 原子工具类组合，按需扫描生成 | **零运行时**，产物极小且体积随项目增长趋于平缓 | 全框架通用（React / Vue / Next / Nuxt） | 开发极快、无命名烦恼、设计系统统一、Bundle 极小 | HTML 类名较长（需配合组件封装或 `cva`）、初期需记忆类名 |

**选型建议（2026 主流趋势）**：
- **中大型跨团队应用 / React 19 + RSC / 快速迭代业务**：首选 **Tailwind CSS**（搭配 `tailwind-merge` + `cva`）或 **CSS Modules**。
- **Vue 3 项目**：**`<style scoped>` + Tailwind / UnoCSS** 组合最为高效。
- **重度 Design System / 基础组件库**：**零运行时 CSS-in-JS（Vanilla Extract / StyleX）** 或 **BEM + CSS 变量 + `@layer`**。

**追问点：**
- 为什么运行时 CSS-in-JS 在 React 19 / Next.js App Router 时代逐渐式微？ → 因为 React Server Components（RSC）运行在服务端且不执行 `useContext` 等客户端 Hooks，而 styled-components/Emotion 依赖 React Context 传递主题并在客户端运行时动态插 `<style>` 标签，导致并发渲染和流式 SSR 性能受损。

---

### 24. Vue `<style scoped>` 的底层实现原理是什么？`:deep()` 为什么能穿透样式？

**答案要点：**
1. **底层编译原理（PostCSS 插件转换）**：
   - Vue 编译器（`@vue/compiler-sfc`）为每个带 `scoped` 的组件生成一个基于文件路径哈希的唯一标识，例如 `data-v-7ba5bd90`。
   - **模板侧**：给该组件模板内的所有 DOM 节点（以及直接子组件的**根节点**）自动添加 `data-v-7ba5bd90` 属性。
   - **样式侧**：给 CSS 选择器的**最后一个简单选择器**自动附加属性选择器 `[data-v-7ba5bd90]`（如 `.card .title` 变成 `.card .title[data-v-7ba5bd90]`）。
2. **为什么默认改不动子组件内部样式？**：
   - 父组件只把自己的 `data-v-父` 挂在子组件的**最外层根节点**上，子组件内部深层 DOM 节点只有 `data-v-子`，因此 `.parent .el-input__inner[data-v-父]` 无法命中子组件内部的 `.el-input__inner`。
3. **`:deep()` / `:slotted()` / `:global()` 的转换原理**：
   - **`:deep(.el-input__inner)`**：把 `[data-v-父]` **提前挂载到 `:deep()` 之前的选择器上**，编译成 `[data-v-父] .el-input__inner`，从而既保留父组件作用域隔离，又能向下匹配子组件内部元素！
   - **`:slotted(.item)`**：给通过 `<slot>` 传入的内容加样式（编译为 `.item[data-v-父-s]`）。
   - **`:global(.modal)`**：逃离 `scoped`，编译为全局无哈希规则（适用于 `<Teleport to="body">` 的弹窗）。

**代码：**
```css
/* 源码（Vue 3 推荐写法，旧版 >>> 和 /deep/ 已废弃） */
.wrapper :deep(.el-input__inner) {
  border-radius: 8px;
}

/* 编译结果 */
.wrapper[data-v-7ba5bd90] .el-input__inner {
  border-radius: 8px;
}
```

**追问点：**
- 为什么子组件如果是多根节点（Fragment），父组件给它写的 scoped 样式不会生效？ → 因为多根节点组件没有单一根节点，Vue 无法决定把父级的 `data-v-父` 和 `class` 透传到哪个节点上，需要显式在某个节点上绑定 `v-bind="$attrs"` 或用 `:deep()`。

---

### ★ 25. 移动端适配有哪些主流方案？（`viewport` / `rem + flexible` / `vw` / 媒体查询）

**答案要点：**
1. **基础前提（`viewport` 配置）**：必须在 HTML `<head>` 中设置 `<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">`，让 CSS 布局视口（Layout Viewport）等于设备独立像素宽度（视觉视口），避免移动端默认按 980px 缩屏显示。
2. **四大主流适配方案对比**：

| 方案 | 核心原理 | 优点 | 缺点与现状 |
| --- | --- | --- | --- |
| **`vw` + PostCSS 自动转换（当前 H5 首选）** | 以 375px 设计稿为例，`1vw = 3.75px`；开发直接按设计稿写 `px`，通过 `postcss-px-to-viewport-8-plugin` 构建期自动转为 `vw` | **纯 CSS 零 JS 侵入**、不改 `html font-size`、无需担心第三方组件库 `rem` 冲突 | 超大屏（iPad / 折叠屏 / PC 预览）下元素会无限制等比放大，需配合 `max-width` + `clamp()` 封顶 |
| **`rem + flexible`** | JS 监听窗口宽度动态设置 `html { font-size: width / 10 }`，样式用 `rem` 相对根字号等比缩放（配合 `postcss-pxtorem`） | 历史生态极其成熟，兼容老旧机型 | 需要注入运行时 JS（可能引发首屏抖动），`flexible.js` 官方早已归档并推荐改用 `viewport`（`vw`） |
| **Flex / Grid 弹性流式 + 媒体查询（响应式首选）** | 文本/按钮用固定 `px`/`rem`，容器宽度用百分比/Flex/Grid 自适应，不同断点（手机/平板/桌面）通过 `@media` 调整列数与布局 | **大屏展示更多信息而非单纯把字放大**，阅读体验最佳（适合新闻、电商列表、跨端响应式站） | 对像素级等比还原的营销活动页不够方便 |
| **`clamp()` 现代流体排版** | `font-size: clamp(14px, 3.73vw, 18px)` 同时指定下限、理想流式值、上限 | 一行解决大屏过度放大和小屏过小问题 | 可与 `vw` 或响应式方案无缝结合 |

3. **实战推荐策略**：
   - **纯移动端营销页 / 强等比还原 H5**：`vw`（PostCSS 自动转换）+ 根容器 `max-width: 540px; margin: 0 auto`（或在超宽屏切换 `clamp()` 限制上限）。
   - **跨手机/折叠屏/平板/PC 的现代 Web App**：**流式 Flex/Grid + 媒体查询 / 容器查询 + 固定可读字号**（不要把平板当放大镜）。

**追问点：**
- 移动端适配中，字体大小（`font-size`）应该跟着 `vw`/`rem` 等比缩放吗？ → 正文、列表类业务 App **不建议**随大屏无限等比放大（用户买大屏手机是为了多看几行字，不是看老人机大字），通常正文用固定 `px` 或 `clamp()` 限幅，仅 Banner/海报标题随 `vw` 缩放。

---

### ★ 26. 移动端 1px 细线问题产生的原因是什么？有哪些经典解法？

**答案要点：**
1. **产生原因**：在高分辨率屏（如 iPhone `dpr = 2` 或 `dpr = 3`）中，CSS 写的 `1px` 是**逻辑像素（CSS 像素）**，渲染时会被映射为 **2 个或 3 个物理像素**，肉眼看起来就会比设计师要求的“1 个物理像素极细线”更粗。
2. **5 种经典解法对比**：

| 解法 | 核心实现 | 优点 | 缺点 |
| --- | --- | --- | --- |
| **1. 伪元素 + `transform: scale()`（最推荐通用）** | 给 `::after` 画 1px 边框，配合 `@media (-webkit-min-device-pixel-ratio: 2/3)` 缩小 `scaleY(0.5)` 或 `scale(0.5)`（画四边框时伪元素宽高设 `200%` 再 `scale(0.5)`） | **兼容性最好**、支持圆角（`border-radius` 也乘以 2）、支持单边与四边、支持任意颜色与圆角 | 占用了 `::after` 伪元素，代码略多（通常封装成公共 class / SCSS mixin） |
| **2. `border: 0.5px solid ...`** | 直接写小数像素（配合媒体查询检测支持度） | 写法最简单 | 旧版 Android WebView 会直接向下取整为 `0px`（线消失）或向上取整仍为 `1px`；iOS 8+ 及现代浏览器支持较好 |
| **3. `box-shadow` 模拟** | `box-shadow: 0 1px 1px -1px rgba(0,0,0,0.5)` | 支持圆角，不占伪元素 | 颜色存在轻微阴影扩散感，不够锐利 |
| **4. 线性渐变 `linear-gradient` 背景** | 高度 1px，背景做一半透明一半实色渐变 | 单边直线清晰、不占伪元素 | 无法实现带圆角的四边框 |
| **5. `viewport` 缩放（`initial-scale = 1/dpr`）** | 全局把页面缩放到物理像素级别 | 所有 1px 天然是物理 1px | 强耦合全局，导致第三方组件尺寸错乱，已基本淘汰 |

**代码：**
```css
/* 推荐：伪元素 + transform 实现 1px 底部细线 */
.hairline-bottom {
  position: relative;
}
.hairline-bottom::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  height: 1px;
  background-color: #e5e7eb;
  transform-origin: 0 100%;
}
@media (-webkit-min-device-pixel-ratio: 2), (min-resolution: 2dppx) {
  .hairline-bottom::after { transform: scaleY(0.5); }
}
@media (-webkit-min-device-pixel-ratio: 3), (min-resolution: 3dppx) {
  .hairline-bottom::after { transform: scaleY(0.3333); }
}
```

**追问点：**
- 为什么用 `transform: scale(0.5)` 画四边圆角边框时，伪元素的 `width`/`height` 和 `border-radius` 都要放大 2 倍？ → 因为等比缩小 `0.5` 会把伪元素宽高和圆角半径一并折半，所以先放大 200% 再以 `transform-origin: 0 0` 缩回 0.5，最终外形才能精准贴合原盒子并保持 1 物理像素线宽。

---

### 27. iPhone 刘海屏与底部安全区（Safe Area）如何适配？

**答案要点：**
1. **核心问题**：全面屏手机（如 iPhone 灵动岛/刘海屏与底部 Home Indicator 横条）的屏幕四角有圆角和系统手势区，若底部固定导航栏（`position: fixed; bottom: 0`）或吸顶标题栏直接贴边，会被小黑条或刘海遮挡，影响点击。
2. **标准三步适配方案**：
   - **Step 1：开启全屏覆盖视口**：在 `<meta name="viewport">` 中必须显式加入 **`viewport-fit=cover`**（默认是 `contain`，浏览器不会把页面铺入安全区外，此时 `env()` 全为 `0`）。
   - **Step 2：使用 CSS 环境变量 `env(safe-area-inset-*)`**：四个方向分别为 `top`、`right`、`bottom`、`left`，同时支持第二个参数作为降级兜底值（如 `env(safe-area-inset-bottom, 16px)`）。
   - **Step 3：正确叠加上原内边距**：底部固定 TabBar 或操作栏切忌直接把 `height` 写死，应该用 `padding-bottom: calc(12px + env(safe-area-inset-bottom))`（或 `max(12px, env(safe-area-inset-bottom))`），保证有小黑条的机型多留安全垫，普通安卓机型仍有正常间距。

**代码：**
```html
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
```

```css
.fixed-footer {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  background: #fff;
  /* 兼容老版 iOS 11.0-11.2 的 constant() 写法已基本无需强求，现代直接用 env() */
  padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
}
```

**追问点：**
- 为什么有时候写了 `env(safe-area-inset-bottom)` 在真机上还是返回 `0px`？ → 最常见两个原因：一是 `<meta name="viewport">` 漏写了 `viewport-fit=cover`；二是页面在 App 内嵌 WebView 中，Native 端本身已经把 WebView 容器做了 SafeArea 裁剪（此时不需要 Web 再重复加一次，否则底部会出现双倍留白）。

---

### 28. 什么是 `dpr`（设备像素比）？如何做好高清图 / 多倍图适配？

**答案要点：**
1. **基本概念**：
   - **`dpr = 物理像素（Device Pixels） / 逻辑像素（CSS Pixels）`**（JS 中可通过 `window.devicePixelRatio` 获取）。
   - 例如逻辑宽 375px 的 iPhone 在 `dpr = 3` 下拥有 1125 个物理像素；若此时仍放一张 375px 宽的 1 倍图，浏览器会把 1 个图片像素拉伸到 3×3 个物理像素上显示，导致图片发虚模糊。
2. **高清图 / 多倍图适配的 4 种标准手段**：
   - **HTML `<img srcset>` + `sizes`（最常用）**：
     - 固定尺寸图标/Logo 用 **像素密度描述符**（`1x`、`2x`、`3x`），浏览器按当前 `dpr` 自动挑最合适的一张下载，避免 1x 屏浪费流量下载 3x 大图。
     - 响应式通栏大图用 **宽度描述符（`w`）+ `sizes`**，浏览器综合视口宽度与 `dpr` 智能决策。
   - **HTML `<picture>`**：支持按**现代图片格式降级**（优先 AVIF → WebP → JPEG）以及按屏幕方向/尺寸裁切不同构图（Art Direction）。
   - **CSS 背景图 `image-set()`**：现代浏览器已全面支持标准 `image-set(url("bg@2x.webp") 2x, url("bg@3x.webp") 3x)`，替代冗长的 `min-device-pixel-ratio` 媒体查询。
   - **矢量优先 + CDN 动态裁图**：简单图标一律用 **SVG**（任意 `dpr` 无限清晰）；业务商品大图结合云存储 CDN 参数（如 `?x-oss-process=image/resize,w_750/format,webp`）根据容器宽 × `Math.min(dpr, 2)` 按需取图。

**代码：**
```html
<picture>
  <source type="image/avif" srcset="hero@1x.avif 1x, hero@2x.avif 2x, hero@3x.avif 3x" />
  <source type="image/webp" srcset="hero@1x.webp 1x, hero@2x.webp 2x, hero@3x.webp 3x" />
  <img src="hero@2x.jpg" alt="banner" width="375" height="200" loading="lazy" />
</picture>
```

**追问点：**
- 移动端有必要一律给商品图加载 3x 原图吗？ → 没必要！3x 图文件体积约为 2x 图的 2.25 倍，而在手机小屏上人眼对 2x 与 3x 照片的差异几乎不可辨识，工程上通常对**照片类资源上限封顶到 `2x`（WebP/AVIF）**，仅对精细线条图标/Logo 使用 SVG 或 3x。

---

### 29. 移动端 H5 开发中还有哪些常见样式与交互坑？

**答案要点：**
1. **弹窗滚动穿透（Scroll Chaining）**：弹窗打开后，手指滑动蒙层导致底层页面跟着滚动。
   - **现代首选解法**：给弹窗内部滚动区及遮罩层加 CSS **`overscroll-behavior: contain`**（彻底阻断滚动链传递到外层）；配合打开弹窗时给 `body` 锁定滚动（注意 iOS Safari 仅 `overflow: hidden` 对 `body` 有时无效，需记录 `scrollY` 后用 `position: fixed; top: -scrollY` 锁定，关闭时恢复）。
2. **`100vh` 在移动端浏览器高度溢出（底部被地址栏遮挡）**：
   - iOS Safari / Android Chrome 中 `100vh` 按地址栏收起后的**最大视口**计算，首屏进入时底部按钮会被工具栏挡住。
   - **现代标准解法**：使用动态/小视口单位 **`100dvh`**（随地址栏显隐动态变化）或 **`100svh`**（按工具栏展开时的最小可视高度，最稳妥不抖动）。
3. **软键盘弹起顶乱 `position: fixed` 底部栏**：
   - iOS 下输入框聚焦时 `fixed` 元素可能飘到页面中间；解法包括：使用 `position: sticky` 替代、将滚动区放在独立容器而非 `window`、或监听 **`window.visualViewport`** 的 `resize` 事件动态调整底部栏位置。
4. **点击态高亮与双击缩放延迟**：
   - 消除点击灰色半透明闪烁：`-webkit-tap-highlight-color: transparent`。
   - 消除 300ms 点击延迟：确保 `<meta viewport width=device-width>` 并在可交互元素上加 `touch-action: manipulation`。
5. **小于 12px 字体限制**：部分旧版移动端/桌面 Chromium 浏览器强制最小字号为 12px，可用 `transform: scale(0.83)`（配合 `transform-origin`）或 SVG 徽标解决；此外 iOS Safari 聚焦 `<input>` 时若字号 `< 16px` 会触发页面自动放大，建议输入框至少设 `font-size: 16px`。

**追问点：**
- `100dvh` 和 `100svh` 在全屏页面布局中怎么选？ → 如果页面滚动时不想因为浏览器地址栏收起导致布局高度突然跳变重排，用 **`100svh`**（稳定无抖动）；需要实时贴合当前屏幕底部的悬浮布局用 **`100dvh`**。

---

### 30. Tailwind CSS 原子化的优缺点是什么？Tailwind v4 在架构上有哪些核心演进？

**答案要点：**
1. **Tailwind CSS（Utility-First 原子化）优缺点**：
   - **优点**：① 彻底告别起类名焦虑与死样式堆积（CSS 产物按需扫描生成，大型项目通常稳定在 10~30KB）；② 设计规范内建约束（间距/色板/字号全套 Token 化）；③ 修改样式仅影响当前组件，无全局副作用；④ 非常适合 AI 辅助编码和组件化开发。
   - **缺点**：① 模板类名较长（需配合组件抽象 + `cva`/`clsx`/`tailwind-merge` 管理变体）；② 极复杂自定义动画、伪元素图形或特殊选择器仍需回退写少量原生 CSS。
2. **Tailwind CSS v4 核心架构演进（主流现状）**：
   - **Oxide 高性能引擎（Rust 驱动）**：全新底层扫描与编译引擎，全量与增量构建速度比 v3 提升数倍至数十倍，且开箱自动发现项目源文件，无需手写繁琐的 `content: [...]` glob 配置。
   - **CSS-first 配置（`@theme` 替代 `tailwind.config.js`）**：只需在 CSS 文件写一行 `@import "tailwindcss";`，所有主题 Token（颜色、字体、断点）直接在 CSS 中通过 **`@theme { --color-brand: #2563eb; }`** 定义，自动同时生成工具类和原生 CSS 变量！
   - **全面拥抱现代 CSS 能力**：原生基于 `@layer` 级联层组织样式、使用 **OKLCH** 广色域色板、内置 **Container Queries**（`@sm:` / `@md:` 无需额外插件）、原生支持 `@starting-style` 入场过渡及 3D 变换工具类。
   - **Vite 一等公民插件**：官方提供 `@tailwindcss/vite`，直接绕过 PostCSS 管线获得极致 HMR 速度。

**代码：**
```css
/* Tailwind CSS v4 入口样式（零 JS 配置文件） */
@import "tailwindcss";

@theme {
  --color-brand: oklch(0.62 0.21 255);
  --font-display: "Inter", sans-serif;
}
```

**追问点：**
- 封装支持外部传入 `className` 覆盖的 Tailwind 组件时，为什么需要 `tailwind-merge`？ → 因为 CSS 优先级看**样式表声明顺序**而非 HTML 中 `class` 字符串的先后顺序；如果组件默认有 `p-4` 而外部传入 `p-2`，纯字符串拼接 `"p-4 p-2"` 可能导致 `p-4` 依然覆盖 `p-2`，`tailwind-merge` 会在运行时智能去重冲突工具类，确保后传入的 `p-2` 胜出。

---

## 本模块速记清单

1. **盒模型与 BFC**：全局必设 `box-sizing: border-box`；触发无副作用 BFC 现代首选 `display: flow-root`（清浮动、防 margin 塌陷、隔绝浮动环绕）。
2. **权重与级联**：`@layer` 顺序 > 选择器权重 `(ID, Class, Element)`（不进位）；`:where()` 永远 0 权重，`:is()/:has()` 取参数最高权重；同权重看 CSS 文件声明顺序。
3. **Flex 与 Grid**：`flex: 1` = `1 1 0%`（等分），`flex: auto` = `1 1 auto`，`flex: none` = `0 0 auto`；防内容撑破加 `min-width: 0`（Grid 用 `minmax(0, 1fr)`）。一维用 Flex，二维用 Grid。
4. **定位与层叠**：`sticky` 失效先查阈值、祖先 `overflow: hidden`（改 `overflow: clip`）和父高/Flex 拉伸；`z-index` 遵循层叠上下文“拼爹”规则，`transform`/`opacity < 1`/`filter` 都会隐式创建新层叠上下文并破坏后代 `fixed` 定位。
5. **渲染性能**：动画只动 `transform` 和 `opacity` 走 GPU 合成层，跳过 Layout/Paint；警惕层爆炸，长列表用 `content-visibility: auto` + `contain` 隔离子树重排。
6. **主题与暗黑**：SCSS Map 管设计结构 + CSS 变量管运行时动态值；暗黑模式用 `prefers-color-scheme` + `data-theme` + `color-scheme: light dark`，`<head>` 内联同步脚本防首屏闪烁。
7. **现代 CSS 五件套**：`:has()` 父选、`@container` 组件级响应、`@layer` 治权重、原生嵌套、`aspect-ratio` 锁比例。
8. **SCSS 现代规范**：全面用 `@use` / `@forward` 替代 `@import` 解决全局污染与重复打包；优先用 `@mixin` 慎用 `@extend`。
9. **工程化趋势**：Vue 用 `<style scoped>`（`[data-v-xxx]`，穿透用 `:deep()`）；跨框架首选 Tailwind v4（CSS-first `@theme` + Oxide 引擎）或 CSS Modules；运行时 CSS-in-JS 因 RSC 兼容性逐步让位给零运行时方案。
10. **移动端四板斧**：适配首选 `vw`（配合 `clamp()` 限幅）或流式响应式；1px 用伪元素 + `transform: scale()`；安全区靠 `viewport-fit=cover` + `env(safe-area-inset-*)`；高清图靠 `<picture>` + `srcset` + WebP/AVIF；视口高度用 `100svh`/`100dvh` 替代 `100vh`。
