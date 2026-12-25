# React 面试题库（React 18 / 19）

本模块聚焦中高级前端面试中的 React 核心原理与工程实践，重点覆盖 Fiber 架构、Hooks 底层机制、React 18 并发渲染、React 19 新特性、React Compiler、RSC、状态管理选型、性能优化以及与 Vue 3.5 的深度对比。

**目录**

- **一、核心架构与渲染原理**
  - 1. JSX 的本质是什么？`React.createElement` 与 `react/jsx-runtime` 有什么区别？虚拟 DOM 的价值是什么？
  - ★ 2. 什么是 Fiber 架构？为什么需要 Fiber？双缓存机制与节点结构如何设计？
  - ★ 3. React 的 Render 阶段与 Commit 阶段分别做什么？为什么 Commit 阶段不可中断？
  - ★ 4. React Scheduler 调度器如何实现时间切片？为什么用 `MessageChannel`？Lane 优先级模型是什么？
  - ★ 5. React Diff 算法的三大策略是什么？单节点与多节点 Diff 流程及 `key` 的作用？
  - 6. React 合成事件（SyntheticEvent）原理是什么？React 17+ 为何将委托从 `document` 改为 `root`？
  - 7. 什么是受控组件与非受控组件？各自适用什么场景？
- **二、Hooks 原理与实战进阶**
  - ★ 8. Hooks 的底层原理是什么？为什么不能写在条件判断或循环中？
  - ★ 9. `useState` 的更新是同步还是异步？React 18 自动批处理与 `flushSync` 是什么？
  - ★ 10. `useEffect`、`useLayoutEffect` 与 `useInsertionEffect` 的执行时机与场景区别？
  - ★ 11. 什么是 Hooks 闭包陷阱（Stale Closure）？如何产生以及有哪些解决方案？
  - 12. `useRef` 的两种常见用法是什么？为何修改 `.current` 不触发重渲染？
  - ★ 13. `React.memo`、`useMemo`、`useCallback` 的原理、正确使用时机与误用代价？
  - 14. `useContext` 有什么性能隐患？有哪些优化方案？
  - 15. `useReducer` 与 `useState` 如何对比选择？如何结合有限状态机实践？
  - 16. 如何设计高质量自定义 Hook？手写 `useDebounce` 与 `useRequest` 核心代码。
  - 17. 类组件生命周期与 Hooks 的映射关系？为何废弃 `componentWillMount` 等生命周期？
  - 18. 错误边界（ErrorBoundary）的原理与局限是什么？如何兜底捕获异步与事件错误？
- **三、React 18 并发特性与 React 19 新特性**
  - ★ 19. React 18 并发渲染的核心思想是什么？`useTransition` 与 `useDeferredValue` 有什么区别？
  - 20. `Suspense` 的底层工作原理是什么？如何与代码分割和异步数据配合？
  - 21. `<StrictMode>` 在开发模式下为何触发双调用？有什么工程价值？
  - ★ 22. React 19 Actions 是什么？`useActionState`、`useFormStatus`、`useOptimistic` 如何协作？
  - 23. React 19 的 `use()` API 有什么能力？它与传统 Hooks 有何本质区别？
  - 24. React 19 还有哪些重要改进（`ref` 作为 prop、`<Context>` 直出 Provider、Document Metadata）？
  - 25. React Compiler（原 React Forget）的原理与意义是什么？它会彻底取代手动 memo 吗？
  - ★ 26. 什么是 RSC（React Server Components）？它与 SSR 有何区别？`'use client'` 边界如何划分？
- **四、状态管理、路由与生态选型**
  - ★ 27. React 状态管理方案如何选型？Redux Toolkit vs Zustand vs Jotai vs TanStack Query 对比。
  - 28. Zustand 与 Jotai 的底层原理简析：如何做到细粒度订阅与免 Provider？
  - 29. React Router v6 / v7 核心原理是什么？如何实现路由懒加载与权限鉴权？
  - 30. 为什么 TanStack Query（React Query）被称为“服务端状态管理”？解决了哪些痛点？
- **五、性能优化与框架深度对比**
  - ★ 31. React 性能优化全景清单：如何系统性地定位与解决性能瓶颈？
  - 32. 什么是“状态下移”与“内容提升（渲染下放）”？为何不用 `React.memo` 也能避免重渲染？
  - 33. React 长列表如何优化？虚拟列表（Virtual List）的核心实现原理是什么？
  - 34. 如何排查 React 性能瓶颈与内存泄漏（Profiler、DevTools、Effect 清理）？
  - ★ 35. Vue 3.5 vs React 18/19 深度对比：原理、心智模型与技术选型。
- **本模块速记清单**

---

## 一、核心架构与渲染原理

### 1. JSX 的本质是什么？`React.createElement` 与 `react/jsx-runtime` 有什么区别？虚拟 DOM 的价值是什么？

**答案要点：**
1. **JSX 本质**：JSX 是 JavaScript 的语法糖，浏览器无法直接识别，需经 Babel / SWC / TypeScript 等编译器转译为创建 React Element（普通 JS 对象，即 Virtual DOM 节点）的函数调用。
2. **Classic Runtime vs Automatic Runtime（React 17+）**：

| 维度 | Classic (`React.createElement`) | Automatic (`react/jsx-runtime`) |
| --- | --- | --- |
| 是否需要手动 `import React` | 需要，否则运行时报 `React is not defined` | 不需要，编译器自动注入 `import { jsx as _jsx } from 'react/jsx-runtime'` |
| 子节点传递方式 | 作为第三及后续可变参数传入 | 直接放在 `props.children` 中（多子节点使用 `jsxs`） |
| `key` 的处理 | 混在 `props` 对象里再剥离 | 作为独立第三参数传入，减少对象拷贝与属性遍历开销 |
| 产物与性能 | 存在 `defaultProps` 等动态查找开销 | 更利于 Tree-shaking，避免不必要的 props 克隆 |

3. **React Element 结构**：核心字段包含 `$$typeof: Symbol.for('react.transitional.element')`（React 19 更新自 `react.element`，用于防御 JSON 注入 XSS 攻击）、`type`、`key`、`props`。
4. **虚拟 DOM 的核心价值**：
   - **并非“比手写原生 DOM 更快”**，而是提供一种**声明式开发范式**下的**性能下限保障**——开发者只关注 `UI = f(state)`，无需手动维护繁琐的 DOM 变更状态。
   - **跨平台抽象能力**：Virtual DOM 是平台无关的 JS 对象树，配合不同 Renderer（`react-dom`、`react-native`、`react-three-fiber`）可渲染到 Web、原生 App、Canvas、终端等环境。
   - **批量与增量更新**：配合 Fiber 与 Diff 算法合并多次状态更新，最小化真实 DOM 操作。

**代码：**
```jsx
// 源码
const el = <div className="box" key="k1"><span>Hello</span></div>;

// React 17+ Automatic Runtime 编译结果
import { jsx as _jsx } from 'react/jsx-runtime';
const el = _jsx('div', {
  className: 'box',
  children: _jsx('span', { children: 'Hello' }),
}, 'k1');
```

**追问点：**
- 为什么 `$$typeof` 要用 `Symbol`？ → 因为 JSON 不支持 `Symbol`，如果服务端接口返回恶意 JSON 对象伪造 React Element，React 校验 `$$typeof` 失败就会拒绝渲染，从而防止 XSS。
- 虚拟 DOM 和 Fiber 节点是一回事吗？ → 不是。React Element（VDOM）是每次 render 重新创建的轻量不可变描述对象；Fiber 是常驻内存、承载状态（`memoizedState`）、副作用（`flags`）与调度信息的链表工作单元。

---

### ★ 2. 什么是 Fiber 架构？为什么需要 Fiber？双缓存机制与节点结构如何设计？

**答案要点：**
1. **为什么需要 Fiber（React 15 Stack Reconciler 的痛点）**：
   - React 15 采用**递归遍历**虚拟 DOM 树执行调和（Reconciliation），一旦开始就必须同步执行完，期间 JS 长期占用主线程（超过 16.6ms），导致浏览器无法响应用户输入和绘制动画，出现明显卡顿掉帧。
   - Fiber（纤程）的本质是将同步递归树遍历改造成**基于链表的可中断、可恢复、带优先级的异步增量渲染架构**。
2. **Fiber 节点的核心结构（三指针静态树 + 动态工作信息）**：
   - **树形链表指针**：`return`（指向父 Fiber）、`child`（指向第一个子 Fiber）、`sibling`（指向下一个兄弟 Fiber）。凭借这三个指针，遍历只需维护当前指针 `workInProgress`，中断后能原地恢复，无需依赖 JS 调用栈。
   - **状态与副作用**：`memoizedState`（Hooks 链表或类组件 state）、`memoizedProps`、`updateQueue`（更新队列）、`flags` / `subtreeFlags`（React 18+ 取代旧版 `effectList` 链表，用位掩码标记增删改等副作用）。
   - **优先级与双缓存**：`lanes` / `childLanes`（优先级位掩码）、`alternate`（指向另一棵树的对应 Fiber）。
3. **双缓存机制（Double Buffering）**：
   - 内存中最多同时存在两棵 Fiber 树：**`current` 树**（当前屏幕已渲染内容）和 **`workInProgress` 树**（正在后台构建的新树），两棵树对应节点通过 `alternate` 互相指向以便复用对象、减少 GC。
   - 整个 Render 阶段都在 `workInProgress` 树上操作，完全不影响当前视图；当 Commit 阶段执行完 DOM 变更后，只需将 `FiberRootNode.current = finishedWork`，一次性切换指针即完成视图切换，避免页面闪烁或半成品状态。

**代码：**
```ts
// 简化的 Fiber 节点核心结构
interface FiberNode {
  tag: WorkTag;               // FunctionComponent / HostComponent / ...
  type: any;                  // 函数组件本身 或 'div' 等原生标签
  key: string | null;
  stateNode: any;             // 真实 DOM 节点 或 类组件实例

  // 链表树结构（支撑可中断遍历）
  return: FiberNode | null;   // 父节点
  child: FiberNode | null;    // 第一个子节点
  sibling: FiberNode | null;  // 下一个兄弟节点

  // 状态与副作用
  memoizedProps: any;
  memoizedState: any;         // 函数组件中指向第一个 Hook 节点
  flags: number;              // 二进制位掩码：Placement / Update / Deletion
  subtreeFlags: number;       // 子树副作用聚合，用于 Commit 阶段剪枝

  // 双缓存与优先级
  alternate: FiberNode | null;
  lanes: number;
  childLanes: number;
}
```

**追问点：**
- 为什么 React 18 把 `effectList` 链表改成了 `subtreeFlags`？ → `subtreeFlags` 通过位运算在归阶段（`completeWork`）向上冒泡，与 Suspense、Offscreen 等需要跳过或重放子树的并发特性兼容性更好，且避免了维护复杂链表的指针开销。
- Fiber 节点什么时候被复用？ → 下一次更新构建 `workInProgress` 树时，直接取 `current.alternate` 复用旧的 Fiber 内存对象并重置属性，最多保留两代树以控制内存。

---

### ★ 3. React 的 Render 阶段与 Commit 阶段分别做什么？为什么 Commit 阶段不可中断？

**答案要点：**
1. **整体渲染流水线**：触发更新（Trigger）→ 调度（Schedule）→ 调和渲染（Render，可中断）→ 提交（Commit，不可中断）。
2. **Render 阶段（Reconciliation，纯计算、可中断）**：
   - 以深度优先遍历（DFS）方式构建 `workInProgress` Fiber 树，分为两个子过程：
     - **递阶段（`beginWork`）**：从根节点向下执行组件函数 / `render()`，计算新状态与子 React Element，通过 Diff 生成子 Fiber，并打上 `Placement` / `Deletion` 等 `flags`。
     - **归阶段（`completeWork`）**：到达叶子节点后向上回溯，为新 HostComponent 创建离屏 DOM 节点、绑定属性、收集更新 props，并将子节点的 `flags` 与 `subtreeFlags` 按位或冒泡到父节点。
   - 并发模式下每处理完一个 Fiber 单元，就会检查 `shouldYield()`，若当前时间片用尽或有更高优先级任务（如用户输入），则让出主线程。
3. **Commit 阶段（同步执行、不可中断）**：
   - 遍历含有 `subtreeFlags` 的子树，分为三个严格有序的子阶段：
     1. **BeforeMutation 阶段**：DOM 尚未变更，执行类组件 `getSnapshotBeforeUpdate`、调度异步 `useEffect`（推入 Scheduler 异步刷新）。
     2. **Mutation 阶段**：真正操作真实 DOM（插入、更新属性、删除节点）、卸载旧 `ref`、同步执行 `useLayoutEffect` 的上一次清理函数（React 18+ 移至此处以保证清理时机一致）。
     3. *(此时切换 `root.current = finishedWork`，新树正式生效)*
     4. **Layout 阶段**：DOM 已更新完成，绑定新 `ref`，**同步执行** `useLayoutEffect` 回调及类组件 `componentDidMount` / `componentDidUpdate`。
   - Commit 结束后，浏览器完成绘制（Paint），随后异步执行之前调度的 `useEffect` 清理与回调。
4. **为什么 Commit 阶段不可中断**：
   - Commit 阶段直接操作真实 DOM。如果中途暂停并让浏览器绘制，用户会看到**撕裂、残缺的半成品 UI**（例如列表删了一半、样式改了一半），同时 `ref`、DOM 测量与 `useLayoutEffect` 依赖一致的 DOM 快照，因此必须同步原子化完成。

