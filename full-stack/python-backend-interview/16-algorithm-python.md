# 算法与数据结构（Python 版 + 后端高频手写题）

本模块聚焦 2026 年 Python 中高级后端与全栈面试中的两类必考编程题：**一是 Pythonic 风格的经典 LeetCode 高频算法，二是大量 Python 后端一面直接替代算法题的工程级手写题（LRU/TTL 缓存、令牌桶限流、异步并发池、通用重试装饰器等）**。内容兼顾前端转全栈开发者的直觉建立、复杂度分析与生产级边界避坑。

## 目录

- **一、Python 刷题标准库利器**
  - ★ 1. Python 刷题与后端编码核心标准库（deque / Counter / defaultdict / heapq / bisect / lru_cache）复杂度与避坑
- **二、经典高频 LeetCode 算法（Pythonic 精讲）**
  - ★ 2. 两数之和与三数之和（哈希表 O(n) vs 排序双指针去重）
  - ★ 3. 无重复字符的最长子串（滑动窗口通用模板）
  - ★ 4. 合并区间（排序 + 贪心区间融合）
  - 5. 有效的括号（栈匹配与工程解析器思维）
  - 6. 最小栈与单调栈（每日温度）
  - ★ 7. 反转链表（迭代与递归实现）
  - 8. 环形链表与入环节点（Floyd 快慢指针）
  - ★ 9. 合并 K 个升序链表（heapq 优先队列与平局避坑）
  - 10. 二叉树层序遍历（deque BFS 模板与变体）
  - 11. 验证二叉搜索树与最近公共祖先（DFS 递归思维）
  - 12. 岛屿数量（网格 DFS / BFS 连通分量）
  - ★ 13. 课程表与拓扑排序（Kahn 算法 DAG 环检测）
  - 14. 最大子数组和（Kadane 算法与状态压缩）
  - 15. 零钱兑换与背包 DP 入门（完全背包 vs 0-1 背包）
  - 16. 最长递增子序列（DP 与 bisect O(n log n) 贪心优化）
  - 17. 二分查找左右边界（bisect 与闭开区间不变量）
- **三、Python 后端专属高频手写编码题**
  - ★ 18. 手写线程安全 LRU 缓存（OrderedDict + RLock 与双向链表手写版）
  - ★ 19. 手写带过期时间的 TTL 缓存（惰性清理 + 定期/容量淘汰）
  - ★ 20. 手写令牌桶（Token Bucket）限流器（线程安全版 + 异步版）
  - ★ 21. 手写异步并发控制池（asyncio.Semaphore + 指数退避重试 + 结果保序）
  - ★ 22. 手写通用重试装饰器（同时兼容同步函数与 async def 协程函数）
  - 23. 手写大日志文件 Top K 高频 IP/URL 流式统计（生成器 + heapq 防 OOM）
  - 24. 手写简化版布隆过滤器（位数组 + 多哈希函数）
  - 25. 手写任务依赖调度器与异步内存事件总线（Pub/Sub + DAG 调度）
- **本模块速记清单**

---

## 一、Python 刷题标准库利器

### ★ 1. Python 刷题与后端编码核心标准库（deque / Counter / defaultdict / heapq / bisect / lru_cache）复杂度与避坑

**答案要点：**

在 Python 后端面试手写代码时，善用 C 语言实现的标准库既能把代码写短写稳，又能避免自己手写低效结构导致的超时（TLE）或内存溢出（OOM）。核心是掌握每个容器的底层结构、时间复杂度及面试高频坑点：

| 标准库组件 | 底层实现 | 关键操作复杂度 | 高频用途与面试避坑 |
| --- | --- | --- | --- |
| `collections.deque` | 双向块链表 | 两端 `append/popleft` 均为 $O(1)$；按索引随机访问 $O(n)$ | BFS 队列、滑动窗口最大值。**避坑**：千万别用 `list.pop(0)` 当队列，它是 $O(n)$ 数组搬移 |
| `collections.Counter` | `dict` 子类 | 计数 $O(n)$；`most_common(k)` 底层用 `heapq.nlargest` 为 $O(n \log k)$ | 词频/IP 统计、变位词判断。**避坑**：访问不存在的 key 返回 `0` 且不插入；相减 `c1 - c2` 会丢弃 `<= 0` 的项 |
| `collections.defaultdict` | `dict` 子类 | 读写平均 $O(1)$ | 邻接表建图 `defaultdict(list)`、分组聚合。**避坑**：读取不存在的 key 会**自动插入默认值**，判断存在请用 `if k in d` |
| `heapq` | 基于 `list` 的二叉**小顶堆** | `heappush/heappop` $O(\log n)$；`heapify` $O(n)$ | Top K、合并 K 个链表、Dijkstra。**避坑**：Python 无原生大顶堆（存负数实现）；元素为元组且第一项相同时会比较第二项，若第二项不可比较会报 `TypeError` |
| `bisect` | 二分查找（针对有序序列） | `bisect_left/right` $O(\log n)$；`insort` $O(n)$ | 查找左右边界、LIS 贪心优化、分段计费。**避坑**：`insort` 虽二分定位但底层 `list.insert` 是 $O(n)$ |
| `functools.lru_cache` / `cache` | 哈希表 + 双向链表 | 命中 $O(1)$ | 记忆化搜索（DFS + Memo）。**避坑**：参数必须可哈希（`list`/`dict` 不行，需转 `tuple`）；装饰**实例方法**会强引用 `self` 导致内存泄漏 |

- **前端类比**：JS 的 `Array.prototype.shift()` 和 Python `list.pop(0)` 一样都是 $O(n)$ 搬移；Python 的 `deque` / `heapq` 相当于给 JS 补齐了原生双端队列与优先队列。
- **额外高频细节**：Python `list.sort()` / `sorted()` 底层是 **Timsort**（归并 + 插入混合），时间复杂度最坏 $O(n \log n)$、最好 $O(n)$，且是**稳定排序**；`in` 操作在 `list` 上是 $O(n)$，在 `set/dict` 上是均摊 $O(1)$。

**代码：**

```python
from collections import Counter, defaultdict, deque
from functools import lru_cache
import bisect
import heapq

# 1. deque: BFS 队列 & 定长滑动窗口（maxlen 自动淘汰最旧元素）
queue: deque[int] = deque([1, 2, 3], maxlen=3)
queue.append(4)        # 自动挤掉 1 -> deque([2, 3, 4])
left = queue.popleft() # O(1)

# 2. defaultdict: 建图防 KeyError，但查存在性必须用 `in`
graph: defaultdict[str, list[str]] = defaultdict(list)
graph["A"].append("B")
exists = "C" in graph  # False，不会污染字典

# 3. heapq: 维护 Top K 最大元素，用大小为 K 的小顶堆，时间 O(n log k)
def top_k_largest(nums: list[int], k: int) -> list[int]:
    min_heap: list[int] = []
    for x in nums:
        if len(min_heap) < k:
            heapq.heappush(min_heap, x)
        elif x > min_heap[0]:
            # heapreplace 比先 pop 再 push 更高效（一次下沉）
            heapq.heapreplace(min_heap, x)
    return sorted(min_heap, reverse=True)

# 4. bisect: Python 3.10+ 支持 key 参数
scores = [60, 75, 85, 90]
grades = ["F", "D", "C", "B", "A"]
grade = grades[bisect.bisect_right(scores, 85)]  # 85 -> "B"

# 5. lru_cache: 记忆化递归（面试结束后记得 cache_clear 释放内存）
@lru_cache(maxsize=None)
def climb_stairs(n: int) -> int:
    if n <= 2:
        return n
    return climb_stairs(n - 1) + climb_stairs(n - 2)

# 6. Counter: 快速频次统计
top2 = Counter(["a", "b", "a", "c", "a", "b"]).most_common(2)  # [('a', 3), ('b', 2)]
```

**追问点：**

- `heapq.heapify(arr)` 为什么是 $O(n)$ 而不是 $O(n \log n)$？ → `heapify` 采用自底向上下沉（Floyd 建堆算法），占节点一半的叶子无需下沉，越靠近底层下沉深度越小，级数求和 $\sum_{h=0}^{\log n} \frac{n}{2^{h+1}} \cdot h = O(n)$。
- `@lru_cache` 修饰类实例方法为什么会导致内存泄漏？怎么解决？ → 缓存 key 包含 `self`，缓存字典挂在类的方法对象上会长期持有实例强引用导致 GC 无法回收；生产中应在 `__init__` 内对局部函数加缓存、使用弱引用缓存，或用 `cachetools` 按实例生命周期管理。
- `heapq.nlargest(k, iterable)` 和自己排序哪个快？ → 当 $k \ll n$ 时 `nlargest` 维护大小为 $k$ 的堆为 $O(n \log k)$ 且空间仅 $O(k)$；当 $k$ 接近 $n$ 时直接 `sorted`（Timsort 常数极小）反而更快。

---

## 二、经典高频 LeetCode 算法（Pythonic 精讲）

### ★ 2. 两数之和与三数之和（哈希表 O(n) vs 排序双指针去重）

**答案要点：**

这两道题是面试最经典的“热身 -> 进阶”组合，核心考察**空间换时间（哈希）**与**有序结构下的双指针降维 + 去重细节**：

1. **两数之和（无序数组求下标）**：
   - 遍历数组时，用字典 `seen` 记录已访问过的 `{数值: 下标}`，每步检查 `target - num` 是否已在 `seen` 中。
   - **复杂度**：时间 $O(n)$，空间 $O(n)$。**注意**：先查再存，避免同一个元素被使用两次。
2. **三数之和（返回所有不重复三元组，和为 0）**：
   - 先对数组排序（$O(n \log n)$），固定第一个数 `nums[i]`，将问题降维为在 `[i+1, n-1]` 中用**左右双指针**找两数之和等于 `-nums[i]`。
   - **四大剪枝与去重关键点（面试必考）**：
     1. 若 `nums[i] > 0`，后面全为正数不可能凑出 0，直接 `break`。
     2. `i > 0 and nums[i] == nums[i - 1]` 时跳过，避免固定位重复（注意是和 `i-1` 比，不能和 `i+1` 比，否则会漏掉 `[-1, -1, 2]`）。
     3. 找到一组解后，同时移动 `left` 和 `right` 并跳过相邻重复值。
   - **复杂度**：时间 $O(n^2)$，空间 $O(\log n)$ ~ $O(n)$（排序栈空间，不含结果集）。

**代码：**

```python
def two_sum(nums: list[int], target: int) -> list[int]:
    """两数之和：一次遍历哈希表，时间 O(n)，空间 O(n)"""
    seen: dict[int, int] = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i
    return []


def three_sum(nums: list[int]) -> list[list[int]]:
    """三数之和：排序 + 双指针 + 去重，时间 O(n^2)"""
    nums.sort()
    n = len(nums)
    res: list[list[int]] = []

    for i in range(n - 2):
        # 剪枝：最小值已大于 0，不可能再凑出 0
        if nums[i] > 0:
            break
        # 固定位去重（和前一个已处理元素比）
        if i > 0 and nums[i] == nums[i - 1]:
            continue

        left, right = i + 1, n - 1
        while left < right:
            total = nums[i] + nums[left] + nums[right]
            if total == 0:
                res.append([nums[i], nums[left], nums[right]])
                left += 1
                right -= 1
                # 双指针去重
                while left < right and nums[left] == nums[left - 1]:
                    left += 1
                while left < right and nums[right] == nums[right + 1]:
                    right -= 1
            elif total < 0:
                left += 1
            else:
                right -= 1
    return res
```

