# TypeScript 面试题库

系统梳理 TypeScript 类型系统原理、高级类型编程、工程化配置及 Vue 3 / React 18-19 实战高频考点（覆盖 TS 5.x 主流特性）。

## 目录

- **一、基础与核心类型系统**
  1. [★ TypeScript 的核心价值与编译原理是什么？](#1-typescript-的核心价值与编译原理是什么)
  2. [★ `type` 和 `interface` 的区别是什么？实际项目如何选型？](#2-type-和-interface-的区别是什么实际项目如何选型)
  3. [★ `any`、`unknown`、`never`、`void` 的区别与适用场景？](#3-anyunknownnevervoid-的区别与适用场景)
  4. [★ 类型守卫与类型收窄有哪些方式？](#4-类型守卫与类型收窄有哪些方式)
  5. [`as const` 和 `satisfies` 运算符的作用与区别是什么？](#5-as-const-和-satisfies-运算符的作用与区别是什么)
  6. [`enum`、`const enum` 与联合类型如何对比与选型？](#6-enumconst-enum-与联合类型如何对比与选型)
- **二、泛型与高级类型编程**
  7. [★ 泛型与泛型约束（`extends` / `keyof`）的核心用法是什么？](#7-泛型与泛型约束extends--keyof的核心用法是什么)
  8. [★ 条件类型、`infer` 关键字与分布式条件类型如何工作？](#8-条件类型infer-关键字与分布式条件类型如何工作)
  9. [映射类型与 Key Remapping（`as` 子句）有哪些常见用法？](#9-映射类型与-key-remappingas-子句有哪些常见用法)
  10. [模板字面量类型（Template Literal Types）的原理与实战场景？](#10-模板字面量类型template-literal-types的原理与实战场景)
  11. [★ TS 常用内置工具类型的原理解析与手写实现](#11-ts-常用内置工具类型的原理解析与手写实现)
  12. [函数重载（Function Overloads）的写法与注意事项？](#12-函数重载function-overloads的写法与注意事项)
  13. [★ 高频类型体操：`DeepPartial` / `DeepReadonly` / `UnionToIntersection` / `PromiseType`](#13-高频类型体操deeppartial--deepreadonly--uniontointersection--promisetype)
- **三、类型系统原理与工程配置**
  14. [★ TS 的结构化类型系统与类型兼容性（协变、逆变、双变）如何理解？](#14-ts-的结构化类型系统与类型兼容性协变逆变双变如何理解)
  15. [什么是类型拓宽（Type Widening）？类型断言与非空断言有哪些风险？](#15-什么是类型拓宽type-widening类型断言与非空断言有哪些风险)
  16. [`declare` 关键字与 `.d.ts` 类型声明文件的工作机制是什么？](#16-declare-关键字与-dts-类型声明文件的工作机制是什么)
  17. [模块扩充（`declare module`）与全局扩展（`declare global`）怎么写？](#17-模块扩充declare-module与全局扩展declare-global怎么写)
  18. [★ `tsconfig.json` 中最关键的编译配置有哪些？](#18-tsconfigjson-中最关键的编译配置有哪些)
  19. [TS 装饰器：TC39 Stage 3 标准装饰器与 `experimentalDecorators` 有何区别？](#19-ts-装饰器tc39-stage-3-标准装饰器与-experimentaldecorators-有何区别)
  20. [TS 5.x 带来哪些值得关注的工程化新特性？](#20-ts-5x-带来哪些值得关注的工程化新特性)
- **四、框架集成与工程最佳实践**
  21. [★ Vue 3（3.5+）中的 TypeScript 最佳实践有哪些？](#21-vue-335中的-typescript-最佳实践有哪些)
  22. [★ React 18/19 中的 TypeScript 最佳实践有哪些？](#22-react-1819-中的-typescript-最佳实践有哪些)
  23. [前后端联调如何保证接口的编译期 + 运行时双重类型安全？](#23-前后端联调如何保证接口的编译期--运行时双重类型安全)
  24. [如何封装一个类型安全的请求层（Axios / Fetch）？](#24-如何封装一个类型安全的请求层axios--fetch)
  25. [大型前端项目如何优化 TypeScript 编译与类型检查性能？](#25-大型前端项目如何优化-typescript-编译与类型检查性能)

---

## 一、基础与核心类型系统

### ★ 1. TypeScript 的核心价值与编译原理是什么？

**答案要点：**
1. **核心价值**：TS 是 JS 的静态类型超集，核心收益有三点：一是**编译期暴露低级错误**（拼写错误、空指针、参数类型错配），把线上 bug 提前到编码阶段；二是**类型即文档 + 强 IDE 智能提示与安全重构**，大幅降低多人协作和大型项目维护成本；三是**零运行时开销**（绝大多数类型语法在编译后会被完全擦除，不产生额外运行代码）。
2. **编译流程（5 个阶段）**：
   - **Scanner（词法分析）**：将源码字符流拆分为 Token 序列。
   - **Parser（语法分析）**：根据 Token 生成抽象语法树（AST）。
   - **Binder（绑定器）**：遍历 AST 创建符号表（Symbol）并建立声明与作用域的关联，支撑后续类型检查。
   - **Checker（类型检查器）**：核心阶段，结合 AST 与 Symbol 执行类型推断、类型兼容性检查并产出诊断错误。
   - **Emitter（发射器）**：将 AST 转换（Transformer）并输出 `.js`、`.d.ts` 和 `.js.map` 文件。
3. **现代构建解耦趋势**：Vite / esbuild / SWC / Rolldown 在开发和打包时**只做类型擦除与转译**，不做完整类型检查，以换取极致构建速度；完整的类型检查通过 `tsc --noEmit`（Vue 项目用 `vue-tsc --noEmit`）在 CI 或独立进程中执行。

**追问点：**
- 为什么 TS 报错时默认仍可能产出 JS 文件？ → `tsc` 类型检查和代码生成默认解耦，需在 `tsconfig.json` 中配置 `noEmitOnError: true` 才会阻止输出。
- 哪些 TS 语法不是纯类型擦除、会产生运行时代码？ → `enum`、`namespace`（含值）、类参数属性（`constructor(public a: number)`）、旧版装饰器等；开启 `erasableSyntaxOnly` 可禁止此类语法以兼容 Node.js 原生类型剥离。

---

### ★ 2. `type` 和 `interface` 的区别是什么？实际项目如何选型？

**答案要点：**
1. **核心定位差异**：`interface` 专为描述**对象/类的形状（Shape）**设计，偏向面向对象契约；`type`（类型别名）可以为**任意类型**起名，包括原始类型、联合类型、元组、条件类型、映射类型等。
2. **关键能力对比**：

| 对比维度 | `interface` | `type` |
| --- | --- | --- |
| 适用范围 | 仅对象结构、函数签名、类结构 | 任意类型（原始、联合、交叉、元组、工具类型） |
| 同名声明合并 | **支持**（Declaration Merging，适合库扩展） | **不支持**（同名直接报错） |
| 继承 / 扩展 | `extends`（属性冲突时编译直接报错，语义严格） | 交叉类型 `&`（属性冲突会合并为 `never`，有时较隐蔽） |
| 映射类型 / 条件类型 | 不支持在体内使用 `[K in ...]` | **支持** |
| 索引签名兼容性 | 默认不含隐式索引签名（传给 `Record<string, unknown>` 可能报错） | 隐式兼容索引签名 |
| 编译性能 | 名称直接缓存，大型继承链在 `tsc` 中略占优势 | 复杂交叉类型可能触发更深的结构展开 |

3. **团队选型建议**：
   - **对外暴露的公共 API、组件库 Props、需要第三方扩展的全局/模块类型**：优先 `interface`（利用声明合并与清晰报错）。
   - **联合类型、工具类型组合、函数签名、状态机 Action、React Props（无需合并时）**：优先 `type`。
   - 最关键的是**同一项目内约定统一风格**，不要无原则混用。

**代码：**
```ts
// interface 支持声明合并（常用于扩展第三方库或 Window）
interface Window {
  __APP_VERSION__: string
}

// type 支持联合类型、元组与映射类型
type Status = 'idle' | 'loading' | 'success' | 'error'
type Nullable<T> = { [K in keyof T]: T[K] | null }
```

**追问点：**
- 为什么把一个 `interface` 赋值给 `Record<string, unknown>` 会报错，而 `type` 不会？ → 因为 `interface` 允许后续声明合并，TS 无法保证它的属性集合已经封闭，所以不赋予隐式索引签名。
- `interface extends` 和 `type &` 处理同名冲突属性有何不同？ → `interface B extends A` 若同名属性类型不兼容会立即报继承错误；`A & B` 不会在定义处报错，而是把冲突属性合并为 `never`。

---

### ★ 3. `any`、`unknown`、`never`、`void` 的区别与适用场景？

**答案要点：**
1. **类型层级定位**：在 TS 的类型集合论中，`unknown` 是安全的**顶层类型（Top Type）**，`never` 是**底层类型（Bottom Type，空集）**，`any` 是逃生舱（同时关闭双向检查），`void` 表示函数无有意义的返回值。
2. **四者核心对比**：

| 类型 | 含义 | 可接收任意值 | 可赋值给其他类型 | 能否直接访问属性/调用 | 典型场景 |
| --- | --- | --- | --- | --- | --- |
| `any` | 关闭类型检查 | 可以 | 可以（除 `never`） | 可以（极易引发运行时错误） | 遗留 JS 渐进迁移、极端动态场景 |
| `unknown` | 类型安全的未知值 | 可以 | 仅可赋给 `unknown`/`any` | **不可以**，必须先类型收窄或断言 | `JSON.parse`、第三方接口入参、`catch (e)` |
| `never` | 永不存在的值 | **不可以**（仅 `never` 本身） | **可以**赋给任意类型 | 无意义 | 抛错函数、死循环、穷尽性检查、条件类型过滤 |
| `void` | 无返回值 | `undefined`（非严格模式含 `null`） | 不可赋给其他具体类型 | 不适用 | 无 `return` 的函数、回调函数签名 |

3. **实战核心细节**：
   - 能用 `unknown` 绝不用 `any`，因为 `unknown` 强迫消费方先做类型守卫校验。
   - 回调函数声明返回 `void`（如 `() => void`）时，允许传入有返回值的函数（如 `arr.forEach(x => result.push(x))`），这是 TS 为贴合 JS 习惯做的特殊设计。

**代码：**
```ts
// 1. unknown 必须收窄后才能使用
function parseInput(input: unknown) {
  if (typeof input === 'string') return input.trim()
  return ''
}

// 2. never 用于 switch 穷尽性检查（Exhaustiveness Check）
type Shape = { kind: 'circle'; r: number } | { kind: 'square'; size: number }
function getArea(shape: Shape): number {
  switch (shape.kind) {
    case 'circle': return Math.PI * shape.r ** 2
    case 'square': return shape.size ** 2
    default: {
      const _exhaustive: never = shape // 新增分支未处理时编译报错
      return _exhaustive
    }
  }
}
```

**追问点：**
- `T | never` 和 `T & never` 分别等于什么？ → 集合论角度：`T | never` 为 `T`（并空集不变），`T & never` 为 `never`（交空集为空）。
- 为什么 `const fn: () => void = () => 123` 合法，但 `function fn(): void { return 123 }` 报错？ → 前者是函数类型赋值兼容性规则（调用方承诺忽略返回值），后者是直接声明函数体返回值约束。

---

### ★ 4. 类型守卫与类型收窄有哪些方式？

**答案要点：**
1. **概念**：类型收窄（Type Narrowing）指 TS 通过控制流分析（CFA），在特定代码分支中将宽泛类型（如联合类型、`unknown`）缩小为更精确的子类型；触发收窄的表达式称为**类型守卫（Type Guard）**。
2. **6 种核心收窄手段**：
   - **`typeof` 守卫**：区分 `string` / `number` / `boolean` / `symbol` / `bigint` / `undefined` / `function` / `object`（注意 `typeof null === 'object'`，需配合真值判断）。
   - **`instanceof` 守卫**：基于原型链判断类实例（如 `Date`、`Error`、自定义 Class），无法用于纯 `interface` 或 `type`。
   - **`in` 操作符守卫**：通过属性名是否存在（`'role' in user`）区分不同结构的对象联合类型。
   - **真值 / 相等性收窄**：`if (val)`、`val !== null`、`a === b` 等，可自动剔除 `null` / `undefined`。
   - **可辨识联合（Discriminated Unions）**：联合类型的每个成员共享一个**字面量类型的标签字段**（如 `type` / `kind` / `status`），通过 `switch (x.kind)` 精准收窄，是状态机与 Redux/Reducer 的最佳实践。
   - **自定义类型谓词（`param is Type`）与断言函数（`asserts param is Type`）**：当内置守卫不足（如校验后端 JSON、数组 `.filter()` 过滤）时使用。注：TS 5.5+ 已支持对简单 `filter(x => x !== null)` **自动推断类型谓词**。

**代码：**
```ts
// 自定义类型谓词
interface Cat { meow(): void }
interface Dog { bark(): void }

function isCat(pet: Cat | Dog): pet is Cat {
  return 'meow' in pet
}

// 断言函数（校验失败直接抛错，后续代码自动收窄）
function assertNonNull<T>(val: T, msg = 'Unexpected null'): asserts val is NonNullable<T> {
  if (val === null || val === undefined) throw new Error(msg)
}
```

**追问点：**
- 使用自定义类型谓词 `x is Foo` 有什么潜在风险？ → TS **信任**你的函数体判断逻辑，不会验证返回值是否真的保证了 `Foo` 的完整结构；若逻辑写错，会造成类型撒谎。
- 数组 `const list = [1, null, 2].filter(Boolean)` 为什么在老版本 TS 中类型仍是 `(number | null)[]`？ → 因为 `Boolean` 构造函数签名是 `(value?: any) => boolean`，不含类型谓词；TS 5.5+ 写成 `.filter((x) => x !== null)` 可自动推断为 `number[]`。

---

### 5. `as const` 和 `satisfies` 运算符的作用与区别是什么？

**答案要点：**
1. **`as const`（常量断言）**：告诉编译器把表达式推导为**最窄的字面量类型**，并且所有对象属性变为 `readonly`、数组变为只读元组 `readonly [...]`。常用于替代 `enum`、定义配置表和路由常量。
2. **`satisfies`（TS 4.9+）**：用于**在不丢失精细推断类型的前提下，校验表达式是否满足某个目标类型约束**。它解决了“直接写类型注解 `: Type` 会丢失字面量/具体分支信息，不写又没有类型校验”的两难问题。
3. **两者对比与黄金组合**：
   - `: Type`：宽化为 `Type`，有校验但丢失具体推断。
   - `as const`：保留最窄只读字面量，但**不校验**结构是否符合契约。
   - `satisfies Type`：既有结构校验，又保留每个字段的具体类型。
   - **`as const satisfies Type`**：既校验配置合法，又把值锁定为只读字面量，是写主题表、路由表、权限映射的终极写法。

**代码：**
```ts
type Color = string | [number, number, number]

// 用 : Record<string, Color> 会导致 palette.red.toUpperCase() 报错（不知道是 string 还是元组）
const palette = {
  red: [255, 0, 0],
  green: '#00ff00',
  // blue: 123 // satisfies 会在此处直接报错！
} as const satisfies Record<string, Color>

palette.green.toUpperCase() // 合法！推断为 '#00ff00'
palette.red[0]              // 合法！推断为只读元组 readonly [255, 0, 0]
```

**追问点：**
- `as const` 和 `Object.freeze()` 有什么区别？ → `as const` 仅是**编译期**递归只读，无运行时开销；`Object.freeze()` 是**运行时**浅冻结（只冻结第一层）。
- `satisfies` 和 `as` 类型断言有何本质区别？ → `as` 是强制告诉编译器“听我的”，可能掩盖类型错误；`satisfies` 是严格向上校验，绝不会放过不合法的属性或值。

---

### 6. `enum`、`const enum` 与联合类型如何对比与选型？

**答案要点：**
1. **三者核心区别**：

| 维度 | `enum`（普通枚举） | `const enum`（常量枚举） | `as const` 对象 + 联合类型 |
| --- | --- | --- | --- |
| 运行时产物 | 生成 IIFE 与双向映射对象（数字枚举） | 编译期直接**内联为字面量**，无对象 | 纯原生 JS 对象，零额外封装 |
| Tree-shaking | 较差（IIFE 易被保守保留） | 极好（直接内联） | **极好**（标准 ESM 对象） |
| `isolatedModules` 兼容 | 兼容 | **不兼容**（跨文件内联需要全局类型信息，Vite/esbuild/Babel 易报错） | 完全兼容 |
| Node 原生运行 / `erasableSyntaxOnly` | 不兼容（非纯类型语法） | 不兼容 | **完全兼容** |
| 反向映射 | 数字枚举支持 `E[0] === 'A'`，字符串枚举不支持 | 不支持 | 不支持（需手动处理） |

2. **现代前端选型建议（2026 主流共识）**：
   - **首选字符串联合类型**（`type Role = 'admin' | 'user'`），若需要运行时遍历所有值，则用 **`const ROLE = { ... } as const` + `type Role = typeof ROLE[keyof typeof ROLE]`**。
   - **避免在库代码或 Vite/esbuild 项目中使用 `const enum`**，因为单文件转译器无法跨模块内联常量枚举，极易引发构建或运行时 `ReferenceError`。
   - 仅在需要名义类型隔离或与后端数字状态码强映射且明确允许非擦除语法时，谨慎使用字符串 `enum`。

**代码：**
```ts
// 推荐模式：as const 对象 + 提取值联合类型
export const OrderStatus = {
  Pending: 'PENDING',
  Paid: 'PAID',
  Shipped: 'SHIPPED',
} as const

export type OrderStatus = (typeof OrderStatus)[keyof typeof OrderStatus]
// 等价于 'PENDING' | 'PAID' | 'SHIPPED'，同时支持运行时 Object.values(OrderStatus)
```

**追问点：**
- 数字枚举为什么存在类型安全漏洞（TS 5.0 之前与之后）？ → 早期 TS 允许将任意 `number` 赋值给数字枚举，容易传入非法值；TS 5.0 将所有枚举升级为联合枚举并加强了字面量校验，但依然不如字符串字面量联合直观安全。

---

## 二、泛型与高级类型编程

### ★ 7. 泛型与泛型约束（`extends` / `keyof`）的核心用法是什么？

**答案要点：**
1. **泛型的本质**：泛型是**类型层面的参数化**，它把具体类型的决定权推迟到调用或实例化时，既保证代码复用，又维持输入与输出之间的类型关联（不像 `any` 会丢失关联信息）。
2. **核心约束工具**：
   - **`extends`（上界约束）**：限制类型参数必须满足某种结构（如 `<T extends { id: string }>`），使函数体内可以安全访问 `id`。
   - **`keyof T`（索引类型查询）**：获取类型 `T` 所有公共属性名组成的联合类型，配合 `K extends keyof T` 实现类型安全的属性读写（`getProperty(obj, key)`）。
   - **`typeof`（类型查询）**：从运行时值反向提取静态类型（如 `keyof typeof config`），避免手写重复类型。
   - **默认类型参数**：如 `interface ApiResponse<T = unknown>`，降低调用方心智负担。
   - **TS 5.0 `const` 泛型参数**：`<const T>` 让调用方无需手写 `as const` 即可保留传入对象的字面量推断。

**代码：**
```ts
// 泛型 + extends + keyof：确保 key 一定是 obj 的合法键，返回值精确到该键对应的类型
function pickValue<T extends object, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key]
}

const user = { id: 1, name: 'Alice' }
const name = pickValue(user, 'name') // 推断为 string
// pickValue(user, 'age')            // 编译报错
```

**追问点：**
- 什么时候不该用泛型？ → 如果一个类型参数只在函数签名中**出现一次**（既没建立入参与出参的关联，也没约束多个入参一致），通常可以直接用联合类型或具体约束类型替代。
- `keyof any` 的结果是什么？ → `string | number | symbol`（TS 中合法的对象属性键类型集合）。

---

### ★ 8. 条件类型、`infer` 关键字与分布式条件类型如何工作？

**答案要点：**
1. **条件类型（Conditional Types）**：形如 `T extends U ? X : Y`，类似类型层面的三元表达式，用于根据类型关系动态分支推导。
2. **`infer` 类型推断**：只能在条件类型的 `extends` 子句中使用，用于声明一个**待推断的类型变量**，从复杂类型（函数、Promise、数组、模板字符串）中“解构”出内部类型。
3. **分布式条件类型（Distributive Conditional Types）**：
   - **触发条件**：当且仅当检查类型 `T` 是一个**裸类型参数（Naked Type Parameter）**且实际传入的是**联合类型**时，TS 会自动将联合类型的每个成员拆开分别计算，再把结果重新联合。
   - **如何关闭分布**：用方括号包裹两边，写成 `[T] extends [U] ? X : Y`，使其作为一个整体进行比较。
   - **特殊边界**：传入 `never` 给分布式条件类型时，因为空联合没有任何成员可分发，结果直接返回 `never`（所以判断 `IsNever<T>` 必须写 `[T] extends [never] ? true : false`）。

**代码：**
```ts
// 1. infer 提取数组元素或函数返回值
type ElementOf<T> = T extends (infer U)[] ? U : T
type A = ElementOf<string[]> // string

// 2. 分布式 vs 非分布式
type ToArray<T> = T extends any ? T[] : never
type ToArrayNonDist<T> = [T] extends [any] ? T[] : never

type R1 = ToArray<string | number>        // string[] | number[]
type R2 = ToArrayNonDist<string | number> // (string | number)[]
```

**追问点：**
- 多个 `infer` 同名出现在协变位置和逆变位置分别会推断成什么？ → 协变位置（如对象属性、返回值）推断为**联合类型**；逆变位置（如函数参数）推断为**交叉类型**（这正是 `UnionToIntersection` 的核心原理）。
- TS 4.7+ 的 `infer U extends Constraint` 有什么用？ → 可以直接在 `infer` 时对推断出的类型加约束，例如 `T extends [infer First extends string, ...unknown[]] ? First : never`，省去嵌套条件判断。

---

### 9. 映射类型与 Key Remapping（`as` 子句）有哪些常见用法？

**答案要点：**
1. **映射类型（Mapped Types）**：通过 `{ [K in keyof T]: ... }` 遍历键集合生成新对象类型，配合修饰符 `+`/`-` 可以增删 `readonly` 和 `?`（如 `-readonly`、`-?`）。
2. **Key Remapping（TS 4.1+ `as` 子句）**：在映射时通过 `[K in keyof T as NewKey]` 对键名进行**重命名**或**过滤**：
   - **重命名**：结合模板字面量类型，如自动生成 `getName` / `onClick` 等 Getter 或事件处理器类型。
   - **过滤键**：当 `as` 后的类型计算为 `never` 时，该属性会被直接剔除，从而可以按**值的类型**筛选属性（例如 `PickByValueType`）。

**代码：**
```ts
// 1. 生成 Getter 类型
type Getters<T> = {
  [K in keyof T as `get${Capitalize<string & K>}`]: () => T[K]
}

// 2. 按值类型过滤属性（as never 剔除不匹配的键）
type PickByType<T, ValueType> = {
  [K in keyof T as T[K] extends ValueType ? K : never]: T[K]
}

interface User { id: number; name: string; active: boolean }
type StringFields = PickByType<User, string> // { name: string }
type UserGetters = Getters<User>             // { getId: () => number; getName: () => string; getActive: () => boolean }
```

**追问点：**
- 为什么 `Capitalize<K>` 中常写 `string & K`？ → 因为 `keyof T` 可能包含 `number | symbol`，而 `Capitalize` 只接受 `string`，交叉 `string & K` 会过滤掉非字符串键。
- 映射类型如何去除所有属性的只读和可选修饰符？ → `{ -readonly [K in keyof T]-?: T[K] }`。

---

### 10. 模板字面量类型（Template Literal Types）的原理与实战场景？

**答案要点：**
1. **核心机制**：借鉴 JS 模板字符串语法 `` `${A}-${B}` ``，在类型层面进行字符串拼接。若插槽内是**联合类型**，TS 会自动做**笛卡尔积展开**（例如 2 个尺寸 × 3 个颜色 = 6 种组合）。
2. **内置字符串操作工具类型**：`Uppercase<S>`、`Lowercase<S>`、`Capitalize<S>`、`Uncapitalize<S>`（由编译器内置 `intrinsic` 实现）。
3. **典型实战场景**：
   - **事件监听类型安全**：根据对象属性名自动推导 `${K}Changed` 事件名及回调参数类型。
   - **CSS / Design Token 约束**：如 `` `${number}px` | `${number}rem` ``、间距类名组合。
   - **路由路径参数解析**：配合条件类型 + `infer` 从 `/users/:id/posts/:postId` 提取 `{ id: string; postId: string }`。
   - **深层路径访问（类似 Lodash `get`）**：递归拼接 `a.b.c` 键路径。

**代码：**
```ts
// 从路由字符串中提取动态参数对象类型
type ExtractRouteParams<T extends string> =
  T extends `${string}:${infer Param}/${infer Rest}`
    ? { [K in Param | keyof ExtractRouteParams<`/${Rest}`>]: string }
    : T extends `${string}:${infer Param}`
      ? { [K in Param]: string }
      : {}

type Params = ExtractRouteParams<'/users/:userId/posts/:postId'>
// { userId: string; postId: string }
```

**追问点：**
- 模板字面量类型的笛卡尔积有什么性能隐患？ → 若多个大联合类型相乘（超过编译器上限约 100,000 个成员），会直接触发 `Expression produces a union type that is too complex to represent`，工程上要控制联合规模。

---

### ★ 11. TS 常用内置工具类型的原理解析与手写实现

**答案要点：**
1. **核心思路归类**：TS 内置工具类型基本由四大原语组合而成——**映射类型（`in keyof`）**、**修饰符（`?` / `-?` / `readonly`）**、**分布式条件类型（`extends ? :`）**和 **`infer` 推断**。
2. **12 个高频内置工具类型速查与手写实现**：

```ts
// 1. 属性修饰类（基于映射类型）
type MyPartial<T> = { [K in keyof T]?: T[K] }
type MyRequired<T> = { [K in keyof T]-?: T[K] }
type MyReadonly<T> = { readonly [K in keyof T]: T[K] }

// 2. 对象裁剪与构造类
type MyPick<T, K extends keyof T> = { [P in K]: T[P] }
type MyRecord<K extends keyof any, T> = { [P in K]: T }
type MyOmit<T, K extends keyof any> = MyPick<T, MyExclude<keyof T, K>>

// 3. 联合类型运算类（利用分布式条件类型）
type MyExclude<T, U> = T extends U ? never : T
type MyExtract<T, U> = T extends U ? T : never
type MyNonNullable<T> = T & {} // TS 4.8+ 官方实现（旧版为 T extends null | undefined ? never : T）

// 4. 函数与 Promise 推断类（利用 infer）
type MyReturnType<T extends (...args: any) => any> =
  T extends (...args: any) => infer R ? R : any

type MyParameters<T extends (...args: any) => any> =
  T extends (...args: infer P) => any ? P : never

// 5. Awaited（支持递归解包 Promise 和 Thenable）
type MyAwaited<T> = T extends null | undefined
  ? T
  : T extends object & { then(onfulfilled: infer F, ...args: infer _): any }
    ? F extends (value: infer V, ...args: infer _) => any
      ? MyAwaited<V>
      : never
    : T
```

**追问点：**
- 为什么官方 `Omit<T, K extends keyof any>` 的 `K` 约束是 `keyof any` 而不是 `keyof T`？ → 为了兼容性与灵活性（允许排除可能不存在于 `T` 上的键）；若业务想要严格拼写检查，可自定义 `StrictOmit<T, K extends keyof T>`。
- TS 4.8 为什么把 `NonNullable<T>` 从条件类型改写成 `T & {}`？ → `T & {}` 在泛型上下文中不需要等待延迟计算，能更快地化简并减少编译器开销（空对象 `{}` 代表一切非 `null`/`undefined` 值）。

---

### 12. 函数重载（Function Overloads）的写法与注意事项？

**答案要点：**
1. **结构组成**：函数重载由**若干个重载签名（Overload Signatures，无函数体）**加上**一个实现签名（Implementation Signature，带函数体）**组成。
2. **核心规则**：
   - **实现签名对外不可见**：外部调用只能匹配上面的重载签名，且实现签名的参数和返回值必须兼容所有重载签名。
   - **自上而下匹配**：TS 按声明顺序匹配第一个满足条件的重载签名，因此**更具体的签名必须写在前面，更宽泛的写在后面**。
3. **何时该用联合类型/泛型替代重载？**：如果所有重载的参数个数相同、返回值类型一致或仅呈简单泛型映射，优先用**联合类型参数**或**泛型**（配合条件类型），因为重载在传递联合类型实参时无法自动分发匹配。

**代码：**
```ts
// 重载签名：更精确的放前面
function format(value: Date): string
function format(value: number, digits?: number): string
// 实现签名：兼容所有重载，对外不可直接调用
function format(value: Date | number, digits = 2): string {
  if (value instanceof Date) return value.toISOString()
  return value.toFixed(digits)
}

const s1 = format(new Date()) // string
const s2 = format(3.1415, 2)  // string
```

**追问点：**
- 如果手里有一个联合类型变量 `const x: Date | number = ...`，直接调用 `format(x)` 会怎样？ → 会报错！因为 `format` 没有接受 `Date | number` 的重载签名，TS 不会自动把联合类型拆分匹配多个重载，需要加一条联合签名或改用条件类型返回。

---

### ★ 13. 高频类型体操：`DeepPartial` / `DeepReadonly` / `UnionToIntersection` / `PromiseType`

**答案要点：**
1. **`DeepPartial<T>` 与 `DeepReadonly<T>`**：核心在于**递归映射**，并注意**终止条件**——对函数、原始类型直接返回 `T`，避免把函数当成空对象映射掉；对数组/元组和 `Map`/`Set` 可按需单独处理。
2. **`UnionToIntersection<U>`（面试高频压轴）**：巧妙利用两点原理——先通过分布式条件类型把联合类型成员 `U` 放进**函数参数（逆变位置）**构造 `(k: A) => void | (k: B) => void`，再用 `infer I` 提取函数参数，TS 会把逆变位置的多候选类型自动推导为**交叉类型 `A & B`**。
3. **`PromiseType<T>`**：利用条件类型 + `infer` 递归解包嵌套的 `Promise<Promise<T>>`。

**代码：**
```ts
// 1. DeepPartial（保留函数，递归处理对象与数组）
type DeepPartial<T> = T extends Function
  ? T
  : T extends Array<infer U>
    ? Array<DeepPartial<U>>
    : T extends object
      ? { [K in keyof T]?: DeepPartial<T[K]> }
      : T

// 2. DeepReadonly
type DeepReadonly<T> = T extends Function
  ? T
  : T extends object
    ? { readonly [K in keyof T]: DeepReadonly<T[K]> }
    : T

// 3. UnionToIntersection：利用分布式 + 逆变位置 infer
type UnionToIntersection<U> =
  (U extends any ? (arg: U) => void : never) extends (arg: infer I) => void
    ? I
    : never

type Inter = UnionToIntersection<{ a: number } | { b: string }> // { a: number } & { b: string }

// 4. PromiseType（递归解包）
type PromiseType<T> = T extends Promise<infer U> ? PromiseType<U> : T
type Res = PromiseType<Promise<Promise<string>>> // string
```

**追问点：**
- 为什么 `DeepReadonly` 中如果不判断 `T extends Function`，函数类型会出问题？ → 函数在 TS 中满足 `extends object`，如果直接进入 `{ readonly [K in keyof T]: ... }`，调用签名会被丢弃，变成 `{}`。
- 递归类型体操深度过深会怎样？ → TS 对尾递归条件类型最多支持 1000 层，普通递归约 50 层，超限会报 `Type instantiation is excessively deep and possibly infinite`，优化方向是改写成**尾递归（accumulator 参数）**。

---

## 三、类型系统原理与工程配置

### ★ 14. TS 的结构化类型系统与类型兼容性（协变、逆变、双变）如何理解？

**答案要点：**
1. **结构化类型（Structural Typing / 鸭子类型）**：TS 判断类型 `A` 能否赋值给 `B`，只看**成员结构是否兼容**，不看类型名是否相同（与 Java/C# 的名义类型 Nominal Typing 不同）。如果 `Sub` 包含 `Base` 的所有必要属性，则 `Sub` 是 `Base` 的子类型（`Sub extends Base`）。
2. **型变（Variance）规则**（假设 `Dog extends Animal`，即狗是动物的子类型）：
   - **协变（Covariance，同向）**：若 `Dog <: Animal`，则 `Box<Dog> <: Box<Animal>`。适用于**只读数据、对象属性、函数返回值、Promise**（产出数据方）。
   - **逆变（Contravariance，反向）**：若 `Dog <: Animal`，则 `(x: Animal) => void <: (x: Dog) => void`。适用于开启 `strictFunctionTypes` 后的**函数参数**（消费数据方）：能处理所有动物的函数，自然能安全处理狗；反之只处理狗的函数如果拿到一只猫就会崩溃。
   - **双变（Bivariance，双向皆可）**：TS 中**方法简写语法**（`handle(x: Dog): void`）与数组（`Dog[]` 可赋给 `Animal[]`）默认是双变的，这是为了兼容 JS 生态（如 `Array.prototype.push`、事件监听），但也隐藏了运行时隐患。
   - **不变（Invariance）**：既读又写的可变容器理论上应为不变；TS 4.7+ 可用 `in`（逆变）、`out`（协变）、`in out`（不变）显式标注泛型参数的型变，既提升类型安全也加速编译器检查。

**代码：**
```ts
interface Animal { name: string }
interface Dog extends Animal { bark(): void }

// 协变（返回值）：返回 Dog 的函数可赋给返回 Animal 的函数
let getAnimal: () => Animal = (): Dog => ({ name: 'Wang', bark() {} })

// 逆变（函数参数，strictFunctionTypes: true）：接受 Animal 的函数可赋给接受 Dog 的函数
let handleDog: (d: Dog) => void = (a: Animal) => console.log(a.name)

// 注意：对象方法语法默认双变，箭头属性语法严格逆变
interface Comparer<T> {
  compareProp: (a: T) => void // 严格逆变（更安全）
  compareMethod(a: T): void   // 双变
}
```

**追问点：**
- 为什么把对象字面量直接赋给某类型时，多出来的属性会报错（而通过中间变量赋值却不报错）？ → 这不是结构化类型失效，而是 TS 专门针对**新鲜对象字面量（Fresh Object Literal）**触发的**多余属性检查（Excess Property Checks）**，专门防止拼写错误。
- 在 TS 中如何模拟名义类型（Nominal Typing / 品牌类型）防止 `UserId` 和 `OrderId` 混传？ → 使用交叉品牌字段（Branded Type）：`type UserId = string & { readonly __brand: 'UserId' }`。

---

### 15. 什么是类型拓宽（Type Widening）？类型断言与非空断言有哪些风险？

**答案要点：**
1. **类型拓宽（Type Widening）**：TS 在推断可变绑定时，会自动将字面量放宽为更通用的基础类型，以方便后续重新赋值：
   - `let x = 'hello'` → 拓宽为 `string`；而 `const y = 'hello'` → 保留字面量类型 `'hello'`。
   - `const obj = { method: 'GET' }` → 虽然 `obj` 是 `const`，但属性可变，所以 `obj.method` 会被拓宽为 `string`（传给只接受 `'GET' | 'POST'` 的函数会报错，需用 `as const` 或 `satisfies` 抑制拓宽）。
   - 未开启 `strictNullChecks` 时，`let a = null` 甚至会拓宽为 `any`。
2. **类型断言（`as Type`）的风险**：
   - `as` 是**编译期逃生舱**，不产生任何运行时校验代码；一旦断言与真实运行时数据不符（尤其后端返回脏数据），就会引发线上 `TypeError`。
   - 双重断言（`x as unknown as Target`）更是强行绕过兼容性检查，应严格限制并在 Code Review 中重点审查。
3. **非空断言（`x!`）何时慎用**：`x!` 只是静默移除 `null | undefined`，如果异步状态未就绪或 DOM 节点尚未挂载就使用 `ref.current!`，会直接触发 `Cannot read properties of null`。**优先使用可选链 `?.`、空值合并 `??` 或显式 `if` 守卫**，仅在控制流明确已初始化但编译器无法追踪时谨慎使用。

**追问点：**
- 什么情况下类型断言是合理的？ → `document.getElementById('canvas') as HTMLCanvasElement` 这类编译器无法感知 HTML 结构的场景（更好做法是加 `instanceof HTMLCanvasElement` 运行时校验）。

---

### 16. `declare` 关键字与 `.d.ts` 类型声明文件的工作机制是什么？

**答案要点：**
1. **`declare` 的作用**：用于**环境声明（Ambient Declarations）**——告诉 TS 编译器“某个变量、函数、类、模块在运行时已经存在（比如由 CDN、构建工具注入或第三方纯 JS 包提供），你只需要知道它的类型，**不要生成任何 JS 运行时代码**”。
2. **`.d.ts` 声明文件的查找与加载机制**：
   - **随包自带**：优先读取 npm 包 `package.json` 的 `exports["."].types`（现代规范，需放在 `exports` 条件最前）或 `types` / `typings` 字段。
   - **社区补丁 `@types/*`**：默认从 `node_modules/@types` 自动加载（可通过 `tsconfig.json` 的 `types` 白名单精确控制，避免污染全局类型）。
   - **本地声明**：位于 `include` 范围内的自定义 `.d.ts`（如 `env.d.ts`、`shims.d.ts`）。
3. **脚本模式 vs 模块模式陷阱**：如果一个 `.d.ts` 文件顶部**没有任何 `import` 或 `export`**，它声明的内容会直接进入**全局作用域**；一旦包含任意 `import`/`export`，它就变成局部模块，要扩展全局必须用 `declare global {}`。

**代码：**
```ts
// src/types/assets.d.ts —— 让 TS 识别非 JS 静态资源导入
declare module '*.svg?raw' {
  const content: string
  export default content
}

// 声明构建工具注入的全局常量
declare const __DEV__: boolean
```

**追问点：**
- 开发第三方 TS 库时如何自动产出 `.d.ts`？ → 开启 `declaration: true`（可选 `declarationMap: true` 支持源码跳转），或使用 `vite-plugin-dts` / `tsdown` / `unbuild` 打包合并声明文件。

---

### 17. 模块扩充（`declare module`）与全局扩展（`declare global`）怎么写？

**答案要点：**
1. **模块扩充（Module Augmentation）**：利用 `interface` 的**声明合并**特性，在不修改第三方库源码的情况下，为其补充自定义属性或方法（典型场景：Vue Router 的 `RouteMeta`、Pinia 自定义插件属性、Axios 请求配置 `AxiosRequestConfig`、Express `Request.user`）。
2. **前提条件**：
   - 文件本身必须是**模块文件**（包含 `import` 或 `export {}`），否则 `declare module 'xxx'` 会被当成**覆盖整个模块声明**（Ambient Module）而非增量合并！
   - 扩充的模块路径名必须与被扩展包导入时的解析路径一致，且只能合并 `interface` / `namespace`，不能合并 `type` 或新增顶层新导出之外的冲突签名。
3. **全局扩展（`declare global`）**：在模块文件内部向全局作用域（如 `Window`、`Document`、全局工具类型）注入声明，必须包裹在 `declare global { ... }` 中并确保文件末尾有 `export {}`。

**代码：**
```ts
// 1. 模块扩充：为 vue-router 的 meta 增加强类型字段
import 'vue-router'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
    roles?: ('admin' | 'editor')[]
  }
}

// 2. 全局扩展：扩展 window 对象
declare global {
  interface Window {
    __TRACKER__?: (event: string, payload?: Record<string, unknown>) => void
  }
}

export {} // 关键：确保当前文件被识别为模块
```

**追问点：**
- 为什么有时候写了 `declare module 'axios'` 后，Axios 原来的所有类型全丢了？ → 因为该 `.d.ts` 文件里没有顶层 `import`/`export`，TS 把它当成了全新模块覆盖声明；在顶部 `import 'axios'` 即可变为增量扩充。

---

### ★ 18. `tsconfig.json` 中最关键的编译配置有哪些？

**答案要点：**
1. **严格模式全家桶（质量基线）**：
   - `strict: true`：一键开启 `strictNullChecks`、`noImplicitAny`、`strictFunctionTypes`、`strictBindCallApply`、`strictPropertyInitialization`、`noImplicitThis`、`alwaysStrict`、`useUnknownInCatchVariables`。
   - 进阶推荐：`noUncheckedIndexedAccess: true`（数组/字典下标访问结果自动带 `| undefined`，极大减少越界空指针）、`noImplicitOverride: true`。
2. **模块与解析策略（最易踩坑）**：
   - `module` & `moduleResolution`：
     - **Vite / Webpack / Rolldown 前端项目**：推荐 `module: "ESNext"` + `moduleResolution: "Bundler"`（TS 5.0+，原生理解 `package.json` `exports` 且无需写 `.js` 后缀）。
     - **Node.js ESM 后端 / CLI**：推荐 `module: "NodeNext"` + `moduleResolution: "NodeNext"`。
   - `baseUrl` & `paths`：配置路径别名（如 `"@/*": ["./src/*"]`），需与打包工具（Vite `resolve.alias`）保持一致。
3. **单文件转译与互操作**：
   - `isolatedModules: true`：确保每个文件可被 esbuild / SWC / Babel 独立转译（禁止 `const enum` 和未带 `type` 的类型再导出）。
   - `verbatimModuleSyntax: true`（TS 5.0+）：强制纯类型导入写出 `import type`，彻底消除导入擦除歧义，避免引入副作用模块。
   - `noEmit: true`：交由构建工具出包，`tsc` 仅做类型检查。
4. **性能与工程配置**：
   - `skipLibCheck: true`：跳过对 `node_modules` 内 `.d.ts` 的重复检查，显著提速（业务项目几乎必开）。
   - `incremental: true` / `composite: true`：开启增量缓存（`.tsbuildinfo`）与 Monorepo Project References。

**代码：**
```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "verbatimModuleSyntax": true,
    "isolatedModules": true,
    "skipLibCheck": true,
    "noEmit": true,
    "paths": { "@/*": ["./src/*"] }
  }
}
```

**追问点：**
- `target` 和 `lib` 有什么区别？ → `target` 决定编译输出的 JS 语法版本（如 `ES2020` 会保留可选链）；`lib` 决定编译器加载哪些内置运行时 API 的类型定义（如 `DOM`、`ES2023`）。
- 为什么推荐使用 `verbatimModuleSyntax` 替代旧的 `importsNotUsedAsValues`？ → 规则更简单直观：有 `type` 关键字必擦除，无 `type` 关键字必保留，不会因为类型推导结果意外删除带副作用的 `import`。

---

### 19. TS 装饰器：TC39 Stage 3 标准装饰器与 `experimentalDecorators` 有何区别？

**答案要点：**
1. **背景演进**：TS 5.0 正式实现了 **ECMAScript（TC39 Stage 3）标准装饰器**，无需任何配置即可使用；而早期 Angular / NestJS / TypeORM 广泛依赖的是 2014 年旧提案的 `experimentalDecorators: true`。两者底层协议**互不兼容**。
2. **核心差异对比**：

| 对比维度 | 旧版 `experimentalDecorators` | TS 5.0+ TC39 标准装饰器 |
| --- | --- | --- |
| 开关配置 | 需开启 `experimentalDecorators: true` | **默认启用**（勿开启旧开关） |
| 参数装饰器 | 支持（如 NestJS `@Body()`） | **暂不支持**（属于独立后续提案） |
| 元数据反射 | 依赖 `emitDecoratorMetadata` + `reflect-metadata` | 通过 `context.metadata`（`Symbol.metadata`）标准方案，不自动发射类型元数据 |
| 装饰器函数签名 | `(target, propertyKey, descriptor)` | `(value, context: ClassDecoratorContext \| ...)` |
| 类字段装饰能力 | 只能拿到原型和属性名，难以拦截初始化 | 支持 `accessor` 自动访问器装饰与 `context.addInitializer` |

3. **工程选型**：新写的纯 TS/前端类工具（日志、防抖、权限拦截）用标准装饰器；使用 NestJS / TypeORM / Angular 等重度依赖依赖注入（DI）参数装饰器的框架时，仍需按框架要求开启 `experimentalDecorators` 和 `emitDecoratorMetadata`。

**代码：**
```ts
// TS 5.0+ 标准方法装饰器：记录方法耗时
function logTime<This, Args extends any[], Return>(
  target: (this: This, ...args: Args) => Return,
  context: ClassMethodDecoratorContext<This, (this: This, ...args: Args) => Return>
) {
  return function (this: This, ...args: Args): Return {
    const start = performance.now()
    const result = target.apply(this, args)
    console.log(`${String(context.name)}: ${(performance.now() - start).toFixed(2)}ms`)
    return result
  }
}

class Service {
  @logTime
  compute(n: number) { return n * 2 }
}
```

**追问点：**
- 装饰器本身对前端代码打包有什么影响？ → 标准装饰器会在编译后的类中注入包装逻辑，若过度滥用会增加样板代码并影响 Tree-shaking；在 Vue 3 / React 函数式组件生态中，高阶函数和 Hooks/Composables 已基本取代装饰器。

---

### 20. TS 5.x 带来哪些值得关注的工程化新特性？

**答案要点：**
1. **`moduleResolution: "Bundler"` 与 `verbatimModuleSyntax`（TS 5.0）**：彻底对齐 Vite/Webpack/esbuild 现代打包器的解析行为，消除类型导入擦除问题。
2. **`const` 泛型类型参数（TS 5.0）**：`<const T>` 让调用函数时无需手写 `as const` 即可自动保留字面量与只读元组类型。
3. **`NoInfer<T>` 内置工具类型（TS 5.4）**：阻止 TS 从某个参数位置推断泛型 `T`，只把该位置作为类型检查消费方（典型场景：默认选中项必须是备选列表中的合法项）。
4. **自动推断类型谓词（TS 5.5）**：`arr.filter(x => x !== undefined)` 无需再手写 `(x): x is T => ...`，编译器会自动识别并收窄结果数组类型。
5. **`isolatedDeclarations: true`（TS 5.5）**：强制导出函数和变量标注显式类型，使工具（如 oxc / swc）能够**完全并行、无需完整类型检查**地极速生成 `.d.ts`，极大提升大型 Monorepo 构建速度。
6. **`erasableSyntaxOnly: true`（TS 5.8）**：禁止 `enum`、类参数属性、带值 `namespace` 等非纯类型擦除语法，保证源码与 Node.js 原生 Type Stripping（直接运行 `.ts`）100% 兼容。

**代码：**
```ts
// NoInfer<T> 示例：T 仅从 list 推断，defaultValue 不能反过来把 T 拓宽
function createSelect<T extends string>(list: T[], defaultValue: NoInfer<T>) {
  return { list, defaultValue }
}

createSelect(['sm', 'md', 'lg'], 'md')  // OK
// createSelect(['sm', 'md'], 'xl')     // 报错！不会把 T 拓宽成 'sm' | 'md' | 'xl'
```

**追问点：**
- `isolatedDeclarations` 对团队编码习惯有什么影响？ → 要求所有 `export` 出去的函数显式写明返回值类型，不能依赖 TS 隐式推导；适合组件库、SDK 和大型 Monorepo 的内部包。

---

## 四、框架集成与工程最佳实践

### ★ 21. Vue 3（3.5+）中的 TypeScript 最佳实践有哪些？

**答案要点：**
1. **Props 与默认值（Vue 3.5+ 响应式解构）**：在 `<script setup lang="ts">` 中使用纯类型声明 `defineProps<Props>()`，Vue 3.5 起原生支持**直接解构 props 并自动保持响应式**，不再需要繁琐的 `withDefaults()`。
2. **事件 `defineEmits` 与双向绑定 `defineModel`**：
   - Vue 3.3+ 支持更简洁的元组语法 `defineEmits<{ change: [id: number]; close: [] }>()`。
   - Vue 3.4+ 稳定提供的 `defineModel<string>('title', { required: true })` 大幅简化 `v-model` 的类型与读写样板代码。
3. **泛型组件与插槽类型**：
   - 使用 `<script setup lang="ts" generic="T extends { id: string }">` 实现表格、下拉框等强类型泛型组件。
   - 使用 `defineSlots<{ default(props: { item: T }): any }>()` 约束作用域插槽入参。
4. **模板引用与依赖注入**：
   - Vue 3.5+ 推荐使用 **`useTemplateRef<HTMLInputElement>('inputRef')`**（无需手动 `ref<...>(null)` 并保证变量名与模板 `ref` 同名）；引用子组件实例用 `ComponentExposed<typeof Child>` 或 `InstanceType<typeof Child>`。
   - `provide` / `inject` 必须使用 **`InjectionKey<T>`** 关联键值类型，避免注入端丢失类型。

**代码：**
```vue
<script setup lang="ts" generic="T extends { id: string; label: string }">
import { useTemplateRef, type InjectionKey } from 'vue'

// 1. Vue 3.5 响应式 Props 解构 + 默认值
const { items, disabled = false } = defineProps<{
  items: T[]
  disabled?: boolean
}>()

// 2. 简洁 Emits 与 v-model
const emit = defineEmits<{ select: [item: T] }>()
const selectedId = defineModel<string>()

// 3. Vue 3.5 模板引用
const listEl = useTemplateRef<HTMLUListElement>('list')

// 4. 类型安全的 provide/inject key
export const ThemeKey: InjectionKey<'light' | 'dark'> = Symbol('theme')
</script>
```

**追问点：**
- 为什么 `vue-tsc` 和 `tsc` 在 Vue 项目里不同？ → 普通 `tsc` 看不懂 `.vue` 单文件组件（SFC）；`vue-tsc` 基于 Volar 将 `.vue` 模板和 `<script setup>` 虚拟转换为 TS 代码，实现模板表达式级别的完整类型检查。

---

### ★ 22. React 18/19 中的 TypeScript 最佳实践有哪些？

**答案要点：**
1. **组件 Props 定义规范**：
   - 推荐直接给函数组件参数标注 Props 类型（`function Button({ size }: ButtonProps)`），**不再推荐 `React.FC`**（`React.FC` 对泛型组件不友好且历史版本隐式注入 `children` 容易误用）。
   - **子元素类型**：绝大多数情况用 **`React.ReactNode`**（覆盖 JSX、string、number、boolean、null、数组）；`React.ReactElement` / `JSX.Element` 仅用于要求必须是合法元素对象（如 `cloneElement`）。
   - **透传原生 HTML 属性**：继承 `React.ComponentPropsWithoutRef<'button'>`（React 19 直接用 `React.ComponentProps<'button'>`），冲突属性先 `Omit`。
2. **React 19 专属类型变化**：
   - **`ref` 直接作为普通 Prop**：React 19 中函数组件可直接声明 `ref?: React.Ref<HTMLInputElement>`，大幅减少 `forwardRef` 繁琐的双泛型体操。
   - **`useRef` 必须传初始值**（`@types/react` 19 变化）：`useRef<HTMLInputElement>(null)`（不再支持无参 `useRef<T>()`）。
   - 新 Hooks：`useActionState<State, Payload>`、`useOptimistic`、`use(promiseOrContext)` 均有完整泛型推导。
3. **事件与 Hooks 泛型**：
   - 事件类型如 `React.ChangeEvent<HTMLInputElement>`、`React.MouseEvent<HTMLButtonElement>`（或直接内联回调利用上下文自动推导）。
   - `useState<User | null>(null)`：初始值为空或联合类型时显式传泛型；简单原始值直接靠类型推断。

**代码：**
```tsx
import { useRef, type ComponentProps, type ReactNode } from 'react'

// React 19：直接将 ref 作为普通 prop，无需 forwardRef
interface InputProps extends Omit<ComponentProps<'input'>, 'size'> {
  label: ReactNode
  size?: 'sm' | 'md' | 'lg'
  ref?: React.Ref<HTMLInputElement>
}

export function TextField({ label, size = 'md', ref, ...rest }: InputProps) {
  return (
    <label data-size={size}>
      {label}
      <input ref={ref} {...rest} />
    </label>
  )
}
```

**追问点：**
- `useRef<HTMLDivElement>(null)` 和 `useRef<HTMLDivElement | null>(null)` 在 React 18 vs 19 中有什么区别？ → React 18 中前者返回只读的 `RefObject`（适合绑 DOM），后者返回可变的 `MutableRefObject`（适合存定时器 ID 等可变值）；React 19 统一合并了 `RefObject<T>`（`current` 可变）并强制传入初始值参数。

---

### 23. 前后端联调如何保证接口的编译期 + 运行时双重类型安全？

**答案要点：**
1. **痛点**：TS 类型只在**编译期**存在，编译成 JS 后完全消失；如果后端改了字段名、把数字返回成字符串或漏传字段，前端纯靠手写 `interface` 完全拦不住运行时崩溃。
2. **两层防线最佳实践**：
   - **契约自动生成（消灭手写 Drift）**：
     - REST 接口：基于后端 OpenAPI 3.x / Swagger JSON，用 `openapi-typescript` + `openapi-fetch`（或 Orval）在构建前自动生成精确的请求路径、参数与响应 TS 类型。
     - 全栈 TS 项目（Next.js / Nuxt / Monorepo）：直接采用 **tRPC** 或 **Hono RPC** 共享路由类型，实现端到端零代码生成推导。
   - **边界运行时校验（Runtime Validation）**：使用 **Zod** / **Valibot** 在网络边界校验并清洗响应数据，同时通过 `z.infer<typeof UserSchema>` **单一事实来源（Single Source of Truth）**反向推导 TS 类型，避免 Schema 与 TS 类型写两遍。

**代码：**
```ts
import { z } from 'zod'

// 单一事实来源：同时充当运行时校验器与编译期类型
const UserSchema = z.object({
  id: z.number(),
  name: z.string(),
  role: z.enum(['admin', 'user']),
})

type User = z.infer<typeof UserSchema>

async function fetchUser(id: number): Promise<User> {
  const res = await fetch(`/api/users/${id}`).then((r) => r.json())
  return UserSchema.parse(res) // 字段异常时立即在边界暴露，而非污染下游 UI
}
```

**追问点：**
- 所有接口都做 Zod 全量校验会不会影响性能？ → 常规接口校验仅需微秒级，开销极小；对万条级超大列表，可在开发/测试环境强校验、生产环境抽样或仅校验核心字段，或选用体积更小速度更快的 Valibot。

---

### 24. 如何封装一个类型安全的请求层（Axios / Fetch）？

**答案要点：**
1. **核心问题**：Axios 默认响应体是 `AxiosResponse<T>`（包含 `status`、`headers`、`data`），而业务拦截器通常会解包直接返回 `res.data.data`（业务负载 `T`）。如果直接调 `axios.get<User>()`，TS 类型仍会误以为返回值是 `AxiosResponse<User>`，导致类型与运行时脱节。
2. **标准解法**：
   - **统一业务响应壳类型**：定义 `interface ApiResult<T> { code: number; message: string; data: T }`。
   - **二选一对齐拦截器解包类型**：
     - 方案 A（推荐）：对外暴露自封装的 `request<T>(config)` 或 `http.get<T>(url, params)` 方法，显式声明返回 `Promise<T>`，隔离 Axios 原始类型细节。
     - 方案 B：通过 `declare module 'axios'` 扩充 `AxiosInstance` 方法签名或自定义 `CustomRequestConfig`（如增加 `skipErrorToast?: boolean`、`rawResponse?: boolean` 标志位）。

**代码：**
```ts
import axios, { type AxiosRequestConfig } from 'axios'

interface ApiEnvelope<T> {
  code: number
  message: string
  data: T
}

interface CustomConfig extends AxiosRequestConfig {
  silent?: boolean // 扩展自定义配置项
}

const instance = axios.create({ baseURL: '/api', timeout: 10_000 })

instance.interceptors.response.use((res) => {
  const body = res.data as ApiEnvelope<unknown>
  if (body.code !== 0) return Promise.reject(new Error(body.message))
  return body.data as any
})

// 对外暴露类型完全对齐解包行为的请求方法
export const http = {
  get<T>(url: string, config?: CustomConfig): Promise<T> {
    return instance.get(url, config)
  },
  post<T, D = unknown>(url: string, data?: D, config?: CustomConfig): Promise<T> {
    return instance.post(url, data, config)
  },
}
```

**追问点：**
- 如果某个接口需要拿到完整的 `headers`（如文件下载拿 `Content-Disposition`）怎么办？ → 可以在 `http` 上单独提供 `requestRaw` 方法，或用**函数重载 + 字面量标志**（`raw: true` 返回 `AxiosResponse<T>`，否则返回 `T`）。

---

### 25. 大型前端项目如何优化 TypeScript 编译与类型检查性能？

**答案要点：**
1. **先诊断再优化**：执行 `tsc --noEmit --extendedDiagnostics` 查看 Check Time、Instantiations 数量和内存占用；用 `tsc --generateTrace traceDir` 生成火焰图（在 Chrome `chrome://tracing` 或 `@typescript/analyze-trace` 中定位最耗时的类型与文件）。
2. **配置级优化（立竿见影）**：
   - 开启 **`skipLibCheck: true`** 跳过第三方 `.d.ts` 检查。
   - 开启 **`incremental: true`** 缓存 `.tsbuildinfo`，CI 中持久化该缓存文件。
   - Monorepo 使用 **Project References（`composite: true` + `tsc -b`）** 拆分边界，按包增量检查。
   - 精确配置 `include` / `exclude` 与 `types: [...]` 白名单，避免扫描无关文件或多余的 `@types/*`。
   - 开发期与构建期用 Vite / Rolldown / esbuild / SWC 做纯转译，类型检查放独立进程或 CI 并行跑（`vue-tsc` / `tsc --noEmit`）。
3. **代码与类型写法优化**：
   - **导出函数显式写明返回值类型**（尤其大型对象/复杂链式调用），截断编译器跨文件递归推断链（配合 `isolatedDeclarations` 效果最佳）。
   - 用 **`interface extends`** 替代超深层的 `type` 交叉 `&` 链（`interface` 内部走名称缓存，避免反复展平属性）。
   - 控制大型联合类型与模板字面量的笛卡尔积爆炸，避免过度复杂的递归类型体操进入公共基础类型。

**追问点：**
- 为什么有时候 IDE 里的 TS 智能提示很卡，但 `tsc` 单独跑还可以？ → 常见原因包括：Monorepo 没配置 Project References 导致 `tsserver` 全量加载多包源码、某些 barrel 文件（`index.ts` 全量 `export *`）引起依赖图雪崩、或第三方重型类型库（如深层嵌套表单/ORM 类型）触发大量类型实例化。

---

## 本模块速记清单

1. **编译解耦**：TS 编译经过 Scanner → Parser → Binder → Checker → Emitter；现代构建工具只擦除类型，完整检查交给 `tsc --noEmit` / `vue-tsc`。
2. **顶底类型**：`unknown` 是安全顶层类型（用前必收窄），`never` 是底层空集（用于穷尽性检查和条件过滤），`any` 关闭双向检查尽量不用。
3. **`type` vs `interface`**：要声明合并、对外契约选 `interface`；联合、元组、映射与条件类型选 `type`。
4. **收窄与校验**：`as const satisfies Type` 既校验结构合法又锁定最窄只读字面量；现代项目优先用 `as const` 对象 + 联合类型替代 `enum` / `const enum`。
5. **条件类型三板斧**：裸类型参数触发**分布式**条件类型（加 `[T]` 可关闭），`infer` 在协变位推联合、在逆变位推交叉（`UnionToIntersection` 核心）。
6. **结构化与型变**：TS 是结构化类型系统；函数返回值**协变**，函数参数（开启 `strictFunctionTypes`）**逆变**。
7. **声明扩展铁律**：`.d.ts` 扩展第三方模块（`declare module`）或全局（`declare global`）时，文件内必须有 `import`/`export {}`，否则会变成全量覆盖。
8. **关键 `tsconfig`**：必开 `strict`、`skipLibCheck`、`isolatedModules`、`verbatimModuleSyntax`；打包器项目配 `moduleResolution: "Bundler"`；追求极致安全加 `noUncheckedIndexedAccess`。
9. **框架现代化**：Vue 3.5+ 用响应式 `defineProps` 解构 + `defineModel` + `useTemplateRef` + `generic` 组件；React 19 直接把 `ref` 当普通 prop 传，子元素统一用 `ReactNode`。
10. **端到端类型安全**：编译期靠 OpenAPI 生成 / tRPC 对齐契约，运行时边界靠 Zod / Valibot 校验防脏数据；性能瓶颈靠 `--generateTrace` 定位 + Project References 拆分。