**追问点：**
- Render 阶段既然可能被打断并重新执行，对开发者写代码有什么约束？ → 组件渲染函数（函数体、`useMemo` 工厂函数、`useState` 初始化与 updater）必须保持**纯函数**，不能在渲染期间产生副作用（如发请求、直接修改外部变量、操作 DOM），否则会因重渲染或废弃渲染引发难以排查的 Bug。
- `useInsertionEffect` 在 Commit 的哪个位置执行？ → 在 Mutation 阶段 DOM 变更之前（专门用于 CSS-in-JS 库动态注入 `<style>` 标签，避免 Layout 阶段读取样式触发二次重排）。

---

### ★ 4. React Scheduler 调度器如何实现时间切片？为什么用 `MessageChannel`？Lane 优先级模型是什么？

**答案要点：**
1. **时间切片（Time Slicing）原理**：
   - 浏览器每帧约 16.6ms（60Hz），Scheduler 将一次长 Render 拆分为多个默认 **5ms**（`frameYieldMs = 5`）的小时间片。
   - 在 `workLoopConcurrent` 循环中，每完成一个 Fiber 节点就调用 `shouldYieldToHost()` 检查是否超过 5ms（或是否有更高优先级输入 `navigator.scheduling.isInputPending`）；若超时则暂停循环，向浏览器归还主线程执行渲染和事件响应，并预约下一个宏任务继续执行。
2. **为什么选择 `MessageChannel` 实现宏任务调度（而不用 `rAF` / `setTimeout` / 微任务）**：

| 候选 API | 不选用的核心原因 |
| --- | --- |
| 微任务 (`Promise` / `queueMicrotask`) | 微任务会在当前事件循环渲染前清空，若持续推入微任务会彻底阻塞浏览器绘制（Paint）和用户交互 |
| `requestAnimationFrame` (rAF) | 执行时机与屏幕刷新率强绑定，不同设备频率不一致，且在标签页后台时停止触发，无法充分利用帧内剩余空闲时间 |
| `requestIdleCallback` (rIC) | 浏览器兼容性差（Safari 长期缺失或支持弱），且触发频率不稳定（约 20Hz），无法满足 React 响应性要求 |
| `setTimeout(fn, 0)` | 浏览器规范规定嵌套深度 ≥ 5 层时会强制施加 **4ms 最小延迟**，平白浪费每帧 16.6ms 中宝贵的 4ms |
| **`MessageChannel`** | 属于**宏任务**，无 4ms 嵌套钳制延迟，且在浏览器绘制之后触发，兼容所有现代浏览器（仅在不支持的环境降级到 `setImmediate` 或 `setTimeout`） |

3. **Lane 优先级模型（React 17+ 取代 `expirationTime`）**：
   - 用一个 **31 位二进制位掩码（bitmask）** 表示不同优先级的“车道”，数值越小优先级越高：
     - `SyncLane`（同步：离散点击事件、`flushSync`）
     - `InputContinuousLane`（连续输入：滚动、拖拽）
     - `DefaultLane`（普通更新：网络请求回调、`setTimeout`）
     - `TransitionLanes`（16 条并发过渡车道：`startTransition`、`useDeferredValue`）
     - `IdleLane`（空闲任务）
   - **相比 `expirationTime` 的优势**：
     - 支持**批处理与位运算表达集合**：用按位或 `|` 合并多个优先级，按位与 `&` 判断交集，O(1) 完成优先级计算。
     - 支持**任务饥饿防饿死机制（Starvation Prevention）**：低优先级任务长期被高优先级打断并超过过期时间后，会被强制标记为过期并提升至同步执行。
     - 将 **IO / 并发优先级** 与 **CPU 渲染优先级** 解耦，天然适配 Suspense 与 Transition。

**代码：**
```js
// MessageChannel 实现零延迟宏任务调度的核心思路
const channel = new MessageChannel();
const port = channel.port2;
channel.port1.onmessage = performWorkUntilDeadline;

function schedulePerformWorkUntilDeadline() {
  port.postMessage(null); // 触发宏任务，不阻塞本帧渲染，无 4ms 嵌套限制
}
```

**追问点：**
- 为什么默认切片是 5ms 而不是 16.6ms？ → 浏览器一帧除了执行 JS，还需要留出时间给样式计算、布局（Layout）、绘制（Paint）以及响应突发输入，同时高刷屏（120Hz）每帧只有 8.3ms，5ms 能在吞吐量与响应延迟之间取得最佳平衡。
- Scheduler 是如何管理任务队列的？ → 内部维护两个**最小堆**（`taskQueue` 存放已就绪任务，按 `expirationTime` 排序；`timerQueue` 存放延时任务，按 `startTime` 排序），每次以 O(1) 取出最紧急任务执行。

---

### ★ 5. React Diff 算法的三大策略是什么？单节点与多节点 Diff 流程及 `key` 的作用？

**答案要点：**
1. **三大启发式策略（将传统树 Diff 的 $O(n^3)$ 降至 $O(n)$）**：
   - **Tree Diff（同层比较）**：只对同一层级节点进行比较，不跨层级移动复用；若节点跨层级移动，直接销毁旧节点并在新位置重建。
   - **Component Diff（类型比较）**：不同 `type` 的组件或元素（如 `div` 变 `p`、`<A>` 变 `<B>`），直接销毁整棵旧子树并重新挂载，不再深入比较子节点。
   - **Element Diff（Key 标识）**：同层列表节点通过唯一 `key` 建立身份映射，实现节点复用与最小化移动。
2. **单节点 Diff 流程（`reconcileSingleElement`）**：
   - 遍历同层旧 Fiber 链表，先比 `key`：
     - `key` 相同且 `type` 相同：复用该 Fiber（调用 `useFiber`），并把剩余旧兄弟节点标记为 `Deletion`。
     - `key` 相同但 `type` 不同：说明同位置已替换，将当前及剩余所有旧节点全部标记 `Deletion`，新建 Fiber。
     - `key` 不同：仅将当前旧节点标记 `Deletion`，继续向后查找匹配的兄弟节点。
3. **多节点 Diff 流程（`reconcileChildrenArray`，两轮遍历）**：
   - **第一轮遍历（处理头部更新与常见不变场景）**：同时从索引 0 开始同步遍历新数组和旧 Fiber 链表。只要 `key` 相同就尝试复用（`type` 相同复用，不同则新建并删旧）；一旦遇到**`key` 不同**立即跳出第一轮。
   - **第一轮结束的快速路径**：若新数组遍历完，删除剩余旧节点；若旧链表遍历完，将剩余新元素全部新建插入。
   - **第二轮遍历（处理节点移动/乱序）**：将剩余未处理的旧 Fiber 存入 `Map<key | index, Fiber>`，维护一个变量 `lastPlacedIndex`（记录已复用节点在旧链表中的最大索引）：
     - 遍历剩余新元素，从 `Map` 中查找可复用的旧 Fiber：
       - 若旧索引 `oldIndex >= lastPlacedIndex`：**不移动**，更新 `lastPlacedIndex = oldIndex`。
       - 若 `oldIndex < lastPlacedIndex`：说明该节点原本在前面、现在跑到了后面，标记 **`Placement` 向右移动**。
     - 最后删除 `Map` 中所有未被复用的残留旧 Fiber。
4. **`key` 的核心作用与为什么不建议用 `index`**：
   - `key` 是 React 识别同层节点**唯一身份**的依据，决定 Fiber 节点及关联的 DOM / 组件状态能否被正确复用。
   - 当列表存在**头部插入、删除、排序**操作时，使用 `index` 会导致所有后续项的 `key` 发生错位：不仅使原本可复用的节点全部重新渲染，更严重的是会造成**非受控输入框内容、内部 `useState` 状态错乱挂到错误数据行上**。仅在**纯静态、永不重排增删**的列表中使用 `index` 才安全。

**追问点：**
- React 为什么不像 Vue 3 那样使用双端 Diff + 最长递增子序列（LIS）？ → 因为 React 的旧节点结构是**单向链表（Fiber 只有 `sibling` 没有 `prev` 指针）**，无法高效从尾部向前遍历，因此采用了单向两轮遍历 + `lastPlacedIndex` 算法。极端情况下把最后一个节点移到最前面（`[A,B,C,D]` → `[D,A,B,C]`），React 会保持 `D` 不动而把 `A,B,C` 依次向右移动（3 次移动而非 1 次），工程上尽量避免频繁尾部提前操作。
- 把 `key` 设成 `Math.random()` 会发生什么？ → 每次渲染 `key` 都变化，React 会认为旧节点被销毁、新节点是全新元素，导致组件不断卸载重建、状态丢失、输入框失焦以及严重的性能退化。

---

### 6. React 合成事件（SyntheticEvent）原理是什么？React 17+ 为何将委托从 `document` 改为 `root`？

**答案要点：**
1. **合成事件（SyntheticEvent）是什么**：
   - React 对浏览器原生 DOM 事件的跨浏览器封装对象，抹平了不同浏览器事件 API 差异，提供统一的属性（如 `stopPropagation()`、`preventDefault()`），并通过 `e.nativeEvent` 暴露底层原生事件。
   - React 17 起**移除了事件池（Event Pooling）机制**，不再需要调用 `e.persist()` 即可在异步回调中安全访问事件对象。
2. **事件委托与调度流程**：
   - React 不会在每个真实 DOM 节点上绑定原生事件，而是在应用挂载时，在容器节点上统一注册绝大多数原生事件的**捕获阶段与冒泡阶段**监听器。
   - 当原生事件触发并流经容器时，React 根据 `e.target` 找到对应的 Fiber 节点，沿 `return` 指针向上收集整条路径上的事件回调（捕获阶段倒序、冒泡阶段正序），构造 `SyntheticEvent` 并按顺序派发执行，同时根据事件类型（离散点击 vs 连续滚动）分配对应的 Lane 优先级。
3. **React 17+ 将委托节点从 `document` 改为 `root` 容器的原因**：
   - **支持多版本 React 共存（微前端场景）**：若页面同时存在 React 16 和 React 18 应用，全部挂在 `document` 上时，一个子应用调用 `e.stopPropagation()` 无法阻止事件冒泡到 `document` 上触发另一个子应用的监听器，容易引发冲突。
   - **与原生 DOM 事件冒泡行为更一致**：此前在子组件原生事件调用 `e.stopPropagation()` 时，若外部用 `document.addEventListener` 监听（如关闭弹窗的点击外部逻辑），合成事件里的 `stopPropagation()` 根本阻止不了已经冒泡到 `document` 的原生监听器；改为挂在 `root` 后，合成事件的 `stopPropagation()` 会真实阻止事件继续冒泡到 `document`。
   - **兼容 Shadow DOM 与嵌套挂载场景**。

**追问点：**
- 合成事件与原生事件混用时，执行顺序是什么（React 17+）？ → 原生捕获（document → root → target） → **React 合成捕获**（挂载在 root 捕获阶段，先于 target 原生事件！） → target 原生事件 → 原生冒泡（target → root） → **React 合成冒泡**（在 root 冒泡阶段触发） → document 原生冒泡。
- 有哪些事件无法冒泡、不在 `root` 上统一委托？ → 如 `scroll`（不冒泡，但 React 17+ 对 `onScroll` 也做了特殊不冒泡处理）、媒体事件（`play`/`pause`）等直接绑定在对应 DOM 元素上，或通过捕获阶段模拟委托（如 `focus`/`blur` 通过 `focusin`/`focusout` 实现）。

---

### 7. 什么是受控组件与非受控组件？各自适用什么场景？

**答案要点：**
1. **核心区别在于表单数据的“单一数据源（Single Source of Truth）”归谁管理**：

| 对比维度 | 受控组件（Controlled） | 非受控组件（Uncontrolled） |
| --- | --- | --- |
| 数据来源 | 由 React 的 `state` 控制，通过 `value` + `onChange` 双向驱动 | 由 DOM 自身内部状态维护，通过 `ref` 或提交时的 `FormData` 读取 |
| 默认值属性 | `value` / `checked` | `defaultValue` / `defaultChecked` |
| 渲染开销 | 每次输入都会 `setState` 触发组件重渲染 | 输入过程不触发 React 重渲染，性能开销极低 |
| 实时校验与联动 | 极易实现（即时格式化、禁用提交按钮、字段联动） | 较难做实时输入限制 |

2. **适用场景与现代实践**：
   - **受控组件**：需要实时校验、输入格式化（如手机号/金额掩码）、多字段动态联动、条件禁用按钮的复杂表单。
   - **非受控组件**：`<input type="file" />`（浏览器安全限制，只能是非受控）、大型高频输入表单（配合 **React Hook Form** 以非受控为主减少重渲染）、简单登录/搜索框（配合 **React 19 Form Actions** 与 `FormData` 原生读取）。
3. **常见坑点**：切勿让一个表单元素在受控与非受控之间切换（例如初始 `value={undefined}` 后来变为字符串），React 会发出 warning，受控表单初始值应设为 `''` 或明确默认值。

**代码：**
```jsx
// 受控组件
function ControlledInput() {
  const [text, setText] = useState('');
  return <input value={text} onChange={(e) => setText(e.target.value.trim())} />;
}

// 非受控组件（结合 React 19 FormData 或 ref）
function UncontrolledForm() {
  const handleSubmit = (e) => {
    e.preventDefault();
    const formData = new FormData(e.currentTarget);
    console.log(formData.get('username'));
  };
  return (
    <form onSubmit={handleSubmit}>
      <input name="username" defaultValue="Alice" />
      <button type="submit">提交</button>
    </form>
  );
}
```

**追问点：**
- 如何设计一个同时支持受控和非受控的通用组件（如 Ant Design 的 `Input`）？ → 同时接收 `value`、`defaultValue` 和 `onChange`。通过判断 `props.value !== undefined` 决定当前是受控还是非受控模式；内部维护一份 `innerValue` state，读取值时受控取 `props.value`、非受控取 `innerValue`，变更时始终调用 `onChange`，非受控时同步更新 `innerValue`（即 `useControllableValue` 模式）。

---

