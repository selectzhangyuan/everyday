# JavaScript 核心与手写题

覆盖 JavaScript 语言核心原理、异步与事件循环、ES6+ 底层机制及 16 道面试高频手写代码题，面向 1-5 年中高级前端面试。

## 目录

- **一、数据类型、作用域与闭包**
  - ★ 1. JavaScript 有哪些数据类型？如何准确判断数据类型？
  - 2. 隐式类型转换的底层规则是什么？`==`、`===` 与 `Object.is` 有何区别？
  - ★ 3. 谈谈执行上下文、作用域链与词法作用域
  - ★ 4. 什么是闭包？底层原理、应用场景与内存泄漏风险是什么？
  - 5. `var`、`let`、`const` 的区别以及暂时性死区（TDZ）原理
  - 6. JS 参数传递是值传递还是引用传递？为什么 `0.1 + 0.2 !== 0.3`？
- **二、this、原型链与继承**
  - ★ 7. `this` 的绑定规则与优先级？箭头函数的 `this` 有什么特点？
  - ★ 8. 讲讲原型、原型链与 `constructor` 的关系
  - 9. ES5 寄生组合继承如何实现？为什么它是最优方案？
  - 10. ES6 `class` 与 `extends` 的本质是什么？与 ES5 继承有何差异？
  - 11. `new`、`Object.create` 与对象字面量创建对象的区别
- **三、异步与事件循环**
  - ★ 12. 详述浏览器与 Node.js 的 Event Loop（含经典输出顺序题）
  - ★ 13. Promise 的底层原理、状态流转与常见坑点
  - ★ 14. `async/await` 的执行原理是什么？如何优雅处理并发与错误？
  - 15. Generator 的工作原理是什么？与协程和 `async/await` 有何关联？
  - 16. 什么是迭代器协议与可迭代协议？`for...of` 与 `for...in` 的区别？
  - 17. 如何实现异步任务中断（`AbortController`）与超时控制？
- **四、ES6+ 与底层机制**
  - ★ 18. ES Module（ESM）与 CommonJS（CJS）的核心差异及循环依赖处理
  - 19. `Proxy` 与 `Reflect` 的原理是什么？为什么二者常配合使用？
  - 20. `Map`、`Set`、`WeakMap`、`WeakSet` 的区别及弱引用回收机制
  - ★ 21. V8 垃圾回收机制与常见内存泄漏场景
  - 22. 属性描述符、`Object.defineProperty`、`Object.freeze` 与 `Object.seal`
  - 23. `Symbol` 与 `BigInt` 的核心应用场景及注意事项
  - 24. JavaScript 严格模式（`'use strict'`）做了哪些限制？
- **五、高频手写代码题**
  - ★ 25. 手写防抖（Debounce，支持 `immediate` 与 `cancel`）
  - ★ 26. 手写节流（Throttle，时间戳 + 定时器结合）
  - ★ 27. 手写深拷贝（Deep Clone，支持循环引用/Date/RegExp/Map/Set）
  - ★ 28. 手写 `call`、`apply` 和 `bind`
  - 29. 手写 `new` 操作符
  - 30. 手写 `instanceof` 操作符
  - ★ 31. 手写简版 Promise（支持异步与链式 `then`）
  - ★ 32. 手写 `Promise.all`、`Promise.race` 与 `Promise.allSettled`
  - 33. 手写发布订阅 `EventEmitter`（`on` / `once` / `off` / `emit`）
  - 34. 手写 LRU 缓存（基于 `Map` 实现）
  - 35. 手写函数柯里化（Curry）
  - 36. 手写数组扁平化（Flat）与数组去重
  - ★ 37. 手写异步并发控制（`Scheduler` / `limitPool`）
  - 38. 手写 `sleep` 与失败重试 `retry`
  - 39. 手写按路径读取对象属性（类似 `lodash.get`）
  - 40. 手写数组转树（`arrayToTree`）与树扁平化（`treeToArray`）

---

## 一、数据类型、作用域与闭包

### ★ 1. JavaScript 有哪些数据类型？如何准确判断数据类型？

**答案要点：**
1. **8 种数据类型**：7 种原始类型（`Undefined`、`Null`、`Boolean`、`Number`、`String`、`Symbol`、`BigInt`）和 1 种引用类型（`Object`，包含普通对象、数组、函数、Date、RegExp、Map/Set 等）。原始值按值访问，引用值在堆中分配对象、栈中保存引用地址（注：现代 V8 引擎中如闭包变量、大字符串等也可能分配在堆上，不能简单说“原始值全在栈中”）。
2. **判断方式对比**：

| 方式 | 适用场景 | 核心缺陷 / 注意点 |
| --- | --- | --- |
| `typeof` | 原始类型 + 函数 | `typeof null === 'object'`（历史遗留：早期 32 位标签 `000` 表示对象，null 全 0）；无法区分数组、Date、普通对象 |
| `instanceof` | 引用类型继承关系 | 顺着原型链查找 `Constructor.prototype`；无法判断原始值；跨 `iframe`/Realm 失效；原型可被修改 |
| `Array.isArray()` | 判断数组 | 跨 `iframe` 依然准确，优先于 `instanceof Array` |
| `Object.prototype.toString.call(x)` | 通用精确类型判断 | 返回 `[object Type]`，可区分 `Null`、`Array`、`Date`、`RegExp` 等；受 `Symbol.toStringTag` 影响 |

**代码：**
```js
function getType(val) {
  if (val === null) return 'null';
  if (typeof val !== 'object') return typeof val; // 原始值与 function
  return Object.prototype.toString.call(val).slice(8, -1).toLowerCase();
}

getType(null);          // 'null'
getType([]);            // 'array'
getType(new Date());    // 'date'
getType(() => {});      // 'function'
```

**追问点：**
- 为什么 `typeof null === 'object'`？ → JS 初版设计中值的低位 1-3 位为类型标签，`000` 表示对象，而 `null` 的机器码是全 0，因此误判为 `'object'`，出于 Web 兼容性一直保留。
- 如何自定义 `Object.prototype.toString` 的输出？ → 在对象或原型上定义 `[Symbol.toStringTag]` 属性（如 `Map.prototype[Symbol.toStringTag] === 'Map'`）。
- `instanceof` 的行为可以被拦截吗？ → 可以，在构造函数上定义静态方法 `[Symbol.hasInstance](instance)` 即可自定义判断逻辑。

---

### 2. 隐式类型转换的底层规则是什么？`==`、`===` 与 `Object.is` 有何区别？

**答案要点：**
1. **对象转原始值（`ToPrimitive(input, hint)`）**：
   - 先查 `[Symbol.toPrimitive](hint)`，若存在则直接调用；
   - 否则若 `hint` 为 `'string'`，依次调用 `toString()` → `valueOf()`；若为 `'number'` 或 `'default'`，依次调用 `valueOf()` → `toString()`（`Date` 对象默认按 `'string'` 处理）；返回原始值即停止，否则抛 `TypeError`。
2. **`==`（抽象相等）核心转换规则**：
   - 类型相同直接按 `===` 比较；
   - `null == undefined` 为 `true`，二者与其他任何值 `==` 均为 `false`；
   - 有布尔值先转数字（`true -> 1`，`false -> 0`）；
   - 字符串与数字比较，字符串转数字；
   - 对象与原始值比较，先对对象执行 `ToPrimitive`。
3. **三种相等比较差异**：

| 比较方式 | 是否隐式转换 | `NaN` 与 `NaN` | `+0` 与 `-0` |
| --- | --- | --- | --- |
| `==` | 是 | `false` | `true` |
| `===` | 否 | `false` | `true` |
| `Object.is()` | 否 | `true` | `false` |

**代码：**
```js
// 经典面试题：如何让 a == 1 && a == 2 && a == 3 为 true？
const a = {
  val: 1,
  [Symbol.toPrimitive]() {
    return this.val++;
  },
};
console.log(a == 1 && a == 2 && a == 3); // true

// 经典陷阱：[] == ![]
// ![] -> false -> 0；[] -> '' -> 0；最终 0 == 0 -> true
console.log([] == ![]); // true
```

**追问点：**
- `+` 运算符何时做字符串拼接、何时做加法？ → 二元 `+` 中只要任意一侧经 `ToPrimitive` 后是字符串，就执行字符串拼接，否则两边都转为数字相加；一元 `+x` 强制执行 `ToNumber`。
- `if` 条件中哪些值属于 Falsy（假值）？ → 共 8 个：`false`、`0`、`-0`、`0n`、`''`、`null`、`undefined`、`NaN`（浏览器中还有历史遗留的 `document.all`）。

---

### ★ 3. 谈谈执行上下文、作用域链与词法作用域

**答案要点：**
1. **执行上下文（Execution Context）**：JS 代码执行时的抽象环境，分为全局上下文、函数上下文和 `eval` 上下文，由 **调用栈（Call Stack）** 按后进先出管理。
2. **上下文内部组成（ES6+ 规范模型）**：
   - **词法环境（Lexical Environment）**：存储 `let`、`const`、函数声明及指向外层词法环境的引用 `outer`；
   - **变量环境（Variable Environment）**：本质也是词法环境，专门存放 `var` 声明（实现变量提升与函数级作用域）；
   - **`ThisBinding`**：当前上下文的 `this` 指向。
3. **生命周期**：分为 **创建阶段**（确定 `this`、扫描声明并完成提升、建立外层环境引用 `outer`）和 **执行阶段**（逐行赋值、执行代码）。
4. **词法作用域与作用域链**：JS 采用 **词法作用域（静态作用域）**，函数的外层作用域在 **定义（编写代码）时** 就已确定，而非调用时决定。查找标识符时从当前词法环境出发，沿着 `outer` 指针逐级向上直到全局环境，这条查找链条就是 **作用域链**。

**代码：**
```js
const x = 'global';
function foo() {
  console.log(x); // 词法作用域指向定义时的全局环境，输出 'global'
}
function bar() {
  const x = 'bar';
  foo();
}
bar(); // 输出 'global'，而非 'bar'
```

**追问点：**
- 函数声明与 `var` 变量声明同名时，提升的优先级如何？ → 创建阶段函数声明优先于 `var` 声明（函数会覆盖同名的 `var` 初始 `undefined`）；执行阶段如果遇到 `var a = 1` 的赋值语句，则会重新将 `a` 覆盖为 `1`。
- `with` 和 `eval` 为什么会影响性能？ → 它们在运行时动态修改词法环境，破坏了静态词法作用域，导致 V8 等引擎无法在编译期确定变量位置，只能放弃优化。

---

### ★ 4. 什么是闭包？底层原理、应用场景与内存泄漏风险是什么？

**答案要点：**
1. **定义**：闭包是“函数与其声明时所处的词法环境的组合”。表现为一个内部函数引用了外部函数的局部变量，即使外部函数已执行完毕并出栈，内部函数依然可以访问并修改这些变量。
2. **底层原理（V8 视角）**：在语法解析（Pre-parsing）阶段，如果引擎发现内部函数引用了外部函数的自由变量，就不会将该变量仅留在栈帧上，而是把它提升到堆上的一个 **Context（Closure）对象** 中；内部函数的 `[[Scopes]]` 内部槽持有对该堆对象的引用，外部函数出栈后只要内部函数仍可达，这些变量就不会被 GC 回收。
3. **常见应用场景**：
   - 数据封装与私有变量（模块模式、计数器）；
   - 函数工厂、防抖/节流、柯里化、缓存记忆（Memoization）；
   - React Hooks（如 `useState` / `useEffect` 捕获当次渲染的 state/props 快照）。
