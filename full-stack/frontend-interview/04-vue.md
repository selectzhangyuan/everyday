# Vue 面试题库（Vue 3.4 / 3.5 主线）

> 面向 3~5 年中高级前端（兼顾 1~3 年核心基础），以 **Vue 3.4 / 3.5** 为核心主线，Vue 2 仅在原理对比与迁移差异中展开。标记 `★` 为高频必背题（15/35）。

## 目录

- **一、设计理念与响应式核心**
  - 1. 什么是 MVVM？Vue 的核心设计理念是什么？
  - ★ 2. Vue 3（Proxy + Reflect）与 Vue 2（Object.defineProperty）响应式原理有何区别？
  - ★ 3. `ref` 与 `reactive` 的区别？为什么需要 `ref`？如何避免响应式丢失？
  - 4. `shallowRef`、`shallowReactive`、`markRaw`、`readonly` 等浅层与只读响应式 API 有何用途？
  - 5. Vue 3.4 与 3.5 在响应式系统及核心 API 上有哪些重大升级？
  - ★ 6. `computed` 的底层原理与缓存机制是什么？
  - ★ 7. `watch` 与 `watchEffect` 的区别？如何控制执行时机与清理副作用？
  - ★ 8. `nextTick` 的实现原理与 Vue 的异步更新队列机制？
- **二、虚拟 DOM、Diff 算法与编译优化**
  - ★ 9. 虚拟 DOM 的价值是什么？Vue 2 双端 Diff 与 Vue 3 快速 Diff（含 LIS）有何区别？
  - 10. `v-for` 中 `key` 的作用是什么？为什么不建议用 `index` 作为 `key`？
  - ★ 11. Vue 3 在编译阶段做了哪些核心优化？（PatchFlag、静态提升、事件缓存、Block Tree）
  - 12. 什么是 Vapor Mode（无虚拟 DOM 编译模式）？它的核心思路和定位是什么？
- **三、组件化、生命周期与内置能力**
  - ★ 13. Composition API 与 Options API 的核心区别？`<script setup>` 的编译原理是什么？
  - ★ 14. Vue 3 生命周期全流程是怎样的？（含 Vue 2/3 对应与父子组件执行顺序）
  - ★ 15. Vue 3 组件通信有哪些方式？各自适用什么场景？
  - ★ 16. `v-model` 的实现原理是什么？多 `v-model` 与 Vue 3.4 `defineModel` 如何工作？
  - 17. `v-if` 与 `v-show` 的区别？`v-for` 与 `v-if` 的优先级在 Vue 2 和 Vue 3 中有何差异？
  - 18. 插槽（默认、具名、作用域插槽）的底层实现原理是什么？
  - ★ 19. `<KeepAlive>` 的实现原理是什么？（LRU 缓存策略、生命周期与陷阱）
  - 20. 自定义指令的生命周期钩子有哪些？如何实现按钮权限指令 `v-permission`？
  - 21. `<Teleport>` 与 `<Suspense>` 的作用、原理与适用场景是什么？
  - 22. 异步组件 `defineAsyncComponent` 的原理是什么？如何配合代码分割提升首屏性能？
  - 23. 为什么 Vue 3 不再推荐使用 Mixin？Composable 组合式函数应该如何规范封装？
- **四、状态管理与路由生态**
  - ★ 24. Pinia 与 Vuex 的核心差异是什么？Setup Store 与持久化如何实现？
  - 25. Pinia 的底层实现原理是什么？（为何支持 `storeToRefs`、无 `mutations`）
  - ★ 26. Vue Router 的底层原理是什么？Hash 模式与 History 模式有何区别及部署 404 如何解决？
  - 27. Vue Router 导航守卫的完整执行顺序是什么？
  - 28. 如何基于 `addRoute` 实现动态路由权限控制？刷新白屏与退出登录残留如何解决？
- **五、工程实践、SSR、迁移与高频坑**
  - 29. Vue 2 迁移到 Vue 3 的主要 Breaking Changes 有哪些？
  - ★ 30. Vue 3 实战中有哪些系统性的性能优化手段？
  - 31. Vue SSR 与 Nuxt 3 的核心原理是什么？（同构渲染、水合 Hydration 与常见坑）
  - 32. 实战高频坑（一）：响应式丢失、`reactive` 整体赋值、`watch` 新旧值相同如何排查？
  - 33. 实战高频坑（二）：`provide`/`inject` 响应性、`watch` 死循环与异步竞态如何处理？
  - 34. `createApp`、插件机制 `app.use` 与全局配置在 Vue 3 中有何设计改进？
  - 35. Vue 3 中如何构建全局错误处理与边界容错机制？
- **本模块速记清单**

---

## 一、设计理念与响应式核心

### 1. 什么是 MVVM？Vue 的核心设计理念是什么？

**答案要点：**
1. **MVVM（Model - View - ViewModel）** 是一种将 UI 与业务数据解耦的架构模式：
   - **Model**：纯数据模型与状态（如 `ref`/`reactive` 状态、接口数据）。
   - **View**：视图模板与真实 DOM。
   - **ViewModel**：连接 View 与 Model 的桥梁（Vue 组件实例本身），通过**数据绑定**把 Model 的变化自动同步到 View，通过**事件监听 / DOM Listeners** 把用户交互反映回 Model，免去了手动操作 DOM。
2. **Vue 并非严格意义上的纯 MVVM**：官方明确指出 Vue 只是受 MVVM 启发，例如通过 `ref`（模板引用）允许开发者直接访问真实 DOM，属于务实的渐进式方案。
3. **Vue 的四大核心设计理念**：
   - **渐进式框架（Progressive）**：从简单的静态 HTML 增强，到组件化 SPA、Router/Pinia 状态管理、再到 Nuxt SSR 全栈，按需引入，无强绑定。
   - **声明式渲染 + 细粒度响应式**：通过模板声明 UI 与状态的映射关系，依赖追踪自动精确触发更新（无需像 React 那样默认整棵子树 re-render 或手动 `memo`）。
   - **编译时与运行时协同（Compile-time Informed Runtime）**：借助模板的静态语法约束，在编译阶段收集静态节点、动态标记（PatchFlag），大幅降低运行时 Diff 成本。
   - **组合式与 TypeScript 友好**：Vue 3 引入 Composition API、`<script setup>` 与独立 `@vue/reactivity` 包，提升逻辑复用能力与类型推导体验。

**追问点：**
- Vue 的响应式更新与 React 的更新模型本质区别是什么？ → Vue 是**推拉结合的细粒度依赖追踪**（组件级或更细粒度精准触发），React 是**自顶向下整棵子树重新渲染**（配合 Fiber 调度与 React Compiler 自动记忆化）。
- MVC、MVP、MVVM 的核心差异？ → MVC 中 View 可直接读 Model 且依赖单向/混乱；MVP 由 Presenter 居中协调但需手写大量胶水代码；MVVM 通过自动数据绑定替代了 Presenter 的手动同步。

---

### ★ 2. Vue 3（Proxy + Reflect）与 Vue 2（Object.defineProperty）响应式原理有何区别？

**答案要点：**
1. **核心机制对比**：

| 对比维度 | Vue 2 (`Object.defineProperty`) | Vue 3 (`Proxy` + `Reflect`) |
| --- | --- | --- |
| 劫持粒度 | 劫持对象的**单个属性**，需递归遍历所有 key | 代理**整个对象**，天然拦截 13 种操作（`get`/`set`/`has`/`deleteProperty`/`ownKeys` 等） |
| 新增/删除属性 | 无法检测，需 `Vue.set` / `Vue.delete` | 原生拦截 `set` / `deleteProperty`，自动响应 |
| 数组处理 | 无法监听下标赋值与 `length` 修改，需重写 7 个原型方法 | 原生支持数组索引赋值、`length` 修改及所有数组方法 |
| 集合类型 | 不支持 `Map`、`Set`、`WeakMap`、`WeakSet` | 原生支持，通过专门的 `collectionHandlers` 拦截 |
| 初始化性能 | 创建时**递归遍历**全量劫持，大对象启动慢 | **惰性代理（Lazy）**：只有访问到嵌套对象属性时才递归 `reactive` |
| 浏览器兼容 | 支持 IE9+ | 仅支持现代浏览器（不支持 IE） |

2. **为什么必须搭配 `Reflect`？**
   - 当代理对象中存在访问器属性（`getter`）且内部使用了 `this`（如 `get fullName() { return this.first + this.last }`），直接写 `target[key]` 时 `this` 指向原始对象 `target`，导致 `first` 和 `last` 无法被 `Proxy` 拦截收集依赖；
   - 使用 `Reflect.get(target, key, receiver)` 可将 `this` 绑定为代理对象 `receiver`，确保嵌套属性也能正确触发 `track`。
   - 此外 `Reflect.set` 返回布尔值，天然符合 Proxy `set` trap 的返回值规范，且处理原型链继承场景更安全。
3. **核心流程**：读取属性触发 `get` → `track(target, key)` 将当前活跃副作用 `activeEffect` 存入 `WeakMap<target, Map<key, Set<effect>>>`；修改属性触发 `set` → `trigger(target, key)` 取出对应依赖集合重新执行。

**代码：**
```js
// 极简版 Vue 3 响应式核心（reactive / effect / track / trigger）
let activeEffect = null
const targetMap = new WeakMap() // target -> Map<key, Set<effect>>

function track(target, key) {
  if (!activeEffect) return
  let depsMap = targetMap.get(target)
  if (!depsMap) targetMap.set(target, (depsMap = new Map()))
  let dep = depsMap.get(key)
  if (!dep) depsMap.set(key, (dep = new Set()))
  dep.add(activeEffect)
}

function trigger(target, key) {
  const depsMap = targetMap.get(target)
  if (!depsMap) return
  const dep = depsMap.get(key)
  if (dep) {
    // 拷贝一份 Set 防止执行过程中增删导致死循环
    new Set(dep).forEach(effect => {
      effect.scheduler ? effect.scheduler() : effect()
    })
  }
}

function effect(fn, options = {}) {
  const effectFn = () => {
    activeEffect = effectFn
    try {
      return fn()
    } finally {
      activeEffect = null // 实际源码用栈支持嵌套 effect
    }
  }
  effectFn.scheduler = options.scheduler
  if (!options.lazy) effectFn()
  return effectFn
}

function reactive(raw) {
  if (typeof raw !== 'object' || raw === null) return raw
  return new Proxy(raw, {
    get(target, key, receiver) {
      const res = Reflect.get(target, key, receiver)
      track(target, key)
      // 惰性代理：访问到嵌套对象时再递归包装
      return typeof res === 'object' && res !== null ? reactive(res) : res
    },
    set(target, key, value, receiver) {
      const oldVal = target[key]
      const res = Reflect.set(target, key, value, receiver)
      if (!Object.is(oldVal, value)) trigger(target, key)
      return res
    },
    deleteProperty(target, key) {
      const hadKey = Object.prototype.hasOwnProperty.call(target, key)
      const res = Reflect.deleteProperty(target, key)
      if (hadKey && res) trigger(target, key)
      return res
    }
  })
}

// 验证
const state = reactive({ count: 0 })
effect(() => console.log('count =', state.count)) // count = 0
state.count++ // count = 1
```

**追问点：**
- 为什么 `targetMap` 用 `WeakMap` 而不是 `Map`？ → `WeakMap` 对键（原始对象）弱引用，当组件卸载、对象不再被业务代码引用时，GC 可自动回收其依赖映射，防止内存泄漏。
- 嵌套 `effect`（如父子组件渲染）如何保证 `activeEffect` 不被覆盖？ → 使用栈（或 Vue 3.2+ 的 `parent` 指针链）保存外层 `activeEffect`，内层结束后恢复。
- `reactive(obj)` 多次调用同一个对象，或者对已代理对象再次调用 `reactive(proxy)` 怎么处理？ → 源码维护 `reactiveMap` 缓存代理对象，并通过 `ReactiveFlags.IS_REACTIVE` 标记避免重复代理。

---

### ★ 3. `ref` 与 `reactive` 的区别？为什么需要 `ref`？如何避免响应式丢失？

**答案要点：**
1. **为什么必须有 `ref`？**
   - JavaScript 的 `Proxy` 只能代理**对象**（Object / Array / Map / Set），无法代理原始值（`number`、`string`、`boolean` 等）；
   - 原始值是按值传递的，赋值给变量或作为参数传递时会丢失引用联系。`ref` 将值包裹在一个带 `.value` 属性的对象（`RefImpl`）中，通过**类的 `getter`/`setter`** 拦截 `.value` 的读写，从而实现对原始值的响应式追踪。
2. **`ref` 与 `reactive` 核心对比**：

| 维度 | `ref` | `reactive` |
| --- | --- | --- |
| 支持类型 | **任意类型**（原始值 + 对象；对象内部会自动调用 `reactive`） | **仅对象类型**（普通对象、数组、Map、Set） |
| 访问方式 | JS 中需 `.value`；模板顶层及作为 `reactive` 属性时**自动解包** | 直接访问属性，无需 `.value` |
| 整体替换 | `state.value = newObj` **保持响应性** | `state = newObj` **会丢失响应性**（改变了局部变量引用） |
| 解构赋值 | 可直接解构传参（传递 ref 本身） | 直接解构属性会**丢失响应性** |
| 官方推荐 | **首选 `ref`**（Vue 3.3+ 官方文档推荐统一用 `ref` 管理状态） | 适合高度内聚的表单/配置对象且不整体替换的场景 |

3. **响应式丢失的常见原因与 `toRefs` / `toRef` 的原理**：
   - 对 `reactive` 对象直接解构 `const { count } = state`，相当于把原始值拷贝到了普通变量，脱离了 Proxy 的 `get`/`set` 拦截；
   - **`toRef(state, 'count')`**：创建一个 `ObjectRefImpl` 对象，其 `getter` 直接返回 `state.count`，`setter` 直接写回 `state.count`，从而把引用桥接回原 Proxy；
   - **`toRefs(state)`**：遍历对象所有 key 批量调用 `toRef`，常用于 Composable 返回值或解构 Props，让调用方安全解构而不丢响应。

**代码：**
```ts
import { reactive, toRef, toRefs } from 'vue'

const state = reactive({ count: 0, name: 'Vue' })

// ❌ 丢失响应：解构出的是普通原始值
const { count } = state

// ✅ 保持响应：每个属性转为与源对象双向关联的 ref
const { count: countRef, name: nameRef } = toRefs(state)
countRef.value++ // state.count 同步变为 1

// Vue 3.3+ toRef 支持 getter 语法（只读 ref，类似轻量 computed 但无缓存）
const doubleRef = toRef(() => state.count * 2)
```

