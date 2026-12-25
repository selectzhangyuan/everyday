# 系统设计与高频业务场景

面向中高级前端（3-5 年）的系统设计面试题库，覆盖高并发上传、权限体系、请求层架构、组件库、虚拟列表、监控埋点、低代码、协同编辑与大数据量处理等 15 道核心场景题。每题均按「需求澄清 → 整体架构/方案 → 关键实现细节 → 边界与优化」组织，附核心可运行代码与追问要点。

**目录**

- **一、基础架构与核心能力**
  - ★ 1. 大文件分片上传、断点续传与秒传
  - ★ 2. 前端权限系统设计
  - ★ 3. 通用请求层封装设计
  - ★ 4. 企业级组件库设计
- **二、渲染性能与可观测性**
  - ★ 5. 长列表无限滚动与不定高虚拟列表设计
  - ★ 6. 前端埋点与全链路监控系统
- **三、平台化、体验与业务场景设计**
  - 7. 低代码平台核心架构设计
  - 8. 前端国际化（i18n）方案设计
  - 9. 主题切换与暗黑模式架构
  - 10. 扫码登录完整流程设计
  - 11. 复杂动态表单引擎设计
- **四、发布协同与大数据场景**
  - 12. 前端灰度发布与 A/B 测试方案
  - 13. 实时消息通知与多端协同基础架构
  - 14. 数据可视化大屏适配方案
  - 15. 前端大数据量 Excel 导入导出优化
- **本模块速记清单**

---

## 一、基础架构与核心能力

### ★ 1. 大文件分片上传、断点续传与秒传

**答案要点：**
1. **需求澄清**：明确文件体积上限（如 1GB~10GB）、是否支持弱网断点续传与跨刷新恢复、是否需要多文件并行上传、后端存储类型（直传 OSS/S3 还是经由业务网关中转）以及秒传的业务安全性要求。
2. **整体架构/方案**：采用「分片切片 + 唯一指纹校验 + 并发池调度 + 服务端合并」四段式链路：
   - **切片**：基于 `File.prototype.slice` 按固定步长（如 2MB~5MB）切分为 `Blob` 数组。
   - **秒传与断点查询**：计算文件 Hash（或抽样 Hash）并调用 `verify` 接口；若服务端已存在完整文件直接返回成功（秒传），若存在部分分片则返回 `uploadedChunks` 列表，前端过滤掉已传分片实现断点续传。
   - **并发上传**：维护固定并发数（通常 3~6，受限于 HTTP/1.1 同域连接数或带宽竞争）的请求队列，单个分片失败时做指数退避重试。
   - **合并校验**：全部分片上传完成后调用 `merge` 接口，服务端按序号合并并比对最终 Hash。
3. **关键实现细节**：
   - **防主线程卡顿算 Hash**：在 Web Worker 中使用 `spark-md5` / `hash-wasm` 增量读取分片（`ArrayBuffer`）；对于超大文件（>1GB）可采用**抽样 Hash**（首尾完整分片 + 中间分片各取头中尾 2 字节，配合文件大小与类型）将计算时间从数秒压至百毫秒级，或通过 `requestIdleCallback` 时间切片计算。
   - **暂停/恢复**：通过 `AbortController` 取消在途分片请求，保留未完成队列状态；恢复时重新查询服务端或继续消费队列。
   - **进度条平滑计算**：已上传分片直接记 100%，在途分片通过 `XMLHttpRequest.upload.onprogress` 汇总已传字节数，避免暂停/失败回退导致进度条倒退（记录 `maxProgress`）。
4. **边界与优化**：
   - **动态分片大小**：根据首个分片上传耗时动态调整后续分片体积（慢网速缩至 1MB 降低重传成本，高速网扩至 10MB 减少 RTT）。
   - **对象存储直传**：生产环境优先使用 OSS/S3 Multipart Upload + STS 临时签名直传，减轻业务服务器带宽压力。
   - **脏片清理与幂等**：服务端对超时未合并的临时分片做定期 GC；分片上传接口以 `(fileHash, chunkIndex)` 保证幂等。

**代码：**
```ts
// 并发池控制 + 失败重试（指数退避）核心实现
interface ChunkTask {
  index: number;
  chunk: Blob;
  hash: string;
}

export async function uploadChunksWithPool(
  tasks: ChunkTask[],
  uploader: (task: ChunkTask, signal: AbortSignal) => Promise<void>,
  options = { concurrency: 4, maxRetries: 3 }
) {
  const queue = [...tasks];
  const controllers = new Set<AbortController>();
  let aborted = false;

  const runWithRetry = async (task: ChunkTask) => {
    for (let attempt = 0; attempt <= options.maxRetries; attempt++) {
      if (aborted) return;
      const controller = new AbortController();
      controllers.add(controller);
      try {
        await uploader(task, controller.signal);
        return;
      } catch (err) {
        if (aborted || attempt === options.maxRetries) throw err;
        // 指数退避等待：500ms -> 1000ms -> 2000ms
        await new Promise((r) => setTimeout(r, 500 * 2 ** attempt));
      } finally {
        controllers.delete(controller);
      }
    }
  };

  const workers = Array.from({ length: Math.min(options.concurrency, queue.length) }, async () => {
    while (queue.length > 0 && !aborted) {
      const task = queue.shift()!;
      await runWithRetry(task);
    }
  });

  return {
    promise: Promise.all(workers),
    pause: () => {
      aborted = true;
      controllers.forEach((c) => c.abort());
    },
  };
}
```

**追问点：**
- 抽样 Hash 发生碰撞怎么办？ → 抽样 Hash 仅用于秒传预检，若命中还需比对 `fileSize + mimeType`，高敏感业务（如财务/合规文档）须在服务端全量计算 SHA-256 复核。
- 刷新页面后如何不重新选择文件就断点续传？ → 浏览器安全模型禁止直接恢复本地文件路径，但可将已上传状态存服务端；若需本地缓存未传分片，可用 IndexedDB 暂存（受磁盘配额限制），或使用 File System Access API（仅 Chromium 支持）保存句柄。
- HTTP/2 下为什么仍需限制并发数？ → HTTP/2 虽然多路复用，但浏览器内存（同时持有多个 Blob/ArrayBuffer）、服务端瞬时连接压力及 TCP 队头阻塞仍会导致全量并发反而变慢，一般控制在 4~6 路。

---

### ★ 2. 前端权限系统设计

**答案要点：**
1. **需求澄清**：确认权限模型（RBAC 基于角色 vs ABAC 基于属性/数据范围）、权限粒度（页面菜单、路由访问、按钮/字段操作、接口数据权限）、是否支持多租户或角色动态切换，以及安全边界认知（前端只做体验控制，后端必须做最终鉴权）。
2. **整体架构/方案**：建立**四层防御体系**，以 RBAC（用户 → 角色 → 权限点 `resource:action`，如 `order:export`）为核心，单一权限树同时驱动 UI 与路由：
   - **菜单级**：根据后端返回的权限树过滤并渲染侧边栏菜单。
   - **路由级**：静态基础路由（登录、403、404）+ 动态路由（登录后按权限过滤异步路由表并挂载，配合全局前置守卫兜底）。
   - **按钮/元素级**：封装权限指令（如 Vue `v-permission`）或鉴权组件（React `<Auth code="order:delete">`），将权限点存入 `Set` 实现 `O(1)` 判断。
   - **接口级**：Axios/Fetch 拦截器统一处理 `401`（未登录/Token 过期触发刷新或跳登录）和 `403`（无权限提示并可上报审计日志）。
3. **关键实现细节**：
   - **动态路由防刷新白屏**：页面刷新后内存中的动态路由会丢失，需在全局路由守卫中判断 `hasLoadedRoutes` 标志位；未加载时先拉取用户信息与权限，执行 `router.addRoute`（Vue Router）或更新路由表状态（React Router），再重定向到目标 `fullPath`（404 兜底路由必须最后注册，防止刷新时误命中 404）。
   - **按钮指令 vs 组件选择**：Vue 自定义指令直接移除 DOM 节点难以应对权限动态切换（切换角色后节点已销毁）；更稳妥的是用高阶组件/函数式组件（`<Permission code="order:edit">`）配合响应式 Store，权限变更时自动重渲染。
   - **组件懒加载映射**：服务端返回菜单 JSON 中的 `componentPath` 不能直接 `import(variable)`，需借助 Vite 的 `import.meta.glob('../views/**/*.vue')` 生成静态映射表按 key 查找。
4. **边界与优化**：
   - **切换账号/登出清理**：必须清空 Store 权限缓存并调用 `removeRoute`（或整页刷新）卸载上一用户的动态路由，防止权限残留越权访问。
   - **多权限组合表达式**：支持 `any`（满足其一）与 `all`（全部满足）两种校验模式。
   - **字段级脱敏与数据权限**：表格列显隐可复用权限点控制，敏感字段（手机号、金额）必须在服务端脱敏下发，前端切忌拿到明文再打码。

**代码：**
```ts
// 权限中心与 React 声明式鉴权组件示例
type PermMode = 'any' | 'all';

class PermissionManager {
  private perms = new Set<string>();

  setPermissions(list: string[]) {
    this.perms = new Set(list);
  }

  has(required: string | string[], mode: PermMode = 'any'): boolean {
    if (this.perms.has('*:*:*')) return true; // 超级管理员通配符
    const codes = Array.isArray(required) ? required : [required];
    return mode === 'all'
      ? codes.every((c) => this.perms.has(c))
      : codes.some((c) => this.perms.has(c));
  }
}

export const permManager = new PermissionManager();

// 动态路由递归过滤（同时保留合法父级壳路由）
export interface RouteItem {
  path: string;
  meta?: { perm?: string };
  children?: RouteItem[];
}

export function filterAsyncRoutes(routes: RouteItem[]): RouteItem[] {
  return routes.reduce<RouteItem[]>((acc, route) => {
    const allowed = !route.meta?.perm || permManager.has(route.meta.perm);
    if (!allowed) return acc;
    const next = { ...route };
    if (next.children) {
      next.children = filterAsyncRoutes(next.children);
      if (next.children.length === 0) return acc; // 无可访问子菜单则隐藏空目录
    }
    acc.push(next);
    return acc;
  }, []);
}
```