4. **内存泄漏与规避**：闭包本身 **不是** 内存泄漏，只有当闭包被长生命周期对象（全局变量、未解绑的事件监听、未清理的定时器）持有，导致本应释放的大对象无法被 GC 时才会泄漏。解决方法是及时解除引用（`removeEventListener`、`clearInterval`、置 `null`）以及避免在闭包中捕获无关大对象。

**代码：**
```js
function createCounter(init = 0) {
  let count = init; // 被返回对象的方法捕获，分配在堆上的 Closure Context
  return {
    inc: () => ++count,
    get: () => count,
  };
}
const c = createCounter(10);
c.inc(); // 11
```

**追问点：**
- 同一个外层函数下定义两个内部函数 A 和 B，A 引用了大对象 `bigData`，B 没有引用，但如果只保留 B，`bigData` 会被回收吗？ → 不会！在 V8 中，同一作用域下所有被任意内部函数捕获的自由变量共享同一个 Context 对象，只要 B 存活并持有该 Context，`bigData` 就无法回收（经典的共享上下文泄漏陷阱）。
- React 中常见的“闭包陷阱（Stale Closure）”怎么产生、怎么解决？ → `useEffect` 或定时器中捕获了旧渲染周期的 `state`；解决方式包括正确填写依赖数组、使用函数式更新 `setState(prev => ...)` 或 `useRef` 保存最新值。

---

### 5. `var`、`let`、`const` 的区别以及暂时性死区（TDZ）原理

**答案要点：**
1. **核心区别对比**：

| 特性 | `var` | `let` | `const` |
| --- | --- | --- | --- |
| 作用域 | 函数作用域 / 全局作用域 | 块级作用域 `{}` | 块级作用域 `{}` |
| 提升表现 | 提升并初始化为 `undefined` | 提升但不初始化（处于 TDZ） | 提升但不初始化（处于 TDZ） |
| 重复声明 | 允许（覆盖） | 同作用域报错 `SyntaxError` | 同作用域报错 `SyntaxError` |
| 挂载全局对象 | 全局下挂到 `window`/`globalThis` | 不挂载 | 不挂载 |
| 重新赋值 | 允许 | 允许 | 禁止（引用类型内部属性仍可变） |

2. **暂时性死区（Temporal Dead Zone, TDZ）原理**：`let`/`const` 并不是“没有提升”，而是在进入块级作用域创建词法环境时，变量名已被注册（**创建**），但尚未执行到声明语句前处于 **uninitialized（未初始化）** 状态。此时访问该变量会抛出 `ReferenceError`（甚至 `typeof x` 也会报错）。TDZ 的设计目的是捕捉提前使用的错误，并保证 `const` 不会先出现 `undefined` 再变成常量值。

**代码：**
```js
let x = 1;
{
  // 进入块级作用域，内层 x 已绑定但未初始化 -> TDZ 生效
  // console.log(x); // ReferenceError: Cannot access 'x' before initialization
  let x = 2;
  console.log(x); // 2
}
```

**追问点：**
- `for (let i = 0; i < 3; i++) { setTimeout(() => console.log(i)); }` 为什么能依次打印 `0, 1, 2`？ → 规范规定 `for` 循环头部的 `let` 在每次迭代都会创建一个新的独立词法环境并拷贝上一轮的 `i` 值，因此每次回调闭包捕获的是各自迭代的 `i`。
- `const obj = {}` 怎样让内部属性也不可修改？ → 使用 `Object.freeze(obj)`（浅冻结），如需深度冻结则需递归冻结所有引用属性。

---

### 6. JS 参数传递是值传递还是引用传递？为什么 `0.1 + 0.2 !== 0.3`？

**答案要点：**
1. **参数传递机制（按值传递 / 按共享传递 Call by Sharing）**：JS 中所有函数参数都是 **按值传递**。原始类型传递值本身；引用类型传递的是 **对象引用的副本（内存地址的拷贝）**。因此在函数内修改对象属性会影响外部，但直接对形参重新赋值（`obj = {}`）只会改变局部变量指向，不会影响外部实参。
2. **`0.1 + 0.2 !== 0.3` 原理**：JS 的 `Number` 遵循 **IEEE 754 双精度 64 位浮点数** 标准（1 位符号 + 11 位指数 + 52 位尾数）。十进制的 `0.1` 和 `0.2` 转为二进制是无限循环小数，在 52 位尾数处会被舍入（对阶相加后再次舍入），最终结果约为 `0.30000000000000004`。
3. **工程解决方案**：
   - 比较相等：`Math.abs(a - b) < Number.EPSILON`；
   - 展示格式化：`toFixed` / `toPrecision`；
   - 金额/高精度计算：转整数（以“分”为单位）或使用 `decimal.js` / `bignumber.js`；超大整数（超过 `Number.MAX_SAFE_INTEGER = 2^53 - 1`）使用 `BigInt` 或字符串传输（如雪花算法 ID）。

**代码：**
```js
function test(obj) {
  obj.name = 'changed'; // 修改同一堆对象，外部可见
  obj = { name: 'new' }; // 重绑形参指向，外部不受影响
}
const user = { name: 'init' };
test(user);
console.log(user.name); // 'changed'

console.log(Math.abs(0.1 + 0.2 - 0.3) < Number.EPSILON); // true
```

**追问点：**
- 为什么安全整数上限是 `2^53 - 1`（`9007199254740991`）？ → IEEE 754 尾数有 52 位，加上规格化隐含的 1 位共 53 位有效二进制精度，超过 `2^53` 后相邻可表示浮点数间隔大于 1，整数会出现精度丢失（如 `2**53 === 2**53 + 1`）。

---

## 二、this、原型链与继承

### ★ 7. `this` 的绑定规则与优先级？箭头函数的 `this` 有什么特点？

**答案要点：**
1. **普通函数的 4 条绑定规则（优先级从高到低）**：
   1. **`new` 绑定**：`new Foo()` 时，`this` 指向新创建的实例对象；
   2. **显式绑定**：`call` / `apply` / `bind` 显式指定 `this`（传入 `null`/`undefined` 时，非严格模式指向全局对象，严格模式保持 `null`/`undefined`）；
   3. **隐式绑定**：作为对象方法调用 `obj.fn()`，`this` 指向调用点前的直接对象 `obj`（注意赋值 `const f = obj.fn; f()` 或作为回调传入会导致隐式丢失）；
   4. **默认绑定**：独立函数调用 `fn()`，非严格模式下指向全局对象（`window`/`globalThis`），严格模式下为 `undefined`。
2. **箭头函数的特点**：
   - 箭头函数 **没有自己的 `this`**，其 `this` 在 **定义时** 从外层最近的非箭头函数（或全局）词法作用域继承，且 **终身不可改变**（`call`/`apply`/`bind` 均无法修改其 `this`）；
   - 同时箭头函数也没有 `arguments`（可用剩余参数 `...args` 替代）、没有 `prototype` 属性、不能作为构造函数（`new` 会报错）、不能用作 Generator 函数。

**代码：**
```js
const obj = {
  name: 'Alice',
  normal() { return this.name; },
  arrow: () => this?.name,
  delayed() {
    setTimeout(() => console.log(this.name), 0); // 继承 delayed 调用时的 this -> 'Alice'
  },
};

obj.normal();              // 'Alice'
const fn = obj.normal;
fn();                      // undefined (严格模式) 或 '' (window.name)
obj.arrow.call(obj);       // undefined，call 无法改变箭头函数 this
```

**追问点：**
- `bind` 连续绑定多次（`fn.bind(a).bind(b)()`），最终 `this` 指向谁？ → 指向 `a`！因为 `bind` 返回一个包装函数，外层的 `bind(b)` 只能改包装函数的 `this`，而内部执行时依然用 `a` 调用原函数。
- DOM 事件监听器中的 `this` 指向什么？ → 普通函数回调指向绑定事件的 `e.currentTarget` 元素；箭头函数则指向外层词法作用域的 `this`。

---

### ★ 8. 讲讲原型、原型链与 `constructor` 的关系

**答案要点：**
1. **核心三角关系**：
   - 每个普通函数（箭头函数除外）都有一个 `prototype` 属性，指向它的 **原型对象**；
   - 原型对象默认有一个 `constructor` 属性，指回该构造函数（`Fn.prototype.constructor === Fn`）；
   - 每个对象实例都有一个内部槽 `[[Prototype]]`（非标准访问器为 `__proto__`，推荐使用 `Object.getPrototypeOf()`），指向其构造函数的 `prototype`。
2. **原型链查找机制**：访问对象属性 `obj.prop` 时，先查自身属性；若无，则沿 `[[Prototype]]` 逐级向上查找，直到 `Object.prototype`；`Object.prototype.__proto__ === null` 是原型链终点，未找到则返回 `undefined`。
3. **函数也是对象**：所有构造函数（包括 `Object`、`Function` 本身）都是 `Function` 的实例，因此 `Function.__proto__ === Function.prototype`、`Object.__proto__ === Function.prototype`，而 `Function.prototype.__proto__ === Object.prototype`。

**代码：**
```js
function Person(name) { this.name = name; }
const p = new Person('Bob');

Object.getPrototypeOf(p) === Person.prototype;            // true
Person.prototype.constructor === Person;                  // true
Object.getPrototypeOf(Person.prototype) === Object.prototype; // true
Object.getPrototypeOf(Object.prototype) === null;         // true
```

**追问点：**
- `hasOwnProperty`、`Object.hasOwn` 与 `in` 运算符的区别？ → `in` 会检查自身 + 原型链；`hasOwnProperty` 只查自身，但若对象是 `Object.create(null)` 或自身覆写了该方法会报错；ES2022 推出的 `Object.hasOwn(obj, key)` 是最安全的替代方案。
- 为什么不建议直接修改 `__proto__` 或使用 `Object.setPrototypeOf`？ → 会破坏 V8 的隐藏类（Hidden Class / Shape）与内联缓存（IC）优化，显著降低属性访问性能；应在创建时就用 `Object.create(proto)` 确定原型。

---

### 9. ES5 寄生组合继承如何实现？为什么它是最优方案？

**答案要点：**
1. **ES5 继承演进痛点**：
   - **原型链继承**（`Child.prototype = new Parent()`）：引用类型属性被所有实例共享，且无法向父类传参；
   - **借用构造函数继承**（`Parent.call(this)`）：无法继承父类原型上的方法；
   - **组合继承**：结合上述两者，但父类构造函数会被调用 **两次**（一次 `new Parent()`，一次 `Parent.call(this)`），子类原型上残留多余的实例属性。
2. **寄生组合继承原理**：
   - 实例属性通过 `Parent.call(this, ...args)` 继承；
   - 原型方法通过 `Object.create(Parent.prototype)` 创建一个以父类原型为原型的新对象赋给 `Child.prototype`，并修复 `Child.prototype.constructor = Child`（不可枚举）。