**追问点：**

- 三数之和为什么不用哈希表直接做？ → 用哈希表去重非常麻烦（需要对每个三元组排序再转 `tuple` 放进 `set`），常数和空间开销都更大；排序 + 双指针可以原位有序去重，代码更清晰且能平滑扩展到四数之和、最接近的三数之和。
- 如果数组已经有序，两数之和最优解是什么？ → 直接使用左右双指针，时间仍是 $O(n)$，但额外空间降为 $O(1)$。
- 如果题目改成“返回所有不重复的两数之和的值对”怎么写？ → 同样排序 + 双指针，或者哈希表配合 `used` 集合，去重逻辑与三数之和内层一致。

---

### ★ 3. 无重复字符的最长子串（滑动窗口通用模板）

**答案要点：**

- **核心结论**：滑动窗口专门解决**连续子串 / 连续子数组**的最值或计数问题，通过维护区间 `[left, right]` 的合法性不变量，让左右指针**各自只向右移动一次**，把暴力 $O(n^2)$ 降到 $O(n)$。
- **算法思路（两种写法）**：
  1. **通用计数收缩版**：右指针扩张纳入 `s[right]`，当窗口内出现重复字符时，`while` 循环右移 `left` 并移除字符直到合法，更新最大长度。
  2. **哈希跳跃优化版（推荐）**：用 `last_pos[ch]` 记录字符最后一次出现的下标。当 `ch` 在当前窗口内重复出现（即 `last_pos[ch] >= left`）时，`left` 直接跳到 `last_pos[ch] + 1`，省去逐步收缩。
- **复杂度**：时间 $O(n)$，空间 $O(|\Sigma|)$（字符集大小，ASCII 为常数 $O(128)$）。
- **前端类比**：和前端虚拟列表维护可视窗口 `[startIdx, endIdx]` 很像，随着滚动增量更新边界，而不是每次从头重算整个列表。

**代码：**

```python
def length_of_longest_substring(s: str) -> int:
    """哈希跳跃版滑动窗口：时间 O(n)，空间 O(min(n, 字符集大小))"""
    last_pos: dict[str, int] = {}
    left = 0
    max_len = 0

    for right, ch in enumerate(s):
        # 只有重复字符落在当前窗口 [left, right) 内才更新 left
        if ch in last_pos and last_pos[ch] >= left:
            left = last_pos[ch] + 1
        last_pos[ch] = right
        if right - left + 1 > max_len:
            max_len = right - left + 1

    return max_len
```

**追问点：**

- 为什么条件里必须写 `last_pos[ch] >= left`，直接写 `left = last_pos[ch] + 1` 会出什么 bug？ → 如果遇到旧窗口之前出现过的字符（如 `"abba"` 扫到最后一个 `'a'` 时 `left` 已经是 `2`），不加判断会导致 `left` **倒退回 `1`**，把重复的 `'b'` 重新包进窗口。也可写成 `left = max(left, last_pos[ch] + 1)`。
- 滑动窗口的使用前提是什么？数组里有负数还能用吗？ → 滑动窗口要求**窗口单调性**（扩张使指标单调增、收缩使指标单调减）。若求“和为 K 的子数组”且含负数，单调性被破坏，不能用滑动窗口，必须改用**前缀和 + 哈希表**。
- 如果要你返回最长无重复子串本身而不是长度，怎么改？ → 在更新 `max_len` 时同步记录 `best_start = left`，最后切片 `s[best_start : best_start + max_len]`，避免在循环内频繁切片产生 $O(n^2)$ 拷贝。

---

### ★ 4. 合并区间（排序 + 贪心区间融合）

**答案要点：**

- **核心结论**：几乎所有区间类题目（合并区间、会议室预定、无重叠区间、插值区间）的第一步都是**按左端点或右端点排序**，排序后重叠区间必然相邻。
- **算法步骤**：
  1. 按区间左端点 `interval[0]` 升序排序。
  2. 维护结果数组 `merged`，遍历每个区间 `[start, end]`：
     - 若 `merged` 为空，或当前区间左端点 `start > merged[-1][1]`（无重叠），直接追加。
     - 否则存在重叠（`start <= merged[-1][1]`），贪心更新末尾区间的右端点：`merged[-1][1] = max(merged[-1][1], end)`。
- **工程场景**：后端时间段排班冲突检测、磁盘/对象存储字节范围请求（HTTP Range）合并、日志时间窗口聚合。
- **复杂度**：时间 $O(n \log n)$（瓶颈在排序），空间 $O(\log n)$ ~ $O(n)$。

**代码：**

```python
def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """合并重叠区间：时间 O(n log n)，空间 O(n)"""
    if not intervals:
        return []

    # 按左端点升序排序
    intervals.sort(key=lambda x: x[0])
    merged: list[list[int]] = [intervals[0][:]]

    for start, end in intervals[1:]:
        last_end = merged[-1][1]
        if start <= last_end:
            # 存在重叠，取右端点最大值（覆盖完全包含的情况如 [1,5] 和 [2,3]）
            if end > last_end:
                merged[-1][1] = end
        else:
            merged.append([start, end])

    return merged
```

**追问点：**

- 为什么合并时要写 `max(last_end, end)` 而不是直接赋值 `end`？ → 因为排序只保证了左端点递增，可能出现前一个区间完全包含后一个区间（如 `[1, 10]` 和 `[2, 5]`），直接赋值会把右端点错误缩短。
- 变体题“会议室 II：求最少需要多少间会议室”怎么做？ → 两种经典做法：① **最小堆法**：按开始时间排序，小顶堆存各会议室的结束时间，若最早结束的会议室 `heap[0] <= start` 就复用（`heapreplace`），否则新开一间（`heappush`），最终堆大小即答案；② **差分/扫描线法**：开始 `+1`、结束 `-1`，按时间排序累加求峰值。
- 如果区间是实时流式不断进来的（Online Merge），怎么办？ → 使用平衡树（Python 可用 `sortedcontainers.SortedList`）维护互不重叠的有序区间，每次插入通过二分定位相邻重叠区间并合并，单次均摊 $O(\log n)$。

---

### 5. 有效的括号（栈匹配与工程解析器思维）

**答案要点：**

- **核心结论**：括号匹配是**后进先出（LIFO）**嵌套结构的典型代表——最近打开的左括号必须最先被对应的右括号闭合。
- **算法思路**：
  1. 剪枝：若字符串长度为奇数，直接返回 `False`。
  2. 建立右括号到左括号的映射 `pairs = {")": "(", "]": "[", "}": "{"}`。
  3. 遍历字符：遇到左括号入栈；遇到右括号时，检查栈是否非空且栈顶等于匹配左括号，不满足立刻返回 `False`。
  4. 遍历结束后，必须确认**栈为空**（防止 `"((("` 这类未闭合情况）。
- **复杂度**：时间 $O(n)$，空间 $O(n)$。

**代码：**

```python
def is_valid_parentheses(s: str) -> bool:
    """有效括号校验：时间 O(n)，空间 O(n)"""
    if len(s) % 2 == 1:
        return False

    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []

    for ch in s:
        if ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
        else:
            stack.append(ch)

    return not stack
```

**追问点：**

- 如果字符串里只有一种括号 `'('` 和 `')'`，能不能做到空间 $O(1)$？ → 可以！不需要栈，只用一个整型计数器 `balance`：遇 `'('` 加 1，遇 `')'` 减 1，中途只要 `balance < 0` 就返回 `False`，最后判断 `balance == 0`。
- 如果面试追问“最长有效括号子串长度”怎么做？ → 栈底放一个哨兵下标 `-1` 表示上一个未匹配右括号的位置：遇 `'('` 压下标；遇 `')'` 先弹栈，若栈空则把当前下标压入作为新哨兵，否则用 `i - stack[-1]` 更新最大长度，时间 $O(n)$。

---

### 6. 最小栈与单调栈（每日温度）

**答案要点：**

栈在面试中有两大进阶变体，极易被连环考察：

1. **最小栈（MinStack）**：要求 `push / pop / top / getMin` 均为 $O(1)$。
   - **解法**：使用同步辅助栈 `min_stack`（或在单栈中存元组 `(val, current_min)`），每次入栈同步记录截至当前的最小值；出栈同步弹出，从而 $O(1)$ 获取历史最小值。
2. **单调栈（每日温度 — 找右边第一个比当前大的元素）**：
   - **核心口诀**：“找下一个更大元素”维护**栈底到栈顶单调递减的栈**（存下标）。
   - 当新元素 `temps[i]` 大于栈顶对应温度时，说明栈顶元素终于等到了右边第一个更暖和的日子，循环弹出并计算距离 `i - prev_idx`，随后将 `i` 入栈。
   - **复杂度**：每个元素最多入栈一次、出栈一次，均摊时间 $O(n)$，空间 $O(n)$。

**代码：**

```python
class MinStack:
    """支持 O(1) 获取最小值的最小栈"""
    def __init__(self) -> None:
        self._stack: list[tuple[int, int]] = []  # (值, 当前最小值)

    def push(self, val: int) -> None:
        cur_min = val if not self._stack else min(val, self._stack[-1][1])
        self._stack.append((val, cur_min))

    def pop(self) -> None:
        self._stack.pop()

    def top(self) -> int:
        return self._stack[-1][0]

    def get_min(self) -> int:
        return self._stack[-1][1]


def daily_temperatures(temperatures: list[int]) -> list[int]:
    """单调递减栈求右侧第一个更大元素的距离：时间 O(n)，空间 O(n)"""
    ans = [0] * len(temperatures)
    stack: list[int] = []  # 存下标，对应温度单调递减

    for i, temp in enumerate(temperatures):
        while stack and temp > temperatures[stack[-1]]:
            prev_idx = stack.pop()
            ans[prev_idx] = i - prev_idx
        stack.append(i)

    return ans
```

**追问点：**

- 单调栈除了“每日温度”，还常考哪些变形？ → **柱状图中最大的矩形**（维护单调递增栈，找左右第一个比当前矮的柱子）和**接雨水**（维护单调递减栈按行蓄水，或双指针按列蓄水）。
- 如果“每日温度”的数组是循环数组（如 Next Greater Element II），怎么处理？ → 遍历两遍数组（`range(2 * n)`），通过 `i % n` 取模索引，仅在第一遍（`i < n`）入栈即可，时间仍为 $O(n)$。

---

### ★ 7. 反转链表（迭代与递归实现）

**答案要点：**

- **核心结论**：链表题的本质是**指针重定向时防止断链**。反转链表是反转区间、判断回文链表、K 个一组翻转链表等几乎所有中难题的基石，必须闭眼写对迭代和递归两版。
- **迭代法（生产与面试首选）**：
  - 维护 `prev = None` 和 `curr = head`。
  - 每步先保存 `nxt = curr.next`，再把 `curr.next = prev`，然后双双右移 `prev, curr = curr, nxt`。
  - 时间 $O(n)$，空间 $O(1)$。
- **递归法（考察递归契约思维）**：
  - 信任子问题：`new_head = reverse_list(head.next)` 已经把后面整条链反转好，此时 `head.next` 正是反转后子链的尾节点。
  - 执行 `head.next.next = head` 并断开 `head.next = None`（防成环）。
  - 时间 $O(n)$，空间 $O(n)$（递归栈，Python 默认递归深度 1000，超长链表会 `RecursionError`）。