**追问点：**
- 既然前端路由和按钮都能被 DevTools 绕过，为什么还要做前端权限？ → 前端权限核心价值是**用户体验与防误操作**（隐藏无权入口、减少无效请求）；真正的安全边界由后端 API 鉴权和数据行级权限（Row-Level Security）保障。
- 权限变更后用户不刷新页面如何即时生效？ → 可通过 WebSocket/SSE 推送权限变更事件，或在接口返回特定错误码/版本号（`X-Perm-Version`）时触发前端重新拉取权限表并重载路由。
- RBAC 和 ABAC 的区别是什么？ → RBAC 通过「角色」绑定权限，管理简单适合大多数中后台；ABAC 基于用户/资源/环境属性（如「仅部门主管在工作时间内可审批 <10 万的本部门订单」）做策略计算，更灵活但维护成本高。

---

### ★ 3. 通用请求层封装设计

**答案要点：**
1. **需求澄清**：明确业务复杂度（是否多后端微服务/多域名、双 Token 认证机制、高频搜索是否存在竞态、是否需要弱网重试和 GET 缓存、SSR 兼容性及 TypeScript 类型推导诉求）。
2. **整体架构/方案**：采用**分层解耦设计**：底层适配器（Axios / 原生 Fetch 封装）→ 中间件/拦截器管线（鉴权注入、去重取消、缓存命中、错误归一化、无感刷新、自动重试）→ 业务 API 模块（按域拆分，统一返回类型 `Result<T>`）。
3. **关键实现细节**：
   - **无感刷新 Token（双 Token 并发锁）**：AccessToken 过期返回 `401` 时，利用 `isRefreshing` 锁标志位与 `pendingQueue` 等待队列：首个 `401` 请求发起 `refreshToken` 接口，期间其他并发 `401` 请求全部挂起成 Promise 推入队列；刷新成功后统一替换新 Token 并重放队列请求，刷新失败则清空队列并统一跳登录页。
   - **取消重复请求与竞态处理**：
     - **防重复提交**：根据 `method + url + params + data` 生成 `requestKey`，维护 `Map<string, AbortController>`，若存在同 key 在途请求，按策略选择取消前一次（搜索联想防竞态）或忽略本次（表单防连点）。
     - **竞态兜底**：列表筛选/Tab 切换除 `AbortController` 外，也可配合递增 `requestId` 丢弃过期响应，或直接使用 TanStack Query / SWR 管理服务端状态。
   - **幂等重试**：仅对网络抖动、超时或 `502/503/504` 且属于**幂等请求（GET/HEAD/PUT）**做指数退避 + 随机抖动（Jitter）重试，严禁盲目重试非幂等 `POST`（如支付/下单），除非携带业务幂等键 `Idempotency-Key`。
   - **分级缓存**：内存 LRU + TTL 缓存高频只读字典接口，合并同时间窗口内并发的相同 GET 请求（Request Deduplication，共享同一个 Promise）。
4. **边界与优化**：
   - **防止刷新接口自身死循环**：`refreshToken` 请求本身必须跳过 `401` 刷新拦截逻辑（通过自定义标记 `_skipAuthRefresh: true`）。
   - **错误分级提示**：支持通过请求配置 `silent: true` 关闭全局 Toast，允许业务侧接管特定业务码（如表单字段校验错误）；区分主动取消（`CanceledError`）与真实网络异常，取消请求不得弹出报错提示。
   - **可观测性注入**：自动注入 `X-Request-Id` / `traceparent` 追踪头，打通前端报错与后端全链路日志。

**代码：**
```ts
// 无感刷新 Token + 并发队列重放核心逻辑
type RetryTask = (newToken: string) => void;

class AuthRefreshQueue {
  private isRefreshing = false;
  private queue: RetryTask[] = [];
  private rejectQueue: Array<(err: unknown) => void> = [];

  async handle401<T>(
    retryRequest: (token: string) => Promise<T>,
    refreshTokenFn: () => Promise<string>,
    onAuthFailed: () => void
  ): Promise<T> {
    if (this.isRefreshing) {
      // 并发 401 请求挂起，等待新 Token
      return new Promise<T>((resolve, reject) => {
        this.queue.push((token) => resolve(retryRequest(token)));
        this.rejectQueue.push(reject);
      });
    }

    this.isRefreshing = true;
    try {
      const newToken = await refreshTokenFn();
      this.queue.forEach((cb) => cb(newToken));
      return await retryRequest(newToken);
    } catch (err) {
      this.rejectQueue.forEach((reject) => reject(err));
      onAuthFailed();
      throw err;
    } finally {
      this.isRefreshing = false;
      this.queue = [];
      this.rejectQueue = [];
    }
  }
}
```

**追问点：**
- Fetch 和 Axios 该怎么选？ → 现代浏览器与 Node 22+ 原生支持 `fetch` + `AbortSignal.timeout()`，体积为零，非常适合轻量项目或 Edge/SSR 环境；但原生 `fetch` 对 HTTP 4xx/5xx 不会 reject、缺少上传进度事件和成熟拦截器，中大型后台通常用 Axios 或 `ky`/`ofetch` 这类 Fetch 封装库。
- 多个浏览器 Tab 同时触发 Token 刷新怎么避免冲突？ → 若后端采用 Refresh Token 轮换（Rotation，用一次即作废），多 Tab 并发刷新会导致后到的 Tab 失败；可用 `BroadcastChannel` 或 `navigator.locks`（Web Locks API）实现跨 Tab 互斥锁，只让一个 Tab 执行刷新并广播新 Token。
- 怎么避免请求层封装成「大泥球」？ → 核心实例只做基础传输，鉴权、缓存、重试、取消均实现为可插拔中间件/配置项，按需开启，避免所有逻辑硬编码在同一个拦截器函数里。

---

### ★ 4. 企业级组件库设计

**答案要点：**
1. **需求澄清**：明确服务范围（单业务线私有库还是公司级跨团队基础库）、技术栈（Vue 3 / React 19 / Web Components 跨框架）、设计体系成熟度（是否已有 Figma Design Token）、是否要兼顾国际化与无障碍（WCAG 2.1 AA）。
2. **整体架构/方案**：采用 **Monorepo（pnpm workspace + Turborepo）** 组织多包架构：
   - `packages/tokens`：设计变量（颜色、间距、圆角、阴影、动效）。
   - `packages/components`：基础与复合 UI 组件。
   - `packages/hooks` & `packages/utils`：无头逻辑（Headless Hooks）与工具函数。
   - `packages/icons`：SVG 自动转组件构建流水线。
   - `apps/docs`：文档站点（VitePress / Storybook / Docusaurus）。
3. **关键实现细节**：
   - **API 设计原则**：遵循「最小惊讶原则」与一致性——统一命名（`value`/`defaultValue`/`onChange` 或 `v-model` 规范）、同时支持受控与非受控模式、提供合理默认值、优先组合（Compound Components，如 `<Select><Select.Option /></Select>`）而非 Props 爆炸、支持样式透传（`className`/`style`）与 `ref` 转发。
   - **Design Token 与主题架构**：建立三层 Token 体系——**基础层（Seed/Primitive）**（如 `blue-6: #1677ff`）→ **语义层（Semantic/Alias）**（如 `--color-primary`、`--bg-surface`）→ **组件层（Component）**（如 `--btn-primary-bg`），通过 CSS Variables 驱动运行时换肤与暗黑模式，零 JS 重渲染开销。
   - **按需加载与产物规范**：构建同时输出 ESM（保留目录结构 `preserveModules: true` 支持精准 Tree Shaking）、CJS 及 `.d.ts` 类型文件；在 `package.json` 声明 `sideEffects: ["**/*.css"]` 和 `exports` 映射，配合 `unplugin-vue-components` 或直接 ESM 按需导入。
   - **无障碍（a11y）**：完整键盘导航（Tab 焦点管理、方向键切换、`Esc` 关闭、焦点陷阱 Focus Trap）、语义化标签与 ARIA 属性（`role`、`aria-expanded`、`aria-controls`、`aria-live`）；复杂交互可直接基于 Radix UI / Floating UI / Headless UI 构建无头层。
   - **文档、测试与发版规范**：采用 Vitest + Testing Library 做单测、Playwright 做视觉回归截图测试；用 **Changesets** 管理 SemVer 语义化版本、自动生成 Changelog 并通过 CI 发布至私有 npm registry。
4. **边界与优化**：
   - **SSR 与水合安全**：避免在模块顶层访问 `window`/`document`，使用 `useId` 生成确定性 ID 防止 SSR 水合不匹配；弹层（Portal/Teleport）仅在客户端挂载后渲染。
   - **样式隔离与层级管理**：使用 BEM 命名空间前缀（支持 `ConfigProvider` 自定义前缀，防止微前端样式冲突）以及统一 `z-index` 管理器。
   - **破坏性变更治理**：废弃属性先发 `@deprecated` 警告并保留至少一个大版本，必要时提供 Codemod 自动迁移脚本。

**代码：**
```css
/* 三层 Design Token 架构示例 */
:root {
  /* 1. 基础色板 Token */
  --palette-blue-500: #1677ff;
  --palette-blue-600: #0958d9;
  --palette-gray-50: #ffffff;
  --palette-gray-900: #141414;

  /* 2. 语义层 Token */
  --color-primary: var(--palette-blue-500);
  --color-primary-hover: var(--palette-blue-600);
  --color-bg-base: var(--palette-gray-50);
  --color-text-base: var(--palette-gray-900);

  /* 3. 组件层 Token（支持局部覆写而不污染全局） */
  --ui-btn-primary-bg: var(--color-primary);
  --ui-btn-primary-bg-hover: var(--color-primary-hover);
}

[data-theme='dark'] {
  --color-bg-base: var(--palette-gray-900);
  --color-text-base: #f5f5f5;
}
```

**追问点：**
- 什么时候适合用 Headless（无头组件）架构？ → 当同一套交互逻辑需要适配多套差异极大的视觉规范（如 C 端品牌定制 + B 端中后台）时，将状态、键盘无障碍与定位抽离为无头层，样式交由业务或 Tailwind/CSS Modules 自由定制，能极大提升复用度。
- 如何防止组件库随着业务迭代变成「什么业务组件都往里塞」的垃圾场？ → 严格分层：基础组件库只收领域无关的原子/分子组件；业务组件沉淀到独立业务包，且遵循「Rule of Three」（至少 3 个场景复用）与 RFC 评审准入机制。
- 如何处理外部样式覆盖组件内部样式的优先级冲突？ → 合理利用 CSS `@layer`（将组件库基础样式放在较低优先级 layer，如 `@layer ui-base`），外部普通样式无需 `!important` 即可优雅覆写。

---

### ★ 5. 长列表无限滚动与不定高虚拟列表设计