3. **优势**：父类构造函数只执行一次；原型链完整保持（`instanceof` 正常）；避免子类原型上产生冗余属性，是 ES5 中最理想的继承模式，也是 Babel 转译 ES6 `extends` 的底层方案。

**代码：**
```js
function Parent(name) {
  this.name = name;
  this.tags = ['base'];
}
Parent.prototype.say = function () {
  return `Hi, ${this.name}`;
};

function Child(name, age) {
  Parent.call(this, name); // 继承实例属性
  this.age = age;
}

// 继承原型方法，避免再次调用 Parent
Child.prototype = Object.create(Parent.prototype, {
  constructor: { value: Child, writable: true, configurable: true },
});
Child.prototype.getAge = function () { return this.age; };

const c = new Child('Tom', 20);
console.log(c.say(), c instanceof Parent, c instanceof Child); // 'Hi, Tom' true true
```

**追问点：**
- 如果还要继承父类的静态属性和静态方法怎么处理？ → 再加一条构造函数之间的原型链：`Object.setPrototypeOf(Child, Parent)`，这也是 ES6 `class extends` 会自动做的事情。

---

### 10. ES6 `class` 与 `extends` 的本质是什么？与 ES5 继承有何差异？

**答案要点：**
1. **本质**：`class` 底层依然基于原型与构造函数，但并非纯粹的“语法糖”，它在语义和继承机制上有诸多 ES5 无法完全等价的原生约束。
2. **核心差异对比**：

| 维度 | ES5 构造函数 + 寄生组合继承 | ES6 `class` + `extends` |
| --- | --- | --- |
| `this` 创建顺序 | 先创建子类实例 `this`，再调 `Parent.call(this)` 修饰 | 先在 `super()` 中由父类创建 `this`，子类再加工（调用 `super()` 前访问 `this` 报错） |
| 继承内置类 | 无法真正继承 `Array`/`Error`（内部槽丢失） | 原生支持继承 `Array`/`Map`/`Error` |
| 静态成员继承 | 需手动设置 `Object.setPrototypeOf(Sub, Super)` | 自动建立双原型链：`Sub.__proto__ === Super` 且 `Sub.prototype.__proto__ === Super.prototype` |
| 声明提升与模式 | 函数提升；默认非严格模式 | 存在 TDZ 不提升；类体强制严格模式 |
| 原型方法枚举性 | 默认可枚举（`enumerable: true`） | 默认不可枚举（`enumerable: false`） |
| 调用方式 | 可不用 `new` 直接调用 | 必须用 `new`，直接调用抛 `TypeError` |

**代码：**
```js
class MyArray extends Array {
  first() { return this[0]; }
}
const arr = new MyArray(1, 2, 3);
console.log(arr.length, arr.first(), arr instanceof Array); // 3 1 true
console.log(Object.getPrototypeOf(MyArray) === Array);      // true（静态方法继承）
```

**追问点：**
- ES2022 的类私有字段（`#field`）和 TS 的 `private` 有什么区别？ → TS 的 `private` 仅在编译期检查，运行时仍是普通属性；JS 原生 `#field` 是运行时真正的强私有（底层由引擎的 WeakMap 语义 / 内部私有槽实现），外部与 `Reflect.ownKeys` 均无法读取。
- 子类 `constructor` 中为什么必须先调 `super()` 才能用 `this`？ → 因为 ES6 继承机制下实例对象由基类构造函数分配（以便初始化如 `Array` 的内部 exotica 对象），`super()` 执行前 `this` 尚未初始化。

---

### 11. `new`、`Object.create` 与对象字面量创建对象的区别

**答案要点：**
1. **对象字面量 `{}`**：最简洁、引擎解析最快；创建的普通对象其 `[[Prototype]]` 固定指向 `Object.prototype`。
2. **`new Fn()`**：通过构造函数创建实例，会将新对象的 `[[Prototype]]` 指向 `Fn.prototype`，并执行构造函数内部初始化逻辑（绑定 `this`、处理返回值）。
3. **`Object.create(proto, descriptors?)`**：直接以指定 `proto` 作为新对象的 `[[Prototype]]`，不执行任何构造函数；特殊用法 `Object.create(null)` 可创建 **纯粹的空原型字典对象**（无 `toString`、`hasOwnProperty` 等继承属性，可防止原型污染，常用于 Vue/Redux 内部映射表）。

**代码：**
```js
const dict = Object.create(null);
console.log('toString' in dict); // false，无原型链干扰
```

**追问点：**
- 什么是原型污染（Prototype Pollution）？如何防范？ → 攻击者通过 `__proto__`、`constructor.prototype` 键名在递归合并（merge/clone）时篡改 `Object.prototype`，影响全局所有对象；防范方式包括使用 `Map` 或 `Object.create(null)`、合并时过滤危险键名（`__proto__`/`constructor`/`prototype`）或 `Object.freeze(Object.prototype)`。

---

## 三、异步与事件循环

### ★ 12. 详述浏览器与 Node.js 的 Event Loop（含经典输出顺序题）

**答案要点：**
1. **为什么需要 Event Loop**：JS 主线程（浏览器渲染主线程）是单线程的，为避免 I/O、定时器等耗时操作阻塞 UI 渲染，通过事件循环调度同步代码、微任务与宏任务。
2. **浏览器 Event Loop 一轮 Tick 流程**：
   1. 从宏任务队列（Task Queue，如整体 `<script>`、`setTimeout`、`setInterval`、I/O、UI 事件、`MessageChannel`）取出 **一个** 任务执行；
   2. **清空整个微任务队列**（Microtask Queue，如 `Promise.then/catch/finally`、`queueMicrotask`、`MutationObserver`）；若微任务执行期间又产生新微任务，会在本轮一并清空；
   3. **判断渲染时机**（按屏幕刷新率如 60Hz ≈ 16.6ms 节拍）：执行 `requestAnimationFrame` → Style/Layout/Paint 渲染管线；
   4. 若帧内有剩余时间，执行 `requestIdleCallback`；进入下一轮循环。
3. **浏览器 vs Node.js（libuv，Node 11+）对比**：
   - Node.js 将宏任务细分为 6 个阶段：`timers` → `pending callbacks` → `idle/prepare` → `poll`（I/O 回调核心阶段） → `check`（`setImmediate`） → `close callbacks`；
   - **微任务优先级**：Node 11+ 后与浏览器行为对齐——**每执行完一个宏任务回调就立即清空微任务队列**；但 Node 中 `process.nextTick` 拥有独立队列，优先级高于 `Promise` 微任务。

**代码：**
```js
console.log('1');

setTimeout(() => {
  console.log('2');
  Promise.resolve().then(() => console.log('3'));
}, 0);

new Promise((resolve) => {
  console.log('4');
  resolve();
}).then(() => {
  console.log('5');
  setTimeout(() => console.log('6'), 0);
});

async function fn() {
  console.log('7');
  await Promise.resolve();
  console.log('8');
}
fn();
console.log('9');

// 同步执行：1 -> 4 -> 7 -> 9
// 清空微任务：5 (注册宏任务 6) -> 8
// 下一宏任务：2 -> 清空微任务：3
// 再下一宏任务：6
// 最终输出：1, 4, 7, 9, 5, 8, 2, 3, 6
```

**追问点：**
- Node.js 中 `setTimeout(fn, 0)` 和 `setImmediate(fn)` 谁先执行？ → 在顶层主模块中不确定（受进程启动耗时与 `setTimeout` 最小 1ms 阈值影响）；如果在 I/O（`poll` 阶段）回调内部调用，紧接着进入 `check` 阶段，因此 `setImmediate` 必定先于 `setTimeout` 执行。
- 微任务不断递归产生新微任务会发生什么？ → 主线程会永远停留在“清空微任务队列”阶段，导致后续宏任务饿死、页面卡死无法渲染。
- `requestAnimationFrame` 属于宏任务还是微任务？ → 严格来说它不属于传统宏/微任务队列，而是由浏览器渲染管线在每一帧 Paint 之前调度的动画回调。

---

### ★ 13. Promise 的底层原理、状态流转与常见坑点

**答案要点：**
1. **核心机制（Promises/A+ 规范）**：
   - 三种状态：`pending`、`fulfilled`、`rejected`；状态只能从 `pending` 单向凝固为后两者之一，不可逆；
   - `new Promise(executor)` 中的 `executor` 是 **同步立即执行** 的，而 `.then` / `.catch` / `.finally` 注册的回调一定在 **微任务** 中异步执行；
   - 每次 `.then()` 都返回一个 **全新的 Promise**，从而实现链式调用，其状态由回调的返回值（普通值、抛出异常、或返回另一个 Promise/Thenable）决定。
2. **常见坑点**：
   - **值穿透**：`.then` 参数不是函数（如 `.then(1)` 或 `.then(null)`）时会被忽略，前一个 Promise 的值或错误直接透传给下一个 `.then`；
   - **错误冒泡与吞错**：`.catch(fn)` 等价于 `.then(undefined, fn)`；若在 `.then(onFulfilled, onRejected)` 的第二个参数捕错，**无法捕获** `onFulfilled` 内部抛出的异常，因此推荐链尾统一 `.catch()`；
   - **返回自身死循环**：`.then` 回调若返回该 `.then` 自身产生的 Promise，规范要求直接 reject 一个 `TypeError`；
   - **`.finally(cb)` 特性**：不接收参数，且默认透传上一个 Promise 的结果或错误（除非 `cb` 自身抛错或返回 rejected Promise）。

**代码：**
```js
Promise.resolve(1)
  .then(2)                        // 非函数 -> 值穿透，仍为 1
  .then((v) => v + 1)             // 2
  .finally(() => 999)             // 忽略普通返回值 999，透传 2
  .then((v) => console.log(v));   // 输出 2
```

**追问点：**
- `Promise.resolve(p)` 和 `new Promise(r => r(p))` 当 `p` 本身是一个 Promise 时有何区别？ → `Promise.resolve(p)` 会直接原样返回 `p`；而 `new Promise(r => r(p))` 会创建一个新的 Promise 并在内部多消耗两个微任务节拍去展开（unwrap）`p`（经典输出顺序差异题）。
- Promise 一旦创建可以取消吗？ → 原生 Promise 无法直接取消状态流转，只能通过 `Promise.race` 忽略结果或结合 `AbortController` 中止底层异步任务。

---

### ★ 14. `async/await` 的执行原理是什么？如何优雅处理并发与错误？

**答案要点：**
1. **执行原理**：`async/await` 本质上是 **Generator + 自动执行器（类似 `co`）+ Promise** 的语言级语法糖。
   - `async` 函数无论返回什么，都会被包装为一个 Promise；内部抛错等同于返回 rejected Promise；
   - `await expr` 会将 `expr` 包装为 `Promise.resolve(expr)`，暂停当前函数执行并让出主线程，把 `await` 之后的代码包裹进该 Promise 的 `.then()` 微任务中恢复执行。
2. **并发误区与优化**：连续写多个 `await` 会变成 **串行请求**；彼此无依赖的异步操作应先同时触发，再用 `Promise.all` / `Promise.allSettled` 并发等待。
3. **优雅的错误处理**：
   - 局部 `try / catch` 包裹；
   - 借鉴 Go 风格的辅助函数 `to(promise)` 返回 `[err, data]` 元组，避免多层嵌套 `try/catch`；
   - 批量并发时用 `Promise.allSettled` 防止单个失败导致整批结果丢失。