**代码：**

```python
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class ListNode:
    val: int = 0
    next: ListNode | None = None


def reverse_list_iter(head: ListNode | None) -> ListNode | None:
    """迭代反转链表：时间 O(n)，空间 O(1)"""
    prev: ListNode | None = None
    curr = head
    while curr is not None:
        nxt = curr.next     # 1. 先暂存后继，防断链
        curr.next = prev    # 2. 指针反转
        prev = curr         # 3. 推进 prev 和 curr
        curr = nxt
    return prev


def reverse_list_rec(head: ListNode | None) -> ListNode | None:
    """递归反转链表：时间 O(n)，空间 O(n)"""
    if head is None or head.next is None:
        return head
    new_head = reverse_list_rec(head.next)
    head.next.next = head   # 让后继节点指回自己
    head.next = None        # 断开原指针，避免形成双向环
    return new_head
```

**追问点：**

- 反转链表第 `left` 到 `right` 个节点怎么做？ → 引入哨兵节点 `dummy = ListNode(0, head)` 统一处理 `left == 1` 的边界；定位到 `left - 1` 作为 `pre`，采用**头插法**循环 `right - left` 次把后续节点依次挪到 `pre.next`，一次遍历即可完成。
- K 个一组翻转链表（Hard 高频）的核心拆解是什么？ → 用 `dummy` 哨兵 + 每次向前探查 `k` 步确认够不够一组（不够直接结束）；够的话记录组前驱与组后继，对组内做局部反转，再把首尾重新接回主链。

---

### 8. 环形链表与入环节点（Floyd 快慢指针）

**答案要点：**

- **核心结论**：用 **Floyd 判圈算法（快慢指针）**可在 $O(n)$ 时间、$O(1)$ 空间内同时解决“是否有环”和“找到入环第一个节点”，比用 `set` 记录访问节点（$O(n)$ 空间）更优。
- **两阶段原理与数学证明（面试官最爱问为什么）**：
  1. **判环**：`slow` 每次走 1 步，`fast` 每次走 2 步。若无环，`fast` 会先到 `None`；若有环，快指针相对慢指针每次多走 1 步，必然在环内相遇（不会跳过）。
  2. **找入环点**：设起点到入环口距离为 $a$，入环口到相遇点距离为 $b$，相遇点回入环口距离为 $c$（环长 $L = b + c$）。
     - 相遇时 `slow` 走了 $a + b$，`fast` 走了 $a + b + kL$。
     - 因速度 2 倍关系：$2(a + b) = a + b + kL \implies a = (k - 1)L + c$。
     - 结论：此时派一个指针从 `head` 出发，另一个从相遇点出发，两者**同速每次走 1 步**，必定在**入环口**相遇！

**代码：**

```python
def detect_cycle(head: ListNode | None) -> ListNode | None:
    """返回链表入环的第一个节点，无环返回 None。时间 O(n)，空间 O(1)"""
    slow = fast = head

    # 阶段一：快慢指针判环
    while fast is not None and fast.next is not None:
        slow = slow.next          # type: ignore[union-attr]
        fast = fast.next.next
        if slow is fast:
            # 阶段二：一个回起点，一个留相遇点，同速前进找入环口
            finder = head
            while finder is not slow:
                finder = finder.next  # type: ignore[union-attr]
                slow = slow.next      # type: ignore[union-attr]
            return finder

    return None
```

**追问点：**

- 为什么快指针每次走 2 步，能不能走 3 步？ → 判环时走 2 步相对速度是 1，保证一定在 `slow` 绕环第一圈内相遇且不会跳过；若走 3 步相对速度为 2，在某些环长下可能错过相遇多绕几圈，且后续求入环点的等式不再简洁。
- 怎么求环的长度？ → 两者首次相遇后，让其中一个指针不动，另一个继续每次走 1 步并计数，再次相遇时的步数即为环长 $L$。
- 这道题在后端还有什么类似思想的应用？ → 找“长度为 $n+1$、元素都在 $[1, n]$ 中的重复数字”（LeetCode 287），把数组值看成 `next` 指针，直接复用 Floyd 找入环口，做到 $O(1)$ 空间且不修改原数组。

---

### ★ 9. 合并 K 个升序链表（heapq 优先队列与平局避坑）

**答案要点：**

- **核心结论**：合并 K 个升序链表本质是**多路归并**（也是数据库外排序、ES 分片聚合、日志按时间戳归并的核心算法），最优解有两种，时间复杂度均为 $O(N \log K)$（$N$ 为总节点数，$K$ 为链表数）：
  1. **最小堆（`heapq`）法（Python 面试最常考）**：把 K 条链表的头节点放入大小为 K 的小顶堆，每次弹出最小节点接到结果链上，并把该节点的 `next` 压入堆中。空间 $O(K)$。
  2. **分治两两归并法**：像归并排序一样两两合并，共 $\log K$ 轮，空间 $O(\log K)$（递归栈）。
- **Python 面试必考避坑点**：
  - `ListNode` 默认没有实现 `__lt__`，如果直接 `heapq.heappush(heap, (node.val, node))`，一旦两个节点的 `val` 相同，Python 会继续比较元组第二项 `node`，直接抛出 **`TypeError: '<' not supported between instances of 'ListNode' and 'ListNode'`**！
  - **标准解法**：存入三元组 `(node.val, idx, node)`，用唯一递增的 `idx`（如链表编号或 `itertools.count()`）打破平局，彻底杜绝比较 `ListNode`。

**代码：**

```python
import heapq


def merge_k_lists(lists: list[ListNode | None]) -> ListNode | None:
    """最小堆多路归并 K 个升序链表：时间 O(N log K)，空间 O(K)"""
    # 三元组 (val, 唯一序号, node)，避免 val 相同时比较 ListNode 报错
    min_heap: list[tuple[int, int, ListNode]] = []
    for idx, node in enumerate(lists):
        if node is not None:
            heapq.heappush(min_heap, (node.val, idx, node))

    dummy = ListNode(0)
    curr = dummy

    while min_heap:
        _, idx, node = heapq.heappop(min_heap)
        curr.next = node
        curr = curr.next
        if node.next is not None:
            heapq.heappush(min_heap, (node.next.val, idx, node.next))

    return dummy.next
```

**追问点：**

- 如果面试官让你处理 100 个 10GB 的有序大日志文件合并成 1 个有序大文件，怎么用这个思路？ → 内存装不下，改用**生成器 + `heapq.merge`**：为每个文件打开一个逐行产出 `(timestamp, line)` 的生成器，把 100 个生成器传给 `heapq.merge(*iters, key=...)` 流式多路归并并逐行写入目标文件，内存占用恒定 $O(K)$。
- 为什么这里可以用链表编号 `idx` 当 tie-breaker 而不会冲突？ → 因为每条链表在堆中**同一时刻最多只有一个节点**，所以来自不同链表的 `idx` 在堆内永远互不相同。

---

### 10. 二叉树层序遍历（deque BFS 模板与变体）

**答案要点：**

- **核心结论**：二叉树层序遍历是 **BFS（广度优先搜索）** 的最标准模板。核心技巧是在每轮 `while queue:` 开始前**锁定当前层长度 `level_size = len(queue)`**，然后精准弹出 `level_size` 个节点，这样就能天然按层分组，轻松派生出“锯齿形层序遍历、右视图、每层最大值、最小深度”等一堆变体。
- **性能细节**：队列必须使用 `collections.deque`（`popleft()` 为 $O(1)$），严禁使用 `list.pop(0)`（$O(n)$）。
- **复杂度**：每个节点入队出队各一次，时间 $O(n)$，空间 $O(w)$（$w$ 为树的最大宽度，最坏满二叉树最后一层为 $O(n/2) = O(n)$）。

**代码：**

```python
from __future__ import annotations
from collections import deque
from dataclasses import dataclass


@dataclass
class TreeNode:
    val: int = 0
    left: TreeNode | None = None
    right: TreeNode | None = None


def level_order(root: TreeNode | None) -> list[list[int]]:
    """二叉树层序遍历（标准 BFS 模板）：时间 O(n)，空间 O(n)"""
    if root is None:
        return []

    res: list[list[int]] = []
    queue: deque[TreeNode] = deque([root])

    while queue:
        level_size = len(queue)
        level: list[int] = []
        for _ in range(level_size):
            node = queue.popleft()
            level.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)
        res.append(level)

    return res
```

**追问点：**

- 如何改动 2 行代码实现“二叉树的右视图”？ → 在 `for i in range(level_size):` 循环中，只需当 `i == level_size - 1` 时把 `node.val` 加入结果集即可。
- 求二叉树的“最小深度”时，BFS 比 DFS 好在哪里？ → BFS 按层扩展，**第一次遇到叶子节点（左右子树都为空）即可立刻返回**，无需遍历整棵树，在极度不平衡的树上优势巨大。

---

### 11. 验证二叉搜索树与最近公共祖先（DFS 递归思维）

**答案要点：**

这两道题代表了二叉树 DFS 递归的**两种核心范式**：**自顶向下传约束（先序）**与**自底向上汇总结果（后序）**。

1. **验证二叉搜索树（Validate BST）**：
   - **经典大坑**：不能只检查 `node.left.val < node.val < node.right.val`！因为右子树里的某个孙子节点可能比根节点还小。
   - **正确解法**：
     - **上下界递归（先序）**：每个节点携带合法开区间 `(low, high)`，左子树收敛为 `(low, node.val)`，右子树收敛为 `(node.val, high)`。
     - **中序遍历法**：BST 的中序遍历结果必然**严格单调递增**，记录 `prev` 逐个比较即可。
2. **二叉树的最近公共祖先（LCA）**：
   - **后序递归定义**：`lca(root, p, q)` 表示在以 `root` 为根的子树中查找 `p` 或 `q`（若两者都在则返回它们的 LCA）。
   - **状态汇总**：
     - 递归基：遇到 `None` 或命中 `p`/`q` 直接返回 `root`。
     - 递归查左右子树得到 `left` 和 `right`：若两者均非空，说明 `p`、`q` 分居两侧，当前 `root` 就是 LCA；否则谁非空返回谁。
- **复杂度**：两题时间均为 $O(n)$，空间均为 $O(h)$（树高，最坏退化成链表为 $O(n)$）。

**代码：**

```python
import math


def is_valid_bst(root: TreeNode | None) -> bool:
    """自顶向下区间约束校验 BST：时间 O(n)，空间 O(h)"""
    def dfs(node: TreeNode | None, low: float, high: float) -> bool:
        if node is None:
            return True
        if not (low < node.val < high):
            return False
        return dfs(node.left, low, node.val) and dfs(node.right, node.val, high)

    return dfs(root, -math.inf, math.inf)


def lowest_common_ancestor(
    root: TreeNode | None, p: TreeNode, q: TreeNode
) -> TreeNode | None:
    """自底向上后序递归求最近公共祖先：时间 O(n)，空间 O(h)"""
    if root is None or root is p or root is q:
        return root

    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)

    if left is not None and right is not None:
        return root
    return left if left is not None else right
```

**追问点：**

- 如果题目给的树已经是**二叉搜索树（BST）**，求 LCA 怎么优化？ → 利用 BST 有序性质迭代即可：若 `p.val` 和 `q.val` 都小于 `curr.val` 就往左走，都大于就往右走，否则（分叉或命中其中一个）当前节点即 LCA，空间降为 $O(1)$，时间 $O(h)$。
- 如果 `p` 或 `q` 可能**不在**树中，上面的 `lowest_common_ancestor` 还能直接用吗？ → 不能！因为遇到其中一个就直接返回了，没验证另一个是否存在。需要完整遍历整棵树并用标志位（或返回 `(lca, found_p, found_q)`）确认两者均存在。