**答案要点：**
1. **需求澄清**：确认列表总数据量（几千 vs 数十万条）、数据来源（一次性全量 vs 分页流式加载）、列表项高度是否固定（如评论流、聊天记录、卡片流为不定高）、是否需要滚动定位锚点（如跳转第 N 条、从底部向上加载聊天历史）及是否需支持浏览器 `Ctrl+F` 搜索。
2. **整体架构/方案**：
   - **无限滚动加载**：在列表底部放置哨兵元素（Sentinel），利用 `IntersectionObserver`（配置 `rootMargin: '200px'` 提前预加载）替代频繁触发的 `scroll` 监听，配合 `loading` 锁与 `hasMore` 标志位避免重复拉取。
   - **不定高虚拟列表**：只渲染可视区 + 上下缓冲区（Overscan，如各 5 条）的 DOM 节点，通过撑开容器总高度（`totalHeight`）和偏移量（`translateY(offset)`）模拟完整滚动条；核心难点在于**动态测量与位置缓存修正**。
3. **关键实现细节**：
   - **预估高度 + 缓存数组**：初始化 `positions` 数组，每项记录 `{ index, height: estimatedHeight, top, bottom }`，先按预估高度渲染首屏。
   - **真实高度测量与局部更新**：挂载/更新后通过 `ResizeObserver`（应对图片加载、文本展开导致的二次变高）获取每个可见项真实 `height`；若与缓存值有偏差 `diff = realHeight - oldHeight`，更新该项 `height`/`bottom` 并向后级联累加更新后续项的 `top`/`bottom` 及总高度。
   - **二分查找定位首项**：因为 `positions[i].bottom` 严格单调递增，滚动时以 `scrollTop` 做二分查找，时间复杂度 `O(log N)` 快速定位 `startIndex`。
   - **滚动锚定防跳动**：当视口上方某项高度发生修正导致 `scrollTop` 相对位置漂移（尤其是向上滚动加载聊天记录）时，将 `container.scrollTop += diff` 补偿位移，保证用户眼前的画面纹丝不动。
4. **边界与优化**：
   - **快速滚动白屏优化**：增大 Overscan 缓冲区、用 `requestAnimationFrame` 合并滚帧计算、对图片采用懒加载并尽量要求后端下发宽高比（`aspect-ratio`）减少二次高度变化。
   - **超大数据量高度上限**：浏览器单个 DOM 高度存在上限（如 Chrome 约 `33554428px`，Firefox 更低），若百万级条目总高度超限，需引入**滚动比例缩放因子（scrollScale）**映射真实逻辑偏移与物理 `scrollTop`。
   - **DOM 复用与状态保持**：严格使用业务唯一 `id` 作为 `key`（而非可视区槽位索引），或将展开/勾选状态上提至外部 Store，避免节点滑出视口卸载后状态丢失。

**代码：**
```ts
// 不定高虚拟列表核心位置管理与二分查找
export interface ItemPos {
  index: number;
  top: number;
  bottom: number;
  height: number;
}

export class DynamicVirtualList {
  positions: ItemPos[] = [];

  constructor(count: number, private estimatedHeight: number) {
    this.positions = Array.from({ length: count }, (_, i) => ({
      index: i,
      height: estimatedHeight,
      top: i * estimatedHeight,
      bottom: (i + 1) * estimatedHeight,
    }));
  }

  get totalHeight() {
    const len = this.positions.length;
    return len ? this.positions[len - 1].bottom : 0;
  }

  // O(log N) 二分查找第一个 bottom > scrollTop 的索引
  findStartIndex(scrollTop: number): number {
    let low = 0;
    let high = this.positions.length - 1;
    let res = high;
    while (low <= high) {
      const mid = (low + high) >>> 1;
      if (this.positions[mid].bottom > scrollTop) {
        res = mid;
        high = mid - 1;
      } else {
        low = mid + 1;
      }
    }
    return res;
  }

  // 真实 DOM 高度变更后增量修正后续位置，返回高度差供滚动锚定补偿
  updateItemHeight(index: number, realHeight: number): number {
    const item = this.positions[index];
    const diff = realHeight - item.height;
    if (Math.abs(diff) < 0.5) return 0;
    item.height = realHeight;
    item.bottom += diff;
    for (let i = index + 1; i < this.positions.length; i++) {
      this.positions[i].top += diff;
      this.positions[i].bottom += diff;
    }
    return diff;
  }
}
```

**追问点：**
- 几十万条数据时，每次高度修正都 `for` 循环遍历后续全部元素会卡顿吗？ → 会变成 `O(N)`；百万级场景可用**树状数组（Fenwick Tree）**或**线段树**维护前缀和，把单点高度更新和按 `scrollTop` 查找都优化到 `O(log N)`。
- 虚拟列表破坏了浏览器原生 `Ctrl+F` 搜索怎么办？ → 常规做法是提供列表内自定义搜索框（搜索内存数据源后自动滚动定位并高亮）；若条目在数千条以内，也可评估使用 CSS `content-visibility: auto; contain-intrinsic-size: auto 80px;` 替代手写虚拟列表，兼顾性能与原生查找。
- 为什么偏移推荐用 `transform: translateY()` 而不是 `paddingTop`？ → `transform` 仅触发合成层（Composite）移动，避免触发布局重排（Reflow），滚动帧率更稳。

---

### ★ 6. 前端埋点与全链路监控系统

**答案要点：**
1. **需求澄清**：明确监控覆盖维度（业务行为 PV/UV/点击/曝光、Web Vitals 性能指标、JS/资源/接口异常、白屏检测）、数据体量与采样率要求、上报实时性，以及隐私合规（GDPR/PIPL 脱敏、不采集密码与敏感输入）。
2. **整体架构/方案**：构建「插件化采集 SDK → 本地缓冲队列与压缩 → 高可靠传输上报 → 清洗存储与告警可视化（SourceMap 还原 + TraceId 串联）」四层体系：
   - **采集层（插件化按需加载）**：
     - *行为埋点*：支持代码埋点（精准核心转化）、声明式属性埋点（`data-track` 统一事件代理）和无埋点（全量事件 + 可视化圈选）；曝光埋点统一用 `IntersectionObserver`。
     - *性能监控*：基于 `PerformanceObserver` / `web-vitals` 采集 LCP、INP、CLS、TTFB，以及资源耗时与长任务（Long Animation Frames / Long Tasks）。
     - *异常监控*：监听 `window.onerror`（运行时错误）、`window.addEventListener('error', cb, true)`（捕获阶段拦资源加载失败）、`unhandledrejection`（未捕获 Promise 异常）、框架错误钩子（React `ErrorBoundary` / Vue `app.config.errorHandler`）以及劫持 `fetch`/`XHR` 捕获接口错误。
     - *白屏检测*：页面加载后在十字/米字采样点调用 `document.elementsFromPoint(x, y)`，若全部只命中 `html/body/root` 且持续超阈值即判定白屏。
   - **缓冲与上报层**：本地队列攒批（按条数阈值如 10 条，或时间窗口如 5s 触发 flush），优先使用 `navigator.sendBeacon`（页面关闭/切后台 `visibilitychange` 时不阻塞卸载且高可靠），降级使用 `fetch(..., { keepalive: true })` 或 `1x1 GIF` 请求。
3. **关键实现细节**：
   - **曝光埋点去重与有效曝光**：用 `IntersectionObserver` 配置 `threshold: 0.5`（露出超 50%），并启动 1s 计时器确认元素持续停留才算一次有效曝光；结合 `Set` 记录已曝光元素 ID 防止来回滚动重复上报。
   - **避免监控反杀业务**：SDK 内部所有逻辑包裹 `try/catch`；上报接口自身域名加入拦截白名单，严防「上报失败 → 触发错误监控 → 再次上报」的死循环；用 `requestIdleCallback` 在主线程空闲时序列化队列。
   - **前后端全链路串联**：发请求时注入 W3C Trace Context（`traceparent`）或 `X-Request-Id`，异常日志携带用户操作面包屑（最近 20 条点击/路由/接口记录）与环境指纹，构建阶段通过 CI 插件上传 SourceMap 至私有服务端（严禁部署到公开 CDN）。
4. **边界与优化**：
   - **采样与限流**：高流量 C 端对性能/常规行为按用户维度（`hash(uid) % 100 < rate`）一致性采样，保证同一会话链路完整；错误类按指纹去重限频（同一堆栈单会话最多报 N 次）防告警风暴。
   - **页面关闭丢数据兜底**：`beforeunload` 在移动端不可靠，必须监听 `document.addEventListener('visibilitychange', ...)` 在变为 `hidden` 时立即 `sendBeacon` 刷出队列（注意单次 payload 限制约 64KB，超限需分包）。
   - **离线缓存**：弱网/断网时可将关键埋点暂存 IndexedDB，待 `online` 事件恢复后补报。

**代码：**
```ts
// 批量队列 + visibilitychange sendBeacon 上报 + 曝光埋点核心实现
class TrackerSDK {
  private queue: Record<string, unknown>[] = [];
  private timer: number | null = null;

  constructor(private endpoint: string, private maxBatch = 10, private flushMs = 5000) {
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'hidden') this.flush(true);
    });
  }

  track(type: string, payload: Record<string, unknown>) {
    this.queue.push({ type, payload, ts: Date.now(), url: location.href });
    if (this.queue.length >= this.maxBatch) {
      this.flush();
    } else if (!this.timer) {
      this.timer = window.setTimeout(() => this.flush(), this.flushMs);
    }
  }

  flush(useBeacon = false) {
    if (!this.queue.length) return;
    if (this.timer) {
      clearTimeout(this.timer);
      this.timer = null;
    }
    const batch = this.queue.splice(0, this.maxBatch);
    const body = JSON.stringify({ events: batch });

    if (useBeacon && navigator.sendBeacon) {
      const ok = navigator.sendBeacon(this.endpoint, new Blob([body], { type: 'application/json' }));
      if (ok) return;
    }
    fetch(this.endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body,
      keepalive: true,
    }).catch(() => {});
  }
}

// 有效曝光观察器（露出 >= 50% 且停留 >= 1s，每个 ID 仅报一次）
export function createExposureObserver(onExpose: (id: string) => void) {
  const reported = new Set<string>();
  const timers = new Map<Element, number>();

  return new IntersectionObserver(
    (entries, observer) => {
      for (const entry of entries) {
        const el = entry.target;
        const id = el.getAttribute('data-expose-id');
        if (!id || reported.has(id)) continue;

        if (entry.isIntersecting && entry.intersectionRatio >= 0.5) {
          if (!timers.has(el)) {
            timers.set(
              el,
              window.setTimeout(() => {
                reported.add(id);
                onExpose(id);
                observer.unobserve(el);
                timers.delete(el);
              }, 1000)
            );
          }
        } else if (timers.has(el)) {
          clearTimeout(timers.get(el));
          timers.delete(el);
        }
      }
    },
    { threshold: [0.5] }
  );
}
```

