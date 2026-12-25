# 前端测试

覆盖前端测试金字塔与策略、Vitest / Jest、Mock 与 MSW、组件测试（Testing Library / Vue Test Utils）、异步与 Hooks 测试、E2E（Playwright / Cypress）、视觉回归与 CI 落地等核心面试题。

**目录**

- 一、测试基础与策略
  - ★ 1. 测试金字塔与前端测试分类（单元测试、集成测试、E2E 测试）
  - 2. TDD 与 BDD 的区别及在前端的落地方式
  - ★ 3. 测试覆盖率指标有哪些？如何理性看待覆盖率？
  - 4. 实际业务项目中，哪些代码最值得写测试？
- 二、测试框架与 Mock
  - ★ 5. Vitest 与 Jest 的核心差异与选型
  - ★ 6. 单元测试中的 Mock 技巧（Spy / Mock / Fake Timers / 模块 Mock）
  - 7. 接口请求 Mock 与 MSW（Mock Service Worker）的原理及优势
- 三、组件与异步测试
  - ★ 8. Testing Library 的核心理念，React Testing Library 与 Vue Test Utils 实践
  - 9. 如何测试异步逻辑与 Hooks / Composables
  - 10. 快照测试（Snapshot）的优缺点与适用场景
- 四、E2E、视觉回归与工程落地
  - ★ 11. Playwright 与 Cypress 的原理对比与选型
  - 12. 什么是前端视觉回归测试？如何落地？
  - 13. E2E 测试为什么容易不稳定（Flaky），如何治理？
  - 14. 如何在 CI 中集成前端测试并优化执行速度？
  - 15. 如何设计一个中大型前端项目的测试体系？

---

## 一、测试基础与策略

### ★ 1. 测试金字塔与前端测试分类（单元测试、集成测试、E2E 测试）

**答案要点：**
1. **测试金字塔（Test Pyramid）**：从下到上依次为**单元测试 → 集成测试 → E2E 测试**，越往下执行越快、成本越低、粒度越细、数量越多；越往上越贴近真实用户，但运行越慢、维护成本越高。
2. **前端测试的现代演进——测试奖杯（Testing Trophy，Kent C. Dodds 提出）**：
   - 底座是**静态检查**（TypeScript + ESLint），以最低成本拦住大量低级错误；
   - 核心重心在**集成测试**（多组件协作、状态管理 + 路由 + Mock 接口），因为前端大量 Bug 出现在组件协作与交互链路中，集成测试性价比（信心 / 维护成本）最高；
   - 辅以关键纯逻辑的单元测试与核心主流程的 E2E 测试。

| 类型 | 测试对象 | 执行速度 | 隔离程度 | 典型工具 |
| --- | --- | --- | --- | --- |
| 静态测试 | 类型与语法规范 | 极快（毫秒级） | 静态分析 | TypeScript、ESLint |
| 单元测试（Unit） | 纯函数、工具方法、算法、Reducer、Hooks | 极快 | 高（Mock 外部依赖） | Vitest、Jest |
| 集成测试（Integration） | 组件交互、表单提交流程、Store + 组件协作 | 较快 | 中（仅 Mock 网络层） | Testing Library + MSW |
| E2E 测试（端到端） | 真实浏览器完整用户链路（登录、下单、支付） | 慢（秒~分钟级） | 极低（接近生产环境） | Playwright、Cypress |

**追问点：**
- 既然 E2E 最接近真实用户，为什么不全写 E2E？→ E2E 启动浏览器慢、环境依赖重、易受网络与动画干扰（Flaky），且失败时只能知道"流程挂了"，难以精准定位到具体出错的函数或分支。

---

### 2. TDD 与 BDD 的区别及在前端的落地方式

**答案要点：**

| 维度 | TDD（测试驱动开发） | BDD（行为驱动开发） |
| --- | --- | --- |
| 核心流程 | **红 → 绿 → 重构**（先写失败测试，再写最少实现让其通过，最后重构） | 从用户故事与业务行为出发，用自然语言描述期望行为再转化为自动化测试 |
| 关注视角 | 开发者视角，聚焦代码实现、接口设计与模块解耦 | 业务/用户视角，强调研发、产品、测试对需求的共识 |
| 表达形式 | `test('calcTotal returns 100')` | `Given / When / Then`（如 Cucumber Gherkin）或 `describe / it('should ...')` |
| 适用场景 | 算法、工具库、SDK、复杂状态机、边界条件明确的纯逻辑 | 页面交互流程、组件行为验收、跨角色对齐的 E2E 场景 |