---

### 12. 岛屿数量（网格 DFS / BFS 连通分量）

**答案要点：**

- **核心结论**：网格类题目本质是**隐式无向图的连通分量计数**（每个格子最多连上下左右 4 个邻居）。遍历整个二维网格，每遇到一块陆地 `'1'`，岛屿计数 `+1`，并立刻通过 DFS 或 BFS 将整块相连的陆地“淹没”标记为 `'0'`（或存入 `visited`），防止重复计数。
- **Python 工程避坑**：
  - Python 默认最大递归深度仅 `1000`（`sys.getrecursionlimit()`），当网格是 $300 \times 300$ 的蛇形全 `'1'` 时，递归 DFS 会直接触发 **`RecursionError`**！
  - 因此在 Python 中，**用 `deque` 写迭代 BFS（或显式栈 DFS）是最稳妥的生产写法**，且必须在**入队时**立刻标记已访问（而非出队时），否则同一节点会被重复多次入队导致超时或爆内存。
- **复杂度**：每个格子最多访问常数次，时间 $O(M \times N)$，BFS 空间 $O(\min(M, N))$（队列最大长度不超过网格对角线）。

**代码：**

```python
from collections import deque


def num_islands(grid: list[list[str]]) -> int:
    """迭代 BFS 求岛屿数量（防 Python 递归栈溢出）：时间 O(M*N)"""
    if not grid or not grid[0]:
        return 0

    rows, cols = len(grid), len(grid[0])
    islands = 0
    directions = ((1, 0), (-1, 0), (0, 1), (0, -1))

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1":
                continue
            islands += 1
            grid[r][c] = "0"  # 入队前立即标记，防止重复入队
            queue: deque[tuple[int, int]] = deque([(r, c)])
            while queue:
                cr, cc = queue.popleft()
                for dr, dc in directions:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                        grid[nr][nc] = "0"
                        queue.append((nr, nc))

    return islands
```

**追问点：**

- 如果面试官要求**不允许修改原输入矩阵 `grid`** 怎么办？ → 额外维护 `visited = [[False] * cols for _ in range(rows)]`（比用 `set[tuple[int, int]]` 更快、更省内存）。
- 如果网格非常大且陆地是**动态一块一块增加**的（LeetCode 305 岛屿数量 II），怎么高效求每次增加后的岛屿数？ → 使用**并查集（Union-Find + 路径压缩 + 按秩合并）**，每加一块新陆地先 `count += 1`，再尝试与四周已有陆地合并，每次成功合并 `count -= 1`，单次操作均摊 $O(\alpha(MN)) \approx O(1)$。

---

### ★ 13. 课程表与拓扑排序（Kahn 算法 DAG 环检测）

**答案要点：**

- **核心结论**：课程表（先修课程依赖）本质是**有向图的拓扑排序与环检测（判断是否为 DAG — 有向无环图）**。这是 Python 后端面试的**超高频核心题**，因为 Airflow/Prefect 工作流编排、CI/CD Pipeline、包依赖解析、微服务启动顺序底层全是它。
- **Kahn 算法（BFS + 入度表，面试首选）**：
  1. 建邻接表 `graph[u]`（学完 `u` 可以解锁哪些课）与入度数组 `indegree[v]`（课 `v` 还差几门前置课）。
  2. 将所有初始 `indegree == 0` 的节点入队（没有前置依赖，可直接执行）。
  3. 不断从队头弹出节点 `u` 加入拓扑序列 `order`，并把 `u` 的所有后继 `v` 入度减 1；若 `indegree[v]` 减为 0 则入队。
  4. 最终若 `len(order) == num_courses`，说明无环且 `order` 是一个合法拓扑序；否则图中必然存在环（剩余入度不为 0 的节点互相死锁）。
- **复杂度**：设顶点数 $V$、边数 $E$，时间 $O(V + E)$，空间 $O(V + E)$。

**代码：**

```python
from collections import deque


def find_course_order(num_courses: int, prerequisites: list[list[int]]) -> list[int]:
    """
    Kahn 拓扑排序（同时解决课程表 I 判环与课程表 II 返回顺序）
    prerequisites 中的 [a, b] 表示学习 a 之前必须先学 b (b -> a)
    时间 O(V + E)，空间 O(V + E)
    """
    graph: list[list[int]] = [[] for _ in range(num_courses)]
    indegree = [0] * num_courses

    for course, pre in prerequisites:
        graph[pre].append(course)
        indegree[course] += 1

    # 所有无前置依赖的节点入队
    queue: deque[int] = deque(i for i in range(num_courses) if indegree[i] == 0)
    order: list[int] = []

    while queue:
        curr = queue.popleft()
        order.append(curr)
        for nxt in graph[curr]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)

    # 若排序出的节点数小于总数，说明存在循环依赖
    return order if len(order) == num_courses else []
```

**追问点：**

- 如何用 DFS 三色标记法实现环检测？相比 Kahn 算法有什么优劣？ → 给节点标记三种状态：`0=未访问`、`1=当前递归栈访问中`、`2=已完成`。若 DFS 时遇到状态 `1` 说明存在回边即有环。Kahn 算法无需递归栈（防爆栈）、天然支持**按层并行调度**（同一批队列里的任务可以 `asyncio.gather` 并发执行），在后端调度器里更实用。
- 如果要求“多个可执行任务同时就绪时，优先按字典序/优先级最小执行”，怎么改？ → 把 `deque` 换成最小堆 `heapq`，入度归 0 时 `heappush`，每次 `heappop` 即可，时间复杂度变为 $O((V + E)\log V)$。
- 如果存在循环依赖，怎么把**具体的环路径**打印出来方便用户排查配置错误？ → 用 DFS 三色法维护 `parent` 字典或当前递归路径栈 `path`，一旦撞到状态 `1` 的节点 `v`，截取 `path[path.index(v):] + [v]` 即为完整闭环。

---

### 14. 最大子数组和（Kadane 算法与状态压缩）

**答案要点：**

- **核心结论**：最大子数组和是动态规划“状态定义 + 滚动变量压缩”的入门代表作（Kadane 算法）。
- **状态转移推导**：
  - 定义 `dp[i]` 为**必须以 `nums[i]` 结尾**的连续子数组最大和。
  - 状态转移：`dp[i] = max(nums[i], dp[i - 1] + nums[i])`。直觉非常清晰：如果前面累积的 `dp[i - 1]` 是负资产（`< 0`），带上它只会拖后腿，不如从 `nums[i]` 另起炉灶！
  - 最终答案是所有 `dp[i]` 中的最大值（注意不能初始化为 `0`，要初始化为 `nums[0]`，以兼容全负数数组）。
- **空间优化**：`dp[i]` 只依赖 `dp[i - 1]`，用一个变量 `curr_sum` 滚动更新即可。
- **复杂度**：时间 $O(n)$，空间 $O(1)$。

**代码：**

```python
def max_subarray(nums: list[int]) -> int:
    """Kadane 算法求最大连续子数组和：时间 O(n)，空间 O(1)"""
    curr_sum = best_sum = nums[0]
    for x in nums[1:]:
        # 前序累积为正才延续，否则从当前元素重新开始
        curr_sum = x if curr_sum < 0 else curr_sum + x
        if curr_sum > best_sum:
            best_sum = curr_sum
    return best_sum
```

**追问点：**

- 如果要求同时返回最大子数组的**起止下标 `[start, end]`**，怎么改？ → 当 `curr_sum < 0` 重置时记录候选起点 `temp_start = i`；每次刷新 `best_sum` 时更新 `best_start = temp_start, best_end = i`。
- 如果数组首尾相连形成**环形数组**（LeetCode 918），最大子数组和怎么求？ → 只有两种情况：① 最大子数组没跨首尾，即普通 Kadane 求 `max_sum`；② 跨了首尾，等价于 `total_sum - min_subarray_sum`！最终取 `max(max_sum, total_sum - min_sum)`（特判全负数时 `max_sum < 0` 直接返回 `max_sum`）。

---

### 15. 零钱兑换与背包 DP 入门（完全背包 vs 0-1 背包）

**答案要点：**

- **核心结论**：零钱兑换是后端面试 DP 题的最高频代表，核心在于分清**完全背包（物品可无限选）**与 **0-1 背包（物品最多选一次）**的状态转移和遍历顺序差异：

| 背包类型 | 典型题目 | 内层容量循环方向 | 核心原因 |
| --- | --- | --- | --- |
| **0-1 背包** | 分割等和子集、目标和 | **倒序**（`amount` -> `coin`） | 保证更新 `dp[j]` 时读取的 `dp[j - w]` 是上一行（未选当前物品）的旧状态，防止同一物品被重复选 |
| **完全背包（最值/组合）** | 零钱兑换 I（最少硬币）、零钱兑换 II（组合数） | **正序**（`coin` -> `amount`） | 允许读取本轮已更新的 `dp[j - coin]`，即同一硬币可多次选取 |

- **零钱兑换 I 推导**：
  - 定义 `dp[x]` 为凑出金额 `x` 所需的最少硬币数；初始化 `dp = [amount + 1] * (amount + 1)`（不可达哨兵值），`dp[0] = 0`。
  - 转移方程：`dp[x] = min(dp[x], dp[x - coin] + 1)`。
  - **为什么不能用贪心（每次优先拿最大面额）？** 反例：硬币 `[1, 3, 4]` 凑 `6`，贪心选 `4+1+1=3` 枚，而最优解是 `3+3=2` 枚。
- **复杂度**：设硬币种数为 $k$，目标金额为 $A$，时间 $O(k \cdot A)$，空间 $O(A)$。

**代码：**

```python
def coin_change(coins: list[int], amount: int) -> int:
    """完全背包求凑出 amount 的最少硬币数：时间 O(k * amount)，空间 O(amount)"""
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0

    for coin in coins:
        # 完全背包正序遍历：同一面额硬币可重复使用
        for x in range(coin, amount + 1):
            candidate = dp[x - coin] + 1
            if candidate < dp[x]:
                dp[x] = candidate

    return -1 if dp[amount] == inf else dp[amount]


def can_partition_01_knapsack(nums: list[int]) -> bool:
    """0-1 背包经典题（分割等和子集）：时间 O(n * target)，空间 O(target)"""
    total = sum(nums)
    if total % 2 == 1:
        return False
    target = total // 2
    dp = [False] * (target + 1)
    dp[0] = True

    for num in nums:
        # 0-1 背包必须倒序遍历，确保每个元素最多使用一次
        for x in range(target, num - 1, -1):
            if dp[x - num]:
                dp[x] = True
    return dp[target]
```

**追问点：**

- 零钱兑换 II（求凑出 `amount` 的**方案数**）中，外层遍历 `coins` 和外层遍历 `amount` 有什么区别？ → **外层物品、内层容量**求的是**组合数**（`1+2` 和 `2+1` 算 1 种，硬币按顺序放入）；**外层容量、内层物品**求的是**排列数**（`1+2` 和 `2+1` 算 2 种，如爬楼梯）。面试高频必杀细节！
- 如果还要打印出具体的硬币组合方案怎么办？ → 额外维护 `choice[x]` 记录达到最优 `dp[x]` 时最后选用的那枚硬币面额，算完后从 `amount` 不断减去 `choice[curr]` 回溯即可。