**追问点：**
- 模板中什么情况下 `ref` **不会**自动解包？ → 当 `ref` 不是顶层属性时（如 `const obj = { id: ref(1) }`），在模板里写 `{{ obj.id + 1 }}` 不会自动解包（插值表达式最终值 `{{ obj.id }}` 才会解包）；数组或 `Map` 中的 `ref` 也不会自动解包。
- `reactive` 嵌套 `ref` 时发生了什么？ → 读取 `reactiveObj.foo` 时若 `foo` 是 ref 会自动解包返回值，赋值 `reactiveObj.foo = 2` 会直接更新 `foo.value`（除非新值本身是另一个 ref，则会替换掉旧 ref）。

---

### 4. `shallowRef`、`shallowReactive`、`markRaw`、`readonly` 等浅层与只读响应式 API 有何用途？

**答案要点：**
1. **为什么需要浅层/非响应式控制？**
   - 默认的 `ref` / `reactive` 是深层递归代理。对于**超大不可变数据列表**（如数万条图表数据、地理 JSON）、或**第三方类实例**（如 ECharts 实例、Three.js Scene、WebSocket 实例、DOM 对象），深层代理既浪费内存与 CPU，又可能破坏第三方类内部的私有字段（`#private`）或 `this` 指向。
2. **核心 API 对比与使用场景**：

| API | 行为特征 | 典型应用场景 |
| --- | --- | --- |
| `shallowRef` | 仅追踪 `.value` 的整体替换，不代理内部属性；可配合 `triggerRef()` 手动触发更新 | 存放 ECharts/Map 实例、大体积接口列表（每次全量替换）、组件对象引用（如动态组件 `:is`） |
| `shallowReactive` | 仅第一层属性具备响应性，深层嵌套保持原始对象 | 只需要监听顶层字段替换的表单/配置容器 |
| `markRaw` | 永久标记对象**永不**转为 Proxy（即使放入 `reactive` 中） | 路由配置中的组件对象、第三方 SDK 实例、静态常量字典 |
| `toRaw` | 返回 `reactive`/`readonly` 代理背后的原始对象 | 临时读取避免触发依赖收集、传给不支持 Proxy 的底层库（如 `structuredClone`、`postMessage`） |
| `readonly` / `shallowReadonly` | 创建只读代理，拦截修改并在开发环境报警 | `provide` 向下游提供只读状态（配合修改方法暴露，践行单向数据流） |

**代码：**
```ts
import { shallowRef, triggerRef, markRaw } from 'vue'
import * as echarts from 'echarts'

// 1. 第三方实例用 shallowRef + markRaw，避免 Proxy 破坏内部状态
const chart = shallowRef<echarts.ECharts | null>(null)
chart.value = markRaw(echarts.init(containerEl))

// 2. 大数组局部修改后手动通知更新
const bigList = shallowRef([{ id: 1, val: 'a' }])
bigList.value[0].val = 'b' // 不会触发视图更新
triggerRef(bigList)        // 手动强制触发依赖更新
```

**追问点：**
- 为什么把组件定义放入 `reactive` 或 `ref` 时 Vue 会报性能警告？ → 组件对象本身不需要响应式代理，代理其所有方法与选项会产生无意义开销，应使用 `shallowRef` 或 `markRaw`。
- `structuredClone(reactiveObj)` 为什么会报错 `DataCloneError`？ → Proxy 对象不可被结构化克隆，必须先 `toRaw`（或深层反代理）再克隆/发送给 Web Worker。

---

### 5. Vue 3.4 与 3.5 在响应式系统及核心 API 上有哪些重大升级？

**答案要点：**
1. **Vue 3.4 核心升级（2023.12）**：
   - **响应式系统重构（脏等级 `DirtyLevels`）**：修复了旧版 `computed` 只要上游依赖变化就无条件触发下游 effect 重新执行的痛点。3.4 中即使上游变化，只要 `computed` 重算后的值与旧值相等（`Object.is`），就不会触发下游组件重渲染。
   - **模板解析器重写**：改用状态机分词器（借鉴 `htmlparser2`），模板解析速度提升约 2 倍，SFC 编译明显提速。
   - **`defineModel()` 正式稳定**：极大简化双向绑定组件写法；支持**同名简写**（`:id` 等价于 `:id="id"`）。
2. **Vue 3.5 核心升级（2024.09，当前主流基线）**：
   - **响应式系统再次深度重构（版本号计数 + 双向链表）**：
     - 摒弃了每个 `Dep` 使用 `Set`/`Map` 存储订阅者的结构，改用**双向链表（`Link` 节点连接 `Dep` 与 `Sub`）**加**全局版本号计数**；
     - 实测**内存占用降低约 56%**，大规模深层响应式数组遍历操作提速高达 **10 倍**，同时彻底解决了挂起的 `computed` 导致的内存泄漏问题。
   - **响应式 Props 解构正式稳定**：在 `<script setup>` 中可以直接解构 `defineProps()` 并赋予默认值，编译器会自动将解构变量编译为 `props.xxx` 访问，**不再丢失响应性**。
   - **`useTemplateRef()`**：通过字符串 key 显式声明模板引用，避免传统 `const el = ref()` 与普通响应式变量混淆，且支持动态 ref 名与更好的 TS 类型推导。
   - **`onWatcherCleanup()`**：在 `watch` / `watchEffect` 回调内任意同步位置注册副作用清理函数，无需把 `onCleanup` 参数层层透传给封装函数。
   - **其他实用增强**：`<Teleport defer>`（允许挂载到同一渲染周期内尚未渲染的目标容器）、`watch` 支持 `deep: number`（指定监听深度）、SSR 新增 `useId()` 与 `data-allow-mismatch`。

**代码：**
```vue
<script setup lang="ts">
import { watch, onWatcherCleanup, useTemplateRef, onMounted } from 'vue'

// 1. Vue 3.5 响应式 Props 解构（带默认值且不丢响应）
const { keyword = '', page = 1 } = defineProps<{
  keyword?: string
  page?: number
}>()

// 2. Vue 3.5 useTemplateRef
const inputRef = useTemplateRef<HTMLInputElement>('searchInput')
onMounted(() => inputRef.value?.focus())

// 3. Vue 3.5 onWatcherCleanup（注意：解构出的 prop 需包成 getter 监听）
watch(
  () => keyword,
  (val) => {
    const controller = new AbortController()
    fetch(`/api/search?q=${val}`, { signal: controller.signal })
    onWatcherCleanup(() => controller.abort())
  }
)
</script>

<template>
  <input ref="searchInput" :value="keyword" />
</template>
```

**追问点：**
- Vue 3.5 响应式 Props 解构后，直接写 `watch(keyword, ...)` 为什么会报错/不生效？ → 解构出的 `keyword` 编译器将其替换为 `props.keyword`（取值表达式），传给 `watch` 等价于传了一个静态值，必须写成 `watch(() => keyword, ...)`。
- Vue 3.5 为什么用链表替换 `Set` 管理依赖？ → `Set` 在每次 effect 重新执行清理旧依赖（cleanup）和重新收集依赖时会有大量对象分配与哈希开销；双向链表配合版本号可原地复用已有 `Link` 节点，仅清理未命中的尾部节点，实现接近零 GC 抖动。

---

### ★ 6. `computed` 的底层原理与缓存机制是什么？

**答案要点：**
1. **本质**：`computed` 是一个**惰性求值（lazy）**且自带**脏标记缓存**的特殊响应式对象（`ComputedRefImpl`），它同时扮演两个角色：
   - **订阅者（Subscriber）**：订阅内部所读取的响应式数据（上游依赖）；
   - **依赖源（Dep）**：被模板渲染或其它 `computed`/`watch` 订阅（下游消费者）。
2. **缓存与更新机制（拉-推结合）**：
   - 初始化时**不会**立刻执行 getter，而是将状态标记为脏（需要计算）；
   - **首次读取 `.value`** 时，触发依赖收集（将读取方记为下游），同时执行 getter 计算结果、收集上游依赖并缓存 `_value`，然后清除脏标记；
   - **再次读取 `.value`** 且上游未变化时，直接返回缓存值，不重复执行 getter；
   - **上游依赖变化时**：并不立即重新计算（惰性），而是将自身标记为脏/待检查，并通知下游（Vue 3.4+ 会先检查 `computed` 实际值是否改变，若 `Object.is(newVal, oldVal)` 为真则拦截传播，避免下游无效重渲染）。
3. **与普通方法（Method）的区别**：普通方法在模板中每次重新渲染都会重新执行；`computed` 只有当响应式依赖变化且自身被读取时才重新求值。

**代码：**
```js
// 简化版 computed 原理示意
function computed(getter) {
  let value
  let dirty = true // 脏标记：true 表示需重算
  const dep = new Set() // 下游订阅者

  const runner = effect(getter, {
    lazy: true,
    scheduler() {
      if (!dirty) {
        dirty = true
        // 通知下游（3.4+ 会按需比对值是否真正变化后再决定是否触发下游）
        dep.forEach(sub => (sub.scheduler ? sub.scheduler() : sub()))
      }
    }
  })

  return {
    get value() {
      if (activeEffect) dep.add(activeEffect) // 收集下游依赖
      if (dirty) {
        value = runner() // 重新执行 getter 并收集上游依赖
        dirty = false
      }
      return value
    }
  }
}
```

**追问点：**
- `computed` 中如果依赖了非响应式数据（如 `Date.now()`、`localStorage.getItem`），会更新吗？ → **不会**，因为它们没有触发 `track`，`computed` 无法感知变化。
- 为什么说不要在 `computed` 的 getter 中制造副作用（如修改其他状态、发请求）？ → `computed` 应该是纯函数派生计算；有副作用不仅导致数据流难以追踪，还可能引发无限更新循环。
- 可写 `computed`（`computed({ get, set })`）常见用途？ → 封装双向绑定的转换层，例如把子组件 `v-model` 映射到 Pinia store 状态或拼接/拆分字段。

---

### ★ 7. `watch` 与 `watchEffect` 的区别？如何控制执行时机与清理副作用？

**答案要点：**
1. **核心差异对比**：

| 对比维度 | `watch` | `watchEffect` |
| --- | --- | --- |
| 依赖声明 | **显式指定**数据源（ref / reactive / getter / 数组） | **自动收集**回调内部同步访问的所有响应式数据 |
| 首次执行 | 默认**惰性**（数据变化才执行），需 `immediate: true` 才会立即执行 | **立即执行**一次以收集依赖 |
| 新旧值 | 可同时拿到 `newVal` 与 `oldVal` | 无法直接获取旧值 |
| 适用场景 | 精准监听特定字段变化、需要对比新旧值、惰性触发 | 多个依赖联动产生同一副作用（如筛选条件组合请求） |

2. **执行时机（`flush` 选项）**：
   - `'pre'`（默认）：在组件 **DOM 更新之前**执行（通过调度器进入微任务队列并排在组件渲染任务之前）；
   - `'post'`（对应别名 `watchPostEffect`）：在组件 **DOM 更新之后**执行，适合需要读取更新后真实 DOM 尺寸/滚动位置的场景；
   - `'sync'`（对应别名 `watchSyncEffect`）：数据变化时**同步立即执行**，无批量去重，慎用（高频修改会造成严重性能损耗）。
3. **深浅监听与 Vue 3.5 `deep: number`**：
   - 监听 `reactive` 对象时默认开启深层监听；监听返回对象的 getter（`() => state.obj`）默认**浅层监听**（仅对象引用替换才触发），需显式配置 `deep: true` 或 Vue 3.5 新增的 `deep: 2`（限制递归深度，避免性能灾难）。
4. **清理副作用（解决异步竞态）**：
   - 回调第 3 个参数 `onCleanup(fn)` 或 Vue 3.5 的 `onWatcherCleanup(fn)` 注册的清理函数，会在**下次回调执行前**以及**组件卸载/停止侦听时**自动调用，常用于取消上一次未完成的 `AbortController` 请求或清除定时器。
   - **注意**：`watchEffect` 仅在首个 `await` **之前**同步读取的响应式属性会被追踪；`onWatcherCleanup` 也必须在 `await` 之前同步注册。

**代码：**
```ts
import { ref, watchEffect, onWatcherCleanup } from 'vue'

const userId = ref(1)
const userInfo = ref(null)

// flush: 'post' 等价于 watchPostEffect；once: true (Vue 3.4+) 仅触发一次
const stop = watchEffect(async () => {
  const id = userId.value // ✅ 同步读取，被自动追踪
  const controller = new AbortController()
  onWatcherCleanup(() => controller.abort()) // ✅ 同步注册清理函数

  const res = await fetch(`/api/user/${id}`, { signal: controller.signal })
  userInfo.value = await res.json()
})

// 需要时可手动停止侦听（异步创建的 watcher 必须手动 stop 防止内存泄漏）
// stop()
```

**追问点：**
- 在 `setTimeout` 或 `async` 函数回调之后创建的 `watch` 会随组件卸载自动销毁吗？ → **不会**！只有同步在 `setup()` 期间创建的 watcher 会绑定到当前组件的 `EffectScope` 并自动清理；异步创建的必须手动调用返回的 `stop()` 函数，或使用 `effectScope()` 统一管理。
- `watch` 配置 `once: true`（Vue 3.4+）是什么作用？ → 回调仅在源数据首次变化时触发一次，随后自动停止侦听。

---

### ★ 8. `nextTick` 的实现原理与 Vue 的异步更新队列机制？

**答案要点：**
1. **为什么需要异步更新队列？**
   - 如果同步修改数据 100 次（例如 `for (let i = 0; i < 100; i++) count.value++`），同步渲染 DOM 会导致 100 次无意义的重排重绘；
   - Vue 将同一事件循环（Tick）内的所有响应式变更触发的组件更新任务（`job`）推入一个**异步缓冲队列**，利用 **去重** 机制确保每个组件在同一 Tick 最多只更新一次，并在当前同步代码执行完毕后的**微任务阶段**统一 flush 更新 DOM。
2. **队列调度与去重细节（`scheduler.ts`）**：
   - 每个组件更新任务都有唯一 `id`（父组件 `id` 小于子组件 `id`）；
   - 入队时按 `id` **升序插入并去重**：确保**先更新父组件再更新子组件**（若父组件更新导致子组件卸载，则可跳过子组件更新），同时避免同一组件重复入队；
   - Vue 3 调度器内部维护三类队列：**Pre 队列**（`flush: 'pre'` 的 watcher）→ **主更新队列**（组件渲染 update）→ **Post 队列**（`flush: 'post'` 的 watcher、生命周期 `updated`/`mounted` 钩子）。