## 二、Hooks 原理与实战进阶

### ★ 8. Hooks 的底层原理是什么？为什么不能写在条件判断或循环中？

**答案要点：**
1. **底层数据结构（单向链表挂载在 `Fiber.memoizedState` 上）**：
   - 函数组件本身没有实例，它的所有 Hooks 状态都保存在对应 Fiber 节点的 `memoizedState` 字段中，以**单向链表**（`hook.next`）依次串联。
   - 每个 Hook 对象的核心结构包含：`memoizedState`（当前状态值 / effect 对象 / `[value, deps]`）、`baseState`、`baseQueue`、`queue`（环状单向链表存储待处理的 `Update`）、`next`（指向下一个 Hook）。
2. **Mount（首次渲染）与 Update（更新渲染）两套不同实现**：
   - React 内部通过全局 `ReactCurrentDispatcher` 在渲染前切换 dispatcher：
     - **Mount 阶段（`mountWorkInProgressHook`）**：每调用一个 Hook，就在链表尾部新建一个 Hook 节点，初始化状态并返回。
     - **Update 阶段（`updateWorkInProgressHook`）**：按照**严格的调用顺序**，通过指针 `currentHook` 沿着 `current.memoizedState` 链表逐个向后步进，克隆节点到 `workInProgress` 树，并消费 `queue` 中的更新队列计算新状态。
3. **为什么不能写在条件判断、循环或嵌套函数中**：
   - Hook 节点上**没有存储名称或 Key**，React 完全依赖**每次渲染时 Hook 的调用次序**来把代码中的第 `i` 次调用与链表中的第 `i` 个节点一一对应。
   - 如果某个 Hook 写在 `if` 条件里，上一次渲染执行了、下一次没执行，链表指针就会发生**错位（Shift）**：后面的 Hook 会读到前面 Hook 的 `memoizedState`（例如 `useEffect` 读到 `useState` 的值），导致状态错乱甚至直接报错崩溃。
4. **例外**：React 19 新增的 `use()` API 是唯一可以在条件语句和循环中调用的 Hook-like 原语（因为它不把状态挂载到 Hook 链表上）。

**代码：**
```ts
// React 内部 Hook 节点简化结构
interface Hook {
  memoizedState: any;        // useState存值, useEffect存effect对象, useMemo存[val, deps]
  baseState: any;
  baseQueue: Update | null;
  queue: UpdateQueue | null; // 环形链表，保存 pending updates
  next: Hook | null;         // 指向下一个 Hook，靠顺序对齐
}
```

**追问点：**
- 为什么 React 不用 `Map`（按变量名或 key 存储 Hook）来避免顺序限制？ → 首先 JS 无法在运行时自动获取解构后的局部变量名；其次若要求开发者手动传唯一 key，会导致自定义 Hook 组合复用时产生 key 命名冲突，破坏组合性。
- 多个 `setState` 的更新队列为什么用环形链表（`queue.pending` 指向最后一个节点）？ → 环形链表同时能在 $O(1)$ 时间访问队尾（插入新更新）和队头（`pending.next`，按顺序消费更新），无需额外维护头尾两个指针。

---

### ★ 9. `useState` 的更新是同步还是异步？React 18 自动批处理与 `flushSync` 是什么？

**答案要点：**
1. **本质结论**：`setState` 函数本身的调用是**同步**的（同步创建一个 Update 对象并推入 Fiber 的 `updateQueue`、触发调度），但它引发的状态生效与组件重渲染在 React 调度层面上默认是**异步批量（Batched）**的，因此在调用 `setState` 后的下一行直接读取 state 变量仍是旧快照（闭包值）。
2. **React 18 自动批处理（Automatic Batching）**：
   - **React 17 及之前**：仅在 React 合成事件处理函数和生命周期内部会自动合并多次 `setState`；在 `setTimeout`、`Promise.then`、原生 DOM 事件回调中不会批处理，每调一次 `setState` 就会触发一次完整重渲染。
   - **React 18+（使用 `createRoot`）**：无论更新发生在合成事件、`Promise`、`setTimeout` 还是原生事件中，React 都会利用**微任务队列（`queueMicrotask`）**合并同一事件循环内的多次状态更新，只执行一次重渲染，大幅减少无效渲染并避免中间半成品状态。
3. **如何退出批处理（`flushSync`）**：
   - 若确实需要在更新后立刻读取最新真实 DOM（例如向列表追加消息后立即滚到底部），可使用 `react-dom` 提供的 `flushSync(() => setState(...))`，它会强制 React 同步完成 Render 与 Commit 阶段。注意不要滥用，会破坏并发与批处理性能优势。
4. **性能优化点（Bailout 机制）**：
   - `useState` 使用 **`Object.is`** 对比新旧状态。如果新值与旧值相同，React 会直接跳过（Bailout）子树的重渲染（注意：如果当前组件已有待处理更新或首次相同，有时会多执行一次组件函数体以确认，但不会重渲染子组件也不触发 Commit）。

**代码：**
```jsx
import { useState } from 'react';
import { flushSync } from 'react-dom';

function BatchDemo() {
  const [count, setCount] = useState(0);
  const [flag, setFlag] = useState(false);

  const handleAsync = () => {
    setTimeout(() => {
      // React 18+ 自动批处理：下面两次更新合并为 1 次重渲染
      setCount((c) => c + 1);
      setFlag((f) => !f);
    }, 100);
  };

  const handleImmediate = () => {
    flushSync(() => setCount((c) => c + 1)); // 立即同步更新 DOM
    // 此处可通过 ref 读取更新后的 DOM，但当前作用域内的 count 仍是旧闭包值
  };

  return <button onClick={handleAsync}>{count} - {String(flag)}</button>;
}
```

**追问点：**
- 连续调用三次 `setCount(count + 1)` 和三次 `setCount(c => c + 1)` 结果有何不同？ → 前者三次传入的都是当前闭包里的同一个 `count + 1`，最终只加 1；后者将三个函数型 updater 放入队列依次基于前一个结果计算，最终加 3。
- `useState(() => heavyCompute())` 惰性初始化有什么用？ → 直接写 `useState(heavyCompute())` 每次重渲染都会执行 `heavyCompute()`（只是返回值被丢弃）；传入函数后，React 仅在组件首次挂载（Mount）时调用一次。

---

### ★ 10. `useEffect`、`useLayoutEffect` 与 `useInsertionEffect` 的执行时机与场景区别？

**答案要点：**
三者都用于处理副作用，核心差异在于**在 Commit 与浏览器绘制（Paint）流水线中的触发时机**以及**是否阻塞视觉渲染**：

| Hook | 触发时机 | 同步 / 异步 | 是否阻塞浏览器绘制 | 能否访问真实 DOM | 典型场景 |
| --- | --- | --- | --- | --- | --- |
| `useInsertionEffect` | Commit 的 **Mutation 阶段 DOM 变更之前** | 同步 | 阻塞 | **不能**（`ref` 未绑定，DOM 未更新） | CSS-in-JS 库动态注入 `<style>` 标签，避免样式后注入导致二次重排 |
| `useLayoutEffect` | Commit 的 **Layout 阶段**（DOM 已变更、浏览器 Paint 之前） | 同步 | 阻塞 | 能 | 测量 DOM 尺寸/位置并同步调整布局（如 Tooltip/Popover 定位防闪烁） |
| `useEffect` | 浏览器完成 **Paint 绘制之后**（由 Scheduler 异步调度） | 异步 | **不阻塞** | 能 | 数据请求、事件订阅、定时器、埋点日志等 95% 的业务副作用 |

1. **执行顺序（包含父子组件与清理函数）**：
   - 挂载/更新顺序：`useInsertionEffect`（子→父） → DOM 变更 → `useLayoutEffect`（子→父） → 浏览器绘制 → `useEffect`（子→父）。
   - 清理函数（Cleanup）时机：每次重新执行 Effect 前或组件卸载时，先执行上一次的 cleanup 函数（React 18+ 中 `useLayoutEffect` 的 cleanup 在 Mutation 阶段同步执行，`useEffect` 的 cleanup 在浏览器绘制后、新 `useEffect` 执行前异步执行）。
2. **SSR 避坑提示**：
   - `useLayoutEffect` 不会在服务端执行，在 SSR 场景下使用会报 warning，通常需判断 `typeof window !== 'undefined'` 或降级为 `useEffect`（或使用条件展示避免首屏依赖布局测量）。

**追问点：**
- 为什么绝大多数场景应首选 `useEffect` 而非 `useLayoutEffect`？ → `useLayoutEffect` 同步阻塞浏览器绘制，如果里面有耗时计算会直接推迟首帧显示并造成卡顿掉帧；只有明确出现“先渲染错位、下一帧闪跳修正”的视觉闪烁问题时，才应升级为 `useLayoutEffect`。
- `useEffect` 依赖数组是如何比较的？ → 逐项使用 `Object.is` 进行浅比较；因此如果依赖项是组件内每次新建的对象或函数，会导致 Effect 每次渲染都重复执行。

---

### ★ 11. 什么是 Hooks 闭包陷阱（Stale Closure）？如何产生以及有哪些解决方案？

**答案要点：**
1. **成因本质**：
   - 函数组件每次渲染都是一次独立的函数调用，都会生成当次渲染专属的词法作用域（快照），`state`、`props` 和内部定义的函数都捕获了**当次渲染时的常量值**。
   - 如果一个长期存活的回调（如 `setInterval`、原生 `addEventListener`、`Promise` 回调、防抖函数、或缺失依赖项的 `useEffect`/`useCallback`）在首次渲染时被创建且未随依赖更新，它内部引用的 `state` 就会永远停留在创建那一刻的旧值，这就是**闭包陷阱（过期闭包）**。
2. **四种主流解决方案**：
   - **方案一：补全依赖数组（最正统）**：开启 `eslint-plugin-react-hooks` 的 `exhaustive-deps` 规则，将使用的状态放入依赖数组，让 Effect 重新清理并订阅。
   - **方案二：函数式更新（推荐用于依赖前值的更新）**：使用 `setCount(prev => prev + 1)`，彻底消除回调对外部 `count` 变量的依赖。
   - **方案三：使用 `useRef` 保存最新值（逃生舱）**：将最新 state 或回调函数同步写入 `ref.current`，长期存活的监听器始终读取 `ref.current`，无需销毁重建定时器/WebSocket。
   - **方案四：使用 `useReducer` 或 `useEffectEvent`**：`dispatch` 引用永远稳定，状态计算转移到 `reducer` 内部；在 React 19.2+ / 实验性模式中也提供了 `useEffectEvent` 将非响应式事件逻辑从 Effect 依赖中抽离。

**代码：**
```jsx
function Counter() {
  const [count, setCount] = useState(0);
  const countRef = useRef(count);
  countRef.current = count; // 每次渲染同步最新值

  useEffect(() => {
    const timer = setInterval(() => {
      // ❌ 闭包陷阱：永远打印 0，且 setCount(count + 1) 永远设为 1
      // console.log(count);

      // ✅ 方案 A：函数式更新解决状态累加
      setCount((prev) => prev + 1);
      // ✅ 方案 B：通过 ref 读取最新值（不重置定时器）
      console.log('latest:', countRef.current);
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  return <div>{count}</div>;
}
```

**追问点：**
- 为什么把 `countRef.current = count` 直接写在渲染函数体里，在并发模式下存在隐患？ → 并发渲染时某次 Render 可能被高优先级任务打断并废弃，直接改 `ref.current` 会造成副作用污染（撕裂）；更严格的做法是在 `useLayoutEffect` 或 `useEffect` 中同步 `ref.current = count`（即经典的 `useLatest` 实现思路）。

---

### 12. `useRef` 的两种常见用法是什么？为何修改 `.current` 不会触发组件重渲染？

**答案要点：**
1. **两种常见用法**：
   - **持有真实 DOM 引用或子组件命令式句柄**：挂载到 `<input ref={inputRef} />` 管理焦点、滚动、媒体播放或测量尺寸；配合 `useImperativeHandle` 向父组件暴露受控方法。
   - **跨渲染周期保存可变数据（实例变量）**：存储定时器 ID、上一次的 props/state（`usePrevious`）、防抖实例、请求 AbortController、最新回调函数引用等不需要参与视图渲染的数据。
2. **为什么修改 `ref.current` 不会触发重渲染**：
   - `useRef(initialValue)` 在底层极其简单：首次渲染时在 Hook 节点的 `memoizedState` 上创建一个普通 JS 对象 `{ current: initialValue }`；后续每次更新都**直接返回同一个对象引用**。
   - `ref.current = newValue` 仅仅是一次普通的 JS 对象属性赋值操作，**没有调用 `scheduleUpdateOnFiber`**，既不会创建 Update 对象，也不会通知 React Scheduler 调度更新，因此完全不触发重渲染。
3. **使用注意事项**：
   - 不要在渲染期间（Render 阶段）读取或写入 `ref.current`（惰性初始化除外），否则会破坏组件的纯函数特性。

**追问点：**
- `useRef` 和在组件外部定义模块级 `let` 变量有什么区别？ → 模块级变量在同一个组件的**所有实例之间共享**，多个组件同时挂载会互相覆盖污染；`useRef` 挂载在各自独立的 Fiber 节点上，每个组件实例拥有完全隔离的一份引用，且随组件卸载被 GC 回收。
- 什么是回调 Ref（Callback Ref）？React 19 对它有什么增强？ → 传一个函数 `ref={(node) => { ... }}`，在 DOM 挂载和卸载时触发，适合需要感知节点动态出现/消失（如条件渲染测量尺寸）的场景；**React 19 支持回调 Ref 返回一个清理函数（cleanup function）**，卸载时自动执行清理，无需再判断 `node === null`。

---

### ★ 13. `React.memo`、`useMemo`、`useCallback` 的原理、正确使用时机与误用代价？