---

### 16. 最长递增子序列（DP 与 bisect O(n log n) 贪心优化）

**答案要点：**

- **核心结论**：最长严格递增子序列（LIS）是区分“只会基础 DP”和“具备算法优化意识”的经典分水岭题，面试时建议先口述 $O(n^2)$ DP 思路，再直接写出 **$O(n \log n)$ 贪心 + 二分（`bisect_left`）** 最优解。
- **两种解法对比**：
  1. **动态规划 $O(n^2)$**：`dp[i]` 表示以 `nums[i]` 结尾的 LIS 长度，枚举所有 `j < i` 且 `nums[j] < nums[i]`，更新 `dp[i] = max(dp[i], dp[j] + 1)`。
  2. **贪心 + 二分 $O(n \log n)$**：
     - 维护数组 `tails`，其中 `tails[k]` 表示**长度为 `k + 1` 的所有递增子序列中，末尾元素的最小值**（贪心思想：同样长度的序列，末尾越小，后面越容易接上新元素，潜力越大）。
     - 易证 `tails` 必然**严格单调递增**！
     - 遍历每个 `x`：用 `bisect.bisect_left(tails, x)` 找到第一个 `>= x` 的位置 `idx`。若 `idx == len(tails)` 则追加延长 LIS；否则用更小的 `x` 原位替换 `tails[idx]`。
     - 最终 `len(tails)` 即为 LIS 长度。
- **复杂度**：时间 $O(n \log n)$，空间 $O(n)$。

**代码：**

```python
import bisect


def length_of_lis(nums: list[int]) -> int:
    """贪心 + 二分求最长严格递增子序列：时间 O(n log n)，空间 O(n)"""
    tails: list[int] = []
    for x in nums:
        # 严格递增用 bisect_left；若允许相等（非递减）改用 bisect_right
        idx = bisect.bisect_left(tails, x)
        if idx == len(tails):
            tails.append(x)
        else:
            tails[idx] = x
    return len(tails)
```

**追问点：**

- `tails` 数组最后的内容一定是真正的最长递增子序列本身吗？ → **不是！** 反例 `[3, 4, 5, 1]` 跑完 `tails` 是 `[1, 4, 5]`，它并不是原数组子序列（`1` 在 `4` 后面），但它的**长度**绝对准确。如果要还原真实 LIS，需记录每个元素插入 `tails` 时的下标和前驱节点索引，最后倒推还原。
- 如果改成求“最长**非递减**子序列”（允许相等元素，如 `[2, 2, 3]` 长度为 3），代码怎么改？ → 把 `bisect_left` 改为 `bisect_right` 即可，这样遇到相等元素不会覆盖，而是往后延续。

---

### 17. 二分查找左右边界（bisect 与闭开区间不变量）

**答案要点：**

- **核心结论**：二分查找写不对、死循环，99% 是因为**循环不变量（开闭区间定义）混用**。只要牢记**左闭右开 `[left, right)`** 这一套统一模板，无论是找精确值、找左边界（第一个 `>= target`）、找右边界（最后一个 `<= target`）还是旋转数组/答案二分，永远不会死循环。
- **核心模板（等价于 `bisect.bisect_left`）**：
  - 搜索区间 `[left, right)`，初始 `left = 0, right = len(nums)`。
  - 循环条件 `while left < right:`（终止时 `left == right`）。
  - `mid = left + (right - left) // 2`：
    - 若 `nums[mid] < target`：说明 `[left, mid]` 全不满足，收缩为 `left = mid + 1`。
    - 否则（`nums[mid] >= target`）：`mid` 可能是答案，收缩为 `right = mid`。
  - 最终返回 `left`，即**第一个 `>= target` 的下标**（也就是左边界）。
- **四类查询一键转换**（假设数组升序）：
  1. 第一个 `>= x`（左边界）：`lower_bound(nums, x)`
  2. 第一个 `> x`：`lower_bound(nums, x + 1)`（针对整数）或 `bisect_right(nums, x)`
  3. 最后一个 `<= x`（右边界）：`bisect_right(nums, x) - 1`
  4. 最后一个 `< x`：`lower_bound(nums, x) - 1`
- **复杂度**：时间 $O(\log n)$，空间 $O(1)$。

**代码：**

```python
def lower_bound(nums: list[int], target: int) -> int:
    """左闭右开 [left, right) 模板：返回第一个 >= target 的下标（等价 bisect_left）"""
    left, right = 0, len(nums)
    while left < right:
        mid = left + (right - left) // 2
        if nums[mid] < target:
            left = mid + 1
        else:
            right = mid
    return left


def search_range(nums: list[int], target: int) -> list[int]:
    """在升序数组中查找 target 的起止位置：时间 O(log n)，空间 O(1)"""
    start = lower_bound(nums, target)
    if start == len(nums) or nums[start] != target:
        return [-1, -1]
    # 最后一个 == target 的位置 = 第一个 >= (target + 1) 的位置 - 1
    end = lower_bound(nums, target + 1) - 1
    return [start, end]
```

**追问点：**

- 除了有序数组查找，面试中还有哪类高频“隐式二分”题？ → **答案二分（Binary Search on Answer）**，例如“爱吃香蕉的珂珂（求最小吃速）”“在 D 天内送达包裹的最小运载能力”“切绳子求最大长度”。只要判定函数 `check(mid)` 具备单调性（如前 False 后 True），就能直接套 `lower_bound` 模板在值域上二分！
- 搜索旋转排序数组（如 `[4,5,6,7,0,1,2]`）的核心思路是什么？ → 每次取 `mid` 后，左右两半必定至少有一半是**严格有序**的（通过 `nums[left] <= nums[mid]` 判断哪半有序）；然后判断 `target` 是否落在有序那半的值域内，决定往左还是往右收缩，时间仍是 $O(\log n)$。

---

## 三、Python 后端专属高频手写编码题

### ★ 18. 手写线程安全 LRU 缓存（OrderedDict + RLock 与双向链表手写版）

**答案要点：**

- **核心结论**：LRU（Least Recently Used，最近最少使用）是 Python 后端一面**出镜率第一**的手写题，要求 `get` 和 `put` 均为 $O(1)$ 时间复杂度。面试官通常先让你用 `OrderedDict + RLock` 写工程版，再追问“如果**不准用 `OrderedDict`**，怎么从零手写底层数据结构”。
- **底层原理（为什么必须是哈希表 + 双向链表？）**：
  - **哈希表（`dict`）**：提供 $O(1)$ 按 `key` 定位节点。
  - **双向链表**：提供 $O(1)$ 节点删除与头/尾移动。**为什么不能用单链表？**因为删除已知节点时，单链表需要从头遍历找前驱节点，会退化为 $O(n)$；双向链表直接 `node.prev.next = node.next` 是严格 $O(1)$。
  - **哨兵节点（`head` / `tail`）**：消除空链表、单节点时的大量 `if None` 分支判断，代码更不易出错。
- **并发安全**：多线程场景下 `get` 也会修改链表顺序（属于写操作！），因此读写都必须加锁。使用 `threading.RLock()`（可重入锁）防止同线程嵌套调用死锁。
- **前端类比**：类似 Vue 的 `<KeepAlive max="10">` 内部缓存组件实例的淘汰策略，命中就挪到最近使用位，超限时淘汰最久未访问的组件。

**代码：**

```python
from __future__ import annotations
from collections import OrderedDict
import threading
from typing import Generic, TypeVar

K = TypeVar("K")
V = TypeVar("V")


# 方案一：工程实战版（OrderedDict + RLock，代码极简且 C 层加速）
class ThreadSafeLRUCache(Generic[K, V]):
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        self._capacity = capacity
        self._cache: OrderedDict[K, V] = OrderedDict()
        self._lock = threading.RLock()

    def get(self, key: K) -> V | None:
        with self._lock:
            if key not in self._cache:
                return None
            # 命中后移到末尾，代表最近使用
            self._cache.move_to_end(key)
            return self._cache[key]

    def put(self, key: K, value: V) -> None:
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                self._cache[key] = value
                return
            if len(self._cache) >= self._capacity:
                # last=False 弹出队头（最久未使用的元素）
                self._cache.popitem(last=False)
            self._cache[key] = value


# 方案二：面试官禁用 OrderedDict 时的纯手写版（哈希表 + 双向链表 + 哨兵）
class _Node:
    __slots__ = ("key", "val", "prev", "next")

    def __init__(self, key: int = 0, val: int = 0) -> None:
        self.key = key
        self.val = val
        self.prev: _Node | None = None
        self.next: _Node | None = None


class ManualLRUCache:
    """时间复杂度 get/put 均为 O(1)，空间 O(capacity)"""

    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self.map: dict[int, _Node] = {}
        self.head = _Node()  # 最近使用端哨兵
        self.tail = _Node()  # 最久未用端哨兵
        self.head.next = self.tail
        self.tail.prev = self.head
        self._lock = threading.RLock()

    def _remove(self, node: _Node) -> None:
        assert node.prev is not None and node.next is not None
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_head(self, node: _Node) -> None:
        nxt = self.head.next
        assert nxt is not None
        node.prev = self.head
        node.next = nxt
        self.head.next = node
        nxt.prev = node

    def get(self, key: int) -> int:
        with self._lock:
            node = self.map.get(key)
            if node is None:
                return -1
            self._remove(node)
            self._add_to_head(node)
            return node.val

    def put(self, key: int, value: int) -> None:
        with self._lock:
            if key in self.map:
                node = self.map[key]
                node.val = value
                self._remove(node)
                self._add_to_head(node)
                return
            if len(self.map) >= self.capacity:
                lru = self.tail.prev
                assert lru is not None and lru is not self.head
                self._remove(lru)
                del self.map[lru.key]
            node = _Node(key, value)
            self._add_to_head(node)
            self.map[key] = node
```

**追问点：**

- 高并发下全局一把 `RLock` 会成为锁竞争瓶颈，怎么优化？ → **分段锁（Sharded LRU）**：按 `hash(key) % num_shards` 拆成 16 或 32 个独立子 LRU，每个分片独立持锁，将锁竞争降低为原来的 $1/N$。
- LRU 在什么场景下会失效（缓存污染）？怎么升级？ → 批量全表扫描或爬虫突发访问大量只读一次的冷数据，会把真正的热点数据全挤出去。工程中升级为 **LRU-K（如 LRU-2，访问两次才进热点队列）** 或 **LFU / W-TinyLFU（Caffeine 核心算法）**。
- `_Node` 类里写 `__slots__` 有什么作用？ → 省去每个节点实例的 `__dict__` 动态属性字典，在大容量缓存下可节省约 40%~50% 内存并略微加速属性访问。

---

### ★ 19. 手写带过期时间的 TTL 缓存（惰性清理 + 定期/容量淘汰）

**答案要点：**