3. **`nextTick` 的实现原理**：
   - Vue 3 不再像 Vue 2 那样兼容 `Promise` → `MutationObserver` → `setImmediate` → `setTimeout` 四级降级，而是**直接使用原生 `Promise.resolve().then(...)`**；
   - 调用 `nextTick(fn)` 时，会将 `fn` 挂载到**当前正在执行的队列刷新 Promise（`currentFlushPromise`）** 的 `.then()` 之后；
   - 因此，当你在修改数据之后调用 `await nextTick()`，此时微任务队列中的 DOM 更新已经 flush 完成，可以安全读取最新的 DOM 状态。

**代码：**
```js
// Vue 3 scheduler & nextTick 核心逻辑精简版
const resolvedPromise = Promise.resolve()
let currentFlushPromise = null
const queue = []
let isFlushing = false
let isFlushPending = false

function queueJob(job) {
  if (!queue.includes(job)) {
    queue.push(job) // 源码按 job.id 二分插入排序
    queueFlush()
  }
}

function queueFlush() {
  if (!isFlushing && !isFlushPending) {
    isFlushPending = true
    currentFlushPromise = resolvedPromise.then(flushJobs)
  }
}

function flushJobs() {
  isFlushPending = false
  isFlushing = true
  try {
    queue.sort((a, b) => a.id - b.id) // 父先于子
    for (let i = 0; i < queue.length; i++) {
      queue[i]()
    }
  } finally {
    queue.length = 0
    isFlushing = false
    currentFlushPromise = null
  }
}

function nextTick(fn) {
  const p = currentFlushPromise || resolvedPromise
  return fn ? p.then(fn) : p
}
```

**追问点：**
- 如果在修改数据**之前**就调用 `nextTick(cb)`，回调里能拿到更新后的 DOM 吗？ → **不能**！因为调用时 `currentFlushPromise` 还是 `null`，`cb` 会先于随后的 `flushJobs` 入队执行；必须在修改数据**之后**调用 `nextTick`。
- `nextTick` 回调执行时，浏览器已经完成页面绘制（Repaint）了吗？ → **没有**。`nextTick` 是微任务，执行时 DOM 树已更新（可读取 `offsetHeight` 等布局属性），但浏览器像素绘制发生在微任务清空之后、下一帧渲染阶段（`requestAnimationFrame` 前后）。

---

## 二、虚拟 DOM、Diff 算法与编译优化

### ★ 9. 虚拟 DOM 的价值是什么？Vue 2 双端 Diff 与 Vue 3 快速 Diff（含 LIS）有何区别？

**答案要点：**
1. **虚拟 DOM（VNode）的核心价值**：
   - 本质是用轻量级 JS 对象描述真实 DOM 结构。**注意**：虚拟 DOM **并不比精细手写原生 DOM 更快**，它的真正价值在于：
     1. 提供**声明式编程抽象**，在可维护性与大多数场景下的性能之间取得最优平衡（兜底性能下限）；
     2. 借助同层 Diff 将零散的状态变化聚合为最小化的真实 DOM 操作；
     3. **跨平台渲染能力**（一套 VNode 可对接 Web DOM、SSR 字符串、Canvas、Weex/小程序/自定义渲染器 `createRenderer`）。
2. **Vue 2 双端 Diff vs Vue 3 快速 Diff 对比**：

| 对比维度 | Vue 2（双端比较算法） | Vue 3（快速 Diff 算法 `patchKeyedChildren`） |
| --- | --- | --- |
| 预处理步骤 | 无专门前后预处理，直接进入四指针循环 | **先同步头尾相同节点**（前序遍历 + 后序遍历），快速收窄乱序区间 |
| 乱序处理 | 4 种猜想比对（头头/尾尾/头尾/尾头），不命中再在旧列表中查找并移动 | 建立新子序列 `key -> newIndex` 映射表，遍历旧序列复用节点并记录位置映射数组 `newIndexToOldIndexMap` |
| DOM 移动优化 | 找到即移动，可能产生多次冗余 `insertBefore` | 计算 `newIndexToOldIndexMap` 的 **最长递增子序列（LIS）**，LIS 中的节点**原地不动**，仅移动非 LIS 节点，**DOM 移动次数理论最少** |
| 时间复杂度 | 最坏 `O(n²)`，平均 `O(n)` | 预处理 `O(n)` + 映射 `O(n)` + LIS 二分优化 `O(k log k)`（`k` 为乱序区间长度） |

3. **Vue 3 快速 Diff 的 5 步执行流程**：
   1. **从头同步（sync from start）**：`i` 从 0 递增，类型与 `key` 相同则直接 `patch`；
   2. **从尾同步（sync from end）**：`e1`、`e2` 分别从旧、新数组末尾递减，相同则 `patch`；
   3. **仅剩新增（`i > e1 && i <= e2`）**：批量挂载剩余新节点；
   4. **仅剩删除（`i > e2 && i <= e1`）**：批量卸载剩余旧节点；
   5. **中间乱序区间**：
      - 用新区间构建 `keyToNewIndexMap`；
      - 遍历旧区间：不存在于 map 的直接卸载；存在的 `patch` 并记录 `newIndexToOldIndexMap[newIdx - s2] = oldIdx + 1`（`0` 代表新增）；过程中若发现新索引非递增，标记 `moved = true`；
      - 若 `moved` 为真，用**贪心 + 二分查找**求出 `newIndexToOldIndexMap` 的 **LIS 索引集合**；从后往前遍历新区间：值为 `0` 则挂载新节点；不在 LIS 中则 `insertBefore` 移动；在 LIS 中则**跳过不移动**。

**代码：**
```js
// Vue 3 求最长递增子序列（LIS）核心算法：贪心 + 二分 + 前驱回溯，O(n log n)
function getSequence(arr) {
  const p = arr.slice() // 记录每个元素的前驱索引，用于最终回溯修正
  const result = [0]    // 存放递增子序列的索引
  const len = arr.length

  for (let i = 0; i < len; i++) {
    const arrI = arr[i]
    if (arrI === 0) continue // 0 表示新挂载节点，不参与移动计算
    const lastIdx = result[result.length - 1]
    if (arr[lastIdx] < arrI) {
      p[i] = lastIdx
      result.push(i)
      continue
    }
    // 二分查找第一个 >= arrI 的位置并替换，保持尾部尽可能小
    let l = 0, r = result.length - 1
    while (l < r) {
      const mid = (l + r) >> 1
      if (arr[result[mid]] < arrI) l = mid + 1
      else r = mid
    }
    if (arrI < arr[result[l]]) {
      if (l > 0) p[i] = result[l - 1]
      result[l] = i
    }
  }
  // 从后往前根据前驱数组回溯出真正合法的递增索引序列
  let u = result.length, v = result[u - 1]
  while (u-- > 0) {
    result[u] = v
    v = p[v]
  }
  return result
}
```

**追问点：**
- 为什么要**从后往前**遍历乱序区间进行移动和挂载？ → 因为 `parent.insertBefore(el, anchor)` 需要一个已确定最终位置的**后一个节点**作为锚点 `anchor`，倒序处理能保证右侧锚点始终已经在正确位置。
- 同层比较如何判断两个 VNode 是否可复用（`isSameVNodeType`）？ → 判断 `n1.type === n2.type && n1.key === n2.key`。

---

### 10. `v-for` 中 `key` 的作用是什么？为什么不建议用 `index` 作为 `key`？

**答案要点：**
1. **`key` 的核心作用**：
   - 作为 VNode 的**唯一身份标识**，帮助 Diff 算法在列表更新（增删、排序、过滤）时精准定位“旧节点对应哪个新节点”，从而最大化**复用已有 DOM 元素和组件实例**，而不是盲目就地更新或重建。
2. **为什么不建议用 `index` 作为 `key`？**
   - **状态错乱（最严重 Bug）**：当列表头部插入、删除或排序时，所有后续元素的 `index` 都会变化。Vue 按相同 `index` 复用旧的 DOM/子组件实例，导致**非受控 DOM 状态**（如 `<input>` 输入内容、checkbox 选中态、视频播放进度）或**子组件内部局部状态**错误地“串位”到另一条数据上；
   - **性能劣化**：比如在 1000 条列表头部插入 1 条数据，用唯一 `id` 只需 1 次 `insertBefore`；用 `index` 会导致全部 1000 个节点的内容都被重新 `patch`，并在尾部多新建 1 个节点；
   - **过渡动画异常**：`<TransitionGroup>` 依赖 `key` 追踪元素位移，用 `index` 会导致增删元素时总是最后一个元素触发动画。
3. **什么时候可以用 `index`？**
   - 仅当列表**纯静态展示**、永不排序/过滤、且绝不会在中间或头部增删（如纯分页只读渲染）且无子组件内部状态时才可勉强使用；即便如此，有唯一稳定业务 ID 时也应始终优先用 `item.id`。
4. **反模式提醒**：绝不要用 `Math.random()` 或 `Date.now()` 当 `key`，这会导致每次渲染 `key` 都变化，强行销毁并重建整个列表 DOM。

**追问点：**
- 不写 `key` 时 Vue 默认如何更新列表？ → 走 `patchUnkeyedChildren`（**就地更新策略**）：按数组下标逐一比对最小长度内的节点并直接修改内容，多出则新增/删除，行为与 `key="index"` 基本一致。
- 利用 `key` 有什么正向妙用？ → 给组件绑定 `:key="resetId"`，改变 `key` 可以**强制销毁并重建组件实例**（常用于切换路由参数复用同一组件时彻底重置内部状态，或重新触发入场动画）。

---

### ★ 11. Vue 3 在编译阶段做了哪些核心优化？（PatchFlag、静态提升、事件缓存、Block Tree）

**答案要点：**
Vue 3 性能大幅领先 Vue 2 的核心原因不仅是 Proxy，更关键的是**编译时 + 运行时协同优化（靶向更新）**，把传统虚拟 DOM 随**模板总大小**增长的 `O(n)` Diff，降维到仅随**动态节点数量**增长。

1. **PatchFlag（补丁标记）**：
   - 编译模板时，静态分析每个动态节点究竟哪些部分会变，生成一个位掩码标记（如 `1 /* TEXT */`、`2 /* CLASS */`、`4 /* STYLE */`、`8 /* PROPS */`）；
   - 运行时 `patchElement` 直接通过位运算 `patchFlag & PatchFlags.TEXT` **只更新变化的属性/文本**，跳过全量 props 遍历。
2. **Block Tree 与动态节点收集（`dynamicChildren`）**：
   - 每个根节点或带结构指令（`v-if`、`v-for`）的节点会被编译为一个 **Block**（调用 `openBlock()` / `createElementBlock()`）；
   - Block 内部维护一个扁平数组 `dynamicChildren`，**仅收集带有 PatchFlag 的后代动态节点**；
   - 更新时直接遍历这个扁平数组做靶向 Diff，**完全跳过中间任意层级的静态嵌套节点**。
3. **静态提升（`hoistStatic`）**：
   - 将纯静态节点的 `createVNode` 提升到 `render` 函数**外部**，只创建一次并永久复用，避免每次重渲染重复创建 VNode 对象与 GC 压力；
   - 当连续静态节点超过阈值（默认 20 个，或包含大量静态属性）时，进一步触发 **预字符串化（`stringifyStatic`）**，直接编译为 `createStaticVNode('<div>...</div>')`，挂载时直接用 `innerHTML` 一次性插入。
4. **事件侦听器缓存（`cacheHandlers`）**：
   - 模板中的内联事件如 `@click="count++"` 会被自动缓存在 `_cache[0]` 中；
   - 避免每次父组件重渲染都生成新的函数引用，从而**避免子组件因 `props`（事件回调）引用变化而无意义重渲染**（同时该节点不再需要 `PatchFlags.PROPS`）。
5. **Tree-shaking 友好**：
   - 编译产物按需 ES import 运行时辅助函数（如 `createElementVNode`、`toDisplayString`、`vShow`），未用到的指令和内置组件（如 `Transition`、`KeepAlive`）在打包阶段会被彻底剔除。

**代码：**
```js
// 模板：
// <div>
//   <p class="static">静态文案</p>
//   <p @click="inc">{{ count }}</p>
// </div>

// 编译后核心产物示意：
const _hoisted_1 = createElementVNode("p", { class: "static" }, "静态文案", -1 /* HOISTED */)

function render(_ctx, _cache) {
  return (openBlock(), createElementBlock("div", null, [
    _hoisted_1, // 静态提升，直接复用
    createElementVNode("p", {
      // 事件缓存，避免每次创建新闭包
      onClick: _cache[0] || (_cache[0] = (...args) => (_ctx.inc && _ctx.inc(...args)))
    }, toDisplayString(_ctx.count), 1 /* TEXT */) // PatchFlag = 1，更新时只比对文本
  ]))
}
```

**追问点：**
- 为什么 `v-if` 和 `v-for` 必须各自开启一个新的子 Block？ → 因为 `v-if`/`v-for` 会改变 DOM 树结构，导致外层 Block 收集到的 `dynamicChildren` 长度和顺序不再固定；将它们作为嵌套 Block 独立维护后，Block Tree 仍能在各分支内部享受靶向更新。
- 为什么在 Vue 3 中手写 `h()` / JSX 渲染函数往往比模板慢？ → 手写 JSX/渲染函数难以做完整的静态分析，无法自动生成 PatchFlag、静态提升和 Block Tree（除非配合专门插件如 `@vue/babel-plugin-jsx` 的有限优化）。

---

### 12. 什么是 Vapor Mode（无虚拟 DOM 编译模式）？它的核心思路和定位是什么？

**答案要点：**
1. **核心定位**：
   - **Vapor Mode** 是 Vue 团队研发的一种**可选的、无虚拟 DOM（No Virtual DOM）的编译策略**（借鉴 Solid.js 思路），目标是让性能敏感场景获得接近原生 JS 的极致渲染性能与极低内存占用，同时保持现有 Vue SFC 语法和 `@vue/reactivity` 响应式模型不变。
2. **核心实现思路**：
   - **跳过 VNode 创建与 Diff**：编译阶段直接把模板静态 HTML 结构抽成原生 `template()` 片段（通过 `cloneNode(true)` 高效克隆整棵静态 DOM）；
   - **细粒度直接 DOM 绑定**：编译器为每个动态绑定生成精准的响应式 `renderEffect`，数据变化时**直接调用原生 DOM API**（如 `setText(el, val)`、`setClass(el, cls)`），完全绕过组件级重渲染和虚拟 DOM Diff。
3. **渐进式与生态兼容定位**：
   - **非破坏性、可按组件粒度混用**：不需要全量重写项目，Vapor 组件可以无缝嵌入现有 VDOM 应用的局部性能热点（如大数据表格、高频实时看板），也可以作为纯 Vapor 应用运行（不打包 VDOM 运行时，基础包体积大幅减小）；
   - **与主流 VDOM 模式共存**：VDOM 模式在高度动态渲染函数（`h()` / JSX）和复杂生态组件上仍具灵活性，Vapor Mode 专注于 `<script setup>` + Composition API 模板的极致性能路径。