1. **前端落地现实**：
   - UI 页面需求变化快、视觉细节多，对普通 CRUD 业务页面强推严格 TDD 往往得不偿失；
   - 最佳实践是**混合落地**：底层工具库/复杂表单校验/价格计算引擎用 **TDD** 保证设计干净与零回归；页面组件和 E2E 用 **BDD 思维**（按用户行为写 `describe/it` 用例，不测内部实现细节）。

**追问点：**
- TDD 最大的收益真的只是"测试覆盖率高"吗？→ 不是，TDD 最大的副产物是**倒逼模块化设计**——为了便于测试，开发者会自然减少隐式全局依赖、拆分纯函数、降低耦合度。

---

### ★ 3. 测试覆盖率指标有哪些？如何理性看待覆盖率？

**答案要点：**
1. **四大核心指标**（由 V8 原生覆盖率或 Istanbul/nyc 统计）：
   - **语句覆盖率（Statements）**：每条可执行语句是否至少执行一次；
   - **分支覆盖率（Branches）**：每个 `if/else`、三元表达式、`&&`/`||`、`switch` 的所有分支路径是否都走到（最能反映逻辑完整性）；
   - **函数覆盖率（Functions）**：每个函数/方法是否至少被调用一次；
   - **行覆盖率（Lines）**：源代码每一可执行行是否执行过（一行多语句时行覆盖率可能高于语句覆盖率）。
2. **理性看待覆盖率**：
   - **高覆盖率 ≠ 无 Bug**：只执行代码不写有效断言（或漏掉边界值/空值/并发场景）依然会有 100% 覆盖率；覆盖率衡量的是"**哪些代码肯定没被测到**"，而不是"测得有多充分"。
   - **避免盲目追求 100%**：最后 10%~20% 往往是防御性兜底或极低频代码，硬凑覆盖率会催生大量无意义的脆弱测试（为指标而测），拖慢迭代速度。
   - **合理卡点策略**：按模块分级要求——公共工具库/基础组件/金融核心逻辑（80%~90%+，重点看**分支覆盖率**）；普通业务页面重核心链路与**增量代码（diff）覆盖率**，不搞全仓一刀切。

**代码：**
```ts
// vitest.config.ts
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html', 'lcov'],
      thresholds: {
        lines: 80,
        branches: 75,
        functions: 80,
      },
    },
  },
});
```

**追问点：**
- V8 覆盖率和 Istanbul 覆盖率有什么区别？→ Istanbul 通过 Babel 在 AST 阶段插桩，兼容好但构建变慢；V8 覆盖率直接利用 Node/V8 引擎原生采集，速度快、零插桩，现代 Vitest 项目优先推荐 V8。
- 什么是变异测试（Mutation Testing）？→ 如 Stryker，故意在源码注入小改动（如把 `>` 改成 `>=`），看现有测试能否捕获异常，用来评估**测试用例本身的质量**。

---

### 4. 实际业务项目中，哪些代码最值得写测试？

**答案要点：**
1. **测试的本质是投入产出比（ROI）**：业务迭代时间有限，应把测试精力集中在**"出错代价高、逻辑复杂、复用度高、改动频繁"**的区域。
2. **高 ROI（强烈建议写）**：
   - **纯业务规则与核心计算**：金额/税费/折扣计算、权限判定、日期时区处理、数据格式转换、复杂表单联动校验（用单测，成本极低、收益极高）。
   - **公共基础资产**：公司级组件库、通用 Hooks/Composables、SDK、封装的请求库（一旦出 Bug 影响面极大）。
   - **核心创收与关键主链路**：登录鉴权、下单结算、支付回调、核心工作台主流程（用少量高稳定 E2E 或集成测试兜底）。
   - **历史线上 Bug 修复**：每修一个线上严重 Bug，补一条对应回归用例，防止同类问题复发。
3. **低 ROI（通常不建议硬写）**：
   - 纯静态展示页面、一次性短期营销活动页；
   - 第三方库本身的能力（例如测试 React `useState` 或 axios 是否工作）；
   - 纯 CSS 样式细节（应交给视觉回归或人工走查，而非单测断言 `style`）。