- **核心结论**：真实业务中的本地缓存不能无限期存活（配置会变更、Token 会过期），必须在 LRU 基础上引入 **TTL（Time To Live）过期机制**。
- **三大设计要点（对标 Redis 过期淘汰策略）**：
  1. **单调时钟 `time.monotonic()`**：计算过期绝对**不要用 `time.time()`**！因为服务器 NTP 对时或人工改系统时间会导致 `time.time()` 回拨或跳变，从而让缓存永不过期或瞬间全灭；`time.monotonic()` 严格单调递增，不受系统时钟调整影响。
  2. **惰性删除（Lazy Expiration）**：在 `get(key)` 时检查 `now >= expire_at`，若已过期立刻删除并返回 `None`，零额外后台开销。
  3. **定期主动清理 + 容量淘汰**：如果大量过期 key 再也没被访问过，单靠惰性删除会造成内存泄漏！因此结合：① 写入超容时**优先清理已过期 key**（利用小顶堆按 `expire_at` 快速淘汰，或局部扫描），仍超容再按 LRU 淘汰；② 可选后台清理方法 `purge_expired()` 定期触发。
- **复杂度**：`get` 均摊 $O(1)$；`put` 结合最小堆维护过期索引为 $O(\log n)$（或普通扫描/惰性版均摊 $O(1)$）。

**代码：**

```python
from collections import OrderedDict
import heapq
import threading
import time
from typing import Any


class TTLCache:
    """
    线程安全 TTL + LRU 缓存：
    - time.monotonic() 防系统时间回拨
    - 惰性删除 + 最小堆加速过期清理 + 超容 LRU 兜底
    """

    def __init__(self, maxsize: int = 1024, default_ttl: float = 60.0) -> None:
        if maxsize <= 0 or default_ttl <= 0:
            raise ValueError("maxsize and default_ttl must be > 0")
        self._maxsize = maxsize
        self._default_ttl = default_ttl
        # key -> (value, expire_at, version)
        self._data: OrderedDict[str, tuple[Any, float, int]] = OrderedDict()
        # 最小堆存 (expire_at, key, version)，用 version 过滤已被更新/删除的旧堆项
        self._expire_heap: list[tuple[float, str, int]] = []
        self._version = 0
        self._lock = threading.RLock()

    def _evict_expired(self, now: float, limit: int = 64) -> None:
        """从最小堆弹出已过期项（限制单次数量防止长尾抖动）"""
        cleaned = 0
        while self._expire_heap and cleaned < limit:
            expire_at, key, ver = self._expire_heap[0]
            if expire_at > now:
                break
            heapq.heappop(self._expire_heap)
            entry = self._data.get(key)
            # 仅当版本号匹配时才删除，避免误删已续期的新值
            if entry is not None and entry[2] == ver:
                del self._data[key]
                cleaned += 1

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return default
            value, expire_at, _ = entry
            if time.monotonic() >= expire_at:
                del self._data[key]
                return default
            self._data.move_to_end(key)
            return value

    def set(self, key: str, value: Any, ttl: float | None = None) -> None:
        ttl_val = self._default_ttl if ttl is None else ttl
        if ttl_val <= 0:
            self.delete(key)
            return

        now = time.monotonic()
        expire_at = now + ttl_val

        with self._lock:
            self._evict_expired(now)
            self._version += 1
            ver = self._version
            self._data[key] = (value, expire_at, ver)
            self._data.move_to_end(key)
            heapq.heappush(self._expire_heap, (expire_at, key, ver))

            # 若仍超出容量，按 LRU 淘汰最久未使用的 key
            while len(self._data) > self._maxsize:
                self._data.popitem(last=False)

    def delete(self, key: str) -> None:
        with self._lock:
            self._data.pop(key, None)

    def purge_expired(self) -> int:
        """供定时任务调用的全量清理接口"""
        now = time.monotonic()
        removed = 0
        with self._lock:
            while self._expire_heap and self._expire_heap[0][0] <= now:
                _, key, ver = heapq.heappop(self._expire_heap)
                entry = self._data.get(key)
                if entry is not None and entry[2] == ver:
                    del self._data[key]
                    removed += 1
        return removed
```

**追问点：**

- 如果某个热点 key 被频繁 `set` 覆盖续期，`_expire_heap` 里积累了很多旧版本号的垃圾项怎么办？ → 在堆长度超过 `2 * maxsize`（例如 `len(self._expire_heap) > self._maxsize * 4`）时触发一次堆重建（compaction），只保留 `_data` 中当前有效项并 `heapq.heapify`，均摊开销极低。
- 生产中如何防止大批 key 在同一秒同时过期引发缓存雪崩？ → 在 `ttl` 上叠加一个随机抖动（Jitter），例如 `ttl * random.uniform(0.9, 1.1)`，把过期时间打散。
- 生产中 Python 推荐直接用什么成熟库做本地 TTL 缓存？ → 同步场景用 `cachetools.TTLCache`（配合 `RLock`）；高并发多进程（如 Uvicorn 多 Worker）需要跨进程共享一致性时应下沉到 **Redis**，或采用「本地短 TTL L1 + Redis L2」两级缓存。

---

### ★ 20. 手写令牌桶（Token Bucket）限流器（线程安全版 + 异步版）

**答案要点：**

- **核心结论**：令牌桶是后端网关与 API 限流的工业标准算法——既能保证**长期平均速率不超过 `rate`（QPS）**，又允许应对**一定程度的突发流量（`capacity` 桶容量）**，且采用**惰性按需补发（Lazy Refill）**，完全不需要起后台定时器线程！
- **惰性补发公式**：
  - 记录上次补充时间戳 `last_refill` 和当前令牌数 `tokens`（初始满桶 `capacity`）。
  - 每次请求到来，计算 `elapsed = now - last_refill`，补充令牌 `tokens = min(capacity, tokens + elapsed * rate)`，更新 `last_refill = now`。
  - 若 `tokens >= needed`，扣减并返回允许；否则计算需要等待的时间 `wait_time = (needed - tokens) / rate`（非阻塞模式直接拒绝，阻塞/异步模式 `sleep(wait_time)`）。
- **四大限流算法速览对比**：
  - **固定窗口**：实现最简单，但存在临界点 2 倍突发毛刺。
  - **滑动窗口**：把窗口切细分片或用 Redis ZSET 记录时间戳，平滑无临界毛刺，内存略高。
  - **漏桶**：恒定速率流出，彻底削峰但**不允许突发**。
  - **令牌桶**：允许不超过桶容量的突发 + 长期限速，空间 $O(1)$，最契合 API / LLM 调用限流。
- **异步版关键避坑**：在 `asyncio` 中绝对**不要把 `await asyncio.sleep(wait_time)` 写在 `async with self._lock:` 内部**！否则会霸占锁导致其他协程无法检查状态甚至排队串行化；应该采用“预扣/预约制”或在锁内算出等待时间后**释放锁再 sleep**。

**代码：**

```python
import asyncio
import threading
import time


class TokenBucket:
    """线程安全同步令牌桶（惰性补充，O(1) 时间与空间）"""

    def __init__(self, rate: float, capacity: float) -> None:
        if rate <= 0 or capacity <= 0:
            raise ValueError("rate and capacity must be > 0")
        self.rate = rate            # 每秒生成令牌数 (tokens/s)
        self.capacity = capacity    # 桶最大容量（允许的最大突发量）
        self._tokens = capacity
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def _refill(self, now: float) -> None:
        elapsed = now - self._last_refill
        if elapsed > 0:
            self._tokens = min(self.capacity, self._tokens + elapsed * self.rate)
            self._last_refill = now

    def allow(self, tokens: float = 1.0) -> bool:
        """非阻塞尝试获取令牌，常用于 HTTP 429 快速失败"""
        if tokens > self.capacity:
            return False
        with self._lock:
            self._refill(time.monotonic())
            if self._tokens >= tokens:
                self._tokens -= tokens
                return True
            return False


class AsyncTokenBucket:
    """异步协程版令牌桶（支持阻塞等待限速，适用于 FastAPI / LLM 外部 API 调用）"""

    def __init__(self, rate: float, capacity: float) -> None:
        if rate <= 0 or capacity <= 0:
            raise ValueError("rate and capacity must be > 0")
        self.rate = rate
        self.capacity = capacity
        self._tokens = capacity
        self._last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self, tokens: float = 1.0) -> None:
        """等待直到成功获取 tokens 个令牌（锁外 sleep，避免阻塞锁）"""
        if tokens > self.capacity:
            raise ValueError("requested tokens exceed bucket capacity")

        while True:
            async with self._lock:
                now = time.monotonic()
                elapsed = now - self._last_refill
                if elapsed > 0:
                    self._tokens = min(self.capacity, self._tokens + elapsed * self.rate)
                    self._last_refill = now

                if self._tokens >= tokens:
                    self._tokens -= tokens
                    return

                wait_seconds = (tokens - self._tokens) / self.rate

            # 关键：在释放锁之后再异步休眠，不堵塞其他协程
            await asyncio.sleep(wait_seconds)
```

**追问点：**

- 多机集群 / 多 Uvicorn Worker 部署下，内存令牌桶只能限单进程，怎么做**分布式令牌桶**？ → 把 `tokens` 和 `last_refill` 存入 Redis Hash，用 **Redis Lua 脚本**在一个原子操作内完成“读取 -> 计算时间差补充 -> 判断并扣减 -> 写回并续期 TTL”，避免竞态条件。
- 为什么高并发下 `AsyncTokenBucket` 锁外 `sleep` 后还要用 `while True` 重新抢令牌？ → 因为醒来时可能有另一个刚到达的协程抢先拿走了刚生成的令牌（非公平竞争）；如果要严格 FIFO 公平排队，可以在锁内直接**允许 `_tokens` 减成负数（透支预约）**并按透支量计算精确 `wait_seconds`，释放锁后 `await asyncio.sleep(wait_seconds)` 即可直接放行，完全消除惊群重试！

---

### ★ 21. 手写异步并发控制池（asyncio.Semaphore + 指数退避重试 + 结果保序）

**答案要点：**

- **核心结论**：在 Python FastAPI / AI Agent / 爬虫 / 批量微服务聚合场景中，直接 `asyncio.gather(*[fetch(u) for u in 10000_urls])` 会瞬间打爆下游服务、触发限流或耗尽本地文件描述符（Too many open files）。面试极高频要求手写一个具备**并发上限控制 + 指数退避重试 + 异常隔离 + 输出与输入严格保序**的异步批量执行器。
- **核心设计四要素**：
  1. **并发限流**：用 `asyncio.Semaphore(max_concurrency)` 控制同时在飞（in-flight）的协程数。
  2. **指数退避 + 随机抖动（Full Jitter）**：每次失败等待 `base_delay * (2 ** attempt) + random.uniform(0, 0.5)`，防止大量失败任务在同一毫秒同时重试造成**重试风暴**。
  3. **单任务超时保护**：用 `asyncio.wait_for(..., timeout=...)`（Python 3.11+ 也可用 `asyncio.timeout(...)`）防止单个慢接口永久占坑卡死整个并发池。
  4. **结果保序与异常隔离**：按原始列表下标收集结果（或借助 `asyncio.gather` 天然保序），单条任务彻底失败时封装为结果对象而不是让整个批次崩溃。
- **前端类比**：类似前端面试高频题 `asyncPool(limit, tasks)`（Promise 并发控制池），Python 用 `asyncio.Semaphore` + `TaskGroup` / `gather` 写起来比手写 Promise 队列更优雅且不容易漏掉边界取消逻辑。

**代码：**