**追问点：**
- Vapor Mode 为什么比 Vue 3 现有 Block Tree + PatchFlag 还能更快？ → Block Tree 依然需要每次重跑组件 `render` 函数生成新的 VNode 对象并做动态数组遍历；Vapor Mode 在挂载时建立信号到 DOM 节点的直接连线，更新时**连组件渲染函数都不再重新执行**，实现真正的 DOM 节点级精确更新。
- Vue 3.5 的链表响应式重构和 Vapor Mode 有什么关系？ → 3.5 引入的低内存、高性能响应式内核（后来进一步演进为 `alien-signals` 思想）正是为 Vapor Mode 细粒度大量独立 `effect` 的低开销运行打下基础。

---

## 三、组件化、生命周期与内置能力

### ★ 13. Composition API 与 Options API 的核心区别？`<script setup>` 的编译原理是什么？

**答案要点：**
1. **Composition API vs Options API 对比**：

| 对比维度 | Options API (`data`/`methods`/`computed`/`watch`) | Composition API (`setup` / `<script setup>`) |
| --- | --- | --- |
| 代码组织 | 按**选项类型**割裂，同一业务功能散落在文件各处（大组件“反复横跳”） | 按**业务关注点**聚合，一个功能的数据、计算、监听、方法写在一起 |
| 逻辑复用 | 依赖 Mixin，存在命名冲突、来源不明、隐式依赖问题 | 通过 **Composable 函数**（`useXxx`）复用，输入输出显式清晰 |
| TypeScript 支持 | 依赖 `this` 上下文推导，类型推导复杂且脆弱 | 纯函数 + 变量声明，天然极佳的 TS 类型推导 |
| Tree-shaking | 实例选项绑定在 `this` 上，难以按需裁剪 | 按需导入 API，打包体积极小 |

2. **`<script setup>` 的编译原理（编译时语法糖）**：
   - 本质上是 `@vue/compiler-sfc` 在编译阶段执行的一套**代码转换宏**，并无独立运行时开销：
     1. 整个 `<script setup>` 顶层代码会被包裹进组件导出的 `setup(__props, { expose: __expose })` 函数体中；
     2. **顶层绑定自动暴露给模板**：不需要手动 `return {}`。在生产模式下编译为 **内联渲染函数（inline template）**，模板直接通过闭包访问顶层变量（跳过 `proxy` 代理层查找，访问更快）；开发模式返回一个 `__returned__` 对象配合 DevTools；
     3. **编译器宏原地转换**：`defineProps`、`defineEmits`、`defineExpose`、`defineOptions`、`defineSlots`、`defineModel` 并非真实运行时函数，编译时会被提取并改写为组件选项（`props`、`emits`）和标准 API 调用；
     4. **顶层 `await` 支持**：若 `<script setup>` 出现顶层 `await`，会被编译为 `async setup()`（配合 `withAsyncContext` 保留组件实例上下文，以便 `await` 之后调用生命周期钩子依然有效），并自动作为 `<Suspense>` 的异步依赖。

**代码：**
```vue
<!-- 源码 -->
<script setup lang="ts">
import { ref } from 'vue'
const props = defineProps<{ title: string }>()
const count = ref(0)
defineExpose({ count })
</script>
<template><h1>{{ props.title }} - {{ count }}</h1></template>
```
```js
// 编译后核心结构示意（生产内联模式）
export default {
  props: { title: { type: String, required: true } },
  setup(__props, { expose: __expose }) {
    const props = __props
    const count = ref(0)
    __expose({ count }) // 默认关闭组件实例暴露，仅暴露显式声明的属性
    return (_ctx, _cache) => (
      openBlock(),
      createElementBlock("h1", null, toDisplayString(props.title) + " - " + toDisplayString(count.value), 1 /* TEXT */)
    )
  }
}
```

**追问点：**
- 为什么 `<script setup>` 组件默认是“关闭”的（父组件通过模板 `ref` 访问不到内部属性）？ → 强制良好的封装边界，防止父组件耦合子组件私有实现；必须通过 `defineExpose({ ... })` 显式暴露公共方法或属性。
- 如果既要用 `<script setup>` 又要定义组件 `name` 或 `inheritAttrs: false` 怎么办？ → Vue 3.3+ 直接使用内置宏 `defineOptions({ name: 'MyComp', inheritAttrs: false })`，不再需要额外写一个普通 `<script>` 块。

---

### ★ 14. Vue 3 生命周期全流程是怎样的？（含 Vue 2/3 对应与父子组件执行顺序）

**答案要点：**
1. **Vue 2 与 Vue 3 生命周期对照表**：

| 阶段 | Vue 2 (Options API) | Vue 3 (Options API) | Vue 3 (Composition API) | 典型用途 |
| --- | --- | --- | --- | --- |
| 创建前/后 | `beforeCreate` / `created` | `beforeCreate` / `created` | **`setup()` 直接替代** | 初始化状态、发起无需 DOM 的异步请求 |
| 挂载前 | `beforeMount` | `beforeMount` | `onBeforeMount` | DOM 尚未生成，较少使用 |
| 挂载后 | `mounted` | `mounted` | `onMounted` | 访问真实 DOM、初始化图表/第三方库、绑定事件 |
| 更新前 | `beforeUpdate` | `beforeUpdate` | `onBeforeUpdate` | 读取更新前的 DOM 状态（如滚动位置） |
| 更新后 | `updated` | `updated` | `onUpdated` | 访问更新后的 DOM（**切忌在此修改响应式数据导致死循环**） |
| 卸载前 | `beforeDestroy` | `beforeUnmount` | `onBeforeUnmount` | 清理定时器、解绑原生事件、断开 WebSocket、销毁图表 |
| 卸载后 | `destroyed` | `unmounted` | `onUnmounted` | 确认完全卸载后的收尾逻辑 |
| 缓存激活/失活 | `activated` / `deactivated` | `activated` / `deactivated` | `onActivated` / `onDeactivated` | `<KeepAlive>` 缓存组件重新拉取/暂停轮询 |
| 错误捕获 | `errorCaptured` | `errorCaptured` | `onErrorCaptured` | 捕获后代组件错误（返回 `false` 阻止继续冒泡） |
| 调试钩子 | 无 | `renderTracked` / `renderTriggered` | `onRenderTracked` / `onRenderTriggered` | 仅开发模式，排查多余重渲染的依赖元凶 |

2. **父子组件生命周期执行顺序（面试必考）**：
   - **首次挂载（由外到内创建，由内到外挂载）**：
     `父 setup` → `父 onBeforeMount` → `子 setup` → `子 onBeforeMount` → **`子 onMounted`** → **`父 onMounted`**
   - **父组件触发子组件更新**：
     `父 onBeforeUpdate` → `子 onBeforeUpdate` → **`子 onUpdated`** → **`父 onUpdated`**
     （注意：若仅父组件自身状态变、未影响子组件 props/插槽，子组件**不会**触发更新）
   - **组件卸载（Vue 3 实测顺序）**：
     `父 onBeforeUnmount` → `子 onBeforeUnmount` → **`子 onUnmounted`** → **`父 onUnmounted`**

**追问点：**
- 为什么初始化接口请求通常放在 `setup()` 顶层（或 Vue 2 的 `created`）而不是 `onMounted`？ → 放在 `setup()` 可以更早发出网络请求、减少首屏等待时间，且在 SSR 中 `onMounted` 根本不会执行；但如果请求依赖真实 DOM 尺寸，则放 `onMounted`。
- 在 `setup()` 中能否多次调用 `onMounted()`？ → **可以**！Composition API 的生命周期钩子允许在同一个组件内注册多次（按注册顺序依次执行），这也是 Composable 能够独立封装完整生命周期的原因。

---

### ★ 15. Vue 3 组件通信有哪些方式？各自适用什么场景？

**答案要点：**
按组件层级关系分为四大类，共 7 种主流方案：

| 通信方式 | 适用层级 | 特点与最佳实践 |
| --- | --- | --- |
| **`props` / `emits`** | 父子组件 | 最核心的标准单向数据流；Vue 3 推荐始终用 `defineProps` / `defineEmits` 声明类型 |
| **`v-model` / `defineModel`** | 父子组件（表单/双向绑定） | `props` + `emits` 的语法糖，支持多 `v-model` 与自定义修饰符，Vue 3.4+ 首选 `defineModel` |
| **`defineExpose` + 模板 `ref`** | 父直接调用子方法 | 如父组件调用子表单的 `validate()` / `reset()`，保持子组件封装性 |
| **`$attrs` / `useAttrs()`** | 跨层级透传（二次封装组件） | 包含父组件传入但未被 `defineProps`/`defineEmits` 消费的所有属性与事件（Vue 3 已将 `$listeners` 合并进 `$attrs`），常配合 `v-bind="$attrs"` |
| **`provide` / `inject`** | 祖先 ↔ 任意深度后代 | 解决“Props 逐层透传（Prop Drilling）”；推荐用 `Symbol` 作 key，并用 `readonly()` 包裹状态 + 提供修改函数 |
| **Pinia（全局状态库）** | 任意组件（全局共享业务状态） | 用户信息、权限、主题、购物车等跨页面共享状态的首选 |
| **事件总线 `mitt`** | 任意非父子组件（轻量事件通知） | Vue 3 移除了 `$on`/`$off`/`$once`，仅在极轻量跨组件一次性事件通知时使用，**记得在 `onUnmounted` 解绑**，大型项目优先 Pinia |

**代码：**
```ts
// 推荐的 provide / inject 类型安全 + 只读防篡改写法
// keys.ts
import type { InjectionKey, Ref } from 'vue'
export interface ThemeCtx {
  theme: Readonly<Ref<'light' | 'dark'>>
  toggle: () => void
}
export const ThemeKey: InjectionKey<ThemeCtx> = Symbol('Theme')

// 祖先组件
const theme = ref<'light' | 'dark'>('light')
provide(ThemeKey, {
  theme: readonly(theme),
  toggle: () => { theme.value = theme.value === 'light' ? 'dark' : 'light' }
})

// 任意后代组件
const ctx = inject(ThemeKey)!
```

**追问点：**
- Vue 3 为什么移除了 `$children` 和 `$listeners`？ → `$children` 顺序不可靠且破坏封装（应使用模板 `ref` 或 `provide/inject`）；`$listeners` 合并进 `$attrs` 后，事件统一表现为 `onXxx` 属性，简化了高阶/包装组件的透传逻辑。
- 为什么封装 UI 组件库二次包装组件时常配 `inheritAttrs: false`？ → 默认 `$attrs` 会自动挂载到组件根元素上；若想透传给内部的 `<input>` 而不是外层 `<div>`，就需要关闭默认继承，再在 `<input v-bind="$attrs" />` 手动绑定。

---

### ★ 16. `v-model` 的实现原理是什么？多 `v-model` 与 Vue 3.4 `defineModel` 如何工作？

**答案要点：**
1. **底层原理（本质是语法糖）**：
   - **作用在原生表单元素上**：根据元素类型与 `type` 自动绑定对应 DOM 属性与事件（`<input type="text">` → `:value` + `@input`；`checkbox/radio` → `:checked` + `@change`；`<select>` → `:value` + `@change`），并在中文输入法 IME 组合期间自动处理 `compositionstart/end` 避免拼音上屏抖动。
   - **作用在自定义组件上**：
     - Vue 2 默认是 `:value` + `@input`（单个组件只能有一个 `v-model`，多个靠 `.sync`）；
     - Vue 3 统一改为 **`:modelValue` + `@update:modelValue`**，废弃 `.sync`，直接支持**多个具名 `v-model`**（如 `v-model:title="t"` 编译为 `:title="t" @update:title="v => t = v"`），且支持**自定义修饰符**（`modelModifiers` / `titleModifiers`）。
2. **Vue 3.4+ `defineModel()` 原理**：
   - 传统写法需要在子组件手写 `defineProps(['modelValue'])` + `defineEmits(['update:modelValue'])` + 可写 `computed`，非常繁琐；
   - `const model = defineModel<string>()` 是一个**编译器宏**，编译时自动：
     1. 向组件注入 `modelValue` prop 与 `update:modelValue` emit；
     2. 在运行时调用 `useModel(props, 'modelValue')`，返回一个与父组件双向同步的 `ref`：读取 `model.value` 返回 `props.modelValue`，写入 `model.value = x` 自动触发 `emit('update:modelValue', x)`（即使父组件未传该 prop，也能作为本地 ref 正常工作，因为内部维护了 `localValue`）。

**代码：**
```vue
<!-- 子组件：Vue 3.4+ defineModel 支持多 v-model 与修饰符 -->
<script setup lang="ts">
// 默认 v-model + 自定义修饰符 .capitalize
const [title, titleModifiers] = defineModel<string>('title', {
  set(value) {
    return titleModifiers.capitalize
      ? value.charAt(0).toUpperCase() + value.slice(1)
      : value
  }
})
const count = defineModel<number>('count', { default: 0 })
</script>

<template>
  <input v-model="title" />
  <button @click="count++">{{ count }}</button>
</template>

<!-- 父组件使用：
<Child v-model:title.capitalize="pageTitle" v-model:count="num" />
-->
```

**追问点：**
- 使用 `defineModel({ default: 0 })` 时有个什么经典坑？ → 如果父组件没有传 `v-model` 对应的 prop，而子组件设置了 `default`，父组件这边对应值为 `undefined`、子组件内部却是 `0`，两边初始不同步（需注意默认值语义）。
- `v-model` 的内置修饰符 `.lazy`、`.number`、`.trim` 底层分别做了什么？ → `.lazy` 把监听事件从 `input` 改为 `change`；`.number` 用 `parseFloat` 尝试转数值；`.trim` 对输入字符串调用 `.trim()`。

---

### 17. `v-if` 与 `v-show` 的区别？`v-for` 与 `v-if` 的优先级在 Vue 2 和 Vue 3 中有何差异？

**答案要点：**
1. **`v-if` vs `v-show` 对比**：

| 对比维度 | `v-if` | `v-show` |
| --- | --- | --- |
| 底层实现 | **条件渲染**：为 `false` 时不创建 DOM（仅留注释占位节点），切换时真正销毁/重建 DOM 与子组件 | **CSS 切换**：始终渲染真实 DOM，仅通过行内样式 `display: none` 切换显隐 |
| 生命周期 | 切换会触发子组件的 `setup`/`mounted` 与 `unmounted` | 仅首次挂载执行一次生命周期，切换不触发生命周期 |
| 开销特征 | **初始渲染开销低**（惰性），**频繁切换开销高** | **初始渲染开销高**，**频繁切换开销极低** |
| 支持 `<template>` | 支持（且支持 `v-else` / `v-else-if`） | 不支持 `<template>`（没有真实 DOM 可挂 `style`） |
| 适用场景 | 权限控制、弹窗/抽屉首次懒渲染、运行时极少切换 | Tab 面板切换、折叠菜单、高频显隐交互 |