**追问点：**
- 为什么跨域脚本报错常显示 `Script error.` 且没有堆栈？如何解决？ → 浏览器同源策略屏蔽了跨域脚本的详细错误；需要同时满足两条件：① `<script crossorigin="anonymous">`；② 静态资源服务器响应头返回 `Access-Control-Allow-Origin`。
- PV 和 UV 在 SPA（单页应用）中如何准确统计？ → SPA 切换路由不刷新页面，需同时监听 `popstate`、`hashchange` 以及重写 `history.pushState` / `replaceState` 触发虚拟 PV；UV 依赖服务端按去重访客 ID（Cookie/设备指纹/登录 UID）在统计层聚合。
- `sendBeacon` 发 `application/json` 为什么有时会触发 CORS 预检并被拒绝？ → `application/json` 不是 CORS 简单请求 Content-Type，若后端未正确配置 `Access-Control-Allow-Origin`（不能为 `*` 当携带凭证时）和 `OPTIONS` 预检会失败；若不需要预检可使用 `text/plain` 发送 JSON 字符串并由服务端解析。

---

## 三、平台化、体验与业务场景设计

### 7. 低代码平台核心架构设计

**答案要点：**
1. **需求澄清**：明确平台定位（营销落地页 H5 搭建 vs 企业级中后台 CRUD 搭建 vs 流程编排）、目标用户（运营人员零代码 vs 研发人员低代码）、交付模式（运行时解释渲染 vs 出码生成源码二次开发）及物料扩展机制。
2. **整体架构/方案**：遵循业界主流的四域解耦架构（参考阿里 LowCodeEngine 协议思想）：
   - **协议层（JSON Schema）**：用标准化组件树 Schema 描述页面结构、属性（`props`）、样式、数据源、状态（`state`）和事件动作（`events`），作为编辑器、渲染器和出码器的唯一事实来源（SSOT）。
   - **编辑器内核（Design Engine）**：包含物料面板、画布区（iframe 隔离运行时）、属性配置器（Setter）、大纲树、历史栈（Undo/Redo）。
   - **渲染引擎（Renderer）**：递归解析 JSON Schema，结合运行时上下文（状态、数据源、表达式沙箱）动态实例化物料组件；编辑态与预览/生产态共享同一渲染内核以保证「所见即所得」。
   - **物料生态与出码层**：物料包包含「组件运行时代码 + Meta 元数据描述（属性类型、默认配置、对应 Setter）」；出码引擎通过 AST / 模板将 Schema 转换为可读的 Vue/React 源码工程。
3. **关键实现细节**：
   - **画布沙箱隔离**：编辑画布放入同源/跨域 `iframe`，彻底隔离编辑器与目标页面的 CSS 样式、路由和全局变量；编辑器与画布通过 `postMessage` 或同源通信桥同步 Schema 变更与选中高亮框坐标（Overlay 渲染在父层避免污染画布 DOM）。
   - **布局与拖拽体系**：中后台优先采用**流式/栅格布局（Flex/Grid）**（通过鼠标位置计算插入目标容器的前/后/内部 Drop Indicator）；营销大屏可支持**自由绝对定位 + 吸附对齐辅助线**。
   - **表达式与联动沙箱**：Schema 中的动态表达式（如 `{{ state.type === 'vip' }}`）严禁直接 `eval`，应使用 `new Function` + `Proxy` 作用域白名单（或轻量 AST 解释器）限制仅可访问受控 `state`/`props`/`utils`，防范 XSS 注入。
   - **历史栈优化**：结合 Immer 生成增量 Patch（`applyPatches`）记录操作历史，避免深拷贝整棵大 Schema 树带来的卡顿与内存暴涨。
4. **边界与优化**：
   - **物料版本演进与兼容**：每个物料携带 SemVer 版本号，Schema 升级时通过 Migration 转换器兼容旧页面；线上采用多版本 CDN 产物，避免物料发版误伤存量已发布页面。
   - **长页面编辑性能**：画布节点按 `nodeId` 细粒度订阅属性变更，修改单个按钮文案只重渲染该节点，不触发整棵 Schema 树重渲染。
   - **复杂业务逃生舱**：提供「自定义代码动作 / 自定义业务物料插槽 / 出码托管」三种逃生舱，解决低代码「前 80% 很快、后 20% 做不了」的死穴。

**代码：**
```ts
// 精简版 Schema 协议与递归渲染器核心骨架
export interface NodeSchema {
  id: string;
  component: string;
  props?: Record<string, unknown>; // 支持 "{{ state.xxx }}" 动态绑定
  hidden?: string | boolean;
  children?: NodeSchema[];
}

// 受控表达式求值（白名单上下文，替代不安全 eval）
export function evalExpression(expr: unknown, scope: Record<string, unknown>) {
  if (typeof expr !== 'string' || !expr.startsWith('{{') || !expr.endsWith('}}')) {
    return expr;
  }
  const code = expr.slice(2, -2).trim();
  const safeScope = new Proxy(scope, {
    has: () => true, // 拦截自由变量查找，防止穿透访问 window
    get: (target, key) => (key in target ? target[key as string] : undefined),
  });
  return new Function('scope', `with(scope){ return (${code}); }`)(safeScope);
}
```

**追问点：**
- 运行时渲染（Runtime）和出码（CodeGen）各有什么优缺点，如何选型？ → 运行时渲染发布快、支持动态热更新，适合营销活动页与轻量表单；出码性能更好、可无缝接入现有研发流与二次深度定制，适合核心复杂中后台。大型平台通常两者并存。
- 编辑器里几百个组件如何做到属性面板的扩展性？ → 基于「Meta 元数据 + Setter 注册表」机制：组件声明某属性类型为 `color`/`select`/`expression`，属性面板自动匹配对应 Setter 组件渲染，并支持自定义复合 Setter。
- 如何解决低代码页面加载体积过大（要把所有物料打包进去）？ → 生产态发布页面时根据当前页面 Schema 静态分析依赖的物料清单，仅按需异步加载用到的物料 UMD/ESM 分片。

---

### 8. 前端国际化（i18n）方案设计

**答案要点：**
1. **需求澄清**：明确支持语言列表（是否含阿拉伯语/希伯来语等 RTL 从右到左语言）、多语言是否需要 SEO（URL 路由策略）、文案管理流程（开发手动维护 vs 对接翻译平台 TMS 如 Crowdin/Lokalise）、以及是否涉及多时区、多币种与合规本地化。
2. **整体架构/方案**：建立「标准化文案 Key 规范 + 运行时 i18n 引擎 + 工程化自动抽离/同步流 + CSS 逻辑属性布局适配」四维方案：
   - **语言检测与持久化优先级**：URL 路径前缀（`/en/pricing`，利于 SEO）> 用户账号配置 > Cookie/LocalStorage > 浏览器 `navigator.languages` 兜底默认语言。
   - **语言包按需加载**：绝不把 20 种语言全打进主包；按「语言 × 业务模块（Namespace）」异步拆分加载（如 `en/order.json`），切换语言时动态 `import()` 并缓存。
   - **格式化能力**：日期、数字、货币、相对时间、排序统一使用浏览器原生 **`Intl` API**（`Intl.DateTimeFormat`、`Intl.NumberFormat`、`Intl.RelativeTimeFormat`），零额外体积且严格遵循 CLDR 地区标准；复数与语法性别遵循 **ICU MessageFormat** 语法。
   - **RTL 布局适配**：根元素动态设置 `<html lang="ar" dir="rtl">`，样式全面采用 **CSS 逻辑属性**（`margin-inline-start` 替代 `margin-left`，`padding-inline-end` 替代 `padding-right`，`inset-inline-start` 替代 `left`），方向性图标（返回箭头）配合 `[dir="rtl"]` 水平翻转。
3. **关键实现细节**：
   - **文案抽离与工程防漏**：使用 AST 工具（如 `i18next-parser` 或自研 Babel/SWC 插件）自动扫描源码中的 `t('key')` 提取词条并检查漏翻/冗余 Key；CI 中集成硬编码中文检测 ESLint 规则防回退。
   - **后端数据与错误码国际化**：接口请求头自动注入 `Accept-Language`，服务端对动态内容和错误消息返回对应语种，或只返标准错误码由前端映射翻译。
   - **排版防溢出**：德语、俄语、法语译文长度通常是中文的 2~3 倍，设计组件时禁止给按钮、Tab、导航栏写死 `width`，统一使用弹性布局与 `min-width` + 合理换行/截断（`text-overflow: ellipsis` + Tooltip）。
4. **边界与优化**：
   - **文案热更新**：语言包独立托管至 CDN（带版本号或哈希），运营修改错别字无需前端重新发版。
   - **字体与加载体验**：不同语系（CJK 中日韩 vs 拉丁 vs 阿拉伯）按 `unicode-range` 分片加载字体，切换语言时同步更新 `<title>`、`lang` 属性与日期组件 locale（如 Day.js / AntD / Element Plus 的 LocaleProvider）。
   - **降级兜底**：目标语种缺失某词条时自动 Fallback 到英文或默认语言，严禁在界面上裸露 `order.status.paid` 原始 Key。

**代码：**
```ts
// 基于原生 Intl API 的日期/货币格式化 + 动态语言包加载示例
const localeCache = new Map<string, Record<string, string>>();

export async function loadLocaleMessages(lang: string, ns = 'common') {
  const cacheKey = `${lang}:${ns}`;
  if (localeCache.has(cacheKey)) return localeCache.get(cacheKey)!;
  const mod = await import(`./locales/${lang}/${ns}.json`);
  localeCache.set(cacheKey, mod.default);
  document.documentElement.lang = lang;
  document.documentElement.dir = ['ar', 'he', 'fa'].includes(lang) ? 'rtl' : 'ltr';
  return mod.default;
}

export function formatCurrency(amount: number, locale: string, currency: string) {
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency,
    maximumFractionDigits: 2,
  }).format(amount);
}
// formatCurrency(1234.5, 'de-DE', 'EUR') -> "1.234,50 €"
// formatCurrency(1234.5, 'en-US', 'USD') -> "$1,234.50"
```

**追问点：**
- 为什么不能用 `str.replace` 简单拼接译文，而要强调带占位符的整句翻译？ → 不同语言语序差异极大（主谓宾 vs 主宾谓），硬拆拼接会导致译文语法错误甚至无法翻译；必须使用命名占位符如 `t('welcome', { name, count })` 与 ICU 复数语法（`{count, plural, one {# item} other {# items}}`）。
- 切换语言后页面需要整页刷新吗？ → 纯客户端 SPA 通过响应式更新 Locale Context 与动态加载语言包即可无刷新切换；但如果涉及 SSR、大量模块级常量缓存或 RTL 切换时复杂第三方图表重绘，有时会选择轻量状态切换或针对性重挂载，视成本权衡。