```python
import asyncio
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
import random
from typing import Generic, TypeVar

T = TypeVar("T")
R = TypeVar("R")


@dataclass
class TaskResult(Generic[R]):
    index: int
    ok: bool
    value: R | None = None
    error: Exception | None = None


async def run_async_pool(
    items: Sequence[T],
    worker: Callable[[T], Awaitable[R]],
    *,
    max_concurrency: int = 10,
    max_retries: int = 3,
    base_delay: float = 0.5,
    timeout: float = 10.0,
) -> list[TaskResult[R]]:
    """
    异步并发控制池：
    - Semaphore 控制最大并发
    - 单次调用超时保护 (asyncio.timeout, Python 3.11+)
    - 指数退避 + Jitter 抖动重试
    - 异常隔离 & 输出顺序与输入 items 严格一致
    """
    semaphore = asyncio.Semaphore(max_concurrency)
    results: list[TaskResult[R] | None] = [None] * len(items)

    async def _execute_one(idx: int, item: T) -> None:
        last_exc: Exception | None = None
        for attempt in range(max_retries + 1):
            try:
                async with semaphore:
                    async with asyncio.timeout(timeout):
                        val = await worker(item)
                results[idx] = TaskResult(index=idx, ok=True, value=val)
                return
            except asyncio.CancelledError:
                # 绝对不能吞掉 CancelledError，必须向上传播以支持优雅取消
                raise
            except Exception as exc:
                last_exc = exc
                if attempt == max_retries:
                    break
                # 关键：在释放 semaphore 之后再退避休眠，不占用并发槽位
                delay = base_delay * (2 ** attempt) + random.uniform(0, base_delay)
                await asyncio.sleep(delay)

        results[idx] = TaskResult(index=idx, ok=False, error=last_exc)

    # Python 3.11+ TaskGroup 具备结构化并发优势；此处每个子任务已捕获业务异常
    async with asyncio.TaskGroup() as tg:
        for i, item in enumerate(items):
            tg.create_task(_execute_one(i, item))

    return [r for r in results if r is not None]
```

**追问点：**

- 为什么 `await asyncio.sleep(delay)` 要放在 `async with semaphore:` 代码块**外面**？ → 如果在持有信号量期间休眠，这个失败正在等待重试的任务会白白占着并发名额，导致真正能执行的任务被饿死，整体吞吐骤降！
- 如果输入 `items` 有 **100 万条**，直接给每条都 `tg.create_task()` 会出什么问题？怎么改？ → 同时创建 100 万个协程对象和 Task 会瞬间吃光内存（OOM）。超大规模任务应改用**生产者-消费者模型**：创建固定 `max_concurrency` 个常驻 Worker 协程，从有界队列 `asyncio.Queue(maxsize=max_concurrency * 2)` 拉取任务，内存恒定 $O(\text{max\_concurrency})$！
- 为什么代码中显式写了 `except asyncio.CancelledError: raise`？ → 在 Python 3.8+ 中 `CancelledError` 继承自 `BaseException`（不是 `Exception`），虽然 `except Exception` 不会误捕它，但显式放行是资深 Python 工程师防范后续误改 `except BaseException` 破坏任务取消机制的最佳实践。

---

### ★ 22. 手写通用重试装饰器（同时兼容同步函数与 async def 协程函数）

**答案要点：**

- **核心结论**：装饰器是 Python 面试必考语言特性，而现代 FastAPI 后端同时存在同步函数（如工具函数、同步 SDK）和异步协程（`async def` 调外部接口/大模型），面试官极爱让你手写一个**带参数、保留原函数元信息、同时兼容同步和异步、支持指定异常类型与指数退避**的通用 `@retry` 装饰器。
- **五个得分关键点**：
  1. **三层嵌套结构**：外层接收装饰器配置参数 -> 中层接收被装饰函数 `func` -> 内层包装执行逻辑。
  2. **`@functools.wraps(func)`**：保留原函数的 `__name__`、`__doc__`、`__annotations__` 和签名，否则 FastAPI 依赖注入/路由文档或日志追踪全会变成 `wrapper`！
  3. **同步/异步自动分流**：用 `inspect.iscoroutinefunction(func)` 在**装饰期（而非每次调用期）**一次性判断返回 `async_wrapper` 还是 `sync_wrapper`，零运行时判断开销。
  4. **精确捕获异常**：只重试指定的瞬态异常（如 `(TimeoutError, ConnectionError)`），不要盲目重试 `ValueError`/`KeyError` 这类逻辑错误（重试一万次也不会成功）。
  5. **防误用校验**：同步路径用 `time.sleep`，异步路径必须用 `await asyncio.sleep`，绝不能在协程里用 `time.sleep` 卡死事件循环。

**代码：**

```python
import asyncio
from collections.abc import Callable
from functools import wraps
import inspect
import random
import time
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


def retry(
    *,
    max_attempts: int = 3,
    base_delay: float = 0.5,
    backoff: float = 2.0,
    jitter: float = 0.2,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
    on_retry: Callable[[int, BaseException, float], None] | None = None,
) -> Callable[[F], F]:
    """
    通用指数退避重试装饰器：自动适配 sync 函数与 async def 协程函数
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    def _calc_delay(attempt: int) -> float:
        delay = base_delay * (backoff ** (attempt - 1))
        if jitter > 0:
            delay += random.uniform(0, jitter * delay)
        return delay

    def decorator(func: F) -> F:
        if inspect.iscoroutinefunction(func):
            @wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                for attempt in range(1, max_attempts + 1):
                    try:
                        return await func(*args, **kwargs)
                    except asyncio.CancelledError:
                        raise
                    except exceptions as exc:
                        if attempt == max_attempts:
                            raise
                        delay = _calc_delay(attempt)
                        if on_retry is not None:
                            on_retry(attempt, exc, delay)
                        await asyncio.sleep(delay)

            return async_wrapper  # type: ignore[return-value]

        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    if attempt == max_attempts:
                        raise
                    delay = _calc_delay(attempt)
                    if on_retry is not None:
                        on_retry(attempt, exc, delay)
                    time.sleep(delay)

        return sync_wrapper  # type: ignore[return-value]

    return decorator
```

**追问点：**

- 如果某个函数不是 `async def`，但它内部返回了一个协程对象（或者被别的装饰器包过、或者是 `functools.partial`），`inspect.iscoroutinefunction` 能识别吗？ → 若前面装饰器正确用了 `@wraps(func)`（保留 `__wrapped__`），Python 3.11+ 的 `inspect.iscoroutinefunction` 会自动解包识别（也能识别 `partial` 包装的协程）；如果是普通同步函数动态返回 `Awaitable`，则需要在调用后通过 `inspect.isawaitable(res)` 处理。
- 业务接口加重试装饰器之前，必须确认的前提是什么？ → **幂等性（Idempotency）**！查询（GET）和带幂等键的更新可以安全重试；非幂等的扣款/创建订单接口如果贸然重试（比如服务端其实已执行成功但回包超时），会导致重复扣款或双倍下单。
- 生产中 Python 最常用的成熟重试库是什么？ → **`tenacity`**（支持同步/异步、自定义停止条件、按返回值重试、指数抖动和丰富回调，FastAPI/LLM 项目标配）。

---

### 23. 手写大日志文件 Top K 高频 IP/URL 流式统计（生成器 + heapq 防 OOM）

**答案要点：**

- **核心结论**：面对几十 GB 甚至 TB 级的 Nginx/网关日志，直接 `f.readlines()` 或把所有日志塞进 `list` 会瞬间触发容器 OOM（Exit Code 137）。后端标准解法是**分两层控制内存**：
  1. **读取层（文件流式迭代）**：Python 文件对象本身是惰性迭代器（配合生成器逐行解析），读取内存恒定 $O(1)$。
  2. **排序层（大小为 K 的小顶堆）**：统计完频次后，不要对全量 $M$ 个唯一 IP 做 $O(M \log M)$ 排序，而是用 `heapq.nlargest(k, ...)` 或手写大小为 $K$ 的小顶堆，时间 $O(M \log K)$，堆空间仅 $O(K)$。
- **进阶面试必考：如果连“唯一 URL/IP 的哈希表”都装不下内存怎么办？（如 100GB 日志、内存只有 1GB）**：
  - **标准大厂答法 — Hash 分片（External Map-Reduce 思想）**：
    1. 第一遍流式读取大文件，按 `hash(ip) % 100` 将每条 IP 路由写入 100 个临时小文件（相同 IP 必定落入同一个分片！）。
    2. 逐个读取每个小文件（约 1GB 级别），用字典精确统计该分片的频次，并用大小为 $K$ 的小顶堆保留该分片的 Top K，处理完立刻释放字典内存。
    3. 最后将 100 个分片产出的 $100 \times K$ 条候选记录汇总，再求一次全局 Top K，内存全程可控且结果 **100% 精确**！

**代码：**

```python
from collections import Counter
from collections.abc import Iterator
import heapq
from pathlib import Path
import re

# 匹配 Nginx 日志行首 IP 的预编译正则
_IP_PATTERN = re.compile(r"^(\d{1,3}(?:\.\d{1,3}){3})\b")


def iter_ips(log_path: str | Path) -> Iterator[str]:
    """惰性生成器：逐行流式提取 IP，内存恒定 O(1)"""
    with open(log_path, mode="r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            match = _IP_PATTERN.match(line)
            if match:
                yield match.group(1)


def top_k_ips(log_path: str | Path, k: int) -> list[tuple[str, int]]:
    """
    流式统计大日志 Top K 高频 IP：
    - 计数阶段：O(N) 时间，O(U) 空间（U 为去重 IP 数）
    - 选 Top K：维护大小为 K 的小顶堆，O(U log K) 时间，O(K) 额外空间
    """
    if k <= 0:
        return []

    counts: Counter[str] = Counter()
    for ip in iter_ips(log_path):
        counts[ip] += 1

    # 手写大小为 K 的小顶堆（等价于 heapq.nlargest(k, counts.items(), key=...)）
    min_heap: list[tuple[int, str]] = []
    for ip, freq in counts.items():
        if len(min_heap) < k:
            heapq.heappush(min_heap, (freq, ip))
        elif freq > min_heap[0][0]:
            heapq.heapreplace(min_heap, (freq, ip))

    # 按频次降序输出 [(ip, freq), ...]
    return [(ip, freq) for freq, ip in sorted(min_heap, reverse=True)]
```

**追问点：**

- 在 Hash 分片方案中，为什么不能直接用 Python 内置的 `hash(ip)` 做跨进程分片？ → Python 3 默认启用 `PYTHONHASHSEED` 随机哈希盐，每次启动进程的 `hash()` 结果不同；跨进程或可复现分片必须使用确定性哈希（如 `zlib.crc32` 或 `hashlib.blake2b`）。
- 如果只需要**近似** Top K（允许极小误差），但要求极低固定内存并支持实时流式查询，用什么数据结构？ → **Count-Min Sketch（频率估算草图） + 大小为 K 的小顶堆**，只需几 MB 固定二维计数器数组即可实时追踪海量流数据的重击者（Heavy Hitters）。

---

### 24. 手写简化版布隆过滤器（位数组 + 多哈希函数）

**答案要点：**

- **核心结论**：布隆过滤器（Bloom Filter）是一种空间效率极高的**概率型数据结构**，底层是一个长度为 $m$ 的位数组（Bit Array）和 $k$ 个独立哈希函数。
- **核心特性（面试必背一句话）**：
  - **判断“不存在”时 100% 准确**（只要有任意一位是 0，元素绝对没插入过）。
  - **判断“存在”时有一定误判率（False Positive）**（可能被其他元素的哈希位恰好拼成全 1）。
  - **不支持标准删除**（把某位清 0 会误伤共享该位的其他元素）。