**代码：**
```js
// 避免多层 try/catch 的通用封装
const to = (promise) => promise.then((data) => [null, data]).catch((err) => [err, null]);

async function loadDashboard() {
  // 并发触发，而非串行 await
  const [err, [user, orders]] = await to(
    Promise.all([fetchUser(), fetchOrders()])
  );
  if (err) return handleError(err);
  return { user, orders };
}
```

**追问点：**
- `forEach` 里写 `async` 回调为什么不会按顺序等待？ → `Array.prototype.forEach` 内部同步遍历调用回调，并不会 `await` 回调返回的 Promise；串行请用 `for...of`，并发请用 `Promise.all(list.map(async ...))`。
- `return await promise` 和 `return promise` 在 `async` 函数中有何区别？ → 在普通位置性能略差一拍微任务；但在 **`try/catch` 块内部**，必须写 `return await promise` 才能让当前 `catch` 捕获到该 promise 的 rejection！

---

### 15. Generator 的工作原理是什么？与协程和 `async/await` 有何关联？

**答案要点：**
1. **核心机制**：`function*` 声明的生成器函数调用时 **不会立即执行函数体**，而是返回一个符合迭代器协议的 Generator 对象。每次调用 `.next(val)` 恢复执行，遇到 `yield expr` 暂停并返回 `{ value: expr, done: false }`；下一次 `.next(arg)` 传入的 `arg` 会作为上一个 `yield` 表达式的返回值（实现双向通信）。
2. **底层实现**：引擎（或 Babel 的 `regeneratorRuntime`）会将 Generator 函数体以 `yield` 为切分点编译为一个 **有限状态机（`switch (context.next)`）**，通过上下文对象保存当前状态指针、局部变量和执行结果，从而实现“可暂停与恢复”的半协程（Semi-coroutine）效果。
3. **与 `async/await` 的关系**：写一个递归调用 `gen.next()` 并将 `yield` 出的 Promise 在 `.then` 中继续驱动的自动执行器，就是 `async/await` 的等价实现。

**代码：**
```js
// 极简 async/await 自动执行器（模拟 co）
function asyncToGenerator(genFn) {
  return function (...args) {
    const gen = genFn.apply(this, args);
    return new Promise((resolve, reject) => {
      function step(key, arg) {
        let res;
        try {
          res = gen[key](arg);
        } catch (err) {
          return reject(err);
        }
        const { value, done } = res;
        if (done) return resolve(value);
        Promise.resolve(value).then(
          (val) => step('next', val),
          (err) => step('throw', err)
        );
      }
      step('next');
    });
  };
}
```

**追问点：**
- Generator 在现代前端工程还有哪些典型应用？ → `redux-saga` 用它编排复杂异步流程（取消、竞态、重试）；流式惰性序列生成（无限 ID 生成器、分页数据按需拉取）；异步生成器 `async function*` 配合 `for await...of` 处理 SSE / AI 流式响应。

---

### 16. 什么是迭代器协议与可迭代协议？`for...of` 与 `for...in` 的区别？

**答案要点：**
1. **两个协议**：
   - **可迭代协议（Iterable）**：对象实现了 `[Symbol.iterator]()` 方法，且该方法返回一个迭代器对象。内置可迭代对象包括 `Array`、`String`、`Map`、`Set`、`TypedArray`、`arguments`、`NodeList`（注意：**普通对象 `{}` 默认不可迭代**）。
   - **迭代器协议（Iterator）**：对象实现了 `next()` 方法，每次调用返回 `{ value, done }`（可选实现 `return()` 在提前 `break` 时清理资源）。
2. **`for...of` 与 `for...in` 对比**：

| 对比项 | `for...of` | `for...in` |
| --- | --- | --- |
| 遍历目标 | 所有实现了 `[Symbol.iterator]` 的可迭代对象 | 任意对象（主要设计用于普通对象） |
| 遍历内容 | 元素 **值（value）** | 自身及原型链上所有 **可枚举字符串键名（key）** |
| 原型链影响 | 不受原型链属性干扰 | 会遍历原型链上的可枚举属性（常需配合 `Object.hasOwn`） |
| 遍历顺序 | 严格按迭代器定义顺序 | 整数索引键升序在前，其余字符串键按创建顺序（不含 Symbol 键） |

**代码：**
```js
// 让普通对象支持 for...of 和解构
const range = {
  from: 1,
  to: 3,
  [Symbol.iterator]() {
    let cur = this.from;
    const end = this.to;
    return {
      next: () => (cur <= end ? { value: cur++, done: false } : { value: undefined, done: true }),
    };
  },
};
console.log([...range]); // [1, 2, 3]
```

**追问点：**
- 哪些语法会自动消费可迭代协议？ → `for...of`、展开运算符 `[...x]`、数组解构 `const [a, b] = x`、`Array.from`、`new Set(x)` / `new Map(x)`、`Promise.all(x)`、`yield*`。

---

### 17. 如何实现异步任务中断（`AbortController`）与超时控制？

**答案要点：**
1. **`AbortController` 标准机制**：创建一个控制器 `const controller = new AbortController()`，将其只读属性 `controller.signal` 传入 `fetch(url, { signal })`、`addEventListener(..., { signal })` 或自定义异步函数；调用 `controller.abort(reason)` 后，`signal.aborted` 变为 `true` 并触发 `abort` 事件，浏览器会真正中止底层网络请求，事件监听器也会自动解绑。
2. **超时控制**：现代环境可直接用 **`AbortSignal.timeout(ms)`** 自动超时中止，也可用 `AbortSignal.any([signal1, signal2])` 组合“用户手动取消 + 超时自动取消”。兼容老环境则结合 `setTimeout` + `controller.abort()`（并在 `finally` 中 `clearTimeout`）。

**代码：**
```js
async function fetchWithTimeout(url, ms = 5000, externalSignal) {
  const timeoutSignal = AbortSignal.timeout(ms);
  const signal = externalSignal
    ? AbortSignal.any([externalSignal, timeoutSignal])
    : timeoutSignal;

  const res = await fetch(url, { signal });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
```

**追问点：**
- 用 `Promise.race([fetch(url), timeoutPromise])` 做超时和用 `AbortController` 有什么区别？ → `Promise.race` 只是忽略了慢请求的结果，底层 TCP/HTTP 连接依然在消耗带宽和连接数；`AbortController` 能真正通知浏览器取消请求并释放资源。

---

## 四、ES6+ 与底层机制

### ★ 18. ES Module（ESM）与 CommonJS（CJS）的核心差异及循环依赖处理

**答案要点：**
1. **核心差异对比**：

| 维度 | CommonJS（`require` / `module.exports`） | ES Module（`import` / `export`） |
| --- | --- | --- |
| 加载时机 | **运行时**动态加载（可写在 `if` 内部） | **编译时**静态分析（顶层声明，支持 Tree Shaking） |
| 执行方式 | 同步加载（适合服务端本地磁盘） | 异步加载（适合浏览器网络与现代 Node） |
| 导出值语义 | **值的浅拷贝**（导出后原模块修改基本类型不影响已导入方） | **实时只读引用（Live Binding）**（原模块更新，导入方同步感知） |
| 顶层 `this` | 指向当前 `exports` 对象 | `undefined`（自动严格模式） |
| 动态导入 | 原生 `require(expr)` | `import(expr)` 返回 Promise |

2. **循环依赖处理机制**：
   - **CJS**：遇到循环引用时，直接返回尚未执行完的模块 **当前已经挂载到 `exports` 上的部分值**，等该模块继续执行完，原始类型不会被更新。
   - **ESM**：分三阶段（构建模块图 → 实例化分配实时绑定内存地址 → 求值）。遇到循环引用时，因为绑定早已建立，只要不触发 `let`/`const` 的 TDZ（例如访问提升的函数声明，或在函数体内延迟读取变量），就能在求值完成后正常拿到最新值。

**代码：**
```js
// counter.mjs (ESM Live Binding 演示)
export let count = 0;
export function inc() { count++; }

// main.mjs
import { count, inc } from './counter.mjs';
console.log(count); // 0
inc();
console.log(count); // 1（实时反映变化，而 CJS 解构拷贝仍是 0）
```

**追问点：**
- 为什么 ESM 支持 Tree Shaking 而 CJS 很难做？ → ESM 的 `import`/`export` 必须是顶层静态字面量，打包器（Rollup/Rolldown/Webpack/Vite）在编译期就能构建完整的模块依赖图并安全消除未引用的死代码；CJS 允许动态拼接路径和运行时修改 `exports`，静态分析难以保证无副作用。
- Node.js 中 CJS 如何加载 ESM？ → 早期只能用异步 `await import()`；Node 22.12+ 起已支持同步 `require(esm)`（前提是被加载的 ESM 模块图不包含 Top-Level `await`）。

---

### 19. `Proxy` 与 `Reflect` 的原理是什么？为什么二者常配合使用？

**答案要点：**
1. **`Proxy` 原理**：在目标对象之前架设一层代理拦截器，通过最多 13 种 trap（如 `get`、`set`、`has`、`deleteProperty`、`ownKeys`、`apply`、`construct`）拦截底层对象元操作。相比 `Object.defineProperty`：
   - 直接代理整个对象而非递归劫持每个属性，天然支持 **新增/删除属性** 和 **数组下标/length 变动**；
   - 支持 `Map`/`Set` 等集合，且支持懒代理（访问深层对象时再递归包裹，这是 Vue 3 响应式比 Vue 2 初始化快的关键）。
2. **`Reflect` 作用**：将 `Object` 的底层内部方法（如 `[[Get]]`、`[[Set]]`）统一规范化为函数式 API，与 `Proxy` 的 13 种 trap 一一对应，且操作失败返回布尔值而非抛错。
3. **为什么必须配合使用（关键：`receiver` 与 `this` 绑定）**：如果在 `Proxy` 的 `get` trap 中直接写 `target[key]`，当目标对象存在 `getter` 访问器且内部引用了 `this.otherProp` 时，`this` 会错误指向原始对象 `target`，从而绕过代理导致依赖收集漏掉；使用 **`Reflect.get(target, key, receiver)`** 可将 `getter` 中的 `this` 正确绑定到代理对象 `receiver` 上。

**代码：**
```js
const target = {
  _a: 1,
  get a() { return this._a; },
};

const proxy = new Proxy(target, {
  get(t, key, receiver) {
    console.log('track:', key);
    return Reflect.get(t, key, receiver); // 触发 track: a 和 track: _a
  },
});

proxy.a; // 若写成 t[key]，则只会打印 track: a，漏掉 _a 的响应式追踪
```

**追问点：**
- `Proxy` 有哪些局限或坑点？ → 对具有内部槽（Internal Slots）的内置对象（如 `Date`、`Map`、`Set`）调用方法时，若方法内部 `this` 是代理对象会报错，需在 `get` 中将函数 `.bind(target)`；此外解构赋值会破坏响应式引用。

---

### 20. `Map`、`Set`、`WeakMap`、`WeakSet` 的区别及弱引用回收机制