---

### 9. 主题切换与暗黑模式架构

**答案要点：**
1. **需求澄清**：确认主题类型（仅亮/暗双模式 vs 多套品牌主题 + 租户白标自定义主色）、是否需要「跟随系统（`system`）+ 手动覆盖（`light`/`dark`）」三态切换、是否为 SSR 应用（涉及首屏防闪烁 FOUC）以及第三方图表/富文本/原生控件的暗色同步需求。
2. **整体架构/方案**：采用 **「Design Token CSS 变量 + `<html data-theme>` 属性切换 + 首屏同步内联初始化脚本 + `matchMedia` 系统监听」** 方案：
   - **样式层**：基于三层 Token 定义亮/暗语义变量，同时在 `:root` 和 `[data-theme="dark"]` 上声明 **`color-scheme: light` / `dark`**，让浏览器原生滚动条、输入框自动填充、日期选择器同步切换暗色风格。
   - **状态层**：持久化用户偏好（`light` | `dark` | `system`）至 `localStorage`（SSR 场景同步写入 `Cookie` 供服务端直出正确的 `data-theme`）。
   - **系统联动**：当偏好为 `system` 时，监听 `window.matchMedia('(prefers-color-scheme: dark)')` 的 `change` 事件实时响应系统日夜切换。
3. **关键实现细节**：
   - **彻底解决首屏白屏闪烁（FOUC）**：如果在 React/Vue 挂载后的 `useEffect`/`onMounted` 才读取 `localStorage` 切换主题，首屏会先渲染亮色再闪一下变暗色。正确做法是在 `<head>` 中 CSS 之后、渲染之前注入一段**极短的同步阻塞内联 `<script>`**，立即读取 `localStorage` 或 `matchMedia` 并给 `<html>` 挂上 `data-theme="dark"`（SSR 则优先直接读 Cookie 在 HTML 模板吐出属性，避免 Hydration Mismatch）。
   - **动态品牌色推导（多租户白标）**：租户仅配置一个主色（Brand Color）时，可用现代 CSS `color-mix(in oklch, var(--brand) 85%, black)` 或 OKLCH/HSL 色彩算法自动生成 Hover/Active/浅底色阶，并检查 WCAG 对比度（正文 >= 4.5:1）。
   - **非 CSS 区域同步**：ECharts/Canvas 图表、Monaco Editor、内嵌 iframe 无法直接感知 CSS 变量变化，需通过主题发布订阅（EventBus / Context）在切换时同步调用图表 `setOption` 或通过 `postMessage` 通知 iframe。
4. **边界与优化**：
   - **切换瞬间过渡卡顿/错乱**：全局加 `* { transition: background-color .3s }` 会导致大量节点同时重绘掉帧，且页面刚加载时产生多余动画；可改为支持 View Transitions API（`document.startViewTransition` 实现丝滑圆形扩散切肤，注意降级与尊重 `prefers-reduced-motion`），或切换瞬间临时禁用局部 transition。
   - **暗黑模式图片刺眼**：对大面积白底插图/二维码在暗色模式下通过 `filter: brightness(0.85) contrast(1.05)` 柔和降亮，或用 `<picture><source srcset="dark.png" media="(prefers-color-scheme: dark)">` 提供深色素材。

**代码：**
```html
<!-- 放在 <head> 中的防闪烁（Anti-FOUC）内联同步脚本 -->
<script>
  (function () {
    try {
      var pref = localStorage.getItem('theme-pref') || 'system';
      var isDark =
        pref === 'dark' ||
        (pref === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches);
      var theme = isDark ? 'dark' : 'light';
      document.documentElement.setAttribute('data-theme', theme);
      document.documentElement.style.colorScheme = theme;
    } catch (e) {}
  })();
</script>
```

```ts
// 结合 View Transitions API 的平滑切换（含降级与减少动态偏好尊重）
export function applyThemeWithTransition(nextTheme: 'light' | 'dark', x?: number, y?: number) {
  const update = () => {
    document.documentElement.setAttribute('data-theme', nextTheme);
    document.documentElement.style.colorScheme = nextTheme;
  };
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!document.startViewTransition || reducedMotion || x == null || y == null) {
    update();
    return;
  }
  const transition = document.startViewTransition(update);
  transition.ready.then(() => {
    const endRadius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    document.documentElement.animate(
      { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${endRadius}px at ${x}px ${y}px)`] },
      { duration: 350, easing: 'ease-in-out', pseudoElement: '::view-transition-new(root)' }
    );
  });
}
```

**追问点：**
- 为什么暗黑模式设计规范里通常不用纯黑 `#000000` 和纯白 `#FFFFFF`？ → 纯黑配纯白对比度过高易引发视觉晕光（Halation）疲劳，且纯黑背景无法通过阴影表达海拔层级；通常采用深灰基调（如 `#121212`），层级越高的卡片表面亮度略微抬升（Elevation overlay）。
- SSR 模式下把主题存在 `localStorage` 为什么会导致水合警告？ → 服务端无法读取 `localStorage`，渲染出 `light` HTML，而客户端内联脚本改成 `dark` 后若框架组件状态不一致会报 Hydration Mismatch；最佳实践是用 Cookie 存主题偏好，服务端与客户端读取同一份 Cookie。

---

### 10. 扫码登录完整流程设计

**答案要点：**
1. **需求澄清**：明确场景（已登录 App 扫 PC Web 二维码登录，如微信/钉钉/GitHub），核心关注**安全防伪造、状态实时反馈、二维码过期与防重放**，以及高并发下服务端连接资源成本。
2. **整体架构/方案**：本质是「**用移动端已认证的身份，为一个未认证的临时会话（`qrcodeId`）背书授权，并换取 PC 端独立凭证**」。整个过程围绕一个**有限状态机（FSM）**运转：
   - **状态流转**：`PENDING`（待扫描）→ `SCANNED`（已扫描，待手机端确认，PC 显示用户头像昵称）→ `CONFIRMED`（已确认，下发一次性换取凭证 `authTicket`） / `CANCELED`（用户取消） / `EXPIRED`（超时过期，如 2~3 分钟）。
   - **端到端时序**：
     1. PC 端请求 `POST /auth/qr/create` → 服务端生成唯一随机 `qrcodeId`（写入 Redis 并设 TTL 120s，状态 `PENDING`）→ PC 将包含 `qrcodeId` 的 URL 渲染成二维码。
     2. PC 端启动状态监听（长轮询 / SSE / WebSocket）。
     3. 已登录的手机 App 扫码解析 `qrcodeId`，携带 App 自身的登录 Token 调用 `POST /auth/qr/scan` → 服务端校验 App Token 有效后，将状态改为 `SCANNED`，返回临时 `confirmToken` 给 App，并展示「确认登录 PC 端（附带 PC IP/地理位置/设备信息）」。
     4. PC 端收到 `SCANNED` 状态，界面切换为「已扫码，请在手机端确认」。
     5. 用户在 App 点击确认，携带 `confirmToken` 调用 `POST /auth/qr/confirm` → 服务端将状态置为 `CONFIRMED` 并绑定一次性短效 `authTicket`。
     6. PC 端收到 `CONFIRMED` + `authTicket`，调用 `POST /auth/qr/exchange` 用 `authTicket` 换取 PC 端专属的 `AccessToken / RefreshToken`（建议下发 `HttpOnly + Secure + SameSite` Cookie），服务端立即销毁 `qrcodeId` 与 `authTicket` 防止重放。
3. **关键实现细节**：
   - **PC 状态同步通道选型**：
     - *短轮询（每 2s）*：实现最简单，但无效空请求多、延迟偏高，仅适合低并发内部系统。
     - *长轮询（Long Polling，30s 挂起）或 SSE（Server-Sent Events）*：**最推荐**——单向服务端推送足够满足扫码场景，基于标准 HTTP 易过防火墙/代理，状态变化秒级送达。
     - *WebSocket*：仅在站点本身已维护长连接时复用，单独为登录页建立 WS 连接偏重。
   - **防中间人钓鱼（二维码劫持）**：坏人把自己的登录二维码发给受害者诱骗扫码；服务端在扫码确认页必须清晰展示 **PC 端请求的地点/IP/浏览器型号**，高敏场景增加 PC 端展示 2 位随机数字让手机端选填校验（类似 Microsoft Authenticator Number Matching）。
   - **客户端状态清理**：页面切后台（`visibilitychange`）或组件卸载时必须 `AbortController.abort()` / `eventSource.close()` 断开监听，避免后台无意义消耗连接；切回前台若二维码已过期直接提示点击刷新，**不要无限自动刷新**防止无人值守页面刷爆 Redis。
4. **边界与优化**：
   - **设备凭证隔离**：PC 端换取的是**独立于手机端的 Session/Token**，支持在手机端「登录设备管理」中单独踢出 PC 端下线，而不影响 App 自身登录态。
   - **多端并发扫码冲突**：通过 Redis 原子操作（`CAS` / Lua 脚本）保证同一个 `qrcodeId` 只能从 `PENDING` 跃迁至 `SCANNED` 一次，避免两个手机同时扫同一个码导致串号。

**代码：**
```ts
// PC 端扫码登录状态机与 SSE 订阅（带页面卸载/隐藏清理）
type QrState = 'PENDING' | 'SCANNED' | 'CONFIRMED' | 'EXPIRED' | 'CANCELED';

interface QrEvent {
  state: QrState;
  avatar?: string;
  ticket?: string;
}

export function startQrLoginSession(
  qrcodeId: string,
  onUpdate: (ev: QrEvent) => void,
  onExchangeSuccess: () => void
) {
  const es = new EventSource(`/api/auth/qr/stream?id=${encodeURIComponent(qrcodeId)}`);

  const stop = () => es.close();

  es.onmessage = async (msg) => {
    const data: QrEvent = JSON.parse(msg.data);
    onUpdate(data);

    if (data.state === 'CONFIRMED' && data.ticket) {
      stop();
      // 用一次性 ticket 换取 HttpOnly 登录凭证
      const res = await fetch('/api/auth/qr/exchange', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ qrcodeId, ticket: data.ticket }),
      });
      if (res.ok) onExchangeSuccess();
    } else if (data.state === 'EXPIRED' || data.state === 'CANCELED') {
      stop();
    }
  };

  es.onerror = () => {
    // 断线容错：可按需降级短轮询或提示用户刷新二维码
    stop();
    onUpdate({ state: 'EXPIRED' });
  };

  return stop; // 在组件 unmount 时调用
}
```