**追问点：**
- 领导要求补测试但排期很紧，你怎么推进？→ 先在 CI 配上轻量测试跑通流程，按"核心工具纯函数 → 公共组件 → 核心链路 E2E → 增量 PR 要求补测"四步渐进落地，而不是停下业务去补全历史存量测试。

---

## 二、测试框架与 Mock

### ★ 5. Vitest 与 Jest 的核心差异与选型

**答案要点：**

| 维度 | Vitest | Jest |
| --- | --- | --- |
| 底层架构 | 基于 **Vite** 的模块转换管线，复用 `vite.config.ts` | 独立运行环境，需单独配置 `babel-jest` / `ts-jest` / `@swc/jest` |
| ESM 与 TypeScript | 原生开箱即用，零额外配置 | 对原生 ESM 支持长期处于实验性/配置繁琐，常需转译为 CJS |
| 启动与 Watch 速度 | 极快，利用 Vite 按需编译与模块图实现**智能 HMR 级重跑**（仅重跑受影响用例） | 冷启动较慢，大型 TS 项目转译开销大（配 swc 可缓解） |
| API 兼容性 | 高度兼容 Jest API（`describe`/`it`/`expect`/`vi.fn`），迁移成本极低 | 行业老牌标准，生态和历史资料最全 |
| 浏览器模式 | 内置 **Browser Mode**（可直接用 Playwright 在真实浏览器跑组件测试，替代 jsdom） | 主要依赖 jsdom 模拟，真实浏览器能力需借助外部方案 |
| 特色能力 | 内置源码内联测试（In-source testing）、类型测试（`expectTypeOf`）、Benchmark | 快照测试生态成熟、React Native 默认深度绑定 |

1. **选型建议**：
   - **现代 Web 项目（Vite / Vue 3 / React 19 / Nuxt / SvelteKit / Monorepo）**：无脑首选 **Vitest**，配置统一、体验与速度断层领先。
   - **React Native、存量大型 Webpack + Jest 稳定项目**：继续使用 **Jest**（若速度慢可替换 `@swc/jest`），无需为了换而换。

**追问点：**
- 为什么 Vitest 的 Browser Mode 越来越受关注？→ `jsdom` / `happy-dom` 只是用 JS 模拟 DOM，缺少真实布局引擎（`getBoundingClientRect`、CSS 媒体查询、Canvas、Web Components、Shadow DOM、真实焦点与滚动行为经常失真），Browser Mode 让组件测试直接在真实浏览器引擎运行且保留 Vitest 的开发体验。

---

### ★ 6. 单元测试中的 Mock 技巧（Spy / Mock / Fake Timers / 模块 Mock）

**答案要点：**
1. **核心概念区分**：
   - **Stub / Mock Function（`vi.fn()` / `jest.fn()`）**：创建一个假函数，可自定义返回值（`mockReturnValue`、`mockResolvedValue`）并记录调用次数与入参。
   - **Spy（`vi.spyOn(obj, 'method')`）**：监听已有对象的方法，默认仍执行原实现（也可链式 `.mockImplementation()` 覆盖），适合验证"方法是否被正确调用"。
   - **Module Mock（`vi.mock('./api')`）**：拦截整个模块导入，替换其中的部分或全部导出（`vi.importActual` 可保留模块其余真实导出）。
   - **Fake Timers（`vi.useFakeTimers()`）**：接管 `setTimeout`、`setInterval`、`Date.now()` 等时间 API，用 `vi.advanceTimersByTime(ms)` 瞬间推进时间，避免测试真实 `sleep` 拖慢速度。
2. **黄金清理规则**：每次测试后必须清理 Mock 状态，避免用例间污染：
   - `mockClear()`：仅清空调用记录；
   - `mockReset()`：清空记录 + 移除自定义实现；
   - `mockRestore()`：还原被 `spyOn` 覆盖的原始实现（推荐在配置中开启 `restoreMocks: true`）。
3. **反模式提醒**：不要**过度 Mock**（Mock 了太多内部模块后，测试测的只是你写的 Mock，代码重构就全红，真正集成出问题却测不出来）。

**代码：**
```ts
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { debounce } from './debounce';

describe('debounce', () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  it('仅在停止触发 300ms 后执行一次', () => {
    const fn = vi.fn();
    const debounced = debounce(fn, 300);

    debounced('a');
    vi.advanceTimersByTime(200);
    debounced('b');
    vi.advanceTimersByTime(299);
    expect(fn).not.toHaveBeenCalled();

    vi.advanceTimersByTime(1);
    expect(fn).toHaveBeenCalledTimes(1);
    expect(fn).toHaveBeenCalledWith('b');
  });
});
```