2. **`v-for` 与 `v-if` 放在同一元素上的优先级差异**：
   - **Vue 2**：`v-for` 优先级 **高于** `v-if`。每次渲染都会先遍历整个列表，再逐项判断 `v-if`，造成严重性能浪费；
   - **Vue 3**：`v-if` 优先级 **高于** `v-for`。这意味着 **`v-if` 条件中无法访问 `v-for` 作用域内的循环变量 `item`**，直接同写会报错（`item is undefined`）。
3. **最佳实践（Vue 2 / 3 通用）**：
   - **永远不要在同一标签上同时写 `v-for` 和 `v-if`**：
     - 如果是按每一项的条件过滤列表 → 用 **`computed` 预先过滤出目标数组**再 `v-for`（既避免无效遍历又能复用缓存）；
     - 如果是按外部开关控制整个列表是否显示 → 把 `v-if` 提升到外层容器或 `<template v-if="show">` 上。

**追问点：**
- 如果被 `v-show` 隐藏的元素原本就有 `display: flex`，`v-show` 从 `false` 切回 `true` 会把 `flex` 覆盖成 `block` 吗？ → **不会**！Vue 在挂载前会用私有属性（`_vod`）记录元素原本的 `display` 值，隐藏时设为 `none`，恢复时还原为原本的 `_vod` 值。

---

### 18. 插槽（默认、具名、作用域插槽）的底层实现原理是什么？

**答案要点：**
1. **核心本质**：
   - 在 Vue 3 中，**所有插槽（默认、具名、作用域）本质上都被编译成了返回 VNode 数组的函数**，存放在父组件传给子组件的 `children` 对象中（形如 `{ default: () => [...], header: (slotProps) => [...] }`）；
   - 子组件模板中的 `<slot name="header" :row="item" />` 会被编译为 `renderSlot($slots, 'header', { row: item })`，即**在子组件渲染时调用父组件传进来的插槽函数**并传入子组件数据。
2. **三类插槽的区别**：
   - **默认插槽**：键名为 `default` 的插槽函数；
   - **具名插槽**：键名为自定义名称（如 `header`、`footer`），允许父组件向子组件不同位置分发内容；
   - **作用域插槽（Scoped Slots）**：子组件调用插槽函数时传入参数对象（如 `{ item, index }`），父组件通过 `#default="{ item }"` 接收参数，实现**“子组件管数据与逻辑，父组件管 UI 样式”**的反转控制（常用于 Table 列自定义、List 列表项）。
3. **Vue 3 的插槽更新优化（与 Vue 2 重要区别）**：
   - Vue 2 中普通插槽在父组件渲染时就已求值生成 VNode，父组件任何状态变化都容易导致子组件被动重渲染；
   - Vue 3 将所有插槽统一延迟为**函数**，插槽函数在**子组件渲染作用域内执行**，因此插槽内读取的响应式依赖会精确收集到**子组件**（或按需标记为动态/稳定插槽 `$stable`），避免不必要的父子连带重渲染。

**代码：**
```js
// 父组件：<MyTable><template #cell="{ row }">{{ row.name }}</template></MyTable>
// 编译后传给 MyTable 的 slots 对象：
createVNode(MyTable, null, {
  cell: withCtx(({ row }) => [createTextVNode(toDisplayString(row.name), 1)]),
  _: 1 // SlotFlags.STABLE，告知运行时该插槽结构稳定，父组件更新时子组件无需强制更新
})

// 子组件：<slot name="cell" :row="currentRow">默认回退内容</slot>
// 编译后：
renderSlot(_ctx.$slots, "cell", { row: _ctx.currentRow }, () => [
  createTextVNode("默认回退内容")
])
```

**追问点：**
- 如何在 `<script setup>` 中为插槽提供 TypeScript 类型检查？ → 使用 Vue 3.3+ 内置宏 `defineSlots<{ default(props: { item: Row }): any }>()`，IDE 和 `vue-tsc` 会自动校验父组件作用域插槽的参数类型。
- `useSlots()` 与 `$slots` 常见使用场景？ → 判断父组件是否传入了某个具名插槽（如 `v-if="$slots.footer"`），决定是否渲染外层包裹 DOM（避免渲染空壳 `<footer>`）。

---

### ★ 19. `<KeepAlive>` 的实现原理是什么？（LRU 缓存策略、生命周期与陷阱）

**答案要点：**
1. **核心定位**：`<KeepAlive>` 是一个**抽象内置组件**（自身不渲染任何真实 DOM），用于缓存动态组件实例，在组件切走时不销毁 DOM 与响应式状态，切回时直接复用，常用于多 Tab 后台页面或列表→详情返回保留滚动位置。
2. **底层实现原理（Vue 3 `KeepAlive.ts`）**：
   - **缓存数据结构**：内部维护 `cache = new Map<CacheKey, VNode>()`（键为组件 `vnode.key ?? vnode.type`，值为完整 VNode 及关联的 `component` 实例）与 `keys = new Set<CacheKey>()`（利用 JS `Set` 的插入顺序维护访问时序）；
   - **隐藏而非卸载（`deactivate`）**：当缓存组件切走时，Vue 不会调用真正的 `unmount`，而是将该组件的真实 DOM 节点**移动（`move`）到一个内存中的隐藏容器 `storageContainer = createElement('div')`**，同时暂停其响应式更新并触发 **`onDeactivated`**；
   - **激活恢复（`activate`）**：再次切回命中缓存时，把 DOM 从隐藏容器移回目标挂载点，将 VNode 标记为 `ShapeFlags.COMPONENT_KEPT_ALIVE`，补丁更新最新 `props`，并触发 **`onActivated`**；
   - **LRU（最近最少使用）淘汰策略**：
     - 每次命中缓存，先 `keys.delete(key)` 再 `keys.add(key)`，将其刷新到队尾（最新）；
     - 新增缓存超过 `max` 限制时，淘汰 `keys.values().next().value`（队首最久未使用的组件），并真正执行 `unmount` 释放内存。
3. **`include` / `exclude` 匹配机制**：
   - 支持字符串（逗号分隔）、正则或数组，匹配的是组件的 **`name` 选项**（`<script setup>` 默认会基于文件名自动推断 `name`，也可显式用 `defineOptions({ name: 'UserList' })` 指定）。
4. **生命周期执行顺序**：
   - 首次进入：`setup` → `onMounted` → **`onActivated`**；
   - 切出缓存：**`onDeactivated`**（不触发 `onUnmounted`）；
   - 再次进入：仅触发 **`onActivated`**（不重走 `setup`/`onMounted`）；
   - 被 `max` 淘汰或移出 `include`：触发 `onUnmounted`。

**代码：**
```vue
<!-- Vue Router 4 + KeepAlive 标准写法（注意与 Vue 2 写法不同） -->
<template>
  <RouterView v-slot="{ Component, route }">
    <KeepAlive :include="cachedNames" :max="10">
      <component :is="Component" :key="route.fullPath" />
    </KeepAlive>
  </RouterView>
</template>
```

**追问点：**
- 为什么 `<KeepAlive>` 嵌套 `<RouterView>` 在 Vue 3 中不能直接写 `<KeepAlive><RouterView /></KeepAlive>`？ → Vue 3 要求 `<KeepAlive>` 的直接子元素必须是具体被缓存的组件，必须通过 `<RouterView v-slot="{ Component }">` 作用域插槽把内部组件拿出来放进 `<KeepAlive>`。
- 使用 `<KeepAlive>` 时如何防止内存泄漏与陈旧数据？ → 必须配置合理的 `max` 上限；在 `onDeactivated` 中暂停定时器/轮询；在 `onActivated` 中按需刷新时效性数据。

---

### 20. 自定义指令的生命周期钩子有哪些？如何实现按钮权限指令 `v-permission`？

**答案要点：**
1. **定位**：当需要**直接操作底层真实 DOM**（且无法通过组件声明式抽象更优雅解决）时使用自定义指令，典型场景如按钮权限控制、点击外部关闭（`v-click-outside`）、图片懒加载、自动聚焦、拖拽、防抖点击。
2. **Vue 3 指令生命周期钩子（与组件生命周期对齐）**：
   - `created(el, binding, vnode)`：绑定元素的 attribute 或事件监听器应用之前；
   - `beforeMount(el, binding, vnode)`：元素插入 DOM 之前；
   - **`mounted(el, binding, vnode)`**：元素及所有子节点都已挂载到 DOM 后（最常用，可安全访问 `el.parentNode`）；
   - `beforeUpdate(el, binding, vnode, prevVnode)`：组件更新前；
   - **`updated(el, binding, vnode, prevVnode)`**：组件及子元素更新后（用于响应指令绑定值动态变化）；
   - `beforeUnmount` / `unmounted`：元素卸载前/后（清理事件监听、IntersectionObserver 等防泄漏）。
   - `binding` 核心参数：`binding.value`（绑定值）、`binding.oldValue`、`binding.arg`（参数如 `v-perm:any`）、`binding.modifiers`（修饰符）。
3. **`v-permission` 按钮级权限指令设计要点**：
   - 在 `mounted` 和 `updated` 中校验权限（支持动态切换角色/权限列表）；
   - **支持字符串或数组**，并通过修饰符 `.all`（全满足）与默认（任一满足）灵活控制；
   - 无权限时从父节点移除 `el`（若需支持运行时角色动态恢复，可用注释占位节点替换以便重新插回，或采用全局权限校验函数 + `v-if`）。

**代码：**
```ts
// directives/permission.ts
import type { Directive, DirectiveBinding } from 'vue'
import { useAuthStore } from '@/stores/auth'

// 记录被移除元素的占位注释节点，支持权限动态变化时还原
const placeholderMap = new WeakMap<HTMLElement, Comment>()

function checkPermission(el: HTMLElement, binding: DirectiveBinding<string | string[]>) {
  const { value, modifiers } = binding
  if (!value) return

  const authStore = useAuthStore()
  const required = Array.isArray(value) ? value : [value]
  const userPerms = authStore.permissions // 如 ['order:create', 'order:delete']

  const hasAuth = modifiers.all
    ? required.every(p => userPerms.includes(p))
    : required.some(p => userPerms.includes(p))

  if (!hasAuth) {
    // 移除真实 DOM，保留注释占位节点
    if (el.parentNode && !placeholderMap.has(el)) {
      const comment = document.createComment('v-permission')
      placeholderMap.set(el, comment)
      el.parentNode.replaceChild(comment, el)
    }
  } else {
    // 若之前被移除且现在有权限，还原 DOM
    const comment = placeholderMap.get(el)
    if (comment && comment.parentNode) {
      comment.parentNode.replaceChild(el, comment)
      placeholderMap.delete(el)
    }
  }
}

export const vPermission: Directive<HTMLElement, string | string[]> = {
  mounted: checkPermission,
  updated: checkPermission,
  unmounted(el) {
    placeholderMap.delete(el)
  }
}

// 注册：app.directive('permission', vPermission)
// 使用：<button v-permission="'order:delete'">删除</button>
// 使用：<button v-permission.all="['order:audit', 'order:export']">审核导出</button>
```

**追问点：**
- 把自定义指令挂在**多根节点组件（Fragment）**上会怎样？ → 指令会被忽略并抛出警告，因为指令必须作用在单一真实 DOM 元素上。
- `v-permission` 指令和 `v-if="hasPerm('xxx')"` 相比有何局限？ → `v-permission` 只移除了 DOM 节点，但该按钮/子组件在挂载前其 `setup` 和绑定表达式仍执行过一次；如果是带复杂接口请求的子组件权限控制，必须用 `v-if` 而非自定义指令。

---

### 21. `<Teleport>` 与 `<Suspense>` 的作用、原理与适用场景是什么？

**答案要点：**
1. **`<Teleport>`（传送门）**：
   - **解决痛点**：弹窗（Modal）、抽屉（Drawer）、全局 Toast 逻辑上属于某个深层子组件，但 DOM 上如果留在父容器内，会受祖先的 `overflow: hidden`、`transform`（改变 `position: fixed` 参照系）或 `z-index` 层叠上下文影响；
   - **原理**：编译器和渲染器在 `process` 阶段不把子 VNode 挂载到当前父 DOM，而是直接调用 `insert` 挂载到 `to` 指定的目标容器（如 `body` 或 `#modal-root`）。**逻辑父子关系保持不变**（`props`、`emits`、`provide/inject`、组件树冒泡照常生效）；
   - **Vue 3.5 `defer` 属性**：`<Teleport defer to="#later-target">` 允许把内容传送到**同一渲染周期内位于模板后面的目标元素**（传统模式要求目标元素在 Teleport 挂载前就已存在于 DOM 中）；
   - **`disabled` 属性**：动态切换是否传送（如视频小窗画中画与内嵌播放无缝切换，且不销毁 `<video>` 实例）。
2. **`<Suspense>`（异步依赖协调器）**：
   - **解决痛点**：组件树深层存在多个异步组件或 `async setup()` 时，无需每个子组件各自维护 `loading` 状态导致页面多处闪烁，可在顶层统一协调加载态与兜底态；
   - **原理**：`<Suspense>` 拥有 `#default` 与 `#fallback` 两个插槽。渲染 `#default` 时在内存中（离屏容器）收集整棵子树的所有异步依赖计数（`deps`）；未全部 resolve 前显示 `#fallback`；全部 resolve 后一次性把真实 DOM 切换上屏。
   - **状态标注**：截至 Vue 3.5，`<Suspense>` 在官方文档中仍标记为实验性特性（但已被 Nuxt 3 等生产框架广泛用于异步页面切换），生产使用时需配合 `onErrorCaptured` 处理异步失败边界。

**代码：**
```vue
<template>
  <!-- Teleport：支持 defer（3.5+）与 disabled -->
  <Teleport to="body" :disabled="isInline">
    <div class="modal" v-if="open">全局模态框</div>
  </Teleport>

  <!-- Suspense：统一编排异步组件或 async setup -->
  <Suspense>
    <template #default>
      <AsyncDashboard />
    </template>
    <template #fallback>
      <DashboardSkeleton />
    </template>
  </Suspense>
</template>
```

**追问点：**
- 多个 `<Teleport to="#modals">` 指向同一目标容器会覆盖吗？ → **不会**，会按挂载顺序依次追加（append）到目标容器内部。
- `<Suspense>` 与 `<KeepAlive>`、`<Transition>` 嵌套的正确顺序是什么？ → 官网规范从外到内：`<RouterView>` → `<Transition>` → `<KeepAlive>` → `<Suspense>` → `<component>`。