**追问点：**
- 为什么扫码确认后不直接把最终的 `AccessToken` 通过 SSE/轮询返回，而要多一步 `authTicket` 换取？ → 一是 SSE 响应无法直接优雅设置 `Set-Cookie`（尤其是 `HttpOnly` Cookie）；二是分离「状态通知」和「凭证签发」，用一次性短效 `ticket` 经由 `POST` 接口换取并绑定请求源指纹（如浏览器 UA/CSRF Token），安全性更高。
- 为什么手机端扫描后还需要单独下发一个 `confirmToken`，而不是再次只传 `qrcodeId`？ → 绑定「扫码者身份 + 当前二维码」，防止攻击者截获 `qrcodeId` 后伪造确认请求，或用另一台已登录设备越权确认。

---

### 11. 复杂动态表单引擎设计

**答案要点：**
1. **需求澄清**：明确表单规模（数十个 vs 上百字段/动态增删子表）、联动复杂度（显隐/禁用/选项级联/公式计算）、校验类型（同步规则 + 异步服务端查重 + 跨字段关联校验）、是否需要配置化下发（后端下发 JSON Schema）以及草稿暂存与多步向导需求。
2. **整体架构/方案**：采用 **「核心状态与联动内核（无 UI 框架耦合） + 标准化 Schema 协议 + 字段级精准订阅渲染器 + 组件注册表」** 架构（借鉴 Formily / React Hook Form 的核心思想）：
   - **Schema 协议层**：声明每个字段的 `name`（支持路径如 `items[0].price`）、`component`、`uiProps`、`rules` 和 `reactions`（联动规则）。
   - **字段图与状态内核（Form Core）**：维护所有 `FieldModel`（包含 `value`、`visible`、`disabled`、`errors`、`loading`、`dataSource`），通过**依赖图（DAG）**管理字段间的联动关系。
   - **渲染适配层**：每个 `<FieldItem name="a.b" />` 仅订阅自身 `FieldModel` 的快照（React 用 `useSyncExternalStore`，Vue 用细粒度 `shallowRef`/响应式节点），彻底隔离无关字段的重渲染。
3. **关键实现细节**：
   - **跨字段联动（主动 vs 被动模式 + 防循环依赖）**：支持「主动模式」（字段 A 变化时去修改 B/C 的显隐或清空 B 的值）和「被动模式」（字段 C 声明依赖 `[A, B]`，任意变化时重算自身 `value = A * B`）；构建依赖图时做环检测或设置最大传播深度，防止 `A → B → A` 死循环。
   - **异步校验与竞态处理**：如「用户名唯一性校验」，需做防抖（300ms）+ 请求取消/版本号校验（仅采纳最后一次异步校验结果）；当字段隐藏（`visible: false`）时，需明确策略——提交时是否跳过校验与剔除值（区分 `display: 'none'` 保留值 vs `display: 'hidden'` 清空并忽略）。
   - **大表单局部渲染性能**：切忌把整个表单对象放在顶层 React `useState` 里每次 `onChange` 深拷贝整棵树导致 200 个输入框一起卡顿；必须做到**单字段输入 → O(1) 定位订阅者 → 仅重渲染该字段及其直接联动字段**；动态数组表格项超百行时结合虚拟滚动，且每行用稳定 `rowId` 作 key（严禁数组下标）。
4. **边界与优化**：
   - **脏值检测与离开拦截**：维护 `initialValues` 快照，通过 `isDirty` 判断是否修改过，路由切换或关页前提示保存草稿。
   - **提交聚焦首个错误项**：整表校验失败后按 DOM 顺序自动 `scrollIntoView({ behavior: 'smooth', block: 'center' })` 并聚焦首个报错控件，大幅提升长表单填写体验。
   - **版本兼容与草稿恢复**：自动防抖持久化草稿至 `IndexedDB`/`localStorage` 时附带 `schemaVersion`，防止表单结构迭代后旧草稿反序列化报错。

**代码：**
```ts
// 细粒度字段订阅 + 跨字段联动（DAG）表单内核精简实现
type Listener = () => void;

export class FormStore {
  private values: Record<string, unknown> = {};
  private fieldListeners = new Map<string, Set<Listener>>();
  private reactions = new Map<string, Array<(store: FormStore) => void>>();

  getValue(name: string) {
    return this.values[name];
  }

  setValue(name: string, val: unknown) {
    if (Object.is(this.values[name], val)) return;
    this.values[name] = val;
    this.notify(name);
    // 仅触发依赖当前字段的联动处理器
    this.reactions.get(name)?.forEach((fn) => fn(this));
  }

  subscribe(name: string, listener: Listener) {
    if (!this.fieldListeners.has(name)) this.fieldListeners.set(name, new Set());
    this.fieldListeners.get(name)!.add(listener);
    return () => this.fieldListeners.get(name)?.delete(listener);
  }

  addReaction(deps: string[], effect: (store: FormStore) => void) {
    deps.forEach((dep) => {
      if (!this.reactions.has(dep)) this.reactions.set(dep, []);
      this.reactions.get(dep)!.push(effect);
    });
  }

  private notify(name: string) {
    this.fieldListeners.get(name)?.forEach((fn) => fn());
  }
}
// 使用：配合 React useSyncExternalStore 做到单字段 O(1) 局部重渲染
```

**追问点：**
- 受控表单（Controlled）和非受控表单（Uncontrolled，如 React Hook Form 默认模式）如何取舍？ → 非受控表单通过 `ref` 直接读取原生 DOM 值，输入期间零 React 重渲染，性能最好；但面对复杂第三方自定义组件、实时格式化和密集跨字段联动时，细粒度原子订阅的受控内核（类似 Formily/Signal 模式）可控性更强。
- 隐藏字段的值到底该清空还是保留？ → 视业务而定，引擎层应提供配置项（如 `preserveOnHide: boolean`）：例如「是否开票」切回「否」再切回「是」，用户通常希望保留刚才填的税号（`display: none` 视觉隐藏但不参与提交）；而切换「国家」后清空「省份」则需显式重置。

---

## 四、发布协同与大数据场景

### 12. 前端灰度发布与 A/B 测试方案

**答案要点：**
1. **需求澄清**：区分两类诉求——**灰度发布（Canary Release）**核心目的是**降低发版风险**，按比例/白名单逐步放量并支持秒级回滚；**A/B 测试（Experimentation）**核心目的是**验证业务策略转化收益**，要求严格正交分流、同用户粘性一致和精准埋点归因。
2. **整体架构/方案**：分「流量层分流（版本级灰度）」和「应用层特性开关（Feature Flag / 实验级分流）」两级协同：
   - **Nginx / Edge CDN 网关层分流（适合整站新旧版本灰度）**：同一域名下部署 `v1/` 与 `v2/` 两套静态构建产物；网关读取用户标识（`Cookie: uid`、白名单 Header、地域/设备）通过一致性哈希（`crc32(uid) % 100 < grayPercent`）将流量路由至 `v2/index.html`（并写回灰度 Cookie 保持粘性），静态 JS/CSS 带内容 Hash 互不冲突。
   - **Feature Flag / A/B SDK（适合单页内功能灰度与多实验并行）**：接入实验平台（如 GrowthBook / LaunchDarkly / 自研），应用启动或 SSR 阶段拉取当前用户的实验命中配置 `flags`，前端代码按 `if (flags.newCheckout)` 渲染对应分支；支持远程 Kill Switch 秒级关闭故障功能而无需重新发版。
   - **分层正交分流与埋点归因**：多实验同时跑时引入**流量层（Layer）**概念——互斥实验放同一层，不相关实验放不同层（用 `hash(uid + layerSalt) % 10000` 独立哈希），保证流量正交不污染；所有业务埋点自动注入当前生效的 `exp_ids`（命中实验与分组 ID），供数据侧做转化率显著性检验（p-value）。
3. **关键实现细节**：
   - **静态资源与 HTML 隔离防 404**：旧版本 `v1` 的静态资产必须保留在 CDN 上不能随 `v2` 发布立即覆盖删除，避免灰度回滚或旧会话懒加载 Chunk 失败。
   - **A/B 测试防首屏闪烁（Anti-Flicker）**：客户端异步拉取实验配置后再切换 UI 会导致页面闪变（严重影响点击实验准确性）；最佳实践是在 **SSR/Edge Worker 层完成分流并直接吐出命中版本的 HTML**，或对关键首屏实验在初始接口/HTML 内联脚本中下发 `window.__FLAGS__`。
   - **曝光归因准确性（SRM 防护）**：只有当用户**真正触达并看到实验改动点**时才上报「实验曝光事件（Exposure）」，而非刚进首页就把全部实验都报曝光，否则会稀释实验样本量导致数据失真。
4. **边界与优化**：
   - **特性开关生命周期治理（防僵尸代码）**：每个 Feature Flag 必须绑定过期时间与 Owner，实验结束全量上线或下线后，及时清理废弃分支代码，避免代码库充斥嵌套 `if (flag)` 变成维护灾难。
   - **紧急回滚与监控联动**：灰度期将新版本错误率/白屏率与基线版本实时对比，异常超阈值自动熔断将网关流量 100% 切回 `v1`。

**代码：**
```nginx
# Nginx 基于 Cookie/白名单 + 一致性比例分流前端灰度版本示例
split_clients "${cookie_uid}${remote_addr}" $gray_bucket {
    10%     "v2";   # 10% 流量命中新版本
    *       "v1";   # 90% 流量保留稳定版
}

map $cookie_force_gray $frontend_version {
    "1"     "v2";          # 内部测试/白名单强制走灰度
    default $gray_bucket;
}

server {
    location = /index.html {
        add_header Cache-Control "no-cache, no-store, must-revalidate";
        add_header X-Frontend-Version $frontend_version;
        root /var/www/app/$frontend_version;
    }

    # 带 Hash 的静态资源汇聚同一目录，新旧版本共存互不覆盖
    location /assets/ {
        add_header Cache-Control "public, max-age=31536000, immutable";
        root /var/www/app/shared;
    }
}
```

**追问点：**
- 灰度期间用户刷新页面一会儿看到 v1 一会儿看到 v2 怎么办？ → 严禁使用纯随机 `Math.random()` 分流；必须基于稳定标识（已登录用 `uid`，未登录用服务端签发的持久匿名 `deviceId` Cookie）做确定性哈希，保证单用户会话一致性。
- 如何避免 A/B 测试代码把前端主包体积越做越大？ → 实验分支涉及较重 UI 时采用动态 `import()` 按命中结果懒加载；实验结案后通过 CI 提醒清理已全量/下线的 Flag 与死代码。