**答案要点：**
1. **核心对比**：

| 类型 | 存储结构 | 键/值类型限制 | 可遍历 / `size` | 引用强弱与 GC |
| --- | --- | --- | --- | --- |
| `Map` | 键值对 | 键可为 **任意类型**（对象、函数、`NaN`） | 支持（按插入顺序） | 强引用 |
| `Set` | 唯一值集合 | 任意类型（内部用 SameValueZero 去重，`NaN === NaN`） | 支持（按插入顺序） | 强引用 |
| `WeakMap` | 键值对 | 键只能是 **对象或非全局 Symbol** | 不支持（无 `size`/`keys`） | 键为 **弱引用** |
| `WeakSet` | 唯一对象集合 | 值只能是 **对象或非全局 Symbol** | 不支持 | 值为 **弱引用** |

2. **弱引用与不可遍历的原因**：`WeakMap` 的键不计入垃圾回收的可达性引用。一旦外部不再持有该键对象，GC 可以随时回收该对象及其对应的 value，从而彻底避免内存泄漏。正因为 GC 时机不确定，若允许遍历或读取 `size` 会产生不可预测的结果，因此规范禁止遍历。
3. **典型场景**：`WeakMap` 常用于缓存/私有数据关联（Vue 3 响应式 `targetMap`、深拷贝循环引用表、DOM 节点附加元数据）；`Map` 常用于频繁增删的字典与 LRU 缓存；`Set` 用于去重及 ES2025 新增集合运算（`union`、`intersection`、`difference`）。

**代码：**
```js
const cache = new WeakMap();
function compute(obj) {
  if (cache.has(obj)) return cache.get(obj);
  const res = { heavy: Object.keys(obj).length };
  cache.set(obj, res);
  return res;
}
// 当外部 obj = null 后，cache 中对应条目自动随 GC 释放
```

**追问点：**
- `Map` 相比普通对象 `{}` 有哪些优势？ → 键不局限于字符串/Symbol；无原型链污染；自带 `size`；严格保持插入顺序；在频繁增删键值对场景下 V8 对 `Map` 的哈希表实现性能优于普通对象。
- 了解 `WeakRef` 和 `FinalizationRegistry` 吗？ → ES2021 提供的底层弱引用 API：`WeakRef` 允许持有对象的弱引用并 `deref()` 读取；`FinalizationRegistry` 可在对象被 GC 回收后触发清理回调（但不要依赖它实现强业务逻辑，因为 GC 时机不保证）。

---

### ★ 21. V8 垃圾回收机制与常见内存泄漏场景

**答案要点：**
1. **分代假说与堆分区**：绝大多数对象“朝生夕死”，少数存活较久。V8 将堆内存划分为 **新生代（New Space）** 和 **老生代（Old Space）**。
2. **新生代回收（Scavenge / Cheney 复制算法）**：
   - 将空间一分为二：`From`（使用区）和 `To`（空闲区）；
   - 标记 `From` 中存活对象并复制到 `To`，整理消除碎片后翻转角色；
   - **晋升（Promotion）**：经历过一次（或两次）Scavenge 仍存活，或复制时 `To` 空间占用超 25% 的对象会晋升到老生代。空间换时间，速度极快。
3. **老生代回收（Mark-Sweep-Compact）**：
   - **标记-清除（Mark-Sweep）**：从 GC Roots（全局对象、调用栈、活跃闭包等）出发深度遍历，通过 **三色标记法**（白：未访问、灰：已访问但子引用未遍历、黑：已访问且子引用已遍历）标记存活对象，清除白色死亡对象；
   - **标记-整理（Mark-Compact）**：当内存碎片过多不足以分配大对象时，将存活对象向一端移动以整理连续空间。
4. **降低停顿（STW）的 Orinoco 优化**：引入 **增量标记**（配合写屏障 Write Barrier 把标记拆成小段穿插在 JS 执行间隙）、**并发标记**（辅助线程在后台并行标记）和 **惰性清理**。
5. **常见内存泄漏场景与排查**：
   - 意外全局变量；未清理的定时器/事件监听/观察者（`ResizeObserver` 等）；游离 DOM 引用（DOM 已从文档移除但 JS 变量仍持有）；无限增长的缓存（无淘汰策略的 Map/数组）；闭包共享上下文持有大对象。
   - **排查手段**：Chrome DevTools `Memory` 面板拍三次 Heap Snapshot（操作前、操作后、手动 GC 后）做 Comparison，筛选 `Detached HTMLElement` 或增量最大的构造函数，查看 Retainers 引用链。

**追问点：**
- 增量标记过程中，如果 JS 代码修改了黑色对象的引用，让它指向了一个白色对象怎么办？ → V8 通过 **写屏障（Write Barrier）** 捕获引用变更，遵循强三色不变性将新引用的白色对象立即染灰（加入待扫描列表），防止误回收存活对象。

---

### 22. 属性描述符、`Object.defineProperty`、`Object.freeze` 与 `Object.seal`

**答案要点：**
1. **两类属性描述符**：
   - **数据描述符**：`value`、`writable`、`enumerable`、`configurable`；
   - **存取描述符**：`get`、`set`、`enumerable`、`configurable`（注意：`value/writable` 与 `get/set` 不能同时存在）。
   - 用 `Object.defineProperty` 新定义的属性，`writable`、`enumerable`、`configurable` 默认全为 **`false`**；字面量直接赋值的属性默认全为 `true`。
2. **对象不可变级别对比（由弱到强）**：

| 方法 | 新增属性 | 删除属性 | 修改属性值 | 修改描述符 | 对应检测方法 |
| --- | --- | --- | --- | --- | --- |
| `Object.preventExtensions` | 禁止 | 允许 | 允许 | 允许 | `Object.isExtensible` |
| `Object.seal`（密封） | 禁止 | 禁止 | 允许（若原可写） | 禁止（`configurable: false`） | `Object.isSealed` |
| `Object.freeze`（冻结） | 禁止 | 禁止 | 禁止（`writable: false`） | 禁止 | `Object.isFrozen` |

3. **实战注意**：三者均为 **浅层操作**（嵌套对象仍可修改）。在 Vue 2 中对只读大列表使用 `Object.freeze()` 可跳过响应式劫持大幅提升性能（Vue 3 推荐用 `shallowRef` / `markRaw`）。

**代码：**
```js
const obj = {};
Object.defineProperty(obj, 'id', {
  value: 1001,
  enumerable: true, // 允许出现在 Object.keys 和 for...in 中
  writable: false,
  configurable: false,
});
```

**追问点：**
- 当 `configurable: false` 但 `writable: true` 时，还能通过 `Object.defineProperty` 修改什么？ → 仍然可以修改 `value`，也可以把 `writable` 从 `true` 改为 `false`（单向不可逆），但不能再改回 `true`，也不能删除属性或转为存取描述符。

---

### 23. `Symbol` 与 `BigInt` 的核心应用场景及注意事项

**答案要点：**
1. **`Symbol` 核心特性与场景**：
   - 表示独一无二的值（`Symbol('a') !== Symbol('a')`），常用于 **防止对象属性名冲突**（如在第三方对象上挂载元信息）和定义枚举常量；
   - **全局注册表**：`Symbol.for('key')` 会在全局跨 Realm 共享并复用同一 Symbol，`Symbol.keyFor(sym)` 反查键名；
   - **内置知名 Symbol（Well-known Symbols）**：用于定制语言底层行为，如 `Symbol.iterator`（迭代）、`Symbol.toPrimitive`（类型转换）、`Symbol.toStringTag`（`toString` 标签）、`Symbol.hasInstance`（`instanceof`）；
   - **注意点**：Symbol 键不会被 `for...in`、`Object.keys`、`JSON.stringify` 遍历到，需用 `Object.getOwnPropertySymbols(obj)` 或 `Reflect.ownKeys(obj)` 读取。
2. **`BigInt` 核心特性与场景**：
   - 用于表示任意精度的超大整数（突破 `2^53 - 1` 限制），如金融分位大数、后端 64 位雪花 ID、密码学计算；
   - **坑点**：不能与 `Number` 混合运算（`1n + 1` 抛 `TypeError`）；不能用于 `Math` 方法；**`JSON.stringify(1n)` 默认抛 `TypeError`**（需传 `replacer` 或定义 `BigInt.prototype.toJSON`）；除法直接向零截断小数（`5n / 2n === 2n`）。

**代码：**
```js
const big = 9007199254740993n;
JSON.stringify({ id: big }, (_, v) => (typeof v === 'bigint' ? v.toString() : v));
// '{"id":"9007199254740993"}'
```

**追问点：**
- `Symbol` 可以作为“完全私有属性”吗？ → 不能，外部依然可以通过 `Object.getOwnPropertySymbols` 或 `Reflect.ownKeys` 拿到它；真正的强私有需用 ES2022 的类私有字段 `#prop` 或闭包/`WeakMap`。

---

### 24. JavaScript 严格模式（`'use strict'`）做了哪些限制？

**答案要点：**
1. **核心目的**：消除 JS 静默错误、减少引擎优化障碍、提高安全性（注意：ES Module 文件和 `class` 内部默认自动启用严格模式，无需手写 `'use strict'`）。
2. **关键限制清单**：
   - 禁止未声明变量直接赋值（防止意外泄漏到全局，改为抛 `ReferenceError`）；
   - 独立函数调用时 `this` 为 `undefined`，不再自动装箱指向全局对象；
   - 禁止给只读属性、不可扩展对象赋值，或 `delete` 不可配置属性（静默失败改为抛 `TypeError`）；
   - 禁止函数形参重名；禁止使用 `with` 语句；禁止八进制字面量 `010`（需用 `0o10`）；
   - `eval` 拥有独立作用域，不会污染外层变量；禁用 `arguments.callee` / `fn.caller`；`arguments` 不再与形参动态双向绑定。

**追问点：**
- 为什么严格模式要禁用 `arguments.callee` 和 `with`？ → `with` 破坏静态作用域导致引擎无法内联查找；`arguments.callee` 阻碍引擎对尾调用与匿名函数的内联优化，具名函数表达式即可优雅替代递归。

---

## 五、高频手写代码题

### ★ 25. 手写防抖（Debounce，支持 `immediate` 与 `cancel`）

**答案要点：**
1. **核心思想**：事件高频触发后，等待 `wait` 毫秒内若无再次触发才执行回调；若期间再次触发则重新计时（适合搜索框联想、窗口 `resize` 结束计算）。
2. **关键细节**：
   - 保留调用时的 `this` 与参数 `...args`；
   - 支持 `immediate`（前缘触发）：首次触发立即执行，冷却 `wait` 毫秒后才能再次立即执行；
   - 提供 `cancel()` 方法清除残留定时器，避免组件卸载后意外触发。

**代码：**
```js
function debounce(fn, wait = 300, immediate = false) {
  let timer = null;

  const debounced = function (...args) {
    const context = this;
    if (timer) clearTimeout(timer);

    if (immediate) {
      const callNow = !timer;
      timer = setTimeout(() => {
        timer = null;
      }, wait);
      if (callNow) return fn.apply(context, args);
    } else {
      timer = setTimeout(() => {
        timer = null;
        fn.apply(context, args);
      }, wait);
    }
  };

  debounced.cancel = () => {
    if (timer) clearTimeout(timer);
    timer = null;
  };

  return debounced;
}
```