**追问点：**
- `vi.mock()` 为什么总能拦截在它前面写的 `import` 语句？→ 编译插件会自动把 `vi.mock()` **提升（hoist）**到文件顶部执行；如果 Mock 工厂依赖外部变量，需用 `vi.hoisted()` 声明或使用 `vi.doMock()` 配合动态 `import()`。

---

### 7. 接口请求 Mock 与 MSW（Mock Service Worker）的原理及优势

**答案要点：**
1. **传统 Mock 接口的痛点**：直接 `vi.mock('axios')` 或 `vi.spyOn(global, 'fetch')` 会把测试与底层请求库强耦合——一旦把 `axios` 换成 `fetch` 或修改请求拦截器，测试全部报错，且无法验证真实的请求 URL、Header、序列化和错误处理逻辑。
2. **MSW（Mock Service Worker）原理**：
   - 在**网络层**而非应用代码层拦截 HTTP / GraphQL 请求；
   - **浏览器环境**：注册真实的 Service Worker，拦截页面发出的 `fetch` / `XHR` 请求并返回自定义响应；
   - **Node 测试环境（Vitest / Jest）**：通过 `setupServer` 底层拦截 Node 的 `http`/`https`/`fetch`（undici）请求，无需启动真实端口。
3. **核心优势**：
   - **请求库无关**：业务代码照常发真实请求，拦截器、鉴权 Header、超时、状态码解析全链路都能测到；
   - **一套 Mock 多处复用**：同一份 `handlers` 可同时用于本地开发 Mock、单元测试/集成测试、Storybook 与 E2E 测试；
   - **单用例局部覆写**：通过 `server.use(...)` 在单个测试里模拟 500 服务端错误、401 过期、网络超时等异常场景，并在 `afterEach` 用 `server.resetHandlers()` 自动还原。

**代码：**
```ts
import { setupServer } from 'msw/node';
import { http, HttpResponse } from 'msw';
import { beforeAll, afterEach, afterAll, it, expect } from 'vitest';

const server = setupServer(
  http.get('/api/user', () => HttpResponse.json({ name: 'Alice' }))
);

beforeAll(() => server.listen({ onUnhandledRequest: 'error' }));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

it('接口 500 时展示错误提示', async () => {
  server.use(
    http.get('/api/user', () => new HttpResponse(null, { status: 500 }))
  );
  // 渲染组件并断言错误 UI ...
});
```

**追问点：**
- `onUnhandledRequest: 'error'` 有什么用？→ 当代码发出了未定义 Mock 的意外请求时直接报错失败，防止测试偷偷请求真实外网或静默失败。

---

## 三、组件与异步测试

### ★ 8. Testing Library 的核心理念，React Testing Library 与 Vue Test Utils 实践

**答案要点：**
1. **Testing Library 核心理念**：*"The more your tests resemble the way your software is used, the more confidence they can give you."* —— **测试用户看到和交互的行为，而不是组件内部实现细节**（不测 `state` 字段名、不测内部方法调用、不依赖脆弱的 CSS 类名）。
2. **查询优先级（引导无障碍 a11y 实践）**：
   - 第一优先（所有人可感知）：`getByRole`（语义角色 + 可访问名称）、`getByLabelText`、`getByPlaceholderText`、`getByText`；
   - 第二优先（语义属性）：`getByAltText`、`getByTitle`；
   - 最后兜底：`getByTestId`（`data-testid`，仅当语义化无法唯一定位时使用）。
3. **三类查询前缀区别**：
   - `getBy*`：同步查找，找不到直接抛错（适合断言元素存在）；
   - `queryBy*`：同步查找，找不到返回 `null`（适合断言元素**不存在**：`expect(screen.queryByText(...)).not.toBeInTheDocument()`）；
   - `findBy*`：返回 Promise，内部自动轮询等待元素出现（适合异步渲染）。
4. **事件触发**：优先用 `@testing-library/user-event` 而非 `fireEvent`，因为 `userEvent` 会完整模拟真实用户交互链（如 `click` 前先 hover/focus，`type` 逐字触发 keydown/input/keyup）。
5. **React Testing Library vs Vue Test Utils**：
   - RTL 严格禁止直接访问组件实例内部状态；
   - Vue 生态既有 `@testing-library/vue`（推荐测业务交互组件），也有官方 `@vue/test-utils`（`mount` / `shallowMount`、支持校验 `emitted()` 事件与插槽，适合基础组件库精细测试）。