---

### 13. 实时消息通知与多端协同基础架构

**答案要点：**
1. **需求澄清**：区分两类场景——**实时通知/IM 聊天**（高可靠、不丢不重、有序到达、多端已读同步）与**多人实时协同编辑**（低延迟、并发冲突自动收敛、光标感知与离线合并），明确并发连接规模与断网弱网容错要求。
2. **整体架构/方案**：
   - **传输通道选型**：
     - **SSE（Server-Sent Events）**：单向服务端推送（站内通知、行情、AI 流式打字机输出），基于标准 HTTP/2 多路复用、内置自动重连与 `Last-Event-ID` 断点续推，开发运维成本最低。
     - **WebSocket**：全双工低延迟通信（IM 聊天、协同编辑、在线对战），建立独立长连接通道，配合自定义二进制（Protobuf）或精简 JSON 帧协议。
     - **兜底降级**：企业严格代理屏蔽 WS 时自动降级长轮询（Long Polling）。
   - **IM 消息可靠性保障（「不丢、不重、有序」）**：
     - *保活与重连*：应用层定时心跳（Ping/Pong，如每 30s），超时未收到 Pong 主动断开并执行**指数退避 + 随机抖动（Jitter）重连**（防止服务端重启后百万客户端同时重连引发「惊群效应」）。
     - *不丢（ACK + 补拉）*：发消息带客户端临时 `clientMsgId` 等服务端 ACK，超时标失败支持重发；客户端持久化当前会话已收到的最大序列号 `lastSeq`，断线重连后立即携带 `lastSeq` 调用 HTTP 增量拉取（Sync）补齐漏掉的离线消息。
     - *不重与有序*：服务端为每条会话消息分配**单调递增序列号 `seq`**（不要信任各端本地时间戳），前端按 `msgId` 去重、按 `seq` 排序渲染。
   - **多端协同编辑冲突解决（OT vs CRDT）**：

| 维度 | OT（Operational Transformation） | CRDT（Conflict-free Replicated Data Types） |
| --- | --- | --- |
| **核心思想** | 服务端作为唯一中心仲裁者，将并发操作相互转换（Transform）后再广播 | 通过数学数据结构（如 Yjs/Automerge 的逻辑时钟 + 唯一节点 ID）保证任意顺序合并结果强最终一致 |
| **架构与离线能力** | 强依赖中心服务器协调，离线合并复杂 | 天生支持去中心化、P2P 与长时离线编辑后无冲突自动合并 |
| **性能与内存** | 操作转换逻辑极复杂（尤其富文本嵌套），内存占用相对小 | 需维护墓碑（Tombstone）和元数据，超大文档需优化 GC/编码（Yjs 压缩效率已非常高） |
| **典型代表** | Google Docs、腾讯文档早期架构 | Figma（类 CRDT 属性级 LWW）、Notion/Linear 部分协同、Yjs 生态 |

3. **关键实现细节**：
   - **多 Tab 共享连接**：同一浏览器打开 10 个标签页时，利用 `SharedWorker`（或 `BroadcastChannel` 选主模式）复用**单条 WebSocket 连接**，由主 Tab 接收推送再广播给其他 Tab，可将服务端连接数直降数倍。
   - **离线乐观更新（Optimistic UI）**：发消息或编辑文档时先本地即时渲染并标记 `sending` 状态，收到服务端确认后替换为正式 `serverMsgId`/`seq`，消除网络 RTT 体感延迟。
   - **协同光标感知（Awareness）**：光标位置与选区属于高频瞬态数据，独立于文档持久化操作流，做 50ms 节流广播且不写入历史快照。
4. **边界与优化**：
   - **消息风暴削峰**：高频行情或群聊刷屏时，收到消息先写入内存缓冲区，用 `requestAnimationFrame` 或每 100ms 批量合帧提交给 React/Vue 状态树，防止 UI 渲染雪崩。
   - **Token 过期重连鉴权**：WS 握手或重连前先校验并刷新 `AccessToken`，切勿把长期 Token 明文拼在会被日志打印的 URL Query 中（可通过首个认证帧或短期一次性 Ticket 建连）。

**代码：**
```ts
// WebSocket 生产级封装：心跳检测 + 指数退避带抖动重连 + 断线消息队列
export class ResilientSocket {
  private ws: WebSocket | null = null;
  private retryCount = 0;
  private heartbeatTimer: number | null = null;
  private pongTimer: number | null = null;
  private manualClosed = false;
  private sendBuffer: string[] = [];

  constructor(private url: string, private onMessage: (data: unknown) => void) {
    this.connect();
  }

  private connect() {
    this.ws = new WebSocket(this.url);

    this.ws.onopen = () => {
      this.retryCount = 0;
      this.startHeartbeat();
      // 补发断线期间缓存的消息
      while (this.sendBuffer.length) this.ws!.send(this.sendBuffer.shift()!);
    };

    this.ws.onmessage = (e) => {
      if (e.data === 'PONG') {
        if (this.pongTimer) clearTimeout(this.pongTimer);
        return;
      }
      this.onMessage(JSON.parse(e.data));
    };

    this.ws.onclose = () => {
      this.stopHeartbeat();
      if (!this.manualClosed) this.scheduleReconnect();
    };
  }

  private startHeartbeat() {
    this.heartbeatTimer = window.setInterval(() => {
      if (this.ws?.readyState !== WebSocket.OPEN) return;
      this.ws.send('PING');
      this.pongTimer = window.setTimeout(() => this.ws?.close(), 5000); // 5s 无响应判死链
    }, 30000);
  }

  private stopHeartbeat() {
    if (this.heartbeatTimer) clearInterval(this.heartbeatTimer);
    if (this.pongTimer) clearTimeout(this.pongTimer);
  }

  private scheduleReconnect() {
    const base = Math.min(30000, 1000 * 2 ** this.retryCount++);
    const jitter = base * (0.7 + Math.random() * 0.6); // 随机抖动防惊群
    setTimeout(() => this.connect(), jitter);
  }

  send(payload: unknown) {
    const msg = JSON.stringify(payload);
    if (this.ws?.readyState === WebSocket.OPEN) this.ws.send(msg);
    else this.sendBuffer.push(msg);
  }

  close() {
    this.manualClosed = true;
    this.stopHeartbeat();
    this.ws?.close();
  }
}
```

**追问点：**
- TCP 本身有 Keep-Alive，为什么应用层还要自己写 Ping/Pong 心跳？ → TCP Keep-Alive 默认探测周期极长（通常 2 小时），且中间 NAT 网关/Nginx 代理常在 60s 空闲后静默掐断连接，前端根本收不到 `onclose`（半开连接）；必须通过应用层心跳快速发现假死并触发重连。
- 多人协同编辑如果用户 A 和用户 B 同时删改同一段文字，CRDT 是怎么保证结果一致的？ → CRDT 给每个插入的字符分配全局唯一且可全序比较的逻辑 ID（如 `(LamportTimestamp, clientId)`），删除仅打墓碑标记而非物理移除，使得所有操作满足**交换律、结合律和幂等律**，无论各端收到消息的先后顺序如何，最终收敛到完全相同的文档状态。

---

### 14. 数据可视化大屏适配方案

**答案要点：**
1. **需求澄清**：明确大屏投放硬件环境（固定 16:9 指挥中心大屏、超宽拼接屏 32:9、还是需同时兼容普通笔记本预览）、图表类型（ECharts/Canvas/WebGL/高德或 Mapbox 地图）、交互密度（纯展示大屏 vs 频繁点击下钻/表单筛选）及画质清晰度要求。
2. **整体架构/方案**：主流方案分为 **`scale` 等比缩放** 与 **`rem / vw + 响应式栅格`** 两大流派，对比如下：

| 方案 | 实现原理 | 优点 | 缺点与坑点 | 适用场景 |
| --- | --- | --- | --- | --- |
| **`transform: scale` 等比缩放** | 容器固定设计稿像素（如 `1920×1080`），监听 `resize` 动态计算 `scaleX`/`scaleY` 居中缩放 | 开发极快（1:1 还原设计稿 `px`）、字体与复杂图表比例绝不错乱 | 宽高比不一致时**两侧留黑边**（等比）或**画面拉伸变形**（不等比）；部分地图/图表 Tooltip 鼠标坐标会偏移；`scale` 放大超 1 时位图/字体可能发糊 | 绝大多数 16:9 监控大屏、领导汇报展厅大屏（**首选**） |
| **`vw/vh` + `rem` 弹性布局** | 根字号按视口宽度动态计算，配合 Flex/Grid 和百分比宽高的图表容器 | 严丝合缝铺满任意屏幕无留白、原生事件坐标完全准确、无缩放模糊 | 极端超宽/超窄屏易出现文字换行、图表挤压变形；ECharts 字号需手动随 `rem` 换算并监听 `resize` 重绘 | 兼顾多终端 PC/超宽屏且交互密集的 BI 看板 |

3. **关键实现细节**：
   - **`scale` 方案的留白与居中**：取 `scale = Math.min(window.innerWidth / designW, window.innerHeight / designH)` 保证完整展示且不畸变；外层容器设为与大屏一致的深色背景融合留白，内层绝对定位居中 `transform: translate(-50%, -50%) scale(${scale})`。
   - **解决 `scale` 导致的事件坐标偏移（高频必考坑）**：部分地图 SDK（如高德/百度地图）和早期 ECharts Tooltip 内部使用 `clientX / offsetX` 计算点击热区，父级被 `CSS scale(0.5)` 后鼠标点击位置与渲染位置错位 2 倍！解法有二：① 对地图/特定图表容器施加**反向缩放** `transform: scale(${1 / scale})` 并等比放大其逻辑宽高再调用 `chart.resize()`；② ECharts 5+ 可设置 `tooltip: { appendToBody: true }` 或使用 `zoom`（仅 Chromium 非标，不推荐跨浏览器）前需充分测试，首选反向缩放隔离地图层。
   - **防缩放模糊（高清屏/4K 大屏）**：Canvas/ECharts 渲染时结合 `window.devicePixelRatio`（或在放大场景提高渲染倍率 `devicePixelRatio: Math.max(dpr, scale)`），图标与装饰边框优先使用 **SVG 矢量图** 替代 PNG；避免给包含文字的大容器滥用 `will-change: transform` 导致浏览器缓存低分辨率纹理后拉伸发糊。