**答案要点：**
1. **三者核心原理对比**：

| API | 作用对象 | 底层缓存机制 | 对比方式 |
| --- | --- | --- | --- |
| `React.memo` | 高阶组件（包裹组件） | 缓存组件上一次渲染的 Fiber 结果；父组件重渲染时若新旧 props 相等则复用子树（Bailout） | 默认对 props 做**浅比较**（`Object.is` 逐属性对比），支持传第二参数自定义比较函数 |
| `useMemo` | **计算结果 / 对象引用** | 将 `[nextValue, deps]` 存在 `hook.memoizedState`，依赖不变则直接返回缓存值 | 对 `deps` 逐项 `Object.is` 比较 |
| `useCallback` | **函数引用** | 本质是 `useMemo(() => fn, deps)` 的语法糖，缓存函数本身而非执行结果 | 对 `deps` 逐项 `Object.is` 比较 |

2. **正确使用时机（记住两点）**：
   - **保持引用稳定性（最主要场景）**：将对象/函数作为 props 传给被 **`React.memo` 包裹的子组件**，或将其作为 **`useEffect` 等 Hook 的依赖项**时，必须配合 `useMemo`/`useCallback` 稳定引用，否则 `React.memo` 会直接失效。
   - **避免真正昂贵的同步计算**：如对上万条数据进行过滤、排序、复杂聚合计算（耗时 > 1ms）。
3. **滥用 / 误用的代价**：
   - **负优化**：每次渲染仍需创建闭包/依赖数组、执行 `Object.is` 遍历比较，并且缓存本身会**常驻内存增加 GC 压力**；对于普通 DOM 或轻量计算，缓存开销反而大于重新计算。
   - **无效包裹**：对未用 `React.memo` 包裹的普通子组件传 `useCallback`，或者给 `React.memo` 组件同时传了内联对象 `style={{ color: 'red' }}` / `children`（JSX 每次都是新对象），缓存完全白费。
   - **降低代码可读性与维护成本**（到处都是冗长的依赖数组，极易漏依赖导致 Bug）。
4. **演进趋势**：**React Compiler（原 React Forget）** 正在通过编译时自动细粒度 Memo 化，逐步消除绝大多数手动编写这三个 API 的心智负担。

**追问点：**
- 为什么给 `React.memo(Child)` 传了 `children`（如 `<MemoChild><span /></MemoChild>`）会导致 `React.memo` 失效？ → 因为 `<span />` 每次父组件渲染都会调用 `_jsx('span', ...)` 生成一个全新的 React Element 对象，`props.children` 引用变化，浅比较永远为 `false`。
- `React.memo` 包裹的组件，内部 `useState` 或消费的 `useContext` 变化时还会重渲染吗？ → 会！`React.memo` 只拦截来自父组件 `props` 引起的重渲染，不拦截组件自身状态或 Context 触发的更新。

---

### 14. `useContext` 有什么性能隐患？有哪些优化方案？

**答案要点：**
1. **性能隐患（为什么容易造成过度渲染）**：
   - React 的 Context **没有内置 Selector 细粒度订阅机制**。
   - 一旦 `<MyContext value={val}>` 的 `value` 发生引用变化（`Object.is` 不等），React 会沿 Fiber 树向下传播，**强制所有调用了 `useContext(MyContext)` 的后代组件全部重渲染**——哪怕某个子组件只用到了 `val.theme`，而变动的是 `val.user`；并且这种更新**会直接穿透 `React.memo`**。
   - 常见低级错误：直接写 `<Ctx value={{ user, setUser }}>`，导致 Provider 所在父组件每次重渲染都生成新对象，全量消费者无辜重渲染。
2. **五大优化方案（由轻到重）**：
   - **缓存 Provider value**：用 `useMemo` 包裹传给 Provider 的 `value` 对象，避免无关渲染生成新引用。
   - **按变化频率与读写职责拆分 Context（最推荐）**：将高频变动状态与低频状态拆开；把 `StateContext` 和 `DispatchContext` 拆成两个 Context，仅触发 action 的按钮组件订阅 `DispatchContext`（引用永不变），彻底免疫重渲染。
   - **组件组合 / 内容提升（`children` 传递）**：把不需要消费 Context 的中间层或静态子树通过 `props.children` 传入，跳过整棵无关子树的渲染。
   - **下沉 `useContext` 消费层级 + `React.memo`**：缩小消费 Context 的组件粒度，仅让真正需要数据的叶子组件消费，外部重型展示子组件用 `React.memo` 隔离。
   - **高频/复杂共享状态改用外部状态库（Zustand / Jotai）**：借助 `useSyncExternalStore` + selector 实现精准按字段订阅。

**代码：**
```jsx
// 读写分离：DispatchContext 永不变化，消费者不会因 state 改变而重渲染
const StateContext = createContext(null);
const DispatchContext = createContext(null);

function AppProvider({ children }) {
  const [state, dispatch] = useReducer(reducer, initialState);
  return (
    <DispatchContext value={dispatch}>
      <StateContext value={state}>{children}</StateContext>
    </DispatchContext>
  );
}
```

**追问点：**
- 如果 Context 中存在多个独立高频更新字段，React 官方是否提供 `useContextSelector`？ → 截至目前 React 核心仍未内置 `useContextSelector`（相关 RFC 长期讨论中），社区方案有 `use-context-selector`，但在生产工程中遇到高频跨组件状态更推荐直接使用 Zustand 或 Jotai。

---

### 15. `useReducer` 与 `useState` 如何对比选择？如何结合有限状态机实践？

**答案要点：**
1. **`useState` 与 `useReducer` 本质与对比**：
   - 底层实现上，**`useState` 本身就是内置了 `basicStateReducer` 的 `useReducer`**。

| 对比维度 | `useState` | `useReducer` |
| --- | --- | --- |
| 适用状态形态 | 独立、简单的原始值或单一对象 | 多字段强联动、状态转换逻辑复杂、下一个状态强依赖前一个状态 |
| 逻辑组织方式 | 分散在各个事件处理函数中 | 集中在纯函数 `reducer(state, action)` 中，高内聚、极易做单元测试 |
| 向下透传稳定性 | 每次传复杂回调需 `useCallback` | `dispatch` 引用在组件生命周期内**永远稳定**，传给子组件或 Context 不引发重渲染 |
| 调试与可预测性 | 较难追踪状态为何被改 | 所有变更通过显式 `action.type` 驱动，语义清晰 |

2. **用 `useReducer` 实践有限状态机（FSM）**：
   - 避免使用多个容易互斥冲突的布尔标志位（如同时出现 `isLoading: true` 且 `isError: true` 的“不可能状态”）。
   - 通过 TypeScript **可辨识联合类型（Discriminated Union）**定义明确的有限状态（`idle | loading | success | error`），在 `reducer` 中严格校验当前 `state.status` 允许响应哪些 `action`，从类型层面杜绝非法状态流转。

**代码：**
```ts
type State =
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success'; data: string }
  | { status: 'error'; error: string };

type Action =
  | { type: 'FETCH' }
  | { type: 'RESOLVE'; data: string }
  | { type: 'REJECT'; error: string };

function fetchReducer(state: State, action: Action): State {
  switch (state.status) {
    case 'idle':
    case 'error':
    case 'success':
      if (action.type === 'FETCH') return { status: 'loading' };
      return state;
    case 'loading':
      if (action.type === 'RESOLVE') return { status: 'success', data: action.data };
      if (action.type === 'REJECT') return { status: 'error', error: action.error };
      return state;
  }
}
```

**追问点：**
- `useReducer` 能不能完全替代 Redux？ → 不能。`useReducer + Context` 缺少细粒度 selector 订阅（易引发全量重渲染）、缺少中间件生态与时间旅行 DevTools，适合中等规模的局部模块状态管理，不适合高频全局复杂状态。

---

### 16. 如何设计高质量自定义 Hook？手写 `useDebounce` 与 `useRequest` 核心代码。

**答案要点：**
1. **自定义 Hook 核心设计原则**：
   - **命名与规则**：必须以 `use` 开头，以便 ESLint 静态检查 Hooks 调用规则；本质是**复用有状态逻辑（而非复用状态本身）**，每次调用都拥有独立的状态空间。
   - **单一职责与清晰契约**：输入参数与返回值尽量稳定（返回固定元组的用数组，返回多个可选字段的用对象）；暴露出的回调尽量用 `useCallback` 保持引用稳定，避免引发调用方 `useEffect` 死循环。
   - **正确处理竞态与副作用清理**：异步请求必须处理组件卸载与过期响应（竞态条件 Race Condition，用 `AbortController` 或递增请求 ID `requestId` 丢弃过时结果）；定时器与事件监听必须返回 cleanup。
   - **避免闭包陷阱**：传入的动态回调（如 `onSuccess`）用 `ref` 保存最新引用，防止调用方未包 `useCallback` 导致内部 Effect 无限重触发。

**代码：**
```ts
import { useState, useEffect, useRef, useCallback } from 'react';

// 1. useDebounce：防抖值 Hook
export function useDebounce<T>(value: T, delay = 300): T {
  const [debounced, setDebounced] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debounced;
}

// 2. useRequest：支持竞态处理（Abort/版本号）、手动触发与错误状态
export function useRequest<T, P extends any[]>(
  service: (...args: P) => Promise<T>,
  options: { manual?: boolean; onSuccess?: (data: T) => void } = {}
) {
  const [data, setData] = useState<T | undefined>();
  const [loading, setLoading] = useState(!options.manual);
  const [error, setError] = useState<Error | null>(null);

  const serviceRef = useRef(service);
  const onSuccessRef = useRef(options.onSuccess);
  serviceRef.current = service;
  onSuccessRef.current = options.onSuccess;

  const reqIdRef = useRef(0); // 解决异步请求竞态条件

  const run = useCallback(async (...args: P) => {
    const currentId = ++reqIdRef.current;
    setLoading(true);
    setError(null);
    try {
      const res = await serviceRef.current(...args);
      if (currentId !== reqIdRef.current) return; // 丢弃过期响应
      setData(res);
      onSuccessRef.current?.(res);
      return res;
    } catch (err) {
      if (currentId !== reqIdRef.current) return;
      setError(err as Error);
    } finally {
      if (currentId === reqIdRef.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!options.manual) (run as () => void)();
    return () => { reqIdRef.current++; }; // 卸载时作废未完成请求
  }, [options.manual, run]);

  return { data, loading, error, run };
}
```

**追问点：**
- 竞态条件（Race Condition）除了用递增 ID 丢弃旧响应，还有什么更彻底的做法？ → 结合 `AbortController` 将 `signal` 传给 `fetch` / `axios`，在新请求发起或组件卸载时调用 `controller.abort()` 真正中止底层网络请求，节省带宽与服务端资源。

---

### 17. 类组件生命周期与 Hooks 的映射关系？为何废弃 `componentWillMount` 等生命周期？

**答案要点：**
1. **类组件生命周期与函数组件 Hooks 映射表**：

| 类组件生命周期 | 函数组件 Hooks 等价方案 | 说明 |
| --- | --- | --- |
| `constructor` | `useState(init)` / 函数体顶部 | 初始化状态，无需再手写 `bind(this)` |
| `getDerivedStateFromProps` | 渲染期间直接派生计算（或条件 `setState`） | 官方推荐直接根据 props 计算派生值，避免冗余状态 |
| `shouldComponentUpdate` | `React.memo` | 浅比较 props 跳过重渲染 |
| `componentDidMount` | `useEffect(fn, [])` / `useLayoutEffect(fn, [])` | 挂载后执行（`useEffect` 异步不阻塞绘制，`useLayoutEffect` 时机更接近） |
| `componentDidUpdate` | `useEffect(fn, [deps])` | 依赖变化后执行（如需跳过首次挂载可用 `isMountedRef` 标记） |
| `componentWillUnmount` | `useEffect` 返回的清理函数 | 组件卸载时释放资源 |
| `getSnapshotBeforeUpdate` | **暂无直接 Hook 替代** | 少数极特殊场景仍需类组件 |
| `getDerivedStateFromError` / `componentDidCatch` | **暂无官方 Hook 替代** | 错误边界（ErrorBoundary）目前仍必须用类组件实现 |

2. **为什么废弃 `componentWillMount`、`componentWillReceiveProps`、`componentWillUpdate`（加 `UNSAFE_` 前缀）**：
   - **根本原因：与 Fiber 并发可中断渲染架构不兼容**。这三个生命周期都位于 **Render 阶段**（Commit 之前）。
   - 在 Fiber 并发模式下，Render 阶段可能被高优先级任务打断、废弃并**多次重新执行**。开发者以前习惯在 `componentWillMount` 里发起网络请求、订阅事件或在 `componentWillUpdate` 里做副作用，一旦 Render 被重跑，就会造成**重复发请求、事件监听器内存泄漏、状态错乱**。
   - 此外，在 `componentWillMount` 中发异步请求并不能阻止首次空白渲染（仍然要等首次 Render 结束），反而易与 SSR 冲突。因此 React 16.3+ 引入了静态纯函数 `getDerivedStateFromProps` 和 Commit 阶段的 `getSnapshotBeforeUpdate` 来替代。

**追问点：**
- Hooks 相比类组件还有哪些架构层面的优势？ → 解决了 HOC / Render Props 带来的“嵌套地狱”（Wrapper Hell）；按业务逻辑而非生命周期碎片化聚合代码；避免了 `this` 指向陷阱；更利于编译器优化（React Compiler）与代码压缩（Tree-shaking）。

---

### 18. 错误边界（ErrorBoundary）的原理与局限是什么？如何兜底捕获异步与事件错误？