**代码：**
```tsx
// React Testing Library 示例
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { LoginForm } from './LoginForm';

it('提交表单后显示欢迎信息', async () => {
  const user = userEvent.setup();
  render(<LoginForm />);

  await user.type(screen.getByLabelText('用户名'), 'Alice');
  await user.click(screen.getByRole('button', { name: '登录' }));

  expect(await screen.findByText('欢迎回来，Alice')).toBeInTheDocument();
});
```

```ts
// Vue Test Utils 示例
import { mount } from '@vue/test-utils';
import Counter from './Counter.vue';

it('点击按钮递增并触发 change 事件', async () => {
  const wrapper = mount(Counter, { props: { initial: 1 } });
  await wrapper.get('button').trigger('click');

  expect(wrapper.text()).toContain('2');
  expect(wrapper.emitted('change')?.[0]).toEqual([2]);
});
```

**追问点：**
- Vue Test Utils 中 `mount` 和 `shallowMount` 有什么区别？→ `mount` 会完整渲染所有子组件（更贴近真实集成）；`shallowMount` 会把子组件存根（stub）掉，隔离性高但容易掩盖父子组件传参集成问题，现代实践更推荐 `mount`。

---

### 9. 如何测试异步逻辑与 Hooks / Composables

**答案要点：**
1. **异步逻辑测试要点**：
   - 必须 `return` 或 `await` Promise，否则测试在回调执行前就结束了（误报绿灯）；
   - 断言异步抛错用 `await expect(fn()).rejects.toThrow('...')`；
   - 等待 DOM 异步更新：RTL 用 `findBy*` 或 `waitFor(() => expect(...))`（注意 `waitFor` 内部只放断言，不要放有副作用的操作）；Vue 用 `await nextTick()` 或 `flushPromises()`；
   - **竞态条件测试**：用手动控制的 `Promise.withResolvers()`（延迟 Promise）刻意让先发的请求后返回，验证旧请求是否被正确忽略或 `AbortController` 取消。
2. **测试 React Hooks**：
   - 简单/通用 Hook 用 RTL 内置的 `renderHook` 配合 `act()` 包裹状态变更；
   - 若 Hook 依赖 Context / Router / Store，通过 `renderHook(fn, { wrapper: Providers })` 注入上下文；
   - 业务耦合度高的私有 Hook，直接通过**使用它的组件**测试往往更直观。
3. **测试 Vue Composables**：
   - 无生命周期钩子（`onMounted`/`onUnmounted`）或 `provide/inject` 的纯响应式 Composable（只用 `ref`/`computed`/`watch`），可直接调用测试；
   - 依赖组件生命周期或 `inject` 的 Composable，必须包在一个极简宿主组件中 `mount`（并在 `unmount` 时验证事件监听/定时器清理）。

**代码：**
```ts
// 测试 React Hook
import { renderHook, act } from '@testing-library/react';
import { useCounter } from './useCounter';

it('支持递增与重置', () => {
  const { result } = renderHook(() => useCounter(10));
  act(() => result.current.inc());
  expect(result.current.count).toBe(11);
});
```

```ts
// 测试带生命周期的 Vue Composable
import { defineComponent } from 'vue';
import { mount } from '@vue/test-utils';

function withSetup<T>(composable: () => T) {
  let result!: T;
  const wrapper = mount(
    defineComponent({
      setup() {
        result = composable();
        return () => null;
      },
    })
  );
  return { result, wrapper };
}
```

**追问点：**
- 为什么 React 测试里经常报 `Warning: An update to X inside a test was not wrapped in act(...)`？→ 状态更新发生在 `act` 边界之外（常见于异步请求返回或定时器触发后组件卸载前更新了 state），应使用 `await findBy*`、`waitFor` 或正确等待异步完成，而不是粗暴用空 `act` 屏蔽警告。

---

### 10. 快照测试（Snapshot）的优缺点与适用场景