4. **边界与优化**：
   - **长时运行防内存泄漏（7×24 小时挂机）**：大屏往往常年不关机，务必在定时轮询更新图表数据时**复用同一个 ECharts 实例调用 `setOption`**（切忌销毁重建或重复 `echarts.init`）；定时清理旧的 DOM 动画与历史数据数组，避免 Chrome 标签页几小时后 OOM 崩溃。
   - **性能降级**：同屏 20+ 图表叠加炫酷 CSS 模糊（`backdrop-filter`）与粒子动画在低配大屏工控机上极易掉帧，应减少 `backdrop-filter` 面积、关闭非必要图表过渡动画、利用 WebGL（ECharts GL）承载十万级散点/飞线。

**代码：**
```ts
// 基于 ResizeObserver 的防抖大屏等比缩放控制器
export function mountScreenScaler(
  el: HTMLElement,
  designWidth = 1920,
  designHeight = 1080,
  onScaleChange?: (scale: number) => void
) {
  el.style.width = `${designWidth}px`;
  el.style.height = `${designHeight}px`;
  el.style.position = 'fixed';
  el.style.left = '50%';
  el.style.top = '50%';
  el.style.transformOrigin = 'center center';

  let rafId = 0;
  const update = () => {
    cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(() => {
      const scaleX = window.innerWidth / designWidth;
      const scaleY = window.innerHeight / designHeight;
      const scale = Math.min(scaleX, scaleY); // 等比无畸变
      el.style.transform = `translate(-50%, -50%) scale(${scale})`;
      onScaleChange?.(scale);
    });
  };

  update();
  window.addEventListener('resize', update);
  return () => {
    cancelAnimationFrame(rafId);
    window.removeEventListener('resize', update);
  };
}
```

**追问点：**
- 为什么不推荐直接用 CSS `zoom` 替代 `transform: scale`？ → `zoom` 虽然不会触发部分坐标偏移，但它在标准支持上历史差异大（Firefox 直到较新版本才补齐且细节行为与 Chromium 仍有差异），且改变 `zoom` 会触发整页布局重排（Reflow），性能不如合成层的 `transform: scale`。
- 超宽拼接屏（如 `5760×1080` 三联屏）怎么做适配？ → 直接按三联屏的真实比例（如 `5760×1080` 或 `3840×1080`）单独出设计稿作为 `designWidth`，按左/中/右三大功能区布局，再用 `scale` 等比适配，不要拿 `1920×1080` 强行铺三联屏。

---

### 15. 前端大数据量 Excel 导入导出优化

**答案要点：**
1. **需求澄清**：明确数据体量（1 万行 vs 10 万~50 万行）、格式需求（纯数据 CSV vs 带合并单元格/样式/公式的 `.xlsx`）、实时性及是否允许后端协作（**重要架构意识**：超 10 万行带复杂样式的报表首选「后端异步流式生成 + OSS 下载链接通知」，纯前端方案主要解决「离线/低后端改造成本/几万至十万级数据防页面卡死」问题）。
2. **整体架构/方案**：核心痛点是 **JS 单线程解析/构建大文件阻塞 UI（页面假死）** 与 **全量驻留内存引发 OOM**，解法为 **「Web Worker 线程卸载 + 分块流式读写 + 零拷贝 Transferable 传输」**：
   - **大数据量导入（解析 + 校验 + 入库）**：
     1. 主线程读取 `File` 对象，将 `ArrayBuffer` 通过 `postMessage(buf, [buf])`（Transferable 零拷贝转移所有权）传给 **Web Worker**。
     2. Worker 内使用 `SheetJS (xlsx)` / `ExcelJS`（或纯 CSV 使用 `PapaParse` 流式分块）解析数据，并同步在 Worker 内完成格式/必填/正则校验，避免把数万条原始对象频繁跨线程结构化克隆。
     3. Worker 按批次（如每 2000 条）发回预览数据与进度百分比；展示错误明细时主线程用**虚拟列表**渲染，上传入库按分片批量提交后端（或直接上传原文件交由后端解析）。
   - **大数据量导出（拉取 + 构建 + 流式落盘）**：
     1. 若数据在服务端：分页并发（或流式接口）拉取数据至 Worker；若已有前端内存数据，直接交由 Worker 组装。
     2. **纯数据优先导出 CSV**（写入 UTF-8 BOM `\uFEFF` 解决 Windows Excel 打开中文乱码，体积小、速度比 `.xlsx` 快一个数量级）；必须 `.xlsx` 且带样式时在 Worker 中使用 `ExcelJS` 分片写入。
     3. **流式下载防内存爆掉**：常规 `Blob + URL.createObjectURL` 需在内存拼出完整文件；超大数据量可利用 **File System Access API**（`window.showSaveFilePicker` 创建 `FileSystemWritableFileStream`，Chromium 原生支持边生成边写盘，内存占用恒定极低）或 `StreamSaver.js`（Service Worker 拦截模拟流式响应），不支持时优雅降级为分段 Blob 下载。
3. **关键实现细节**：
   - **Excel 导出经典业务坑处理**：
     - 长数字（身份证号、银行卡号、订单号 > 15 位）会被 Excel 转成科学计数法并丢失精度 → 单元格显式设为文本类型（`.xlsx` 设 `t: 's'`，CSV 加 `\t` 前缀或 `="12345..."`）。
     - **CSV 公式注入（CSV Injection 安全隐患）**：用户输入的字段若以 `=`、`+`、`-`、`@` 开头，导出后在 Excel 打开可能执行恶意公式 → 导出前对这些前缀字符转义（前置单引号 `'`）。
     - 及时释放 `URL.revokeObjectURL(url)` 防止大 Blob 长期滞留内存。
4. **边界与优化**：
   - **导入导出进度与可取消**：Worker 内维护取消标志位，用户在长时间导出中途点取消时立即终止 `worker.terminate()` 并释放内存。
   - **超大数据量（> 20 万行）架构分界线**：主动向面试官说明**何时不该在前端硬扛**——浏览器单 Tab 内存上限通常在 1~4GB，前端导出 50 万行 `.xlsx` 的 XML 压缩极易 OOM；此时应改为「前端提交异步导出任务 → 后端流式查库写临时文件上传 OSS → 站内信/WS 通知用户下载中心取件」。

**代码：**
```ts
// 导出 Worker（export.worker.ts）：分块生成带 UTF-8 BOM 的 CSV（防公式注入与中文乱码）
const escapeCsvCell = (val: unknown): string => {
  let str = val == null ? '' : String(val);
  // 防 CSV 公式注入（=, +, -, @）
  if (/^[=+\-@]/.test(str)) str = `'${str}`;
  if (/[",\n\r]/.test(str)) str = `"${str.replace(/"/g, '""')}"`;
  return str;
};

self.onmessage = (e: MessageEvent<{ headers: string[]; rows: Record<string, unknown>[] }>) => {
  const { headers, rows } = e.data;
  const chunks: string[] = ['\uFEFF' + headers.map(escapeCsvCell).join(',') + '\n'];
  const CHUNK_SIZE = 5000;

  for (let i = 0; i < rows.length; i += CHUNK_SIZE) {
    const end = Math.min(i + CHUNK_SIZE, rows.length);
    let block = '';
    for (let j = i; j < end; j++) {
      block += headers.map((h) => escapeCsvCell(rows[j][h])).join(',') + '\n';
    }
    chunks.push(block);
    self.postMessage({ type: 'progress', percent: Math.round((end / rows.length) * 100) });
  }

  const blob = new Blob(chunks, { type: 'text/csv;charset=utf-8;' });
  self.postMessage({ type: 'done', blob });
};
```

**追问点：**
- 为什么把 `ArrayBuffer` 传给 Worker 时要用 Transferable（第二个参数 `[buf]`）？ → 默认 `postMessage` 会执行结构化克隆（Structured Clone），100MB 的文件会在内存里复制出第二份 100MB 并阻塞主线程数百毫秒；使用 Transferable 直接转移底层内存所有权，耗时几乎为 0ms（转移后主线程原 buffer 变为 detached 不可再读）。
- 如果产品坚持要导出 50 万行带样式的 `.xlsx`，你如何说服技术方案走后端异步导出？ → 从用户稳定性与成本两方面量化：50 万行 `.xlsx` 仅 XML DOM 展开在浏览器内就会突破 GB 级内存直接导致低配电脑 Tab 崩溃，且中途关页即失败；走后端流式库（如 EasyExcel / streaming ExcelJS）+ OSS 异步下载中心，既不卡界面又支持断点续传与历史下载记录复用。

---

## 本模块速记清单

1. **系统设计万能答题四步法**：先**需求澄清**（规模、约束、安全边界），再画**整体架构**，深挖 2~3 个**关键细节/算法**，最后补齐**异常边界与扩展优化**。
2. **大文件上传四件套**：`File.slice` 分片 + Web Worker 增量/抽样 Hash 秒传校验 + 并发池（4~6 路）与指数退避重试 + `AbortController` 暂停/服务端合并。
3. **前端权限与安全底线**：菜单/动态路由/按钮/接口 401-403 四层体验控制，记住刷新防白屏、登出清路由，**安全鉴权与敏感脱敏永远由后端兜底**。
4. **请求层核心三大难题**：双 Token 无感刷新靠**锁 + Pending 队列**（多 Tab 用 Web Locks/BroadcastChannel），竞态靠 **`AbortController` / 请求序号**，重试仅限**幂等请求**。
5. **长列表与大表单性能本质**：把 `O(N)` 的全量 DOM 与全量状态更新压成 **`O(可视区)` 虚拟渲染 + `O(log N)` 二分/树状数组定位 + `O(1)` 字段级原子订阅**。
6. **埋点监控三原则**：采集插件化（`IntersectionObserver` 曝光 + `PerformanceObserver` 性能 + 全局异常捕获）、上报队列攒批 + `visibilitychange` 时 `sendBeacon`、SDK 自身严防报错死循环。
7. **换肤与国际化核心**：三层 Design Token + CSS 变量（暗黑模式 `<head>` 同步脚本防 FOUC + `color-scheme`）；国际化靠原生 `Intl` API、语言包按需加载与 CSS 逻辑属性适配 RTL。
8. **实时与灰度可靠机制**：扫码登录用 FSM 状态机 + SSE + 一次性 `ticket` 换凭证；长连接靠应用层心跳 + 抖动重连 + `seq` 排序去重；灰度发布靠网关一致哈希分流与 Feature Flag 归因。
9. **大数据量前端边界意识**：大屏 `scale` 注意反向缩放解坐标偏移与长时挂机防内存泄漏；大数据 Excel 靠 Web Worker + Transferable + 流式写盘，超十万行复杂导出果断协同后端异步化。