**追问点：**
- 如果被防抖的函数有返回值或需要异步拿到结果怎么办？ → `immediate` 模式下可直接 `return`；延迟执行模式下可让 `debounced` 返回 Promise（或支持传入结果回调），并在新触发时决定是否 reject 上一次未执行的 Promise。

---

### ★ 26. 手写节流（Throttle，时间戳 + 定时器结合）

**答案要点：**
1. **核心思想**：规定在每 `wait` 毫秒的时间窗口内，回调最多执行一次（适合滚动监听、拖拽、按钮防连点）。
2. **两种基础方案的互补**：
   - **时间戳版**：首次立即执行，但停止触发后最后一次不会补执行；
   - **定时器版**：首次延迟执行，但停止触发后最后一次会补执行；
   - **双剑合璧版**：同时维护 `lastTime` 与 `timer`，并支持通过 `leading`（首次是否立即执行）和 `trailing`（结束后是否补执行最后一次）精细控制，同时保留最新一次的 `this` 和 `args`。

**代码：**
```js
function throttle(fn, wait = 300, { leading = true, trailing = true } = {}) {
  let timer = null;
  let lastTime = 0;

  const throttled = function (...args) {
    const now = Date.now();
    // 禁用首次立即执行时，将上次触发时间初始化为当前时间
    if (!lastTime && !leading) lastTime = now;
    const remaining = wait - (now - lastTime);

    if (remaining <= 0 || remaining > wait) {
      if (timer) {
        clearTimeout(timer);
        timer = null;
      }
      lastTime = now;
      fn.apply(this, args);
    } else if (!timer && trailing) {
      timer = setTimeout(() => {
        lastTime = leading ? Date.now() : 0;
        timer = null;
        fn.apply(this, args);
      }, remaining);
    }
  };

  throttled.cancel = () => {
    if (timer) clearTimeout(timer);
    timer = null;
    lastTime = 0;
  };

  return throttled;
}
```

**追问点：**
- 为什么要判断 `remaining > wait`？ → 防御系统时钟被用户手动往前回调的极端情况，避免 `remaining` 异常变大导致长期不触发。

---

### ★ 27. 手写深拷贝（Deep Clone，支持循环引用/Date/RegExp/Map/Set）

**答案要点：**
1. **为什么不用 `JSON.parse(JSON.stringify(obj))`**：会丢失 `undefined`/函数/`Symbol` 键；`NaN`/`Infinity` 变 `null`；`Date` 变字符串、`RegExp`/`Map`/`Set` 变 `{}`；遇到循环引用直接抛错；丢失原型链。
2. **现代浏览器原生方案**：**`structuredClone(obj)`** 支持循环引用、`Date`/`RegExp`/`Map`/`Set`/`ArrayBuffer` 等，但仍不支持函数、DOM 节点、原型链与属性描述符。
3. **手写核心要点**：
   - 用 **`WeakMap`** 缓存“原对象 → 克隆对象”映射，彻底解决循环引用并避免内存泄漏；
   - 分类处理原始值、函数（直接返回引用）、`Date`、`RegExp`、`Map`、`Set`、普通对象/数组（保留原型 `Object.getPrototypeOf`）；
   - 使用 **`Reflect.ownKeys(target)`** 遍历自身字符串键与 `Symbol` 键。

**代码：**
```js
function deepClone(target, hash = new WeakMap()) {
  if (target === null || typeof target !== 'object') return target;
  if (hash.has(target)) return hash.get(target);

  if (target instanceof Date) return new Date(target.getTime());
  if (target instanceof RegExp) {
    const re = new RegExp(target.source, target.flags);
    re.lastIndex = target.lastIndex;
    return re;
  }

  if (target instanceof Map) {
    const cloneMap = new Map();
    hash.set(target, cloneMap);
    target.forEach((v, k) => {
      cloneMap.set(deepClone(k, hash), deepClone(v, hash));
    });
    return cloneMap;
  }

  if (target instanceof Set) {
    const cloneSet = new Set();
    hash.set(target, cloneSet);
    target.forEach((v) => {
      cloneSet.add(deepClone(v, hash));
    });
    return cloneSet;
  }

  const cloneObj = Array.isArray(target)
    ? []
    : Object.create(Object.getPrototypeOf(target));
  hash.set(target, cloneObj);

  for (const key of Reflect.ownKeys(target)) {
    cloneObj[key] = deepClone(target[key], hash);
  }
  return cloneObj;
}
```

**追问点：**
- 如何防止超深嵌套对象导致递归爆栈（Maximum call stack size exceeded）？ → 改用显式栈（`stack` 数组）迭代遍历对象图进行广度/深度优先克隆。
- 如果要求连属性的 `getter`/`setter` 或 `writable: false` 描述符也一并克隆怎么做？ → 使用 `Object.getOwnPropertyDescriptors(target)` 配合 `Object.defineProperty` 复制属性描述符。

---

### ★ 28. 手写 `call`、`apply` 和 `bind`

**答案要点：**
1. **`call` / `apply` 原理**：将目标函数临时挂载到目标上下文 `ctx` 的一个 **`Symbol` 唯一属性** 上，通过 `ctx[fnKey](...args)` 触发隐式绑定改变 `this`，执行完立即 `delete ctx[fnKey]` 并返回结果；`ctx` 为 `null`/`undefined` 时回退到 `globalThis`，原始值用 `Object(ctx)` 装箱。
2. **`bind` 原理与难点**：
   - 返回一个新函数，支持 **偏函数参数预设**（拼接 `bind` 时与调用时的参数）；
   - **支持 `new` 调用**：如果返回的函数被当作构造函数 `new BoundFn()` 调用，此时 `this instanceof BoundFn` 为 `true`，`this` 应指向新创建的实例而非绑定时的 `ctx`；
   - **原型维护**：通过 `Object.create(self.prototype)` 继承原函数原型，使 `new` 出的实例能访问原函数原型链，同时避免直接修改 `BoundFn.prototype` 污染原函数原型。

**代码：**
```js
Function.prototype.myCall = function (ctx, ...args) {
  if (typeof this !== 'function') throw new TypeError('Caller must be a function');
  const context = ctx == null ? globalThis : Object(ctx);
  const key = Symbol('fn');
  context[key] = this;
  try {
    return context[key](...args);
  } finally {
    delete context[key];
  }
};

Function.prototype.myApply = function (ctx, args = []) {
  if (typeof this !== 'function') throw new TypeError('Caller must be a function');
  const context = ctx == null ? globalThis : Object(ctx);
  const key = Symbol('fn');
  context[key] = this;
  try {
    return context[key](...(args || []));
  } finally {
    delete context[key];
  }
};

Function.prototype.myBind = function (ctx, ...presetArgs) {
  if (typeof this !== 'function') throw new TypeError('Caller must be a function');
  const self = this;

  function BoundFn(...callArgs) {
    // 若通过 new 调用，this 指向新实例；否则使用绑定的 ctx
    const isNew = new.target !== undefined; // 或 this instanceof BoundFn
    return self.apply(isNew ? this : ctx, [...presetArgs, ...callArgs]);
  }

  if (self.prototype) {
    BoundFn.prototype = Object.create(self.prototype);
  }
  return BoundFn;
};
```

**追问点：**
- 为什么代码里用 `try / finally` 删除 `context[key]`？ → 即使原函数内部抛出异常，也能保证临时挂载的 `Symbol` 属性被可靠清理，不污染目标对象。

---

### 29. 手写 `new` 操作符

**答案要点：**
1. **`new Constructor(...args)` 执行的 4 个步骤**：
   1. 校验 `Constructor` 必须是函数（且非箭头函数）；
   2. 创建一个全新的空对象，将其 `[[Prototype]]` 指向 `Constructor.prototype`（即 `Object.create(Constructor.prototype)`）；
   3. 以新对象为 `this` 执行构造函数 `const res = Constructor.apply(instance, args)`；
   4. 判断返回值：如果 `res` 是 **非 null 的对象或函数**，则返回 `res`；否则返回新创建的 `instance`。

**代码：**
```js
function myNew(Constructor, ...args) {
  if (typeof Constructor !== 'function' || !Constructor.prototype) {
    throw new TypeError(`${Constructor} is not a constructor`);
  }
  const instance = Object.create(Constructor.prototype);
  const result = Constructor.apply(instance, args);
  const isObjectOrFn =
    (typeof result === 'object' && result !== null) || typeof result === 'function';
  return isObjectOrFn ? result : instance;
}
```

**追问点：**
- 如果构造函数返回了原始值（如 `return 123` 或 `return null`），`new` 表达式最终得到什么？ → 忽略该原始值，依然返回新创建的实例对象 `instance`。

---

### 30. 手写 `instanceof` 操作符

**答案要点：**
1. **核心逻辑**：判断右操作数 `Constructor.prototype` 是否出现在左操作数 `left` 的原型链上。
2. **边界条件**：
   - 若右操作数不是函数（或缺少 `prototype`）抛 `TypeError`；
   - 若左操作数是原始值或 `null`，直接返回 `false`；
   - 若右操作数实现了 `[Symbol.hasInstance]`，规范优先调用该方法；
   - 通过 `Object.getPrototypeOf(proto)` 循环向上查找，直到 `proto === null` 返回 `false`。

**代码：**
```js
function myInstanceof(left, right) {
  if (right === null || (typeof right !== 'object' && typeof right !== 'function')) {
    throw new TypeError('Right-hand side of instanceof is not an object');
  }
  if (typeof right[Symbol.hasInstance] === 'function') {
    return Boolean(right[Symbol.hasInstance](left));
  }
  if (left === null || (typeof left !== 'object' && typeof left !== 'function')) {
    return false;
  }
  let proto = Object.getPrototypeOf(left);
  while (proto !== null) {
    if (proto === right.prototype) return true;
    proto = Object.getPrototypeOf(proto);
  }
  return false;
}
```

**追问点：**
- `Object instanceof Function` 和 `Function instanceof Object` 分别是什么？ → 都是 `true`！因为 `Object.__proto__ === Function.prototype`，而 `Function.__proto__.__proto__ === Object.prototype`。

---

### ★ 31. 手写简版 Promise（支持异步与链式 `then`）

**答案要点：**
1. **核心数据结构**：`state`（`pending`/`fulfilled`/`rejected`）、`value`/`reason`、以及存放异步挂起回调的两个数组 `onFulfilledCallbacks` 和 `onRejectedCallbacks`（发布订阅模式）。
2. **核心流程**：
   - `executor(resolve, reject)` 同步执行并包裹 `try/catch`；
   - `resolve`/`reject` 仅在 `pending` 态生效，凝固状态并触发回调队列；
   - `.then(onFulfilled, onRejected)` 必须 **返回一个新 Promise**；非函数参数做默认值穿透（`v => v` 与 `err => { throw err; }`）；
   - 回调必须放入 **微任务**（`queueMicrotask`）中执行，并通过 `resolvePromise(promise2, x, resolve, reject)` 处理返回值为自身（防死循环）或返回新 Promise 的链式展开。