**答案要点：**
1. **原理**：
   - 错误边界是定义了静态方法 `static getDerivedStateFromError(error)` 和/或实例方法 `componentDidCatch(error, info)` 的**类组件**。
   - 当其任意**后代组件**在渲染期间、生命周期方法或构造函数中抛出异常时，React 会在 Fiber 树中沿 `return` 指针向上冒泡查找最近的错误边界 Fiber：
     - `getDerivedStateFromError` 在 **Render 阶段**同步调用，返回新 state 渲染降级 UI（Fallback UI），防止整个应用白屏崩溃。
     - `componentDidCatch` 在 **Commit 阶段**调用，适合上报错误监控平台（如 Sentry），并附带 `componentStack` 组件调用栈。
2. **四大局限（无法捕获的场景）**：
   - **事件处理函数中的错误**（如 `onClick` 内报错：事件不在渲染流程中，需自行 `try/catch`）。
   - **异步代码中的错误**（如 `setTimeout`、`Promise.reject`、`async/await` 回调）。
   - **服务端渲染（SSR）错误**。
   - **错误边界自身抛出的错误**（只能被更上层的错误边界捕获）。
3. **React 19 增强与全链路兜底方案**：
   - React 19 在 `createRoot` 新增了 `onCaughtError`、`onUncaughtError`、`onRecoverableError` 根级错误钩子，便于统一接入监控。
   - 工程实践：使用成熟的 **`react-error-boundary`** 库（支持 `resetKeys` 自动重置与 `useErrorBoundary()` 手动把异步/事件错误抛给错误边界）；同时在全局注册 `window.addEventListener('error')` 与 `window.addEventListener('unhandledrejection')` 兜底上报所有漏网异常。

**代码：**
```jsx
class ErrorBoundary extends React.Component {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true }; // Render 阶段更新状态，展示降级 UI
  }

  componentDidCatch(error, info) {
    reportToSentry(error, info.componentStack); // Commit 阶段上报错误
  }

  render() {
    return this.state.hasError ? this.props.fallback : this.props.children;
  }
}
```

**追问点：**
- 如果想把一个 `async` 接口错误交给外层的 ErrorBoundary 处理，怎么做？ → 可以在 `catch` 中通过 `setState(() => { throw err; })` 在下一次渲染时重新抛出（`react-error-boundary` 的 `showBoundary(err)` 底层就是这个原理），或者使用 React 19 的 `use(promise)` / Suspense 集成自动冒泡到 ErrorBoundary。

---

## 三、React 18 并发特性与 React 19 新特性

### ★ 19. React 18 并发渲染的核心思想是什么？`useTransition` 与 `useDeferredValue` 有什么区别？

**答案要点：**
1. **并发渲染（Concurrent Rendering）的核心思想**：
   - 并发不是多线程，而是**渲染任务的可中断、可恢复、可按优先级抢占**的调度机制（基于 Fiber + Lane + Scheduler）。
   - 核心目标是将 UI 更新区分为**紧急更新（Urgent Updates，如打字、点击）**和**过渡更新（Transition Updates，如大列表筛选、Tab 切换）**。当用户在过渡渲染尚未完成时继续输入，React 会立刻中断低优先级渲染、优先响应输入，保证交互始终流畅无卡顿。
   - **前提**：必须使用 React 18 的 `createRoot` 挂载应用，且**只有主动使用并发特性**（如 `useTransition`、`useDeferredValue`、`Suspense`）时才会触发并发渲染（渐进式采用）。
2. **`useTransition` vs `useDeferredValue` 深度对比**：

| 对比维度 | `useTransition` | `useDeferredValue` |
| --- | --- | --- |
| 返回值 / 形式 | `const [isPending, startTransition] = useTransition()` | `const deferredValue = useDeferredValue(value, initialValue?)`（React 19 支持 `initialValue`） |
| 适用控制权 | **能控制状态更新代码**（主动包裹 `setState` 或 React 19 异步 Action） | **无法控制状态源头**（例如只收到父组件传入的 `props`，或第三方库状态） |
| 渲染次数与机制 | 将包裹内的状态更新标记为 `TransitionLane`，直接以低优先级在后台渲染，旧 UI 保持响应 | 先用**旧值**完成一次高优先级紧急渲染，再在后台以低优先级用**新值**重新渲染 |
| 加载态反馈 | 原生提供 `isPending` 布尔值展示过渡提示 | 通过 `value !== deferredValue` 自行判断是否处于陈旧过渡态 |
| 优化配合 | 适用于触发路由/Tab 切换、搜索筛选提交 | 需配合 **`React.memo`** 包裹下游重型列表组件（只依赖 `deferredValue`），否则紧急渲染时仍会重渲染 |

3. **与防抖（Debounce）/ 节流（Throttle）的本质区别**：
   - 防抖/节流是**人为设定固定等待时长**（如 300ms），在高性能设备上白白增加了感知延迟，且开始渲染后依然会卡死主线程。
   - `useTransition` / `useDeferredValue` **无固定人为延迟**，紧接紧急渲染后立刻在后台启动渲染；若设备快则瞬间完成，若设备慢且用户持续输入则随时中断重算，不阻塞主线程（注意：防抖仍适合减少网络请求次数，二者可互补）。

**代码：**
```jsx
import { useState, useTransition, useDeferredValue, memo } from 'react';

const HeavyList = memo(({ keyword }) => {
  const items = Array.from({ length: 5000 }, (_, i) => `Item ${i} - ${keyword}`);
  return <ul>{items.map((t, i) => <li key={i}>{t}</li>)}</ul>;
});

function SearchBox() {
  const [input, setInput] = useState('');
  const [query, setQuery] = useState('');
  const [isPending, startTransition] = useTransition();

  // 方式一：控制 setState，用 startTransition 降级列表更新优先级
  const onChange = (e) => {
    const val = e.target.value;
    setInput(val); // 紧急更新：输入框实时响应不卡顿
    startTransition(() => setQuery(val)); // 过渡更新：可被打断
  };

  // 方式二：如果只拿到 props，可用 const deferredInput = useDeferredValue(input)
  return (
    <>
      <input value={input} onChange={onChange} />
      {isPending && <span>筛选中...</span>}
      <HeavyList keyword={query} />
    </>
  );
}
```

**追问点：**
- React 19 对 `startTransition` 做了什么重要升级？ → React 18 中传给 `startTransition` 的函数必须是同步的；**React 19 支持传入 `async` 异步函数（即 Async Transition / Action）**，React 会自动追踪整个异步过程直到结束，`isPending` 全程为 `true`。

---

### 20. `Suspense` 的底层工作原理是什么？如何与代码分割和异步数据配合？

**答案要点：**
1. **核心工作机制（捕获 Promise / Thenable）**：
   - 当 `<Suspense fallback={<Loading />}>` 内部某个后代组件尚未就绪时（如 `React.lazy` 加载分包、React 19 `use(promise)`、TanStack Query `useSuspenseQuery`、RSC 异步组件），该组件会在渲染期间**向 React 抛出一个处于 pending 状态的 Promise（Thenable）**。
   - React 在 Render 阶段的 `workLoop` 异常捕获机制中拦截到这个 Promise（区别于普通 Error 交给 ErrorBoundary），向上寻找最近的 `<Suspense>` Fiber 边界：
     - 暂停该子树的提交，转而渲染 `fallback` 占位 UI。
     - 调用 `promise.then(retry)` 注册回调；当 Promise resolve 后，React 重新调度该子树渲染并切换回真实内容；若 Promise reject，则转交给最近的 `ErrorBoundary` 处理。
2. **三大核心应用场景**：
   - **代码分割（路由/组件懒加载）**：配合 `React.lazy(() => import('./Page'))` 按需加载 JS Bundle。
   - **声明式异步数据获取**：消除每个组件手写 `if (loading) ... if (error) ...` 的样板代码，通过嵌套 `<Suspense>` 精细控制页面骨架屏与加载瀑布流。
   - **React 18+ 流式 SSR（Streaming SSR & Selective Hydration）**：服务端用 `renderToPipeableStream` 先行吐出页面外壳 HTML，耗时模块先发 `fallback`，数据就绪后再流式注入 `<script>` 替换 DOM；客户端还能根据用户点击优先对交互区域进行**选择性注水（Selective Hydration）**。
3. **配合 `useTransition` 防止回退闪烁**：
   - Tab 切换触发新 Suspense 数据时，如果不包 `startTransition`，页面会立刻闪回 `fallback` 骨架屏（体验割裂）；用 `startTransition` 包裹切换后，React 会**继续展示旧 Tab 内容**直到新数据就绪再无缝切换。

**追问点：**
- 为什么不能自己在普通函数组件里直接 `throw fetch('/api')` 来触发 Suspense？ → 每次重试渲染都会重新调用 `fetch()` 产生新的 Promise，造成**无限死循环请求**！必须结合缓存层（框架/库如 TanStack Query、Relay，或外部缓存 Promise 后配合 React 19 的 `use(promise)`）确保同一次请求复用同一个 Promise 引用。

---

### 21. `<StrictMode>` 在开发模式下为何触发双调用？有什么工程价值？

**答案要点：**
1. **双调用表现（仅限开发环境 `NODE_ENV !== 'production'`，生产包零开销）**：
   - **双渲染**：组件函数体、`useState`/`useMemo`/`useReducer` 的初始化与 updater 函数会被连续执行两次（第二次结果作为准）。
   - **Effect 双执行（React 18 新增）**：组件挂载后会模拟执行 `mount → unmount (cleanup) → remount`，即 `useEffect` / `useLayoutEffect` 和 Ref 回调都会多跑一次“挂载-清理-再挂载”循环。
2. **为什么要这么做（工程价值）**：
   - **暴露不纯的渲染逻辑**：Fiber 并发渲染要求 Render 阶段必须是幂等的纯函数（因为随时可能被打断重跑）。如果开发者在组件函数体里写了 `arr.push()`、修改外部对象或累加全局变量，双调用会立刻让 Bug（如列表重复项）在开发期暴露。
   - **强制检验 Effect 清理逻辑（Cleanup）**：确保组件在未来 `<Activity>`（Offscreen 状态保留/复用）或快速路由切换场景下可安全重复挂载卸载。如果 `useEffect` 中订阅了事件、建了 WebSocket 或发了请求却漏写清理/取消逻辑（`AbortController` / `clearInterval`），双调用会立刻暴露重复订阅、内存泄漏或并发竞态 Bug。
3. **正确应对态度**：
   - **不要为了“消除两次请求”就删除 `<StrictMode>`**，而应正确编写 cleanup（如用 `AbortController` 中止前一次请求、或使用 TanStack Query 等带去重缓存的数据库）。

**追问点：**
- 开发环境双渲染时，为什么 `console.log` 有时第二次颜色是灰色的？ → React DevTools 会自动将 `<StrictMode>` 第二次重复调用的控制台日志调暗为灰色，方便开发者区分这是严格模式校验日志而非真实渲染了两次。

---

### ★ 22. React 19 Actions 是什么？`useActionState`、`useFormStatus`、`useOptimistic` 如何协作？

**答案要点：**
1. **什么是 React 19 Actions**：
   - React 19 将**在 Transition 中执行的异步函数**统一称为 **Action**（可传给 `startTransition(async () => ...)`、`<form action={fn}>`、`<button formAction={fn}>` 或 `useActionState`）。
   - React 原生接管了异步数据变更（Mutation）的整套状态流转：**Pending 加载态、错误冒泡到 ErrorBoundary、乐观更新回滚、以及表单提交成功后自动重置非受控表单**，大幅减少手写 `isLoading` / `error` 的样板代码。
2. **三大配套新 Hook 职责与协作**：

| Hook | 来源包 | 核心作用 | 典型场景 |
| --- | --- | --- | --- |
| `useActionState(action, initState)` | `react` | 返回 `[state, formAction, isPending]`，将异步 Action 与表单结果/错误状态及提交中状态绑定，并按序排队执行多次提交 | 登录/注册/资料提交表单的状态与报错管理 |
| `useFormStatus()` | `react-dom` | 在 `<form>` 的**子组件**内直接读取父表单状态 `{ pending, data, method, action }`，无需层层 props 透传 | 通用 `<SubmitButton />` 自动禁用并展示 Loading |
| `useOptimistic(state, updateFn)` | `react` | 在异步 Action 完成前，立即向 UI 展示**乐观预测值**；若请求成功则无缝同步真实状态，若失败或结束自动回滚 | 点赞、收藏、评论即时上屏、购物车数量增减 |

3. **关键细节注意**：
   - `useFormStatus()` **必须在 `<form>` 内部渲染的子组件中调用**，在渲染 `<form>` 的同一个组件里直接调用是读取不到该表单状态的（类似 Context 消费规则）。

**代码：**
```jsx
import { useActionState, useOptimistic } from 'react';
import { useFormStatus } from 'react-dom';

function SubmitBtn() {
  const { pending } = useFormStatus(); // 自动感知父级 <form> 提交状态
  return <button disabled={pending}>{pending ? '发送中...' : '发送'}</button>;
}

function CommentBox({ initialComments, postCommentApi }) {
  const [comments, setComments] = useState(initialComments);
  const [optimisticComments, addOptimistic] = useOptimistic(
    comments,
    (curr, newText) => [...curr, { id: 'temp', text: newText, sending: true }]
  );

  const [error, formAction] = useActionState(async (_prevErr, formData) => {
    const text = formData.get('text');
    addOptimistic(text); // 1. 立即乐观上屏
    try {
      const saved = await postCommentApi(text); // 2. 真实请求
      setComments((prev) => [...prev, saved]);
      return null;
    } catch (e) {
      return e.message; // 3. 失败后 optimistic 自动回滚，并返回错误信息
    }
  }, null);

  return (
    <form action={formAction}>
      <ul>
        {optimisticComments.map((c, i) => (
          <li key={c.id + i}>{c.text} {c.sending && '(发送中...)'}</li>
        ))}
      </ul>
      <input name="text" required />
      <SubmitBtn />
      {error && <p style={{ color: 'red' }}>{error}</p>}
    </form>
  );
}
```