- **核心工程场景**：防止 Redis **缓存穿透**（把所有合法商品 ID 预热进布隆过滤器，非法随机 ID 直接拦截在缓存和 DB 之外）、分布式爬虫 URL 去重、黑名单快速拦截。
- **数学最优参数公式（加分项）**：
  - 给定预计元素数 $n$ 和容忍误判率 $p$：
    - 最优位数组大小：$m = -\frac{n \ln p}{(\ln 2)^2}$
    - 最优哈希函数个数：$k = \frac{m}{n} \ln 2$
  - **双哈希优化（Kirsch-Mitzenmacher 技巧）**：只需算 2 个哈希值 $h_1, h_2$，用 $g_i(x) = (h_1(x) + i \cdot h_2(x)) \bmod m$ 即可模拟 $k$ 个独立哈希函数，性能大幅提升！

**代码：**

```python
import hashlib
import math


class BloomFilter:
    """
    轻量级布隆过滤器：
    - 使用 bytearray 做位数组，比 list[bool] 节省约 8~64 倍内存
    - 采用 Kirsch-Mitzenmacher 双哈希法生成 k 个哈希槽位
    """

    def __init__(self, expected_items: int, false_positive_rate: float = 0.01) -> None:
        if expected_items <= 0 or not (0 < false_positive_rate < 1):
            raise ValueError("Invalid expected_items or false_positive_rate")

        # 计算最优位数 m 与哈希次数 k
        self.bit_size = max(
            8, int(-expected_items * math.log(false_positive_rate) / (math.log(2) ** 2))
        )
        self.hash_count = max(1, round((self.bit_size / expected_items) * math.log(2)))
        self._bits = bytearray((self.bit_size + 7) // 8)

    def _hashes(self, item: str) -> list[int]:
        digest = hashlib.blake2b(item.encode("utf-8"), digest_size=16).digest()
        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:], "big")
        return [(h1 + i * h2) % self.bit_size for i in range(self.hash_count)]

    def add(self, item: str) -> None:
        for pos in self._hashes(item):
            self._bits[pos >> 3] |= 1 << (pos & 7)

    def __contains__(self, item: str) -> bool:
        for pos in self._hashes(item):
            if not (self._bits[pos >> 3] & (1 << (pos & 7))):
                return False
        return True
```

**追问点：**

- 如果业务一定要支持“删除”操作（如商品下架），怎么改造布隆过滤器？ → 两种主流升级：① **计数布隆过滤器（Counting Bloom Filter）**：把每个 bit 扩成 4-bit 计数器，插入 `+1`、删除 `-1`（内存膨胀 4 倍）；② **布谷鸟过滤器（Cuckoo Filter）**：存短指纹支持高效删除，空间效率往往比计数布隆更高。
- 在分布式架构中，布隆过滤器怎么落地？ → 直接使用 **Redis Stack 的 `RedisBloom` 模块**（`BF.RESERVE / BF.ADD / BF.EXISTS`），或者用 Redis 原生 `Bitmap`（`SETBIT / GETBIT`）配合 Lua 脚本自行封装。

---

### 25. 手写任务依赖调度器与异步内存事件总线（Pub/Sub + DAG 调度）

**答案要点：**

这两道设计编码题在 Python 中高级后端（尤其是 AI Agent 工作流编排、FastAPI 领域事件解耦）面试中越来越高频，核心考察 **asyncio 并发编排、图拓扑调度、异常隔离与面向对象设计能力**：

1. **异步内存事件总线（Async Event Bus / Pub-Sub）**：
   - 支持 `subscribe(event, handler)`（兼容同步与异步回调）、`unsubscribe`、`publish(event, payload)`。
   - **关键工程细节**：① 发布时拷贝一份订阅者快照，防止回调内部取消订阅引发迭代报错；② 并发执行所有监听者并用 `return_exceptions=True` 做异常隔离，保证一个监听者报错不影响其他订阅者；③ 支持通配符或按需返回错误日志。
   - **前端类比**：相当于前端熟悉的 `EventEmitter` / `mitt`，但在后端需要额外处理 `async def` 协程并发与单听众崩溃隔离。
2. **异步 DAG 任务依赖调度器**：
   - 将前面第 13 题的 **Kahn 拓扑排序**与 `asyncio` 结合：所有前置依赖都完成（入度归 0）的任务**立即并行发射**，任一任务完成后即时扣减下游入度并立刻拉起新就绪的任务（比“按层 `gather` 等待整层最慢任务”吞吐更高！）。
   - 开始调度前先检查是否有环，发现循环依赖直接抛异常拒绝执行。

**代码：**

```python
import asyncio
from collections import defaultdict
from collections.abc import Awaitable, Callable
import inspect
from typing import Any

Handler = Callable[[Any], Any | Awaitable[Any]]


class AsyncEventBus:
    """支持同步/异步混合回调 + 异常隔离的内存事件总线"""

    def __init__(self) -> None:
        self._subscribers: defaultdict[str, list[Handler]] = defaultdict(list)

    def subscribe(self, event: str, handler: Handler) -> None:
        if handler not in self._subscribers[event]:
            self._subscribers[event].append(handler)

    def unsubscribe(self, event: str, handler: Handler) -> None:
        handlers = self._subscribers.get(event)
        if handlers and handler in handlers:
            handlers.remove(handler)

    async def publish(self, event: str, payload: Any = None) -> list[Exception]:
        # 快照遍历，防止回调中修改订阅列表导致遍历异常
        handlers = list(self._subscribers.get(event, ()))
        if not handlers:
            return []

        async def _invoke(fn: Handler) -> None:
            if inspect.iscoroutinefunction(fn):
                await fn(payload)
            else:
                fn(payload)

        outcomes = await asyncio.gather(
            *(_invoke(h) for h in handlers), return_exceptions=True
        )
        return [err for err in outcomes if isinstance(err, Exception)]


class AsyncDAGScheduler:
    """异步 DAG 任务依赖调度器：环检测 + 就绪即并发执行"""

    def __init__(self) -> None:
        self._tasks: dict[str, Callable[[dict[str, Any]], Awaitable[Any]]] = {}
        self._deps: dict[str, set[str]] = {}

    def add_task(
        self,
        name: str,
        coro_fn: Callable[[dict[str, Any]], Awaitable[Any]],
        depends_on: list[str] | None = None,
    ) -> None:
        self._tasks[name] = coro_fn
        self._deps[name] = set(depends_on or ())

    async def run(self) -> dict[str, Any]:
        # 1. 构建正向图与入度表，校验依赖存在性
        downstream: defaultdict[str, list[str]] = defaultdict(list)
        indegree: dict[str, int] = {name: 0 for name in self._tasks}

        for name, deps in self._deps.items():
            for dep in deps:
                if dep not in self._tasks:
                    raise ValueError(f"Unknown dependency: {dep} for task {name}")
                downstream[dep].append(name)
                indegree[name] += 1

        # 2. 预检是否有环（模拟 Kahn 拓扑）
        sim_indegree = dict(indegree)
        ready = [n for n, d in sim_indegree.items() if d == 0]
        visited = 0
        while ready:
            curr = ready.pop()
            visited += 1
            for nxt in downstream[curr]:
                sim_indegree[nxt] -= 1
                if sim_indegree[nxt] == 0:
                    ready.append(nxt)
        if visited != len(self._tasks):
            raise ValueError("Cycle detected in task DAG")

        # 3. 动态事件驱动并发调度：前置一完成，下游立刻启动
        results: dict[str, Any] = {}
        running: set[asyncio.Task[tuple[str, Any]]] = set()

        def _launch(task_name: str) -> None:
            async def _runner() -> tuple[str, Any]:
                dep_results = {d: results[d] for d in self._deps[task_name]}
                return task_name, await self._tasks[task_name](dep_results)

            running.add(asyncio.create_task(_runner()))

        for name, deg in indegree.items():
            if deg == 0:
                _launch(name)

        while running:
            done, running = await asyncio.wait(
                running, return_when=asyncio.FIRST_COMPLETED
            )
            for finished in done:
                name, value = finished.result()  # 若子任务失败，此处抛出异常
                results[name] = value
                for nxt in downstream[name]:
                    indegree[nxt] -= 1
                    if indegree[nxt] == 0:
                        _launch(nxt)

        return results
```

**追问点：**

- `AsyncDAGScheduler` 中如果某个分支任务抛出异常，如何避免其他正在运行的任务变成孤儿任务泄漏？ → 在 `finished.result()` 捕获异常时，立刻遍历剩余 `running` 集合逐个 `task.cancel()` 并 `await asyncio.gather(*running, return_exceptions=True)` 完成清理后再重新抛出（或用 `asyncio.TaskGroup` 托管生命周期）。
- 内存事件总线（`AsyncEventBus`）与 Redis Pub/Sub、RabbitMQ/Kafka 在架构选型上如何界定？ → 进程内 `AsyncEventBus` 零网络延迟，适合**单体服务内部模块解耦**（如用户注册后同进程发审计日志/刷新本地缓存），缺点是**进程崩溃事件即丢失且不跨实例**；需要跨服务、持久化防丢、削峰填谷或失败重放时，必须升级到 RabbitMQ / Kafka / Redis Streams。

---

## 本模块速记清单

1. **标准库复杂度底线**：队列用 `deque`（$O(1)$）别用 `list.pop(0)`（$O(n)$）；优先队列 `heapq` 存不可比较对象必须加唯一序号 `(val, idx, obj)` 防 `TypeError`；`defaultdict` 查存在性必用 `in`。
2. **双指针与滑动窗口**：三数之和先排序再固定一位 + 双指针，注意和前一位去重；滑动窗口只适用于具备**单调性**的连续子串/子数组，含负数求和改用**前缀和 + 哈希**。
3. **链表与二叉树通用套路**：链表增删改头必加 `dummy` 哨兵；判环找入环口记牢 Floyd 推导 `a = (k-1)L + c`；Python 网格遍历优先迭代 BFS 防 1000 层递归爆栈。
4. **DAG 拓扑排序（Kahn 算法）**：建邻接表 + 入度表，入度为 0 入队，结果数 `< 节点数` 即有环，是任务调度与依赖解析的绝对核心。
5. **DP 与二分不变量**：0-1 背包内层**倒序**防复用，完全背包内层**正序**；LIS 用 `tails + bisect_left` 优化至 $O(n \log n)$；二分统一死守**左闭右开 `[left, right)`** 不变量，永不死循环。
6. **LRU 与 TTL 缓存**：手写 LRU 必用**哈希表 + 双向链表 + 哨兵**实现双 $O(1)$；TTL 过期必用 **`time.monotonic()`** 防时钟回拨，配合惰性删除 + 最小堆主动清理防内存泄漏。
7. **令牌桶限流器**：惰性按时间差补发实现 $O(1)$ 空间，允许可控突发；异步版务必在**释放锁之后再 `await asyncio.sleep`**，分布式场景下沉 Redis + Lua 脚本保证原子性。
8. **异步并发池与重试装饰器**：`Semaphore` 限并发且重试休眠必须在信号量外；`@wraps` 保留元信息、`inspect.iscoroutinefunction` 分流同步/异步、绝不吞 `CancelledError`、业务重试前提是**幂等**。
9. **海量日志 Top K 与布隆过滤器**：大文件防 OOM 用**生成器流式读 + 大小为 K 的小顶堆**（超内存再叠加 Hash 分片）；布隆过滤器说“不存在”100% 准，说“存在”有误判，不支持删除。