**答案要点：**
1. **原理**：首次运行时把组件渲染输出或序列化数据结构保存为快照文件（`.snap` 或 `toMatchInlineSnapshot()` 内联快照），后续运行将新输出与快照做 Diff，不一致则报错，开发者确认变更合理后更新快照（`-u`）。
2. **优点**：
   - 编写成本极低，一行断言即可监控大段结构输出；
   - 适合捕捉**意外的结构变化**（如序列化格式、AST 转换结果、错误文案模板、CLI 输出）。
3. **缺点（高频踩坑点）**：
   - **过于脆弱**：改一个无关的 className、日期格式或属性顺序就会触发大面积失败；
   - **盲目更新（Rubber-stamping）**：快照动辄几百行，PR Review 没人细看，开发者习惯直接跑 `vitest -u` 覆盖，彻底失去保护意义；
   - **无法表达意图**：只知道输出变了，看不出产品预期行为是什么。
4. **最佳实践**：
   - **避免对整个大型页面做全量 DOM 快照**；
   - 优先使用**小型内联快照（`toMatchInlineSnapshot`）**，改动一目了然；
   - 精准用于**纯数据/代码转换产物**（如 Babel/Vite 插件输出、表单 Schema 生成结果、稳定基础组件的精简 DOM）。

**追问点：**
- 快照里包含随机 ID 或当前时间戳每次都失败怎么办？→ 使用 `vi.useFakeTimers().setSystemTime(...)` 固定时间，或在断言中传属性匹配器 `toMatchSnapshot({ id: expect.any(String) })`。

---

## 四、E2E、视觉回归与工程落地

### ★ 11. Playwright 与 Cypress 的原理对比与选型

**答案要点：**

| 维度 | Playwright（Microsoft） | Cypress |
| --- | --- | --- |
| 架构原理 | 运行在浏览器外的 Node 进程，通过 **CDP / 浏览器私有协议**（WebSocket）直接控制浏览器 | 测试代码注入并运行在**浏览器内部的 iframe** 中，与被测应用同处一个事件循环 |
| 浏览器覆盖 | Chromium、Firefox、WebKit（Safari 引擎），跨平台原生支持 | Chromium、Firefox、WebKit（实验性） |
| 多标签 / 跨域 / iframe | **原生无缝支持**（多 Tab、弹窗、多用户 Context 并行隔离） | 受同源策略限制较多，跨域需 `cy.origin()`，不支持真正多标签页 |
| 异步写法 | 标准 JS `async / await`，语义清晰直观 | 独有的链式命令队列（非真 Promise，不能直接 `await`），有一定心智负担 |
| 并发与速度 | 原生多 Worker 免费并发、BrowserContext 毫秒级隔离，速度极快 | 免费版单机串行，多机并发与高级面板需 Cypress Cloud（或社区方案） |
| 调试体验 | Trace Viewer（时间旅行、DOM 快照、网络、源码）、Codegen 录制、UI Mode | 交互式 Test Runner 极佳、实时 DOM 时间旅行调试非常直观 |

1. **自动等待（Auto-waiting）**：两者在点击/输入前都会自动等待元素可见、稳定、可点击，大幅减少手写 `sleep`。
2. **2026 选型结论**：新项目 E2E 测试**首选 Playwright**（跨浏览器最全、原生多 Tab/多角色鉴权场景强、并发免费、Trace 排错极强，且可无缝支撑 Vitest Browser Mode）；已有成熟 Cypress 套件且聚焦单页 SPA 的团队可继续沿用。

**代码：**
```ts
// Playwright 示例（基于 Locator 与自动等待）
import { test, expect } from '@playwright/test';

test('搜索并加入购物车', async ({ page }) => {
  await page.goto('/products');
  await page.getByPlaceholder('搜索商品').fill('机械键盘');
  await page.getByRole('button', { name: '搜索' }).click();

  await page.getByRole('button', { name: '加入购物车' }).first().click();
  await expect(page.getByTestId('cart-badge')).toHaveText('1');
});
```

**追问点：**
- Playwright 为什么能用极低开销隔离每个用例？→ 它不是为每个用例重启浏览器进程，而是复用浏览器实例并创建独立的 **BrowserContext**（类似无痕窗口，Cookie / LocalStorage / 缓存完全隔离），创建仅需几十毫秒。

---

### 12. 什么是前端视觉回归测试？如何落地？