**追问点：**
- `useActionState` 和以前实验版的 `useFormState` 是什么关系？ → `useActionState` 是正式版命名（移入 `react` 包），取代了早期 Canary/Next.js 中的 `react-dom` `useFormState`，并额外返回了第三个元素 `isPending`。

---

### 23. React 19 的 `use()` API 有什么能力？它与传统 Hooks 有何本质区别？

**答案要点：**
1. **`use(resource)` 的两大能力**：
   - **读取 Promise**：在组件渲染期间直接消费一个 Promise。如果 Promise 处于 pending，组件自动 Suspend 并触发最近的 `<Suspense fallback>`；如果 reject，自动交由最近的 `<ErrorBoundary>` 处理；如果 resolve，直接返回解析后的值。
   - **读取 Context**：`use(ThemeContext)` 功能等同于 `useContext(ThemeContext)`，但更灵活。
2. **与传统 Hooks（`useState` / `useContext` 等）的本质区别**：
   - **`use()` 可以在条件语句（`if`）、循环（`for`）以及早期 `return` 之后调用**！因为它不需要在 Fiber 的 `memoizedState` Hook 链表中占据固定槽位。
   - 但它仍然**只能在 React 组件函数或自定义 Hook 内部调用**（不能在普通事件处理函数或类组件中调用）。
3. **关键避坑点**：
   - **禁止在客户端组件渲染体中直接 `use(fetch(...))`**：每次重渲染都会创建新 Promise 导致死循环或无法稳定解析。Promise 应当由 **Server Component 透传给 Client Component**（流式传输，极佳模式），或由支持 Suspense 的数据缓存框架（如 TanStack Query）创建并缓存。

**代码：**
```jsx
import { use, Suspense } from 'react';

function UserProfile({ userPromise, showTheme }) {
  // ✅ 支持在 if 条件中调用 use() 读取 Context 或 Promise
  if (showTheme) {
    const theme = use(ThemeContext);
    console.log(theme);
  }
  const user = use(userPromise); // pending 时自动触发外层 Suspense
  return <div>{user.name}</div>;
}
```

**追问点：**
- 为什么 `use(promise)` 可以放在 `if` 条件里不破坏链表，而 `useState` 不行？ → 因为 `useState` 需要在组件多次渲染之间把私有状态持久化保存在 Fiber 的单向链表节点上，必须靠调用顺序对齐；而 `use(Context)` 直接读取当前 Context 栈的值、`use(Promise)` 直接检查传入 Promise 对象上挂载的状态（`status` / `value` / `reason`），本身不依赖 Fiber Hook 链表槽位。

---

### 24. React 19 还有哪些重要改进（`ref` 作为 prop、`<Context>` 直出 Provider、Document Metadata）？

**答案要点：**
React 19 在开发者体验（DX）和浏览器原生能力集成上有多项高频改进：
1. **`ref` 直接作为普通 `prop` 传递（告别 `forwardRef`）**：
   - 函数组件可以直接解构 `{ ref, ...props }` 并绑定到内部元素，不再需要用繁琐的 `forwardRef((props, ref) => ...)` 包裹；同时支持 **Ref 清理函数**（`ref={(el) => { ...; return () => cleanup(); }}`）。
2. **`<Context>` 直接作为 Provider**：
   - 可以直接写 `<ThemeContext value="dark">{children}</ThemeContext>`，无需再写 `<ThemeContext.Provider value="dark">`（旧写法逐步废弃）。
3. **原生 Document Metadata（文档元数据管理）**：
   - 可在任意组件树深处直接渲染 `<title>`、`<meta>`、`<link>` 标签，React 19 会自动将其**提升（Hoist）到 `<head>`** 中，支持客户端渲染、SSR 和 RSC，大幅减少对 `react-helmet` 等第三方库的依赖。
4. **样式表与资源预加载支持**：
   - 内置支持 `<link rel="stylesheet" precedence="default" href="..." />` 管理样式优先级与 Suspense 协调（避免 FOUC 样式闪烁）；
   - 提供 `preload`、`preinit`、`prefetchDNS`、`preconnect` 等 API（来自 `react-dom`）声明式优化首屏资源加载；
   - 完整支持 **Web Components（Custom Elements）** 的属性（property）与自定义事件绑定，以及更清晰的 **Hydration Diff 报错提示**。

**代码：**
```jsx
// React 19 精简写法：无 forwardRef、无 Context.Provider、内置 Metadata
const ThemeContext = createContext('light');

function MyInput({ placeholder, ref }) {
  return <input placeholder={placeholder} ref={ref} />;
}

function Page() {
  const inputRef = useRef(null);
  return (
    <ThemeContext value="dark">
      <title>React 19 示例页</title>
      <meta name="description" content="内置 Head 提升" />
      <MyInput ref={inputRef} placeholder="自动接收 ref" />
    </ThemeContext>
  );
}
```

**追问点：**
- 为什么以前 `ref` 不能直接作为 `prop` 传给函数组件？ → 历史设计中 React 把 `key` 和 `ref` 作为保留字段从 `props` 中剥离单独处理（主要源于早期类组件 `ref` 指向组件实例的架构包袱）；React 19 统一了机制，使函数组件中的 `ref` 回归普通 prop。

---

### 25. React Compiler（原 React Forget）的原理与意义是什么？它会彻底取代手动 memo 吗？

**答案要点：**
1. **解决什么痛点**：
   - React 的心智模型是“状态一变，整棵子树重新执行”，开发者为了防止无效重渲染，不得不手动到处写 `React.memo`、`useMemo`、`useCallback`，既繁琐又容易漏依赖出错。
2. **核心编译原理（AOT 构建时静态分析与自动缓存）**：
   - React Compiler 是一个 **Babel / 构建工具插件**（现已正式发布稳定版），在构建阶段分析组件和自定义 Hook 的 JavaScript / TypeScript AST，理解数据流与可变性（Mutability & Aliasing Analysis），符合 **Rules of React**（纯渲染、不可变 props/state）。
   - 它会自动在编译产物中注入一个轻量运行时 Hook（`useMemoCache(size)`，底层是一个固定长度的缓存数组 `$`），对**每一个独立的表达式、对象、回调函数甚至单个 JSX 子节点**做细粒度依赖比对与缓存——其缓存粒度甚至比手写 `useMemo` 更精细（支持在条件分支内自动缓存）。
3. **工程意义与是否彻底取代手动 Memo**：
   - **意义**：让 React 从“需要开发者手动防御的运行时重渲染”，进化到接近“编译时自动细粒度更新”的体验，在保留纯 JS 表达力的同时大幅提升交互性能与代码整洁度。
   - **是否彻底取代？短期不会完全消失**：
     - 业务代码只要遵循 React 规则，90% 以上场景**不再需要手写** `useMemo`/`useCallback`/`React.memo`。
     - 但在某些需要**精确语义控制**的场景（如严格控制某个 `useEffect` 的触发时机、或接入不遵守纯函数规则的遗留第三方库时），手动 `useMemo`/`useCallback` 仍可作为逃生舱；遇到违反 React 规则的组件，Compiler 会自动安全跳过（Skip）该组件而不破坏功能。

**代码：**
```jsx
// 开发者只需写最纯粹的代码（无需手写 memo/useCallback）
function Profile({ user, onFollow }) {
  const fullName = `${user.first} ${user.last}`;
  return <Button onClick={() => onFollow(user.id)}>{fullName}</Button>;
}

// React Compiler 编译后的伪代码思路：通过缓存槽数组 $ 实现细粒度记忆
function Profile(t0) {
  const $ = _c(4); // 分配长度为 4 的缓存槽
  const { user, onFollow } = t0;
  let fullName;
  if ($[0] !== user.first || $[1] !== user.last) {
    fullName = `${user.first} ${user.last}`;
    $[0] = user.first; $[1] = user.last; $[2] = fullName;
  } else {
    fullName = $[2];
  }
  // JSX 节点同样自动缓存复用...
}
```

**追问点：**
- 开启 React Compiler 前需要做哪些准备？ → 先用官方 ESLint 插件检查并修复违反 Rules of React 的代码（如直接 mutate props/state、在渲染期间读 ref），支持按目录/组件渐进式开启（`'use memo'` / annotation 模式）。

---

### ★ 26. 什么是 RSC（React Server Components）？它与 SSR 有何区别？`'use client'` 边界如何划分？

**答案要点：**
1. **什么是 RSC（React Server Components）**：
   - RSC 是 React 18/19 引入的全新组件范式：允许组件**只在服务端运行**（可以是 `async` 函数，直接查数据库、读文件系统、调内部微服务），**其组件代码与依赖库（如 Markdown 解析器、日期库）完全不会打包发送到浏览器（零客户端 Bundle 体积）**。
   - 服务端执行 RSC 后，并不是输出 HTML，而是输出一种特殊的流式序列化协议格式——**RSC Payload（Flight 格式）**，描述组件树结构、已渲染的 Server 数据以及 Client Component 的占位引用；客户端收到后可以直接**原地合并更新现有 React 树，且不丢失客户端组件的本地 State（如输入框内容、弹窗展开状态）**。
2. **RSC vs 传统 SSR 深度对比（两者不是替代而是互补）**：

| 对比维度 | 传统 SSR（Server-Side Rendering） | RSC（React Server Components） |
| --- | --- | --- |
| 输出产物 | 静态 **HTML 字符串** | 流式 **RSC Payload**（类 JSON 树结构描述） |
| JS Bundle 与水合 | **所有组件代码都要发到浏览器**并执行 Hydration | Server Component 代码**永远不发给浏览器**，无需 Hydration |
| 触发时机 | 仅在**首屏访问 / 整页刷新**时生效 | 首屏与**后续每次路由切换 / 数据刷新**都可在服务端重算并流式下发 |
| 状态保留 | 重新请求 SSR HTML 会刷新页面、丢失状态 | 客户端拿到新 RSC Payload 进行局部树调和，**保留 Client 组件状态** |
| 数据获取位置 | 通常局限于路由级（如 `getServerSideProps`） | **任意组件级**（直接在组件内部 `await db.query()`） |
| 协同关系 | 在 Next.js App Router 中，首屏同时结合 **RSC + SSR**：先执行 RSC，再由 SSR 生成首屏 HTML 秒开，随后仅对 Client Component 水合 |

3. **`'use client'` 与 `'use server'` 边界规则（以 Next.js App Router 为例）**：
   - App Router 中**所有组件默认都是 Server Component**。
   - **`'use client'` 指令**定义的是“服务端到客户端的**模块边界**”：凡是需要浏览器交互（`onClick`、`useState`、`useEffect`、浏览器 API）的组件需在文件顶部声明 `'use client'`；一旦某文件标记了 `'use client'`，它**`import` 的所有子模块都会被自动划入客户端 Bundle**。
   - **黄金组合模式（Donut Pattern 甜甜圈模式）**：Client Component **不能直接 `import` Server Component**，但可以把 Server Component 作为 **`children` 或其他 JSX prop** 传给 Client Component，从而把 `'use client'` 边界尽量下沉到叶子交互节点，最大化缩小客户端 JS 体积。
   - **`'use server'` 指令**用于声明 **Server Functions / Server Actions**（服务端可执行 RPC 函数，供客户端表单或事件安全调用），**不是用来声明 Server Component 的**。

**代码：**
```jsx
// ServerPage.tsx (默认 Server Component，不打包进浏览器)
import db from '@/lib/db';
import ClientModal from './ClientModal'; // 含 'use client'
import ServerReport from './ServerReport';

export default async function ServerPage() {
  const user = await db.user.findFirst(); // 直接查库
  return (
    <ClientModal title={user.name}>
      {/* ✅ 通过 children 将 Server Component 传入 Client Component */}
      <ServerReport userId={user.id} />
    </ClientModal>
  );
}
```

**追问点：**
- 标记了 `'use client'` 的组件在首屏还会做 SSR 吗？ → **会！** 这是一个常见误区。在 Next.js App Router 中，`'use client'` 组件在首次页面请求时同样会在服务端预渲染成 HTML（保证 SEO 和 FCP），然后才在浏览器端下载 JS 并完成水合交互。
- 从 Server Component 传给 Client Component 的 props 有什么限制？ → 必须是**可序列化**的数据（如字符串、数字、普通对象、数组、Date、Promise、JSX 元素等），不能传递普通函数（Server Action 除外）或类实例。

---

## 四、状态管理、路由与生态选型

### ★ 27. React 状态管理方案如何选型？Redux Toolkit vs Zustand vs Jotai vs TanStack Query 对比。

**答案要点：**
1. **现代 React 状态管理第一原则：先分清“服务端状态”与“客户端状态”**：
   - 项目中 70%~80% 的全局数据其实是从接口拉取的**服务端缓存状态**（有过期、竞态、轮询、乐观更新需求），应交给 **TanStack Query / SWR**；剩下的 20% 纯**客户端状态**（主题、侧边栏、表单草稿、画布/编辑器状态）再按复杂度选用轻量或重型状态库。
2. **四大主流方案核心对比**：