---

### 22. 异步组件 `defineAsyncComponent` 的原理是什么？如何配合代码分割提升首屏性能？

**答案要点：**
1. **底层原理**：
   - `defineAsyncComponent(loader)` 返回一个轻量的**高阶包装组件（AsyncComponentWrapper）**；
   - 渲染该包装组件时才触发 `loader()`（即 ES 动态导入 `() => import('./HeavyChart.vue')`），加载期间默认渲染空注释节点或配置好的 `loadingComponent`；
   - Promise resolve 后把真实组件保存到内部响应式 `ref`（`resolvedComp`），触发包装组件重新渲染，替换为真正目标组件；若超时或失败则渲染 `errorComponent` 或走 `onError` 重试策略。
2. **配合构建工具实现代码分割（Code Splitting）**：
   - Vite / Webpack / Rolldown 遇到 `import('./HeavyChart.vue')` 会自动将其拆分为独立 JS/CSS chunk，**不打入首屏主包**，仅当组件真正被条件渲染（如打开某个弹窗、切到某 Tab、进入某路由）时才按需网络拉取；
   - **Vue 3.5 `hydrate` 选项（SSR 延迟水合）**：支持 `hydrateOnVisible()`、`hydrateOnIdle()`、`hydrateOnInteraction()` 等策略，让首屏非关键交互区域延迟水合，显著降低 SSR 页面 TBT/INP。

**代码：**
```ts
import { defineAsyncComponent } from 'vue'
import LoadingSpinner from './LoadingSpinner.vue'
import ErrorTip from './ErrorTip.vue'

const HeavyEditor = defineAsyncComponent({
  loader: () => import('./HeavyEditor.vue'),
  loadingComponent: LoadingSpinner,
  delay: 200,      // 超过 200ms 才显示 loading，避免网速快时闪烁
  errorComponent: ErrorTip,
  timeout: 10000,  // 10s 超时判定失败
  onError(error, retry, fail, attempts) {
    // 弱网自动重试最多 2 次
    if (attempts <= 2) retry()
    else fail()
  }
})
```

**追问点：**
- 路由懒加载 `component: () => import('./Page.vue')` 需要再用 `defineAsyncComponent` 包一层吗？ → **不需要**！Vue Router 4 原生支持异步工厂函数，额外包一层反而会干扰路由守卫与元信息处理。
- 如何避免异步组件点击触发后出现加载卡顿？ → 对高概率访问的异步 chunk，可在浏览器空闲时通过 `<link rel="prefetch">` 或在鼠标 `mouseenter` 时提前触发 `import()` 预加载。

---

### 23. 为什么 Vue 3 不再推荐使用 Mixin？Composable 组合式函数应该如何规范封装？

**答案要点：**
1. **Vue 2 Mixin 的三大致命缺陷**：
   - **来源不清晰（不透明）**：组件引入多个 Mixin 后，模板里用到了 `this.userList`，根本看不出它来自组件自身还是哪个 Mixin；
   - **命名空间冲突**：多个 Mixin 或组件自身定义了同名 `data`、`methods` 会发生静默覆盖（合并策略复杂且容易踩坑）；
   - **隐式跨 Mixin 耦合**：Mixin A 偷偷依赖 Mixin B 注入的某个属性名，重构时极易牵一发而动全身，且 TypeScript 几乎无法正确推导。
2. **Composable（组合式函数）的核心优势**：
   - 本质是利用 Composition API 封装**有状态逻辑**的普通 JS/TS 函数（如 `useMouse`、`useRequest`、`useTable`）；
   - 输入（参数）与输出（返回值）**完全显式**，解构时可自由重命名避免冲突，天然支持完整 TS 类型推导与函数间自由组合。
3. **高质量 Composable 封装规范（面试加分项）**：
   - **命名规范**：统一以驼峰 `use` 开头（如 `usePagination`）；
   - **入参兼容响应式与普通值**：接收 `MaybeRefOrGetter<T>`，内部用 Vue 3.3+ 的 **`toValue(input)`** 统一解包（同时支持普通值、`ref`、getter 函数）；
   - **返回值规范**：始终返回**包含 `ref` 的普通对象**（而非 `reactive`），确保调用方 `const { data, loading } = useFetch()` 解构不丢响应；
   - **副作用自清理**：在内部通过 `onUnmounted` / `onScopeDispose` 自动清理事件监听、定时器、请求控制器，做到“开箱即用、零泄漏”；
   - **SSR 安全**：操作 `window`/`document` 等 DOM API 的逻辑放在 `onMounted` 中执行。

**代码：**
```ts
// composables/useFetch.ts — 符合 Vue 3.5 最佳实践的 Composable
import { ref, watchEffect, toValue, onWatcherCleanup, type MaybeRefOrGetter } from 'vue'

export function useFetch<T>(url: MaybeRefOrGetter<string>) {
  const data = ref<T | null>(null)
  const error = ref<Error | null>(null)
  const loading = ref(false)

  watchEffect(async () => {
    const endpoint = toValue(url) // 同时兼容 string、Ref<string>、() => string
    const controller = new AbortController()
    onWatcherCleanup(() => controller.abort())

    loading.value = true
    error.value = null
    try {
      const res = await fetch(endpoint, { signal: controller.signal })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      data.value = await res.json()
    } catch (e: any) {
      if (e.name !== 'AbortError') error.value = e
    } finally {
      loading.value = false
    }
  })

  return { data, error, loading } // 返回普通对象包裹 ref，支持解构
}
```

**追问点：**
- 为什么 Composable 清理副作用时，通用库作者更偏好 `onScopeDispose` 而不是 `onUnmounted`？ → `onUnmounted` 只能在组件实例内调用；`onScopeDispose` 既能在组件卸载时触发，也能在独立的 `effectScope()`（如 Pinia Store 内部）销毁时触发，通用性更强。

---

## 四、状态管理与路由生态

### ★ 24. Pinia 与 Vuex 的核心差异是什么？Setup Store 与持久化如何实现？

**答案要点：**
1. **Pinia vs Vuex 4 核心对比**：

| 对比维度 | Vuex 4 | Pinia（Vue 官方推荐） |
| --- | --- | --- |
| 核心概念 | `state` / `getters` / `mutations` / `actions` / `modules` | 仅 **`state` / `getters` / `actions`**（移除 `mutations` 与嵌套 `modules`） |
| 模块化方式 | 单一 Root Store + 嵌套命名空间 `modules`（字符串路径易出错） | **天然扁平多 Store**，按需导入，打包自动代码分割（Code Splitting） |
| TypeScript 体验 | 较差（`commit('user/setName')` 缺乏类型推导，需大量手写声明） | **极佳**，纯函数/属性调用，天然完整类型推导与自动补全 |
| 写法风格 | 仅 Options 风格 | 支持 **Options Store** 与 **Setup Store**（完美契合 Composition API） |
| 体积与生态 | 体积较大，已进入维护模式 | 极轻量（约 1~2KB gzip），完整支持 DevTools、SSR、热更新 HMR |

2. **Setup Store 写法与注意事项**：
   - `defineStore('id', () => { ... })` 中：`ref()` 就是 `state`，`computed()` 就是 `getters`，普通函数就是 `actions`；
   - **重要约定**：Setup Store 必须**返回所有 `state` 属性**，否则 SSR 水合、DevTools 追踪以及持久化插件无法感知到私有状态；另外 Setup Store 默认没有内置的 `$reset()`，需通过插件或自定义 `reset()` 方法补充。
3. **状态持久化实现方式**：
   - **方案一（工程推荐）**：使用成熟插件 `pinia-plugin-persistedstate`，按 Store 声明 `persist: { key, storage, pick: ['token'] }` 精准持久化部分字段；
   - **方案二（手写 Pinia 插件）**：利用 `pinia.use(({ store }) => { ... })` 在初始化时从 `localStorage` 恢复并调用 `store.$patch(saved)`，同时通过 `store.$subscribe((mutation, state) => ...)` 监听变更写回存储。

**代码：**
```ts
// stores/user.ts — Setup Store 示例
import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', () => {
  const token = ref('')
  const profile = ref<{ name: string; roles: string[] } | null>(null)

  const isLogin = computed(() => Boolean(token.value))

  async function login(payload: { username: string; password: string }) {
    const res = await fetch('/api/login', { method: 'POST', body: JSON.stringify(payload) })
    const data = await res.json()
    token.value = data.token
    profile.value = data.profile
  }

  function logout() {
    token.value = ''
    profile.value = null
  }

  return { token, profile, isLogin, login, logout }
}, {
  // 配合 pinia-plugin-persistedstate 仅持久化 token
  persist: { pick: ['token'] }
})
```

**追问点：**
- 什么时候用 `$patch` 批量修改状态比逐个属性赋值更好？ → 批量修改多个字段时，`$patch({ a: 1, b: 2 })` 只在 DevTools 产生一条时间旅行记录，且仅触发一次 `$subscribe` 回调（对持久化插件性能友好）。
- 在路由守卫或普通 TS 工具文件里调用 `useUserStore()` 报错 `getActivePinia() was called but there was no active Pinia` 怎么解决？ → 不要在模块顶层同步调用 `useUserStore()`（此时 `app.use(pinia)` 还没执行），应放到守卫回调或函数体内部按需调用。

---

### 25. Pinia 的底层实现原理是什么？（为何支持 `storeToRefs`、无 `mutations`）

**答案要点：**
1. **响应式底座**：
   - 每个 Pinia 实例内部创建一个根级 `effectScope(true)` 与一个响应式的 `pinia.state = ref({})` 对象；
   - 创建某个 Store 时，在根 `effectScope` 下再开启一个独立子 `effectScope`（方便 `$dispose()` 一键卸载该 Store 的所有 `computed` 和 `watch`），最终把 `state`、`getters`、`actions` 合并包装为一个 **`reactive(partialStore)`** 对象返回。
2. **为什么直接解构 Store 会丢响应，而 `storeToRefs` 不会？**
   - 因为 `useXxxStore()` 返回的是一个 `reactive` 代理对象，直接 `const { count } = store` 会丢失 Proxy 拦截；
   - **`storeToRefs(store)` 的原理**：先用 `toRaw(store)` 拿到原始对象，遍历所有属性，**只跳过函数（`actions`）和非响应式属性**，仅对 `isRef(val) || isReactive(val)` 的属性执行 `toRef(store, key)` 返回（比 Vue 原生 `toRefs` 更精准，不会把方法也错包成 ref）；
   - `actions` 是普通函数，可直接从 `store` 解构使用。
3. **为什么 Pinia 敢取消 `mutations`？**
   - 当年 Vuex 区分同步 `mutations` 与异步 `actions`，主要是为了给旧版 DevTools 提供可靠的状态快照追踪边界；
   - Pinia 借助 Vue 3 响应式系统 + `$subscribe` / `$onAction` 钩子 + 新版 DevTools 插件 API，直接就能追踪每次状态修改与 Action 调用栈，不再需要让开发者写大量冗余的 `COMMIT_TYPE` 模板代码。
4. **跨 Store 互调**：在 `actions` 或 `getters` 内部直接调用其他 `useOtherStore()` 即可（注意避免两个 Store 在初始化顶层产生同步循环引用）。

**追问点：**
- Pinia 如何实现跨请求隔离（避免 SSR 状态污染）？ → 在 SSR 中，每个 HTTP 请求都会调用 `createPinia()` 创建独立实例并通过 `app.use(pinia)` 挂载到当前请求的 `app`（底层通过 `provide/inject` 绑定到组件上下文），绝不共享全局单例。

---

### ★ 26. Vue Router 的底层原理是什么？Hash 模式与 History 模式有何区别及部署 404 如何解决？

**答案要点：**
1. **SPA 前端路由的核心本质**：
   - 在**不刷新整个页面（不重新请求 HTML）**的前提下，监听浏览器 URL 变化，匹配对应路由表中的组件配置，并通过响应式 `currentRoute` 驱动 `<RouterView>` 动态渲染目标组件。
2. **Hash 模式 vs HTML5 History 模式对比**：

| 对比维度 | Hash 模式 (`createWebHashHistory`) | History 模式 (`createWebHistory`) |
| --- | --- | --- |
| URL 形态 | 带 `#` 号（如 `/#/user/123`） | 标准干净路径（如 `/user/123`） |
| 底层 API | `location.hash` + 监听 `hashchange` 事件 | `history.pushState` / `replaceState` + 监听 `popstate` 事件 |
| HTTP 请求行为 | `#` 及其后内容**不会**随请求发给服务端 | 刷新或直接访问子路径时，完整路径会发给服务端 |
| 服务端配置 | 无需特殊配置，直接部署即用 | **必须配置 Fallback 回退到 `index.html`**，否则刷新 404 |
| SEO / 分享 | 较差（部分平台对 `#` 锚点有特殊处理，如微信支付/OAuth 回调） | 友好，完全符合标准 Web URL 语义 |

3. **History 模式部署后刷新 404 的原因与解决方案**：
   - **原因**：SPA 只有根目录一个 `index.html`。前端跳转 `/order/detail` 只是调用 `pushState` 改了地址栏，并未请求服务器；但用户**刷新页面**时，浏览器会真正向 Nginx/服务端发起 `GET /order/detail`，服务端硬盘上没有这个文件，于是返回 404。
   - **解决方案（以 Nginx 为例）**：配置 `try_files` 将找不到的静态路径统一回退给 `index.html`，交由前端 Vue Router 接管解析（同时前端路由表末尾加一个通配符 `/:pathMatch(.*)*` 渲染真正的 404 页面）。

**代码：**
```nginx
# Nginx 解决 Vue Router History 模式刷新 404
server {
  listen 80;
  server_name example.com;
  root /var/www/dist;
  index index.html;

  location / {
    # 依次查找文件 -> 目录 -> 回退到 /index.html
    try_files $uri $uri/ /index.html;
  }

  # 建议：API 代理独立配置，避免接口 404 也错误返回 index.html
  location /api/ {
    proxy_pass http://127.0.0.1:3000;
  }
}
```

**追问点：**
- 为什么调用 `history.pushState()` 不会触发 `popstate` 事件？Vue Router 是如何感知编程式跳转的？ → 浏览器规定只有前进/后退或 `history.back()/go()` 才触发 `popstate`。调用 `router.push()` 时，Vue Router 会主动执行路由匹配与守卫，并在成功后手动更新内部的响应式 `currentRoute` 和调用 `pushState`。
- 除了 Hash 和 History，Vue Router 4 还有第三种模式吗？ → `createMemoryHistory()`，完全在内存中维护历史记录，不操作浏览器地址栏，用于 **SSR 服务端渲染** 或微前端子应用/单元测试。