**答案要点：**
1. **定义**：将当前版本的页面/组件真实渲染截图与**基线图（Baseline）**做像素级或感知级比对，发现功能测试测不出来的 UI 回归（如样式错位、文字截断、暗黑模式配色异常、z-index 遮挡、字体未加载）。
2. **主流落地方式**：
   - **基于组件级（Storybook + Chromatic / Loki / Playwright）**：把组件不同状态写成 Story，隔离数据与网络波动，做高精度组件级视觉对比（组件库团队最常用）。
   - **基于页面级（Playwright `toHaveScreenshot()`）**：零额外服务即可生成与对比截图，适合关键落地页与核心视图。
   - **第三方 SaaS（Percy / Applitools）**：提供云端基线管理、PR 审图界面及 AI 布局忽略能力。
3. **消除视觉误报（核心难点）**：
   - **统一渲染环境**：不同 OS（macOS vs Linux）字体抗锯齿渲染不同，**必须在统一 Docker 容器或同一 CI 镜像中生成和对比基线图**；
   - **冻结动态内容**：禁用 CSS 动画（Playwright `animations: 'disabled'`）、用 `mask` 遮盖验证码/实时图表/广告位、固定时间戳与 Mock 数据；
   - 合理设置像素差异阈值（`maxDiffPixelRatio`）。

**代码：**
```ts
// Playwright 视觉回归断言
await expect(page).toHaveScreenshot('checkout-page.png', {
  animations: 'disabled',
  mask: [page.getByTestId('live-clock')],
  maxDiffPixelRatio: 0.01,
});
```

**追问点：**
- 为什么本地 macOS 跑通的视觉测试推到 Linux CI 就全挂？→ 字体库与字体栅格化/次像素抗锯齿引擎存在 OS 差异，必须约定基线图统一在 CI Linux 容器或本地 Docker 中生成。

---

### 13. E2E 测试为什么容易不稳定（Flaky），如何治理？

**答案要点：**
1. **常见根因**：
   - **硬编码等待（`waitForTimeout(3000)`）**：机器负载抖动时等待不足就失败，过长又拖慢流水线；
   - **测试数据污染与状态耦合**：用例 A 删了公共账号或改了列表排序，导致并发运行的用例 B 失败；
   - **外部环境不稳定**：依赖公网/第三方测试环境接口抖动、数据库未重置；
   - **脆弱选择器**：依赖易变的 DOM 层级（`div > div:nth-child(3)`）或构建随机类名；
   - **动画与网络竞态**：点击按钮时元素仍在位移，或列表尚未加载完就断言数量。
2. **系统化治理方案**：
   - **断言与等待**：禁止 `sleep`，使用 Web-First Assertions（如 Playwright `expect(locator).toBeVisible()`）和精准等待响应（`page.waitForResponse`）；
   - **数据与鉴权隔离**：每个测试用独立账号/唯一前缀数据，或通过 API 造数/清理；登录态通过 `storageState` 复用而非每条用例都走 UI 登录；
   - **可控 Mock**：非核心第三方依赖（支付网关、埋点、天气 API）用 `page.route()` 或 MSW 拦截；
   - **可观测与兜底**：开启失败重试（CI `retries: 2`）+ 仅在失败时录制 **Trace / Video / Screenshot**（`trace: 'on-first-retry'`），定期统计 Flaky Rate，隔离（quarantine）并限期修复高抖动用例。

**追问点：**
- 加了 `retries: 2` 后绿灯了，是不是问题就解决了？→ 不是，重试只是减少误拦截 PR 的兜底手段；若不持续追踪和清理 Flaky 用例，重试会把真实偶发 Bug 掩盖掉并拖慢 CI。

---

### 14. 如何在 CI 中集成前端测试并优化执行速度？

**答案要点：**
1. **分层触发（把不同耗时的测试放在合适时机）**：
   - **PR 提交阶段（快速反馈，目标 < 5 分钟）**：Lint + 类型检查 + 增量单元测试/组件测试 + 极少量核心冒烟 E2E；
   - **合并主干 / 预发部署后**：全量 E2E 回归 + 跨浏览器矩阵 + 视觉回归；
   - **定时巡检（Nightly）**：大范围全链路、性能测试与弱网测试。