| 维度 | Redux Toolkit (RTK) | Zustand | Jotai | TanStack Query (React Query) |
| --- | --- | --- | --- | --- |
| 定位 | 严格规范的企业级全局状态管理 | 极简轻量的外部 Store（主流默认首选） | 原子化（Bottom-up）细粒度状态管理 | 专职**服务端异步状态与缓存管理** |
| 数据流模式 | 单向 Flux（Action → Reducer → Store，内置 Immer） | 简化版单 Store / 多 Store（发布订阅 + Selector） | 原子图（Atom 组合派生，类似 Signals 思维） | 声明式 QueryKey 缓存 + 自动失效重拉 |
| 是否需要 Provider | 需要 `<Provider store={store}>` | **不需要**（模块级 Store，也支持 Context 隔离） | 默认不需要（多实例隔离可用 `<Provider>`） | 需要 `<QueryClientProvider>` |
| 样板代码量 | 中等（RTK 已大幅精简，仍有 Slice/Dispatch 概念） | **极少**（约 1KB，API 极直观） | **极少**（类似 `useState` 体验） | 少（消除了手写 loading/error/cache 逻辑） |
| 核心优势 | 生态庞大、时间旅行调试、严格可追踪、内置 RTK Query | 零样板、支持组件外读写、中间件丰富（persist/devtools/immer） | 天然细粒度依赖追踪、极适合高频联动（画布/表格/低代码） | 缓存去重、后台保鲜、乐观更新、分页/无限滚动、离线重试 |
| 适用场景 | 超大型多人协作团队、极度强调强约束与审计追踪 | 中小型到大型绝大多数项目的**客户端全局状态** | 表单引擎、图形编辑器、多派生依赖的高频更新场景 | 几乎所有中大型项目的**接口请求与服务端数据缓存** |

3. **2026 年主流工程黄金组合**：
   - **绝大多数项目**：`TanStack Query`（服务端状态） + `Zustand`（客户端全局状态） + `React Hook Form`（复杂表单状态） + URL SearchParams（筛选/分页状态）。

**追问点：**
- 什么时候根本不需要引入任何状态管理库？ → 当跨组件共享的只是低频静态配置（如当前登录用户信息、暗黑主题、国际化语言）时，直接使用原生 `Context` + `useReducer` 即可；筛选条件与分页状态优先放在 **URL 查询参数**（方便分享和刷新保留）。

---

### 28. Zustand 与 Jotai 的底层原理简析：如何做到细粒度订阅与免 Provider？

**答案要点：**
1. **Zustand 的核心原理（不足百行核心代码）**：
   - **免 Provider 原因**：Store 通过闭包维护在 React 组件树之外的普通 JS 模块中（`let state` + `const listeners = new Set()`），因此组件内外（如 Axios 拦截器、WebSocket 回调）均可直接调用 `useStore.getState()` / `useStore.setState()`。
   - **细粒度订阅与并发防撕裂（Tearing）**：内部直接基于 React 18 官方提供的 **`useSyncExternalStore(api.subscribe, () => selector(api.getState()), getServerSnapshot)`**。
     - 当任意 state 变更时，Store 通知所有 `listeners`，React 对每个订阅组件重新执行 `selector(state)` 并用 **`Object.is`** 对比切片结果；**只有 selector 返回值发生变化的组件才会重渲染**。
   - **常见踩坑**：如果 `selector` 返回新对象（如 `state => ({ a: state.a, b: state.b })`），每次引用都变会触发无限重渲染；应拆成多个原子 selector 或使用 Zustand 提供的 `useShallow`。
2. **Jotai 的核心原理（基于 WeakMap 的原子依赖图）**：
   - 每个 `atom(init)` 只是一个轻量的**配置描述对象（不存真实值）**；真实状态值存放在 Store 内部的 **`WeakMap<Atom, AtomState>`** 中（自动支持 GC 回收、免 Provider 使用默认全局 Store）。
   - 当派生原子 `atom((get) => get(a) + get(b))` 执行时，通过 `get` 函数自动收集依赖图（类似响应式系统的依赖追踪）；当底层 `a` 变化时，只精准重新计算依赖链下游的原子并通知订阅对应原子的组件。

**代码：**
```ts
// 极简版 Zustand 核心实现（~20 行揭示本质）
import { useSyncExternalStore } from 'react';

function createStore<T>(initializer: (set: (partial: Partial<T>) => void, get: () => T) => T) {
  let state: T;
  const listeners = new Set<() => void>();
  const getState = () => state;
  const setState = (partial: Partial<T>) => {
    const next = Object.assign({}, state, partial);
    if (!Object.is(next, state)) {
      state = next;
      listeners.forEach((l) => l());
    }
  };
  const subscribe = (listener: () => void) => {
    listeners.add(listener);
    return () => listeners.delete(listener);
  };
  state = initializer(setState, getState);
  return function useStore<S>(selector: (s: T) => S): S {
    return useSyncExternalStore(subscribe, () => selector(getState()), () => selector(getState()));
  };
}
```

**追问点：**
- 什么是并发模式下的“撕裂（Tearing）”，为什么外部状态库必须用 `useSyncExternalStore`？ → 在并发渲染期间，渲染可能暂停让出主线程；如果此时外部 Store 发生了变更，暂停前渲染的组件读到旧 Store 值、恢复后渲染的组件读到新 Store 值，导致同一屏幕出现数据不一致（撕裂）。`useSyncExternalStore` 会在检测到外部快照变化时强制退回同步重渲染整棵树，确保 UI 一致性。

---

### 29. React Router v6 / v7 核心原理是什么？如何实现路由懒加载与权限鉴权？

**答案要点：**
1. **底层核心原理**：
   - **路由监听与状态同步**：基于浏览器 **History API**（`history.pushState` / `replaceState` + 监听 `popstate` 事件）或 Hash 模式（`hashchange`），将当前 `location` 保存在顶层 Context 中，URL 变更时触发路由树重新匹配渲染。
   - **算法升级（v6+ 排名匹配系统）**：摒弃了 v5 依赖 `<Switch>` 编写顺序的脆弱匹配，改用**静态评分算法（Route Ranking）**，根据路径静态段、动态参数 `:id`、通配符 `*` 自动计算优先级，路由书写顺序不再影响匹配结果。
   - **嵌套布局与 `<Outlet />`**：通过树形嵌套路由配合 `<Outlet />` 插槽，切换子路由时父级导航栏/侧边栏不会卸载重渲染。
   - **数据路由与 v7 演进**：v6.4 引入了 Data Router（`createBrowserRouter` + `loader` / `action`，实现**边导航边并行拉数据**，避免组件挂载后再请求的 Waterfall）；**React Router v7** 进一步将 Remix 能力合并为统一框架，提供**声明式模式（Declarative）、数据模式（Data）、全栈框架模式（Framework，支持类型安全路由、SSR 与预渲染）**三种渐进用法，且平滑兼容 v6 API。
2. **路由懒加载方案**：
   - 声明式模式：`React.lazy(() => import('./Dashboard'))` 配合外层 `<Suspense fallback={<Skeleton />} />`。
   - 数据路由模式（推荐）：使用路由配置对象的 **`lazy` 属性**（`lazy: () => import('./Dashboard')`），允许同时并行按需加载组件代码与该路由的 `loader` 数据函数。
3. **权限鉴权最佳实践**：
   - **路由守卫包装组件 / Layout 路由**：用一个 `<AuthGuard>` 布局路由包裹所有受保护子路由，校验 Token / 角色权限；未登录则 `<Navigate to="/login" state={{ from: location }} replace />`，有权限则渲染 `<Outlet />`。
   - **Data Router 的 `loader` 鉴权**：在进入组件前直接于 `loader` 中校验权限并 `throw redirect('/login')`，避免页面组件先挂载闪烁。
   - **细粒度控制（RBAC）**：路由级控制菜单与页面访问，按钮/操作级封装 `<Permission code="order:delete">` 组件；所有前端鉴权仅为体验优化，核心必须由**后端接口鉴权**兜底。

**代码：**
```jsx
import { createBrowserRouter, Navigate, Outlet, useLocation } from 'react-router';

function AuthGuard({ requiredRole }) {
  const { user } = useAuth();
  const location = useLocation();
  if (!user) return <Navigate to="/login" state={{ from: location }} replace />;
  if (requiredRole && !user.roles.includes(requiredRole)) return <Navigate to="/403" replace />;
  return <Outlet />;
}

const router = createBrowserRouter([
  { path: '/login', Component: LoginPage },
  {
    element: <AuthGuard requiredRole="admin" />,
    children: [
      {
        path: '/dashboard',
        // 路由级代码分割（同时懒加载 Component 和 loader）
        lazy: async () => {
          const { Dashboard, dashboardLoader } = await import('./Dashboard');
          return { Component: Dashboard, loader: dashboardLoader };
        },
      },
    ],
  },
]);
```

**追问点：**
- 浏览器 History 模式下，直接刷新 `/dashboard/123` 为什么会 404？如何解决？ → 因为浏览器直接向后端请求该路径的静态资源而服务器上不存在对应文件；需在 Nginx（`try_files $uri $uri/ /index.html;`）或 CDN / 后端配置 Fallback，将非静态资源路由统一回退到 `index.html`。

---

### 30. 为什么 TanStack Query（React Query）被称为“服务端状态管理”？解决了哪些痛点？

**答案要点：**
1. **手写 `useEffect + fetch` 的六大痛点**：
   - 重复的 `loading` / `error` / `data` 样板状态；
   - 缺乏跨组件缓存，多个组件用到同一份接口数据时反复请求；
   - 容易忽略**竞态条件**（先发后到的旧响应覆盖新响应）和卸载后的状态更新；
   - 缺少缓存失效、后台静默更新、断网重连、窗口聚焦自动刷新等机制；
   - 很难优雅处理分页预取（`placeholderData: keepPreviousData`）、无限滚动与乐观更新回滚。
2. **TanStack Query 的核心机制**：
   - **基于 `queryKey` 的全局缓存表**：把每个异步接口视作服务端状态在客户端的**本地缓存快照**，相同 `queryKey` 在同一时间片内自动请求去重（Deduplication）。
   - **SWR（Stale-While-Revalidate）策略**：区分 **`staleTime`**（数据保鲜期：期内直接读缓存不发请求）与 **`gcTime`**（原 `cacheTime`，无组件订阅后在内存中保留多久再垃圾回收）。数据过期后先立即返回旧缓存保证秒开，同时在后台静默拉取最新数据并平滑更新 UI。
   - **读写闭环（`useMutation` + `invalidateQueries`）**：提交变更后精准使关联 `queryKey` 失效触发自动刷新，或在 `onMutate` 中修改缓存实现丝滑乐观更新、`onError` 自动回滚。
   - **支持 Suspense（`useSuspenseQuery`）**，与 React 18/19 并发及错误边界无缝协同。

**追问点：**
- `staleTime` 和 `gcTime`（旧称 `cacheTime`）有什么区别？ → `staleTime`（默认 `0`）决定缓存数据**多久后被视作过期**（过期后组件挂载或窗口聚焦会触发后台重新请求）；`gcTime`（默认 5 分钟）决定当**没有任何活跃组件订阅该缓存**时，这份数据在内存中保留多久后被彻底销毁回收。

---

## 五、性能优化与框架深度对比

### ★ 31. React 性能优化全景清单：如何系统性地定位与解决性能瓶颈？

**答案要点：**
遵循 **“先测量定位，再按层级治理，不盲目提前优化”** 的原则，React 性能优化可分为五大维度：

| 优化维度 | 核心手段 | 原理与收益 |
| --- | --- | --- |
| **1. 架构与组件设计（最高性价比）** | **状态下移（State Colocation）**、**内容提升（`children` 传递）**、合理拆分 Context | 零额外缓存开销，从结构上切断无关子树重渲染 |
| **2. 减少无效重渲染** | 启用 **React Compiler**；手动场景下精准配合 `React.memo` + `useMemo` + `useCallback`；用 Zustand/Jotai 的 selector 替代大 Context | 命中 Fiber Bailout 策略，跳过未变化子树的调和过程 |
| **3. 并发与大渲染治理** | `useTransition` / `useDeferredValue` 降级非紧急更新；**虚拟列表（`@tanstack/react-virtual`）**渲染万级数据；`<Suspense>` 流式渐进展示 | 保证主线程不被长任务阻塞，维持高帧率与低输入延迟（INP） |
| **4. 产物与加载优化** | 路由与重型组件（图表/富文本）`React.lazy` 代码分割；合理使用 **RSC** 消除客户端重依赖；图片懒加载与资源 `preload` | 降低首屏 JS 下载、解析与 Hydration 耗时（优化 LCP / TTI） |
| **5. 列表与高频细节** | 稳定唯一 `key`；高频动画用 CSS / Web Animations API 或 `ref` 直接改 DOM 绕过 React 渲染；避免渲染期创建昂贵对象或滥用 `useLayoutEffect` | 消除 Diff 错位与主线程高频 GC 抖动 |

**追问点：**
- 优化顺序应该怎么排？ → 1）用 React DevTools Profiler / Chrome Performance 抓真实火焰图定位瓶颈（区分是加载慢、渲染慢还是交互卡顿）；2）优先看组件结构（状态下移/内容提升）和状态订阅粒度；3）长列表上虚拟化、大计算加并发/缓存；4）最后才考虑细枝末节的手动 `useMemo`/`useCallback`。

---

### 32. 什么是“状态下移”与“内容提升（渲染下放）”？为何不用 `React.memo` 也能避免重渲染？

**答案要点：**
1. **核心原理（为什么不需要 `React.memo` 也能跳过子组件重渲染）**：
   - React 判断一个子节点能否跳过重渲染（Bailout），首要条件之一是 **`oldProps === newProps`（严格引用相等）**。
   - 当某个组件重新渲染时，它内部直接书写的 JSX `<ExpensiveTree />` 会重新执行 `_jsx(ExpensiveTree, {})` 生成**全新的 React Element 对象**，导致引用变化而触发子组件重渲染。
   - 如果把 `<ExpensiveTree />` 挪到**没有重新渲染的父组件**里创建，再作为 `children` prop 传给持有高频状态的包装组件，那么高频状态变化时，包装组件收到的 **`props.children` 引用与上一次完全相同**，React 直接命中 Bailout 彻底跳过 `<ExpensiveTree />` 的渲染！