---

### 27. Vue Router 导航守卫的完整执行顺序是什么？

**答案要点：**
1. **三类守卫**：全局守卫（`beforeEach` / `beforeResolve` / `afterEach`）、路由独享守卫（`beforeEnter`）、组件内守卫（`beforeRouteEnter` / `beforeRouteUpdate` / `beforeRouteLeave`）。
2. **完整的 12 步导航解析流程（按精确顺序背诵）**：
   1. 导航被触发；
   2. 在**失活（即将离开）的组件**里调用 **`beforeRouteLeave`**（可用于拦截未保存表单）；
   3. 调用全局 **`beforeEach`** 守卫（最常用：登录鉴权、动态路由注入、NProgress 开始）；
   4. 若是**重用组件**（如 `/user/1` → `/user/2`），调用组件内 **`beforeRouteUpdate`**；
   5. 在目标路由配置里调用独享 **`beforeEnter`**；
   6. 解析异步路由组件（执行 `() => import(...)`）；
   7. 在**被激活的新组件**里调用 **`beforeRouteEnter`**（注意：此时组件实例**尚未创建**，无法访问 `this`，可通过 `next(vm => ...)` 回调访问；且 `<script setup>` 中不支持此钩子，需额外普通 `<script>` 块或改用 `beforeEnter`）；
   8. 调用全局 **`beforeResolve`** 守卫（所有组件内守卫和异步路由组件均已解析完，导航确认前最后一道关卡）；
   9. **导航被确认**，更新 URL；
   10. 调用全局 **`afterEach`** 钩子（无 `next`/返回值拦截能力，常用于埋点、修改 `document.title`、结束进度条）；
   11. 触发 DOM 更新；
   12. 调用 `beforeRouteEnter` 中传给 `next` 的回调函数，并将创建好的组件实例作为参数传入。
3. **Vue Router 4 推荐写法**：守卫中**不再推荐使用 `next()` 回调**（易漏调或重复调用导致死循环），推荐直接**返回 `true`/`undefined`（放行）、`false`（取消）或目标路由对象 `{ name: 'Login' }`（重定向）**。

**追问点：**
- 在 `<script setup>` 中如何使用组件内路由守卫？ → Vue Router 4 提供了组合式 API `onBeforeRouteLeave` 和 `onBeforeRouteUpdate`；但没有 `onBeforeRouteEnter`（因为 `setup` 执行时路由已经进入完成）。
- 从 `/detail/1` 跳到 `/detail/2` 时，组件 `onMounted` 会重新执行吗？ → **不会**！因为命中了同一路由组件，Vue 会复用组件实例，只会触发 `onBeforeRouteUpdate` 或 `watch(() => route.params.id)`。

---

### 28. 如何基于 `addRoute` 实现动态路由权限控制？刷新白屏与退出登录残留如何解决？

**答案要点：**
1. **标准动态路由架构**：
   - 将路由拆分为**静态路由**（`Login`、`404`、基础布局）与**动态权限路由**（根据后端返回的菜单树/角色列表动态过滤或生成）；
   - 登录成功后获取权限菜单，通过 `router.addRoute('Layout', route)` 挂载到对应父路由下。
2. **两大经典高频坑与根治方案**：
   - **坑一：页面刷新后白屏或误跳 404（最高频面试题）**
     - **原因**：`addRoute` 挂载的路由仅存在于内存中，刷新页面后内存清空；此时首次导航已开始匹配，动态路由尚未添加完成，所以既匹配不到目标页，或被提前注册在静态表里的 `/:pathMatch(.*)*` 404 路由截胡。
     - **根治方案**：
       1. 在全局 `beforeEach` 中判断：若已有 `token` 但权限 store 的 `isRoutesLoaded` 为 `false`，则异步拉取用户权限 → 批量 `router.addRoute(...)` → **最后再动态注册 404 兜底路由** → 标记 `isRoutesLoaded = true`；
       2. 动态添加完毕后，必须 **`return { ...to, replace: true }`**（重新触发一次导航以匹配刚刚注入的新路由，且 `replace: true` 不留冗余历史记录）。
   - **坑二：切换账号/退出登录后，上个高权限用户的路由仍残留在 Router 实例中**
     - **原因**：不清理已注册的动态路由，低权限账号手动输入高权限 URL 依然能打开页面；
     - **根治方案**：利用 `addRoute()` 返回的**卸载函数数组**（`removeFns.push(router.addRoute(...))`）或在退出登录时遍历调用 `router.removeRoute(routeName)` 彻底清除所有动态路由，同时重置 `isRoutesLoaded = false`。

**代码：**
```ts
// router/guard.ts — 动态路由防刷新白屏 + 安全清理模板
const removeRouteFns: Array<() => void> = []

export function resetDynamicRoutes() {
  removeRouteFns.forEach(fn => fn())
  removeRouteFns.length = 0
}

router.beforeEach(async (to) => {
  const authStore = useAuthStore()
  if (!authStore.token) {
    return to.meta.public ? true : { name: 'Login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'Login') return { path: '/' }

  if (!authStore.isRoutesLoaded) {
    const dynamicRoutes = await authStore.fetchPermissionRoutes()
    dynamicRoutes.forEach(r => removeRouteFns.push(router.addRoute('Layout', r)))
    // 404 路由在动态路由之后挂载，防止刷新被提前截胡
    removeRouteFns.push(router.addRoute({ path: '/:pathMatch(.*)*', name: 'NotFound', component: NotFound }))
    authStore.isRoutesLoaded = true
    // 关键：重新定向到目标路由，使刚 addRoute 的路由生效
    return { path: to.fullPath, replace: true }
  }
  return true
})
```

**追问点：**
- Vite 中如何根据后端返回的组件路径字符串（如 `'views/order/List.vue'`）动态加载组件？ → Vite 不支持完全动态变量的 `import(path)`，需使用 **`import.meta.glob('../views/**/*.vue')`** 在编译期生成路径到懒加载函数的映射表，运行时按 key 匹配。

---

## 五、工程实践、SSR、迁移与高频坑

### 29. Vue 2 迁移到 Vue 3 的主要 Breaking Changes 有哪些？

**答案要点：**
按影响面从大到小整理为 6 类核心非兼容变更：

| 类别 | Vue 2 写法 | Vue 3 变更 |
| --- | --- | --- |
| **全局 API 与应用实例** | `new Vue()`、`Vue.use()`、`Vue.prototype.$http` | `createApp()` 实例隔离、`app.use()`、`app.config.globalProperties` |
| **`v-model` 与 `.sync`** | 默认 `value` + `input`，多双向靠 `.sync` | 统一为 **`modelValue` + `update:modelValue`**，移除 `.sync`，原生支持多 `v-model` |
| **模板与指令** | `v-for` 优先于 `v-if`；`keyCode` 修饰符（`@keyup.13`）；`v-on.native` | **`v-if` 优先于 `v-for`**；移除数字 `keyCode`（用 `.enter`）；移除 `.native`（未在 `emits` 声明的事件自动透传）；支持 **Fragment 多根节点** |
| **生命周期与组件 API** | `beforeDestroy`/`destroyed`；`$listeners`、`$children`、`$on`/`$off`/`$once`；过滤器 `filters` | 重命名 `beforeUnmount`/`unmounted`；`$listeners` 并入 `$attrs`；移除 `$children`、事件总线 API 和 `filters`（改用函数或 `computed`） |
| **自定义指令钩子** | `bind`/`inserted`/`update`/`componentUpdated`/`unbind` | 与组件生命周期统一：`created`/`beforeMount`/`mounted`/`beforeUpdate`/`updated`/`beforeUnmount`/`unmounted` |
| **过渡与插槽/路由** | `.v-enter` / `.v-leave`；`<KeepAlive><router-view/></KeepAlive>` | 重命名 `.v-enter-from` / `.v-leave-from`；`<RouterView v-slot="{ Component }">` 嵌套 `<KeepAlive>` |

**迁移工程实践**：
- 大型存量项目通常采用官方迁移构建版本 `@vue/compat` 渐进过渡，或先升级至 **Vue 2.7**（已内置 Composition API 与 `<script setup>`），先把业务代码重构为 Composition API 再平滑切到 Vue 3 + Vite + Pinia + Vue Router 4。

**追问点：**
- Vue 3 移除 `filters`（管道过滤器 `{{ price | currency }}`）的原因是什么？ → 过滤器语法与 JS 按位或操作符 `|` 冲突，额外增加模板解析与学习成本，且普通方法或 `computed` 完全可替代且具备完整 TS 类型检查。
- 为什么 Vue 3 的组件模板允许多个根节点（Fragment）？需要注意什么？ → 运行时原生支持 `Fragment` VNode；唯一注意点是**多根节点组件无法自动推断 `$attrs` 应该继承到哪个节点**，必须显式用 `v-bind="$attrs"` 指定，否则开发环境会报警告。

---

### ★ 30. Vue 3 实战中有哪些系统性的性能优化手段？

**答案要点：**
按**渲染与响应式层 → 组件与列表层 → 构建与加载层**三层体系作答，条理清晰且直击痛点：

1. **响应式与模板渲染优化**：
   - **减少不必要深层代理**：超大静态/全量替换数组、第三方实例（ECharts/Map）使用 **`shallowRef` / `shallowReactive` / `markRaw`**；
   - **跳过不变子树更新**：纯一次性静态展示用 **`v-once`**；大列表/复杂卡片按条件精准跳过重渲染用 **`v-memo="[item.id, item.selected]"`**（仅依赖数组变化时才 Diff 该子树）；
   - **保持 Props 引用稳定**：避免每次父组件渲染都传入新字面量对象/过滤后的新数组导致子组件连带更新（结合 `computed` 缓存派生数据，事件回调交由模板自动 `cacheHandlers`）；
   - **控制 `computed` 稳定性**：善用 Vue 3.4+ 的特性，让 `computed` 返回原始值（如 `const isActive = computed(() => item.id === activeId.value)`），而非把整个 `activeId` 传进 1000 个列表项，避免切换选中项时 1000 行全部重渲染。
2. **长列表与交互体验优化**：
   - **虚拟滚动（Virtual Scrolling）**：上千/上万条数据渲染仅挂载可视区 + 缓冲区 DOM（如 `vue-virtual-scroller` 或 `@tanstack/vue-virtual`）；
   - **合理使用 `<KeepAlive :max="N">`** 缓存高频切换页面，同时限制 `max` 防止内存膨胀；
   - **高频交互节流/防抖**、非关键计算延后至 `requestIdleCallback` 或 Web Worker。
3. **打包体积与首屏加载优化**：
   - **路由级 + 重型弹窗/图表组件级懒加载**（`() => import(...)` + `defineAsyncComponent`）；
   - **合理分包（Code Splitting）**：在 Vite / Rollup / Rolldown 的 `manualChunks` 中将稳定大依赖（如 `vue`/`pinia`/`element-plus`/`echarts`）拆分为独立 vendor chunk，最大化浏览器 HTTP 长缓存命中率；
   - **按需引入 + Tree-shaking**：使用 `unplugin-vue-components` 按需引入 UI 组件与图标，拒绝全量导入 `lodash`（改用 `lodash-es`）；
   - **SSR / SSG / 预渲染 + 延迟水合**（Vue 3.5 `hydrateOnVisible`）优化首屏 FCP / LCP 与 SEO。

**代码：**
```vue
<!-- v-memo 典型优化：1000 行表格切换选中行，只更新旧选中行与新选中行（2 行） -->
<template>
  <div
    v-for="item in list"
    :key="item.id"
    v-memo="[item.id === selectedId, item.title]"
    :class="{ active: item.id === selectedId }"
  >
    <HeavyRowContent :item="item" />
  </div>
</template>
```

**追问点：**
- 如何在开发阶段精准定位究竟是哪个响应式数据触发了组件的多余重渲染？ → 在目标组件内注册 **`onRenderTriggered((e) => console.log(e))`**，打印 `e.key`、`e.target`、`e.type`，一眼锁定罪魁祸首。
- `v-memo` 使用有什么禁忌？ → 依赖数组不要遗漏模板中用到的动态变量，否则会导致视图不更新（脏展示）；并且不要把它滥用到极简单的小节点上，反而得不偿失。

---

### 31. Vue SSR 与 Nuxt 3 的核心原理是什么？（同构渲染、水合 Hydration 与常见坑）

**答案要点：**
1. **为什么需要 SSR？**
   - 解决纯 CSR（客户端 SPA）的两大短板：**首屏白屏时间长（FCP/LCP 差）**（需等 JS 下载解析执行并请求接口后才出内容）以及 **SEO 不友好**（部分爬虫不执行或延迟执行 JS）。
2. **核心原理（同构渲染 + 水合 Hydration）**：
   - **同构（Universal / Isomorphic）**：同一套 Vue 组件代码同时在 **Node.js/Edge 服务端** 和 **浏览器客户端** 运行；
   - **服务端阶段**：收到请求 → 为本次请求创建**独立**的 App / Router / Pinia 实例（防止跨请求状态污染） → 预取页面异步数据 → 调用 `renderToString(app)` 生成完整 HTML 字符串，并将预取好的初始状态序列化挂载到 HTML（如 `window.__NUXT_DATA__`）一并返回给浏览器 → 用户立刻看到完整首屏画面；
   - **客户端水合（Hydration）**：浏览器下载并执行客户端 JS Bundle，调用 **`createSSRApp`** 创建应用，Vue **不会重新创建和替换已有 DOM**，而是遍历现有服务端 HTML 节点，复用 DOM 并“注入”响应式事件监听器、组件实例与恢复序列化的状态，让静态页面“活”起来。
3. **Nuxt 3 的核心架构亮点**：
   - 基于 **Vite** 开发构建 + **Nitro** 服务端引擎（支持 Node、Cloudflare Workers、Vercel Edge 等多平台部署，自带 API 路由 `server/api/`）；
   - 提供文件系统路由、自动导入、`useAsyncData` / `useFetch`（自动处理服务端预取 + Payload 序列化传输，避免客户端水合时**重复请求接口**）；
   - 支持**混合渲染（Hybrid Rendering / Route Rules）**：同一应用内按路由自由组合 SSR、SSG（静态预渲染）、ISR（增量静态再生）和 CSR（如后台管理页）。