**代码：**
```js
const PENDING = 'pending';
const FULFILLED = 'fulfilled';
const REJECTED = 'rejected';

function resolvePromise(promise2, x, resolve, reject) {
  if (promise2 === x) {
    return reject(new TypeError('Chaining cycle detected for promise'));
  }
  if (x instanceof MyPromise) {
    return x.then(resolve, reject);
  }
  resolve(x);
}

class MyPromise {
  constructor(executor) {
    this.state = PENDING;
    this.value = undefined;
    this.reason = undefined;
    this.onFulfilledCbs = [];
    this.onRejectedCbs = [];

    const resolve = (value) => {
      if (value instanceof MyPromise) {
        return value.then(resolve, reject);
      }
      if (this.state !== PENDING) return;
      this.state = FULFILLED;
      this.value = value;
      this.onFulfilledCbs.forEach((fn) => fn());
    };

    const reject = (reason) => {
      if (this.state !== PENDING) return;
      this.state = REJECTED;
      this.reason = reason;
      this.onRejectedCbs.forEach((fn) => fn());
    };

    try {
      executor(resolve, reject);
    } catch (err) {
      reject(err);
    }
  }

  then(onFulfilled, onRejected) {
    const realFulfilled = typeof onFulfilled === 'function' ? onFulfilled : (v) => v;
    const realRejected =
      typeof onRejected === 'function'
        ? onRejected
        : (err) => {
            throw err;
          };

    const promise2 = new MyPromise((resolve, reject) => {
      const handle = (fn, arg) => {
        queueMicrotask(() => {
          try {
            const x = fn(arg);
            resolvePromise(promise2, x, resolve, reject);
          } catch (err) {
            reject(err);
          }
        });
      };

      if (this.state === FULFILLED) {
        handle(realFulfilled, this.value);
      } else if (this.state === REJECTED) {
        handle(realRejected, this.reason);
      } else {
        this.onFulfilledCbs.push(() => handle(realFulfilled, this.value));
        this.onRejectedCbs.push(() => handle(realRejected, this.reason));
      }
    });

    return promise2;
  }

  catch(onRejected) {
    return this.then(undefined, onRejected);
  }

  static resolve(val) {
    return val instanceof MyPromise ? val : new MyPromise((r) => r(val));
  }
}
```

**追问点：**
- 完整 Promises/A+ 规范中 `resolvePromise` 还要考虑什么？ → 兼容外部 Thenable 对象（任意带有 `then` 方法的对象/函数），且必须用 `called` 标志位防止第三方 Thenable 多次调用 `resolve`/`reject`。

---

### ★ 32. 手写 `Promise.all`、`Promise.race` 与 `Promise.allSettled`

**答案要点：**
1. **共性要求**：输入是 **可迭代对象（Iterable）** 而非仅数组（用 `Array.from` 或 `for...of`）；元素可能不是 Promise，统一用 `Promise.resolve(item)` 包装。
2. **各自语义**：
   - **`Promise.all`**：全部成功才 resolve，**结果顺序必须与输入顺序一致**（按索引 `results[i] = val` 存入，而非 `push`），并用计数器 `completed === total` 判断完成；空数组直接 resolve `[]`；任一失败立即 reject。
   - **`Promise.race`**：哪个先敲定（无论成功或失败）就采用哪个的结果；空数组永远保持 `pending`。
   - **`Promise.allSettled`**：永不 reject，等待所有任务落定后返回 `{ status: 'fulfilled', value }` 或 `{ status: 'rejected', reason }` 数组。

**代码：**
```js
function promiseAll(iterable) {
  return new Promise((resolve, reject) => {
    const items = Array.from(iterable);
    if (items.length === 0) return resolve([]);
    const results = new Array(items.length);
    let completed = 0;

    items.forEach((item, index) => {
      Promise.resolve(item).then((val) => {
        results[index] = val;
        if (++completed === items.length) resolve(results);
      }, reject);
    });
  });
}

function promiseRace(iterable) {
  return new Promise((resolve, reject) => {
    for (const item of iterable) {
      Promise.resolve(item).then(resolve, reject);
    }
  });
}

function promiseAllSettled(iterable) {
  return new Promise((resolve) => {
    const items = Array.from(iterable);
    if (items.length === 0) return resolve([]);
    const results = new Array(items.length);
    let completed = 0;

    items.forEach((item, index) => {
      Promise.resolve(item).then(
        (value) => {
          results[index] = { status: 'fulfilled', value };
          if (++completed === items.length) resolve(results);
        },
        (reason) => {
          results[index] = { status: 'rejected', reason };
          if (++completed === items.length) resolve(results);
        }
      );
    });
  });
}
```

**追问点：**
- `Promise.any` 的语义是什么？全部失败时抛什么错误？ → 任意一个成功就 resolve；只有全部失败才 reject 一个 `AggregateError(errors, 'All promises were rejected')`（空数组也直接 reject `AggregateError`）。

---

### 33. 手写发布订阅 `EventEmitter`（`on` / `once` / `off` / `emit`）

**答案要点：**
1. **数据结构**：使用 `Map<eventName, Set<handler>>` 管理事件与监听函数集合，`Set` 天然防重复注册且删除为 O(1)。
2. **关键细节**：
   - **`emit` 快照遍历**：遍历回调时先浅拷贝 `[...handlers]`，防止某个回调内部调用 `off` 或 `once` 导致迭代器跳过下一个监听器；
   - **`once` 与 `off` 联动**：`once` 内部构造一个 `wrapper` 函数并在触发前先 `off`，同时在 `wrapper` 上挂载 `wrapper.raw = fn`，这样用户在触发前调用 `off(event, fn)` 也能准确移除 `once` 注册的监听！

**代码：**
```js
class EventEmitter {
  constructor() {
    this.events = new Map();
  }

  on(event, fn) {
    if (!this.events.has(event)) this.events.set(event, new Set());
    this.events.get(event).add(fn);
    return this;
  }

  once(event, fn) {
    const wrapper = (...args) => {
      this.off(event, wrapper);
      fn.apply(this, args);
    };
    wrapper.raw = fn; // 支持在触发前通过原函数 off 移除
    return this.on(event, wrapper);
  }

  off(event, fn) {
    const handlers = this.events.get(event);
    if (!handlers) return this;
    if (!fn) {
      this.events.delete(event);
      return this;
    }
    for (const h of handlers) {
      if (h === fn || h.raw === fn) handlers.delete(h);
    }
    if (handlers.size === 0) this.events.delete(event);
    return this;
  }

  emit(event, ...args) {
    const handlers = this.events.get(event);
    if (!handlers) return false;
    [...handlers].forEach((fn) => fn.apply(this, args));
    return true;
  }
}
```

**追问点：**
- 发布订阅模式（Pub/Sub）和观察者模式（Observer）有什么区别？ → 观察者模式中目标（Subject）直接维护并通知观察者列表，二者松散耦合但彼此知晓；发布订阅模式在发布者与订阅者之间多了一层事件总线/调度中心（Event Channel），发布者和订阅者完全解耦、互不感知。

---

### 34. 手写 LRU 缓存（基于 `Map` 实现）

**答案要点：**
1. **LRU（Least Recently Used）规则**：固定容量 `capacity`，读取或写入命中时将该键更新为“最近使用”；容量满后插入新键时，淘汰“最久未使用”的键，要求 `get` 和 `put` 均为 **O(1)**。
2. **利用 ES6 `Map` 的有序性**：JS 的 `Map` 底层按插入顺序维护双向链表，头部是最老的键，尾部是最新的键。
   - 刷新热度的 O(1) 技巧：先 `map.delete(key)` 再 `map.set(key, val)`；
   - 淘汰最久未用键：`const oldestKey = map.keys().next().value; map.delete(oldestKey)`。

**代码：**
```js
class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.cache = new Map();
  }

  get(key) {
    if (!this.cache.has(key)) return -1;
    const val = this.cache.get(key);
    this.cache.delete(key);
    this.cache.set(key, val); // 移至队尾（最新使用）
    return val;
  }

  put(key, value) {
    if (this.cache.has(key)) {
      this.cache.delete(key);
    } else if (this.cache.size >= this.capacity) {
      const oldestKey = this.cache.keys().next().value;
      this.cache.delete(oldestKey); // 淘汰队头（最久未用）
    }
    this.cache.set(key, value);
  }
}
```

**追问点：**
- 如果面试官禁止使用 `Map` 的插入有序特性，如何实现 O(1) LRU？ → 使用 **哈希表（Object/Map）+ 双向链表（带哨兵头尾节点 `head`/`tail`）**，哈希表定位节点实现 O(1) 查找，双向链表实现 O(1) 节点移动与尾部淘汰。
- 前端框架里哪里用到了 LRU？ → Vue 的 `<KeepAlive :max="10">` 组件实例缓存淘汰策略就是典型的 LRU 算法。

---

### 35. 手写函数柯里化（Curry）

**答案要点：**
1. **核心概念**：将接收多个参数的函数转换为一系列接收部分参数的函数，当累积参数个数达到原函数形参个数 `fn.length` 时自动执行原函数并返回结果；否则继续返回收集剩余参数的新函数。
2. **细节注意**：保持 `this` 指向；支持单次传入多个参数（如 `curried(1, 2)(3)`）；对于不定参累加题（如 `sum(1)(2)(3).valueOf()`），则需要通过覆写 `toString`/`valueOf` 或显式空括号 `()` 结束调用。

**代码：**
```js
function curry(fn, ...presetArgs) {
  return function curried(...args) {
    const allArgs = [...presetArgs, ...args];
    if (allArgs.length >= fn.length) {
      return fn.apply(this, allArgs);
    }
    return curry.call(this, fn, ...allArgs);
  };
}

// 示例
const add = (a, b, c) => a + b + c;
const curriedAdd = curry(add);
console.log(curriedAdd(1)(2)(3));    // 6
console.log(curriedAdd(1, 2)(3));    // 6
```

**追问点：**
- 如果原函数带有默认参数或剩余参数（如 `(a, b = 1, ...rest) => {}`），`fn.length` 是多少？ → `fn.length` 只统计 **第一个带默认值的形参之前** 的形参个数（且不含 `...rest`），上述例子 `fn.length === 1`；因此在通用库中可允许手动传入目标 `arity` 参数覆盖 `fn.length`。

---

### 36. 手写数组扁平化（Flat）与数组去重

**答案要点：**
1. **数组扁平化（支持指定 `depth`）**：
   - 递归版：`reduce` 结合 `Array.isArray`，`depth > 0` 时递归展开 `depth - 1`；默认 `depth = 1` 与原生 `Array.prototype.flat` 对齐，传入 `Infinity` 彻底打平；
   - 迭代版（防爆栈）：用栈从后往前弹出元素，遇数组则拆开压回，最后 `reverse()`。
2. **数组去重**：
   - 原始值最快：`[...new Set(arr)]`（天然正确处理 `NaN`，且时间复杂度 O(n)）；
   - 对象数组按字段去重：利用 `Map` 按指定 `key`（或生成函数）过滤，保持原顺序。