2. **两种结构性优化模式**：
   - **状态下移（Push State Down）**：把仅局部使用的高频状态（如弹窗开关、输入框草稿、鼠标坐标）封装到独立的叶子组件内部，不再放在包含重型兄弟组件的父组件中。
   - **内容提升 / 渲染下放（Lift Content Up）**：当高频状态必须作用在包裹容器上（如容器滚动位置 `onScroll` 改变背景色）时，将容器逻辑抽离为 `<ScrollWrapper>{children}</ScrollWrapper>`，把重型内容作为 `children` 从更外层传入。

**代码：**
```jsx
// ❌ 糟糕：color 每次变化，ExpensiveTree 都会被迫重渲染
function BadApp() {
  const [color, setColor] = useState('red');
  return (
    <div style={{ color }}>
      <input value={color} onChange={(e) => setColor(e.target.value)} />
      <ExpensiveTree />
    </div>
  );
}

// ✅ 内容提升：children 由外层 App 创建，ColorPicker 重渲染时 children 引用不变，ExpensiveTree 零重渲染
function ColorPicker({ children }) {
  const [color, setColor] = useState('red');
  return (
    <div style={{ color }}>
      <input value={color} onChange={(e) => setColor(e.target.value)} />
      {children}
    </div>
  );
}

function GoodApp() {
  return (
    <ColorPicker>
      <ExpensiveTree />
    </ColorPicker>
  );
}
```

**追问点：**
- 如果传的不是 `children` 而是 Render Props（如 `renderContent={() => <ExpensiveTree />}`），还能跳过重渲染吗？ → **不能！** 因为 `ColorPicker` 重渲染时会再次调用 `renderContent()`，每次调用都会返回全新的 `<ExpensiveTree />` Element 对象，导致引用失效。

---

### 33. React 长列表如何优化？虚拟列表（Virtual List）的核心实现原理是什么？

**答案要点：**
1. **长列表卡顿原因**：一次性渲染几千上万条 DOM 节点会导致巨量的 Fiber 调和计算、DOM 节点创建、浏览器样式计算（Recalculate Style）与重排（Layout），极易造成数秒卡顿甚至内存暴涨。
2. **虚拟列表（Windowing / Virtualization）核心原理**：
   - **只渲染当前可视窗口（Viewport）内的数据 + 上下少量缓冲区（Overscan，如各多渲染 3~5 条防快速滚动白屏）**，无论总数据有 1 万条还是 100 万条，真实 DOM 节点始终维持在几十个以内。
   - **三层 DOM 结构**：
     1. **外层滚动容器**：固定高度 + `overflow-y: auto`，监听 `scroll` 事件获取 `scrollTop`。
     2. **撑开高度的占位层（Phantom）**：高度设为 `totalCount * itemHeight`（不定高则用预估总高），维持滚动条真实比例。
     3. **可视渲染层**：根据 `scrollTop` 计算起止索引 `startIndex` / `endIndex`，截取 `list.slice(startIndex, endIndex)` 渲染，并通过 **`transform: translate3d(0, offsetY, 0)`** 定位到当前滚动位置（利用 GPU 合成层避免重排）。
3. **动态不定高列表如何实现**：
   - 先给每项设置一个**预估高度（`estimatedItemHeight`）**并建立位置缓存数组 `positions`（记录每项 `top`/`bottom`/`height`）。
   - 用**二分查找**根据 `scrollTop` 快速定位 `startIndex`（$O(\log n)$）。
   - 真实 DOM 渲染后，利用 **`ResizeObserver`** 测量每项实际高度，修正 `positions` 缓存与后续项偏移量并更新总高度。
4. **工程选型**：生产环境优先使用成熟的无头库 **`@tanstack/react-virtual`** 或 `react-virtuoso`，同时对列表项配合 `content-visibility: auto` 等 CSS 优化。

**代码：**
```jsx
// 定高虚拟列表核心逻辑
function FixedVirtualList({ items, itemHeight = 50, containerHeight = 400, overscan = 3 }) {
  const [scrollTop, setScrollTop] = useState(0);

  const visibleCount = Math.ceil(containerHeight / itemHeight);
  const startIndex = Math.max(0, Math.floor(scrollTop / itemHeight) - overscan);
  const endIndex = Math.min(items.length, startIndex + visibleCount + overscan * 2);
  const offsetY = startIndex * itemHeight;

  return (
    <div
      style={{ height: containerHeight, overflowY: 'auto', position: 'relative' }}
      onScroll={(e) => setScrollTop(e.currentTarget.scrollTop)}
    >
      <div style={{ height: items.length * itemHeight, position: 'relative' }}>
        <div style={{ transform: `translate3d(0, ${offsetY}px, 0)` }}>
          {items.slice(startIndex, endIndex).map((item, idx) => (
            <div key={item.id ?? startIndex + idx} style={{ height: itemHeight }}>
              {item.label}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
```

**追问点：**
- 快速拖动滚动条时为什么偶尔会出现白屏？怎么缓解？ → 浏览器滚动在合成线程进行，而 `scroll` 事件回调和 React 渲染在主线程存在一定帧延迟。可通过增大 `overscan` 缓冲区、简化单个列表项渲染耗时、以及用轻量占位骨架减少单帧重绘压力来缓解。

---

### 34. 如何排查 React 性能瓶颈与内存泄漏（Profiler、DevTools、Effect 清理）？

**答案要点：**
1. **渲染性能排查工具链**：
   - **React DevTools Profiler**：录制交互过程，通过**火焰图（Flamegraph）**和**耗时排名图（Ranked）**定位渲染耗时最长的组件；勾选 *"Record why each component rendered"* 直接看到每次重渲染的元凶（哪个 props / state / hook / Context 变了）；开启 *"Highlight updates when components render"* 直观发现屏幕闪烁的多余渲染区域。
   - **`<React.Profiler id="List" onRender={cb}>`**：在代码中嵌入监控，采集线上真实用户的 `actualDuration`（本次实际耗时）与 `baseDuration`（未 memo 估算耗时）上报至 APM 平台（结合 Web Vitals 的 **INP** 指标）。
   - **Chrome DevTools Performance 面板**：结合 React 19 内置的 Performance Tracks（用户定时标记）查看 JS 长任务（Long Task > 50ms）、Layout Thrashing（强制同步布局）和主线程阻塞归因。
   - **开发辅助库**：`@welldone-software/why-did-you-render` 或 `react-scan` 自动高亮并打印无效重渲染原因。
2. **常见 React 内存泄漏原因与排查**：
   - **典型成因**：`useEffect` 中未清理的 `setInterval`、`window.addEventListener`、`ResizeObserver` / `IntersectionObserver`、WebSocket 订阅、第三方图表/地图实例（ECharts/Mapbox 未 `dispose()`），以及模块级缓存 Map 无限增长、闭包意外持有大 DOM 树引用。
   - **排查方法**：使用 Chrome DevTools **Memory 面板**录制多次切换路由前后的 **Heap Snapshot（堆快照）**，切换为 **Comparison（对比视图）** 搜索 `Detached HTMLElement`（游离 DOM）和增量持续上涨的对象，沿 **Retainers（引用链）** 反查是哪个闭包或全局监听器阻止了垃圾回收。

**追问点：**
- 为什么有时候 React 渲染耗时很短（Profiler 里只有 2ms），但用户依然觉得点击卡顿？ → 因为性能瓶颈可能不在 React JS 执行，而在浏览器后续的 **Recalculate Style / Layout / Paint**（例如一次性改动了复杂阴影、巨型 DOM 树样式或触发强制同步回流），必须用 Chrome Performance 面板看完整帧流水线。

---

### ★ 35. Vue 3.5 vs React 18/19 深度对比：原理、心智模型与技术选型。

**答案要点：**
1. **核心原理与工程维度全景对比**：

| 对比维度 | Vue 3.5 | React 18 / 19 |
| --- | --- | --- |
| **更新驱动机制** | **细粒度响应式依赖追踪**（`Proxy` + 双向链表依赖图，3.5 进一步优化内存与数组追踪）；精准定位到具体组件甚至指令更新 | **不可变数据 + 自顶向下重渲染（Re-render）** + Fiber Diff 调和；靠 `memo`/结构优化或 **React Compiler** 跳过无关子树 |
| **编译时 vs 运行时** | **重编译时优化**：模板静态分析（PatchFlag 靶向更新、静态提升、Block Tree），甚至探索无 VDOM 的 Vapor Mode | 传统上**重运行时调度**（Fiber 时间切片、并发优先级）；现通过 **React Compiler** 补齐编译时自动细粒度 Memo 化 |
| **心智模型** | **可变（Mutable）响应式**（直接修改 `count.value++` / `state.list.push()`），组件 `setup` 只执行一次，**无 Hooks 闭包陷阱** | **不可变（Immutable）函数式**（`UI = f(state)`），每次更新重新执行组件函数，需理解快照闭包与纯函数约束 |
| **模板与表达力** | 默认 SFC 单文件组件（`<template>` + `<script setup>` + `<style scoped>`），关注点分离清晰、上手门槛低，也支持 JSX | 一切皆 JavaScript（JSX），组合抽象与高阶动态渲染极其灵活，与 TypeScript 类型推导天然契合 |
| **并发与全栈能力** | 依赖精准追踪通常无需时间切片；全栈框架为 **Nuxt**（成熟 SSR/混合渲染） | 原生具备 **Fiber 并发调度**（`useTransition`）、**Suspense 流式水合**与 **RSC（React Server Components）**，全栈以 **Next.js / React Router v7** 为代表 |
| **生态与跨端** | 官方全家桶统一（Vue Router、Pinia、VitePress），选型成本极低，中小团队开箱即用 | 全球最大前端社区与最丰富生态（TanStack、Shadcn/ui、React Native、Electron），但技术栈选型自由度高、需团队制定规范 |

2. **技术选型建议（面试高分回答框架）**：
   - **优先选 Vue 3.5**：团队成员背景偏多样（含刚转前端或全栈开发）、追求高交付效率与统一规范、常规中后台管理系统、内容展示与营销页、不希望在状态管理和性能优化心智负担上过度消耗。
   - **优先选 React 18/19**：大型复杂交互应用（协同文档、画布、低代码、数据密集型 BI 平台）、深度 TypeScript 类型工程、需要共享 **React Native** 跨端团队与代码资产、或者看重 Next.js + RSC 全栈与国际化顶尖开源生态。
   - **本质趋同趋势**：两大框架正在互相汲取优点——React 引入了编译时优化（React Compiler）弥补运行时重渲染代价；Vue 借鉴了 Hooks 组合思想（Composition API）并持续强化编译时极致性能，本质都是围绕“高开发体验 + 高运行性能”寻求平衡。

**追问点：**
- 为什么 Vue 不需要 Fiber 时间切片？ → 因为 Vue 靠编译时 PatchFlag 和运行时 Proxy 响应式已经把单次更新范围精确收敛到了极小粒度（仅更新受影响的组件与动态节点），JS 调和耗时极低，通常不会长时间霸占主线程；而 React 默认是自顶向下整棵子树重新执行函数并 Diff，面对超大组件树时更需要 Fiber 可中断调度来兜底交互流畅度。

---

## 本模块速记清单

1. **JSX 与 VDOM**：React 17+ 默认走 `react/jsx-runtime`，`$$typeof: Symbol` 防 XSS；VDOM 核心价值是声明式开发范式与跨平台抽象，而非比原生 DOM 更快。
2. **Fiber 与双缓存**：Fiber 用 `return/child/sibling` 单向链表把同步递归改造成可中断循环；`current` 与 `workInProgress` 通过 `alternate` 互指，Commit 完毕瞬切指针防白屏。
3. **两阶段流水线**：Render 阶段纯计算可中断（`beginWork` 递 + `completeWork` 归）；Commit 阶段操作真实 DOM 不可中断（`BeforeMutation → Mutation → Layout`）。
4. **调度与优先级**：Scheduler 用 `MessageChannel` 实现无 4ms 限制的 5ms 宏任务时间切片；Lane 用 31 位位掩码管理优先级，支持按位合并与饥饿防饿死。
5. **Diff 与 Key**：三大策略（同层、类型、Key）将复杂度降至 $O(n)$；多节点 Diff 走两轮遍历 + `lastPlacedIndex` 向右移动策略，列表会增删重排时严禁使用 `index` 作 `key`。
6. **Hooks 底层铁律**：所有 Hook 按调用顺序挂在 `Fiber.memoizedState` 单向链表上，因此不能放进条件或循环（唯一例外是 React 19 的 `use()`）；防闭包陷阱三板斧：补依赖、函数式更新、`useRef`。
7. **批处理与 Effect 时机**：React 18+ 全场景默认自动批处理（`flushSync` 可强制同步）；同步阻塞绘制的是 `useInsertionEffect`（DOM 变更前注入样式）和 `useLayoutEffect`（DOM 变更后 Paint 前测布局），业务首选异步不阻塞的 `useEffect`。
8. **并发与 React 19**：`useTransition` / `useDeferredValue` 把渲染分为紧急与过渡优先级；React 19 新增异步 Actions（`useActionState` / `useFormStatus` / `useOptimistic`）、`use()`、免 `forwardRef`、原生 `<title>/<meta>` 提升，以及编译时自动 Memo 的 **React Compiler**。
9. **RSC 与 SSR**：SSR 产出 HTML 且全量 JS 下发水合；RSC 产出流式 Flight Payload、零客户端 Bundle 且更新保留客户端状态；`'use client'` 是模块边界，优先用 `children` 组合模式把边界下沉到叶子节点。
10. **选型与优化心法**：服务端缓存用 TanStack Query，客户端全局用 Zustand / Jotai；性能优化先用 Profiler 测量，优先靠**状态下移 / 内容提升**与**虚拟列表 / 并发特性**结构化治本，再配合编译器或精准 memo 治标。