2. **提速关键手段**：
   - **变更增量执行**：Monorepo 用 Turborepo/Nx 配合 `--affected` 或 Vitest `--changed`，只测本次 PR 影响的包与文件；
   - **并行与分片（Sharding）**：CI 多机分片运行 E2E（如 `playwright test --shard=1/4`），最后合并报告与 Trace；
   - **缓存复用**：缓存依赖 store（pnpm store）、Playwright 浏览器二进制缓存、Turborepo 远程缓存；
   - **跳过重复登录**：Playwright 用 `globalSetup` 调接口登录后保存 `storageState.json`，所有用例直接注入登录态；
   - **按需隔离**：非 DOM 纯函数测试在 Vitest 使用 `environment: 'node'`，避免启动 jsdom 的额外开销。

**代码：**
```yaml
# GitHub Actions Playwright 分片示例片段
strategy:
  fail-fast: false
  matrix:
    shard: [1/4, 2/4, 3/4, 4/4]
steps:
  - run: pnpm exec playwright test --shard=${{ matrix.shard }}
```

**追问点：**
- 测试挂了后怎么让开发者在 CI 上快速排查？→ 自动把 Playwright Trace / 截图、Vitest 覆盖率摘要作为 Artifact 上传，并在 PR Comment 中直接贴出失败用例与可下载的报告链接。

---

### 15. 如何设计一个中大型前端项目的测试体系？

**答案要点：**
1. **明确分层与技术栈选型（一套高效现代组合）**：
   - **L0 静态层**：TypeScript 严格模式 + ESLint / Oxlint（IDE + PR 强卡点）；
   - **L1 单元与组件集成层**：**Vitest + Testing Library + MSW**（覆盖纯业务计算、公共 Hooks/组件、关键交互表单）；
   - **L2 端到端层**：**Playwright**（覆盖登录、核心转化与权限主路径，3~10 条高价值 P0 链路）；
   - **L3 视觉与契约层（按需）**：公共组件库接入 Storybook 视觉回归；前后端接口联调可引入 OpenAPI Schema 校验/契约测试。
2. **建立规范与工程闭环**：
   - 统一封装测试工具函数（`renderWithProviders` 注入 Router/Store/i18n）、公共 MSW handlers 与测试数据工厂（Factory）；
   - CI 设置清晰门禁（增量覆盖率阈值、P0 E2E 必过、禁止提交 `.only`）；
   - 将测试编写纳入 **Definition of Done（DoD）**：公共模块改动和严重 Bug 修复必须附带回归用例。
3. **度量与持续演进**：关注**线上逃逸 Bug 率、CI 耗时、Flaky 率**三项指标，持续淘汰高维护低价值的脆弱用例，保持测试套件长期健康。

**追问点：**
- 面试官问"你们项目之前没写测试，你如何从 0 到 1 推动落地？"→ 切忌喊口号铺大摊子：先选一个痛点最明显的核心模块（如结算逻辑或公共组件）做试点并量化拦下的 Bug 数量，沉淀好脚手架与模板降低团队上手门槛，再通过增量 PR 门禁逐步推广。

---

## 本模块速记清单

1. **测试策略看性价比**：采用“测试奖杯”思路——TS/ESLint 静态检查打底，**组件集成测试为主力**，纯逻辑补单测，P0 主链路配少量 E2E。
2. **覆盖率不是 KPI**：关注语句/分支/函数/行四项指标（重点看分支覆盖率），按模块分级卡点，优先保障核心逻辑与增量覆盖率，杜绝为凑 100% 写无意义测试。
3. **Vitest 是现代首选**：复用 Vite 配置、原生 ESM/TS、HMR 级热重跑且兼容 Jest API，Browser Mode 更可直接跑在真实浏览器引擎中。
4. **Mock 遵循克制与清理**：时间用 `useFakeTimers`，状态用 `restoreMocks: true` 自动还原；接口 Mock 优先用 **MSW 在网络层拦截**，避免与请求库强耦合。
5. **Testing Library 核心理念**：按用户视角（Role / Label / Text + `userEvent`）测行为而非测内部 state，异步渲染用 `findBy*` / `waitFor`。
6. **快照测试要克制**：禁止全页大快照导致盲目更新，仅用于纯数据/编译输出或精简组件的内联快照。
7. **E2E 首选 Playwright**：CDP 直连、三引擎跨浏览器、原生多 Tab 与 BrowserContext 隔离；治 Flaky 靠 Web-First 断言、数据隔离、复用 `storageState` 与失败录 Trace。
8. **CI 提速三件套**：分层触发（PR 跑增量 + 冒烟，合并/夜间跑全量）、Playwright 多机分片（`--shard`）、依赖与远程任务缓存。