**代码：**
```js
// 1. 支持指定深度的扁平化
function myFlat(arr, depth = 1) {
  if (depth <= 0) return arr.slice();
  return arr.reduce(
    (acc, cur) => acc.concat(Array.isArray(cur) ? myFlat(cur, depth - 1) : cur),
    []
  );
}

// 2. 通用去重（支持原始值与对象数组按 key/函数去重）
function unique(arr, keySelector) {
  if (!keySelector) return [...new Set(arr)];
  const seen = new Set();
  const getKey = typeof keySelector === 'function' ? keySelector : (item) => item[keySelector];
  return arr.filter((item) => {
    const key = getKey(item);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

myFlat([1, [2, [3, [4]]]], 2);              // [1, 2, 3, [4]]
unique([{ id: 1 }, { id: 2 }, { id: 1 }], 'id'); // [{ id: 1 }, { id: 2 }]
```

**追问点：**
- 原生 `Array.prototype.flat()` 遇到稀疏数组（如 `[1, , 3]`）会怎样？ → 原生 `flat()` 会自动移除空槽（empty slots）；使用 `forEach`/`reduce` 实现也会自然跳过空槽，与规范一致。

---

### ★ 37. 手写异步并发控制（`Scheduler` / `limitPool`）

**答案要点：**
1. **核心场景**：浏览器对同域名 HTTP/1.1 并发连接有限制，大文件分片上传、批量接口请求时需要将最大同时执行数控制在 `limit` 以内。
2. **两种高频考察形式**：
   - **动态调度器 `Scheduler`**：`add(task)` 返回 Promise；若当前运行数 `running < limit` 立即执行，否则推入等待队列；任务无论成功失败在 `finally` 中递减 `running` 并从队列头部取出下一个任务补位；
   - **批量并发池 `limitPool(tasks, limit)`**：启动 `Math.min(limit, tasks.length)` 个 Worker 协程，每个 Worker 循环消费共享下标 `nextIndex++` 直到任务全部完成，并按原下标收集结果。

**代码：**
```js
// 形式一：动态调度器 Scheduler
class Scheduler {
  constructor(limit = 2) {
    this.limit = limit;
    this.running = 0;
    this.queue = [];
  }

  add(task) {
    return new Promise((resolve, reject) => {
      this.queue.push({ task, resolve, reject });
      this.run();
    });
  }

  run() {
    while (this.running < this.limit && this.queue.length > 0) {
      const { task, resolve, reject } = this.queue.shift();
      this.running++;
      Promise.resolve()
        .then(task)
        .then(resolve, reject)
        .finally(() => {
          this.running--;
          this.run();
        });
    }
  }
}

// 形式二：批量并发池 limitPool（保持结果顺序）
async function limitPool(tasks, limit = 3) {
  const results = new Array(tasks.length);
  let nextIndex = 0;

  async function worker() {
    while (nextIndex < tasks.length) {
      const current = nextIndex++;
      results[current] = await tasks[current]();
    }
  }

  const workers = Array.from({ length: Math.min(limit, tasks.length) }, worker);
  await Promise.all(workers);
  return results;
}
```

**追问点：**
- 为什么 `Scheduler` 里要用 `Promise.resolve().then(task)` 而不是直接 `task()`？ → 防止 `task` 内部 **同步抛出异常** 导致未走到 `.finally()`、`this.running` 永远无法减一从而死锁！
- 如果 `limitPool` 中单个任务失败不希望中断其他任务怎么改？ → 在 `worker` 内部用 `try/catch` 捕获并将 `{ status: 'rejected', reason }` 存入 `results[current]`。

---

### 38. 手写 `sleep` 与失败重试 `retry`

**答案要点：**
1. **`sleep(ms, signal?)`**：基于 `setTimeout` 返回 Promise，可选支持 `AbortSignal` 提前唤醒中断，避免残留定时器。
2. **`retry(fn, options)`**：在网络抖动或临时限流时自动重试，工程实践中应支持：
   - 最大重试次数 `retries`；
   - **指数退避（Exponential Backoff）** 延迟（如 `delay * 2 ** attempt`），可叠加随机抖动（Jitter）防止惊群效应；
   - `shouldRetry(err)` 断言：对 4xx 参数错误等不可恢复错误直接终止，不白白重试。

**代码：**
```js
function sleep(ms, signal) {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) return reject(signal.reason);
    const timer = setTimeout(() => {
      signal?.removeEventListener('abort', onAbort);
      resolve();
    }, ms);
    const onAbort = () => {
      clearTimeout(timer);
      reject(signal.reason);
    };
    signal?.addEventListener('abort', onAbort, { once: true });
  });
}

async function retry(
  fn,
  { retries = 3, delay = 200, backoff = 2, shouldRetry = () => true, signal } = {}
) {
  let lastError;
  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      return await fn(attempt);
    } catch (err) {
      lastError = err;
      if (attempt === retries || !shouldRetry(err) || signal?.aborted) {
        throw lastError;
      }
      await sleep(delay * backoff ** attempt, signal);
    }
  }
}
```

**追问点：**
- 什么是重试风暴 / 惊群效应？如何缓解？ → 大量客户端同时失败后按固定间隔同时发起重试，导致服务雪崩；通过在指数退避时间上增加随机抖动（如 `Math.random() * wait`）打散请求尖峰。

---

### 39. 手写按路径读取对象属性（类似 `lodash.get`）

**答案要点：**
1. **支持格式**：字符串路径（如 `'a.b[0].c'`、`'a["b.c"][1]'`）以及路径数组（如 `['a', 'b', '0', 'c']`）。
2. **核心要点**：
   - 将方括号下标语法统一规范化为键名数组（过滤空片段）；
   - 沿路径逐层取值，一旦中间节点为 `null` 或 `undefined` 立即中断返回 `defaultValue`；
   - 只有最终结果为 **`undefined`** 时才返回 `defaultValue`（注意：真实值为 `null`、`0`、`false`、`''` 时必须原样返回！）。

**代码：**
```js
function get(obj, path, defaultValue = undefined) {
  if (obj == null) return defaultValue;

  const keys = Array.isArray(path)
    ? path
    : String(path)
        .replace(/\[(['"]?)([^'"\]]+)\1\]/g, '.$2')
        .split('.')
        .filter(Boolean);

  let current = obj;
  for (const key of keys) {
    if (current == null) return defaultValue;
    current = current[key];
  }
  return current === undefined ? defaultValue : current;
}

const data = { a: { b: [{ c: 0 }, { 'x-y': 'ok' }] } };
console.log(get(data, 'a.b[0].c', 99));        // 0（不能误返回 99）
console.log(get(data, 'a.b[1]["x-y"]'));       // 'ok'
console.log(get(data, 'a.not.exist', 'N/A'));  // 'N/A'
```

**追问点：**
- 如果键名本身包含点号（如 `a["foo.bar"]`），上面的简单正则会出什么问题？ → `replace` 后再按 `.` `split` 会把 `foo.bar` 误拆成两段；更严谨的做法是用全局正则 `match(/[^.[\]'"]+/g)` 或逐字符状态机解析引号内的完整键名。

---

### 40. 手写数组转树（`arrayToTree`）与树扁平化（`treeToArray`）

**答案要点：**
1. **数组转树 O(n) 解法（哈希表一遍/两遍扫描）**：
   - 避免 O(n²) 嵌套递归查找！先将所有节点以 `id` 为键存入 `Map`（同时浅拷贝对象避免修改原数据，并初始化 `children: []`）；
   - 遍历所有节点：若 `parentId` 对应父节点存在于 `Map` 中，就挂入父节点的 `children`；否则作为根节点推入 `roots`。
2. **树扁平化（DFS / BFS）**：
   - 用栈（深度优先，顺序与先序遍历一致）或队列（广度优先，按层级展开）遍历每个节点，提取不含 `children` 的节点字段并压入结果数组。

**代码：**
```js
// O(n) 数组转树
function arrayToTree(list, { idKey = 'id', pidKey = 'parentId', childrenKey = 'children' } = {}) {
  const map = new Map();
  const roots = [];

  for (const item of list) {
    map.set(item[idKey], { ...item, [childrenKey]: [] });
  }

  for (const node of map.values()) {
    const parent = map.get(node[pidKey]);
    if (parent) {
      parent[childrenKey].push(node);
    } else {
      roots.push(node);
    }
  }
  return roots;
}

// 树转数组（DFS 迭代，防深层递归爆栈）
function treeToArray(tree, childrenKey = 'children') {
  const result = [];
  const stack = [...tree].reverse();

  while (stack.length > 0) {
    const node = stack.pop();
    const { [childrenKey]: children, ...rest } = node;
    result.push(rest);
    if (Array.isArray(children) && children.length > 0) {
      for (let i = children.length - 1; i >= 0; i--) {
        stack.push(children[i]);
      }
    }
  }
  return result;
}
```

**追问点：**
- 如何在一次循环内完成 `arrayToTree`（无需先建完整 Map）？ → 遍历时如果 `parentId` 在 Map 中尚未创建，先为该 `parentId` 预建一个占位对象 `{ children: [] }`，等后续遍历到真正的父节点时合并其属性；但两遍扫描代码更清晰且同为 O(n)。
- 如果数据中存在脏数据环（A 的父是 B，B 的父是 A）怎么检测？ → 建树后统计从 `roots` 可达的节点总数，若小于 `list.length` 即存在孤立环路。

---

## 本模块速记清单

1. **类型判断**：`typeof` 判原始值与函数（注意 `typeof null === 'object'`），`Array.isArray` 判数组，通用精确判断用 `Object.prototype.toString.call(x)`。
2. **作用域与闭包**：JS 是词法（静态）作用域；闭包本质是函数 `[[Scopes]]` 持有了堆上共享的 Closure Context，警惕长生命周期引用和同作用域共享上下文导致的内存泄漏。
3. **`this` 优先级**：`new` > `call/apply/bind` > 对象隐式调用 > 默认绑定（严格模式 `undefined`）；箭头函数无自身 `this`，定义时绑定外层词法 `this` 且永不可改。
4. **原型与继承**：实例 `__proto__` 指向构造函数 `prototype`；ES5 最优为寄生组合继承，ES6 `class extends` 建立双原型链且由 `super()` 先创建 `this` 才能支持继承内置类。
5. **Event Loop**：每个宏任务后清空全部微任务队列，再由浏览器决定是否执行 `rAF` 与渲染；Node 11+ 与浏览器对齐，但 `process.nextTick` 优先级高于 `Promise` 微任务。
6. **异步核心**：`Promise` 状态不可逆、`executor` 同步、`.then` 必进微任务；`async/await` 是 Generator + 自动执行器 + Promise；真正取消请求靠 `AbortController` / `AbortSignal.timeout`。
7. **ESM vs CJS**：ESM 是编译时静态、异步、**实时只读引用**（支持 Tree Shaking）；CJS 是运行时动态、同步、**值浅拷贝**。
8. **元编程与 GC**：`Proxy` 务必配 `Reflect(..., receiver)` 保证 `getter` 内 `this` 不丢代理；V8 分代回收采用新生代 Scavenge 复制 + 老生代三色增量/并发标记-清除-整理。
9. **手写题共性细节**：防抖节流保 `this`/`args` 加 `cancel`；深拷贝用 `WeakMap` 破循环引用；`Promise.all` 按索引保序；`Scheduler` 防同步抛错在 `finally` 释放并发槽。