4. **SSR 高频坑与规避**：
   - **跨请求状态污染**：绝不能在模块顶层声明全局可变单例状态（`const user = ref()`），每个请求必须绑定到独立的 App / Pinia / Nuxt `useState`；
   - **水合不匹配（Hydration Mismatch）**：服务端与客户端首次渲染输出 HTML 不一致（常见原因：使用了 `Math.random()`、`new Date()` 时区差异、非法 HTML 嵌套如 `<p><div></div></p>`、依赖 `window.innerWidth` 的条件渲染）。解决：客户端特有逻辑放 `onMounted` 或 `<ClientOnly>`，Vue 3.5 可使用 `useId()` 生成同构一致 ID 或局部加 `data-allow-mismatch`；
   - **浏览器 API 报错**：`setup()` 中不能直接访问 `window` / `document` / `localStorage`。

**追问点：**
- 什么是 Vue 3.5 的**选择性/延迟水合（Lazy Hydration）**？ → 配合 `defineAsyncComponent({ loader, hydrate: hydrateOnVisible() })`，服务端正常输出完整首屏 HTML，但客户端直到该区块滚动进入视口（或空闲/交互）时才下载对应 JS 并水合，显著降低首屏主线程阻塞（INP/TBT）。

---

### 32. 实战高频坑（一）：响应式丢失、`reactive` 整体赋值、`watch` 新旧值相同如何排查？

**答案要点：**
1. **坑一：解构 `reactive` / Pinia Store 丢失响应性**
   - **表现**：`const { count } = state` 或 `const { token } = userStore` 后视图不更新；
   - **原因**：解构出的是原始值快照，脱离了 Proxy；
   - **解决**：`reactive` 用 `toRefs(state)`；Pinia Store 用 `storeToRefs(store)`；Props 在 Vue 3.5+ 可直接解构（`< 3.5` 用 `toRefs(props)`）。
2. **坑二：`reactive` 整体重新赋值断开响应连接**
   - **表现**：`let list = reactive([]); list = await fetchList()` 后界面一片空白；
   - **原因**：重新赋值只是改了局部变量 `list` 指向一个普通数组，模板和之前依赖追踪绑定的仍是旧的 Proxy 对象；
   - **解决**：优先改用 **`const list = ref([])`** 然后 `list.value = await fetchList()`；若坚持用 `reactive`，只能原地修改（`list.splice(0, list.length, ...newList)` 或 `Object.assign(state, newState)`）。
3. **坑三：`watch` 监听对象时 `newVal` 与 `oldVal` 完全相等**
   - **表现**：`watch(state, (newVal, oldVal) => console.log(newVal === oldVal))` 打印 `true`；
   - **原因**：修改对象内部属性时，对象本身并未被替换，`newVal` 和 `oldVal` 指向**同一个对象引用**；
   - **解决**：如果确实需要对比变化前的旧值，监听具体原始字段 `watch(() => state.name, ...)`，或用返回深拷贝快照的 getter `watch(() => structuredClone(toRaw(state)), ...)`（注意大对象性能开销）。
4. **坑四：`v-for` 与 `ref` 在 `v-if` 内部或数组动态变化时取值异常**
   - **表现**：给 `v-for` 绑定 `ref="itemRefs"` 后，列表重排或删除，数组顺序与 DOM 顺序不一致；
   - **解决**：使用函数模板引用 `:ref="el => setItemRef(item.id, el)"` 存入 `Map`（组件卸载时 `el` 为 `null` 及时删除），或 Vue 3.5 `useTemplateRef`。

**代码：**
```ts
// 坑三解决方案示例
import { reactive, watch, toRaw } from 'vue'

const form = reactive({ keyword: '', page: 1 })

// ❌ newVal === oldVal 为 true
watch(form, (n, o) => console.log(n === o))

// ✅ 方案 A：精准监听字段（最推荐、性能最好）
watch(() => form.keyword, (newKw, oldKw) => console.log(newKw, oldKw))

// ✅ 方案 B：必须对比整对象旧快照时，对原始对象深拷贝
watch(
  () => structuredClone(toRaw(form)),
  (newSnap, oldSnap) => console.log(newSnap, oldSnap)
)
```

**追问点：**
- 为什么把 `ref` 作为对象属性放到普通对象 `const obj = { count: ref(0) }` 里，在模板写 `{{ obj.count + 1 }}` 会显示 `[object Object]1`？ → 因为非顶层的 `ref` 只有在作为最终插值表达式 `{{ obj.count }}` 时才自动解包，参与运算时不会自动解包，应将其提升为顶层 `const { count } = obj` 或改用 `reactive`。

---

### 33. 实战高频坑（二）：`provide`/`inject` 响应性、`watch` 死循环与异步竞态如何处理？

**答案要点：**
1. **坑一：`provide` 传入非响应式值导致后代不更新**
   - **表现**：`provide('count', state.count)`（传了原始值）或 `provide('theme', themeRef.value)`，祖先改变值后后代视图不变；
   - **解决**：直接 `provide('count', countRef)`（传入 `ref` 或 `reactive` 本身，或 `computed`），并推荐用 `readonly()` 保护数据，同时 `provide` 修改函数确保单向可控。
2. **坑二：`watch` / `watchEffect` / `onUpdated` 引发无限更新死循环**
   - **常见诱因**：在 `watchEffect` 中**既读取又修改**同一个响应式变量（如 `watchEffect(() => { list.value = list.value.sort(...) })`——`Array.prototype.sort()` 会原地变更数组并再次触发自身！）；或在 `onUpdated` 中无条件修改组件状态；
   - **解决**：数组排序/反转前先拷贝（`[...list.value].sort()` 或 ES2023 非变异方法 **`list.value.toSorted()`**）；副作用只读不写同一依赖，或用 `watch` 显式限定触发源。
3. **坑三：快速切换 Tab / 搜索关键词导致的接口异步竞态（Race Condition）**
   - **表现**：先搜 `"a"`（耗时 2s），紧接着搜 `"ab"`（耗时 200ms），结果先展示 `"ab"` 的数据，1.8s 后被迟到的 `"a"` 覆盖；
   - **解决**：利用 `watch` / `watchEffect` 的 **`onWatcherCleanup`（Vue 3.5+）或 `onCleanup`** 配合 `AbortController` 取消前一次请求，或用布尔标记 `let expired = false` 丢弃过期响应。
4. **坑四：异步回调中注册生命周期或 `watch` 失效 / 泄漏**
   - **原因**：Vue 依赖同步执行栈上的 `currentInstance` 绑定生命周期与 `EffectScope`，一旦跨过 `await` 或 `setTimeout`，上下文丢失（仅 `<script setup>` 顶层 `await` 有编译器 `withAsyncContext` 兜底）；
   - **解决**：所有生命周期钩子、`inject`、`watch` 一律在 `setup()` **同步顶层**调用。

**追问点：**
- 如果在一个弹窗关闭后，弹窗组件内部的异步接口才回来并尝试更新状态，会报错吗？ → 组件卸载后其渲染 effect 已停止，更新局部 `ref` 不会渲染 DOM，但若回调里操作了真实 DOM 或全局 Store 仍可能引发逻辑错误，最佳实践是在 `onUnmounted` 中 `abort()` 未完成请求。

---

### 34. `createApp`、插件机制 `app.use` 与全局配置在 Vue 3 中有何设计改进？

**答案要点：**
1. **Vue 2 全局单例污染痛点**：
   - Vue 2 中 `Vue.use()`、`Vue.mixin()`、`Vue.component()`、`Vue.prototype.$xxx` 全部挂载在**全局 `Vue` 构造函数**上；
   - 如果同一页面挂载多个独立 Vue 应用（如微前端、嵌入式小组件）或运行并发单元测试，应用之间会互相污染配置与插件。
2. **Vue 3 `createApp()` 实例隔离设计**：
   - 每次调用 `createApp(Root)` 返回一个独立的**应用实例（App）**，所有全局组件、指令、插件、错误处理器和配置（`app.config`）全部严格隔离在该实例内部，彻底解决跨应用与测试污染；
   - 原 `Vue.prototype.$xxx` 迁移为 `app.config.globalProperties.$xxx`（但在 Composition API `<script setup>` 中**不推荐**依赖它，更推荐用 ES 模块导出或 `app.provide()` + `inject()`，因为后者有完整的 TypeScript 类型支持）。
3. **Vue 插件（`app.use`）的工作机制**：
   - 插件是一个带有 `install(app, options)` 方法的对象，或直接是一个函数 `(app, options) => {}`；
   - `app.use(plugin, options)` 内部维护一个 `installedPlugins = new Set()` 自动**防重复安装**，然后调用 `plugin.install(app, options)`，并返回 `app` 支持链式调用；
   - 常见插件用途：注册全局组件库、挂载自定义指令、注入 Pinia/Router（底层即通过 `app.provide` 把实例注入整棵组件树）。

**代码：**
```ts
// plugins/i18n.ts — 标准 Vue 3 插件（支持 TypeScript + provide/inject）
import type { App, InjectionKey } from 'vue'

export const I18nKey: InjectionKey<(key: string) => string> = Symbol('i18n')

export const i18nPlugin = {
  install(app: App, messages: Record<string, string>) {
    const t = (key: string) => messages[key] ?? key
    app.provide(I18nKey, t)
    app.config.globalProperties.$t = t // 供模板直接使用 {{ $t('hello') }}
  }
}

// main.ts
// createApp(App).use(i18nPlugin, { hello: '你好' }).mount('#app')
```

**追问点：**
- 为什么 `<script setup>` 里不建议通过 `getCurrentInstance().appContext.config.globalProperties` 来取全局工具？ → 官方明确声明 `getCurrentInstance()` 是内部高级 API，不推荐在业务代码中依赖；直接 `import` 模块或使用 `provide`/`inject`（配合 `InjectionKey`）更简洁且类型安全。

---

### 35. Vue 3 中如何构建全局错误处理与边界容错机制？

**答案要点：**
一个健壮的中大型 Vue 3 应用应采用**三层分层错误捕获体系**：

1. **组件树级错误边界：`onErrorCaptured`（类似 React ErrorBoundary）**：
   - 可捕获**所有后代组件**在渲染函数、生命周期钩子、事件处理器、Watcher 和自定义指令中抛出的同步错误与 Promise 异步错误；
   - 回调接收 `(err, instance, info)`；**返回 `false`** 可阻止错误继续向上冒泡到父组件和全局 `errorHandler`，从而实现局部降级 UI（如单个图表卡片崩溃时展示“加载失败，点击重试”，而不影响整个大盘页面）。
2. **应用级兜底：`app.config.errorHandler`**：
   - 捕获整个 Vue 应用中未被 `onErrorCaptured` 拦截的所有组件错误，统一上报监控平台（Sentry / 自研埋点），携带组件名、错误堆栈与 `info`（如 `'render function'`、`'mounted hook'`）。
3. **浏览器全局兜底：`window.onerror` + `window.addEventListener('unhandledrejection')`**：
   - 捕获脱离 Vue 上下文的异常（如独立 `setTimeout`、第三方脚本报错、未 `catch` 的裸 Promise 拒绝、资源加载失败）。

**代码：**
```vue
<!-- components/ErrorBoundary.vue — 通用 Vue 3 错误边界组件 -->
<script setup lang="ts">
import { ref, onErrorCaptured } from 'vue'

const error = ref<Error | null>(null)

onErrorCaptured((err, instance, info) => {
  error.value = err as Error
  console.error('[ErrorBoundary]', info, err)
  // 可在此上报监控，返回 false 阻止继续向上冒泡导致整页白屏
  return false
})

const retry = () => { error.value = null }
</script>

<template>
  <slot v-if="!error" />
  <div v-else class="error-fallback">
    <p>模块渲染异常：{{ error.message }}</p>
    <button @click="retry">重试</button>
  </div>
</template>
```

**追问点：**
- `onErrorCaptured` 能捕获组件**自身**抛出的错误吗？ → **不能**！它只捕获**后代组件**的错误，因此错误边界必须设计成外层包装组件（如 `<ErrorBoundary><BizWidget /></ErrorBoundary>`）。
- 生产环境压缩混淆后，`errorHandler` 上报的堆栈看不懂怎么办？ → 构建时生成 `hidden` SourceMap（不暴露给公网，仅上传至 Sentry 等监控平台）做线上还原定位。

---

## 本模块速记清单

1. **响应式本质**：Vue 3 用 `Proxy + Reflect` 代理整个对象并惰性递归，通过 `WeakMap<target, Map<key, dep>>`（3.5 进一步重构为**版本号 + 双向链表**，降内存 56%）追踪依赖；原始值靠 `ref` 的 `.value` getter/setter 包装，官方首选 `ref`。
2. **3.4 / 3.5 核心亮点**：3.4 解决 `computed` 值不变却误触发下游重渲染并稳定 `defineModel`；3.5 落地链表响应式、**响应式 Props 解构**、`useTemplateRef`、`onWatcherCleanup`、`<Teleport defer>` 与延迟水合。
3. **三大计算/监听/调度机制**：`computed` = 惰性求值 + 脏标记缓存；`watch` 显式监听可取新旧值，`watchEffect` 自动收集立即执行，`onWatcherCleanup` 解决异步竞态；`nextTick` 基于原生 `Promise` 微任务，挂在同 Tick 异步去重排序刷新队列之后。
4. **编译 + Diff 双引擎提速**：编译期通过 **PatchFlag + Block Tree（动态节点扁平收集）+ 静态提升 + 事件缓存** 把 Diff 缩减到仅遍历动态节点；列表乱序 Diff 借助 **LIS（最长递增子序列）** 让 DOM 移动次数理论最少；`key` 用唯一稳定 ID 避开 `index` 引发的状态串位。
5. **组件与内置能力**：`<script setup>` 是编译时语法糖（内联渲染函数 + 默认关闭需 `defineExpose`）；`v-model` 统一为 `modelValue` + `update:modelValue`，3.4 起首选 `defineModel`；`<KeepAlive>` 靠隐藏容器搬移 DOM + `Map/Set` 实现 **LRU 缓存**并触发 `onActivated`/`onDeactivated`。
6. **逻辑复用与生态**：用显式输入输出、入参 `toValue`、返回 `ref` 对象且自清理副作用的 **Composable** 彻底取代 Mixin；状态管理首选 **Pinia**（扁平多 Store、无 mutations、Setup Store、`storeToRefs` 防解构丢响应）。
7. **路由与权限**：History 模式刷新 404 靠 Nginx `try_files $uri $uri/ /index.html` 回退；动态路由 `addRoute` 刷新白屏需在 `beforeEach` 补齐挂载后把 404 放最后并 `return { path: to.fullPath, replace: true }`，登出务必清理残留动态路由。
8. **性能与工程避坑**：大列表/第三方实例用 `shallowRef`/`markRaw`，局部热点用 `v-memo` + 虚拟滚动，首屏靠懒加载分包与 SSR/Nuxt 3 同构水合；警惕 `reactive` 整体赋值、解构丢响应、`watch` 对象新旧同引用及 SSR 跨请求状态污染。
