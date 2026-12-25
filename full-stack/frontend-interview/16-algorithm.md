# 算法与数据结构

面向中高级前端工程师的高频算法面试题：涵盖哈希与双指针、栈与队列、链表、二叉树与图、动态规划与回溯、排序与二分以及前端高频业务算法。

## 目录

**一、哈希与双指针**
- ★ 1. 两数之和（Two Sum）
- ★ 2. 三数之和（3Sum）
- 3. 合并两个有序数组（Merge Sorted Array）
- ★ 4. 无重复字符的最长子串（滑动窗口）
- 5. 盛最多水的容器（Container With Most Water）

**二、栈与队列**
- ★ 6. 有效的括号（Valid Parentheses）
- 7. 用两个栈实现队列 & 最小栈

**三、链表**
- ★ 8. 反转链表（迭代 + 递归）
- ★ 9. 环形链表与入环节点（快慢指针）
- 10. 合并两个有序链表
- ★ 11. LRU 缓存（双向链表 + 哈希表 / Map 解法）

**四、二叉树与图**
- 12. 二叉树前/中/后序遍历（递归 + 迭代统一思路）
- ★ 13. 二叉树层序遍历（BFS）
- 14. 二叉树最大深度
- 15. 翻转二叉树
- 16. 对称二叉树
- 17. 岛屿数量（DFS / BFS）

**五、动态规划与回溯**
- 18. 爬楼梯
- ★ 19. 最大子数组和（Kadane 算法）
- 20. 买卖股票的最佳时机
- ★ 21. 最长递增子序列（LIS，附 O(n log n) 二分贪心优化）
- 22. 全排列（回溯）

**六、排序、二分与前端业务高频**
- ★ 23. 二分查找（基础版 + 左右边界）
- 24. 快速排序与归并排序（对比稳定性与复杂度）
- ★ 25. 扁平数组转树（O(n) Map 解法）
- 26. 版本号比较
- 27. 大数相加与千分位格式化

---

## 一、哈希与双指针

### ★ 1. 两数之和（Two Sum）

**答案要点：**
1. **题意**：给定整数数组 `nums` 和目标值 `target`，找出和为 `target` 的两个元素下标（假设恰好有一个解，不能重复使用同一元素）。
2. **核心思路**：用哈希表（`Map`）做**空间换时间**。遍历数组时，对当前元素 `nums[i]` 计算补数 `need = target - nums[i]`；若 `need` 已在 `Map` 中，直接返回 `[map.get(need), i]`；否则存入 `map.set(nums[i], i)`。
3. **一次遍历即可**：边查边存天然避免“同一元素匹配自己”的问题。
4. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(n)`（相比暴力双重循环的 `O(n²)` 大幅优化）。

**代码：**
```js
function twoSum(nums, target) {
  const map = new Map();
  for (let i = 0; i < nums.length; i++) {
    const need = target - nums[i];
    if (map.has(need)) return [map.get(need), i];
    map.set(nums[i], i);
  }
  return [];
}
```

**追问点：**
- 如果数组已经有序呢？→ 用左右双指针，时间 `O(n)`，空间降为 `O(1)`（即 Two Sum II）
- 如果存在多组解且要求返回不重复的值对？→ 排序 + 双指针，命中后跳过相同元素

---

### ★ 2. 三数之和（3Sum）

**答案要点：**
1. **题意**：给定整数数组 `nums`，找出所有和为 `0` 且**不重复**的三元组 `[nums[i], nums[j], nums[k]]`。
2. **核心思路（排序 + 双指针）**：
   - 先将数组升序排序，便于使用双指针和跳过重复值；
   - 外层固定第一个数 `nums[i]`（若 `nums[i] > 0` 直接提前终止，因为后面都大于 0）；
   - 内层在 `[i + 1, n - 1]` 区间用左右指针 `left`、`right` 夹逼：和小于 0 则 `left++`，大于 0 则 `right--`，等于 0 则记录答案；
   - **去重关键（高频易错点）**：外层 `i > 0 && nums[i] === nums[i - 1]` 跳过；内层命中后同样跳过相邻重复的 `left` 和 `right`。
3. **复杂度**：时间复杂度 `O(n²)`（排序 `O(n log n)` + 外层循环 × 内层双指针），空间复杂度 `O(log n)` ~ `O(n)`（取决于排序实现，不计结果数组）。

**代码：**
```js
function threeSum(nums) {
  const res = [];
  nums.sort((a, b) => a - b);

  for (let i = 0; i < nums.length - 2; i++) {
    if (nums[i] > 0) break; // 剪枝：最小值已大于 0
    if (i > 0 && nums[i] === nums[i - 1]) continue; // 外层去重

    let left = i + 1;
    let right = nums.length - 1;
    while (left < right) {
      const sum = nums[i] + nums[left] + nums[right];
      if (sum === 0) {
        res.push([nums[i], nums[left], nums[right]]);
        while (left < right && nums[left] === nums[left + 1]) left++;
        while (left < right && nums[right] === nums[right - 1]) right--;
        left++;
        right--;
      } else if (sum < 0) {
        left++;
      } else {
        right--;
      }
    }
  }
  return res;
}
```

**追问点：**
- 为什么外层去重是 `nums[i] === nums[i - 1]` 而不是 `nums[i] === nums[i + 1]`？→ 后者会漏掉 `[-1, -1, 2]` 这类合法解；前者是“用过第一个再跳过后面相同的”
- 如何扩展到四数之和 / K 数之和？→ 递归降维：外层固定一个数并剪枝去重，递归到 `k === 2` 时用双指针，时间 `O(n^(k-1))`

---

### 3. 合并两个有序数组（Merge Sorted Array）

**答案要点：**
1. **题意**：两个非递减数组 `nums1`（有效长度 `m`，总长度 `m + n`，末尾补 0）和 `nums2`（长度 `n`），要求**原地**把 `nums2` 合并进 `nums1` 并保持有序。
2. **核心思路（逆向双指针）**：
   - 从前往后合并会覆盖 `nums1` 未比较的元素，需要额外空间；
   - **从后往前填**：指针 `i = m - 1`、`j = n - 1`、`k = m + n - 1`，每次取 `nums1[i]` 和 `nums2[j]` 中较大者放到 `nums1[k]`；
   - 只需循环到 `j >= 0`：若 `nums2` 先耗尽，`nums1` 剩余元素已在正确位置；若 `nums1` 先耗尽，把 `nums2` 剩余元素拷贝到前面即可。
3. **复杂度**：时间复杂度 `O(m + n)`，空间复杂度 `O(1)`。

**代码：**
```js
function merge(nums1, m, nums2, n) {
  let i = m - 1;
  let j = n - 1;
  let k = m + n - 1;

  while (j >= 0) {
    if (i >= 0 && nums1[i] > nums2[j]) {
      nums1[k--] = nums1[i--];
    } else {
      nums1[k--] = nums2[j--];
    }
  }
}
```

**追问点：**
- 为什么只判断 `while (j >= 0)` 就够了？→ 当 `j < 0` 时说明 `nums2` 已全部合并，`nums1[0..i]` 本身就有序且无需移动
- 合并 K 个有序数组怎么做？→ 最小堆（优先队列）或分治两两归并，时间 `O(N log K)`（N 为总元素数）

---

### ★ 4. 无重复字符的最长子串（滑动窗口）

**答案要点：**
1. **题意**：给定字符串 `s`，找出不含重复字符的**最长连续子串**的长度。
2. **核心思路（滑动窗口 + 哈希表）**：
   - 维护窗口 `[left, right]`，保证窗口内字符互不重复；用 `Map` 记录每个字符**最新一次出现的下标**；
   - 右指针 `right` 不断向右扩展：若当前字符 `ch` 已在 `Map` 中且上次位置 `>= left`（在当前窗口内），直接把 `left` 跳到 `map.get(ch) + 1`；
   - 更新 `map.set(ch, right)`，并更新最大长度 `maxLen = Math.max(maxLen, right - left + 1)`。
3. **易错点**：必须判断 `map.get(ch) >= left`，否则遇到窗口外的旧记录会让 `left` 倒退。
4. **复杂度**：时间复杂度 `O(n)`（每个字符最多被访问一次），空间复杂度 `O(min(n, |Σ|))`（字符集大小）。

**代码：**
```js
function lengthOfLongestSubstring(s) {
  const lastIndex = new Map();
  let left = 0;
  let maxLen = 0;

  for (let right = 0; right < s.length; right++) {
    const ch = s[right];
    if (lastIndex.has(ch) && lastIndex.get(ch) >= left) {
      left = lastIndex.get(ch) + 1;
    }
    lastIndex.set(ch, right);
    maxLen = Math.max(maxLen, right - left + 1);
  }
  return maxLen;
}
```

**追问点：**
- 如果要返回最长子串本身而不是长度？→ 更新 `maxLen` 时同步记录 `start = left`，最后 `s.slice(start, start + maxLen)`
- 滑动窗口类题目通用模板？→ 右指针扩张纳入新元素 → 触发条件时左指针收缩直到满足约束 → 在合法时机更新答案（如“最小覆盖子串”、“找到字符串中所有字母异位词”）

---

### 5. 盛最多水的容器（Container With Most Water）

**答案要点：**
1. **题意**：给定整数数组 `height`，第 `i` 条垂线端点为 `(i, 0)` 和 `(i, height[i])`，任选两条线与 x 轴构成容器，求最大储水量。
2. **核心思路（对撞双指针 + 贪心）**：
   - 容积公式：`area = Math.min(height[left], height[right]) * (right - left)`；
   - 初始取最宽位置 `left = 0, right = n - 1`；
   - **每次移动较短的那一侧指针**：因为宽度在减小，若移动长板，新高度不可能超过原短板，面积必然变小；只有移动短板才可能遇到更高的线，从而获得更大面积。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(1)`。

**代码：**
```js
function maxArea(height) {
  let left = 0;
  let right = height.length - 1;
  let max = 0;

  while (left < right) {
    const h = Math.min(height[left], height[right]);
    max = Math.max(max, h * (right - left));
    if (height[left] < height[right]) left++;
    else right--;
  }
  return max;
}
```

**追问点：**
- 这题和“接雨水（Trapping Rain Water）”有什么区别？→ 本题只选两条线、中间的线忽略；接雨水是累加每个柱子上方能接的水，用双指针维护 `leftMax`/`rightMax` 或单调栈，时间也是 `O(n)`

---

## 二、栈与队列

### ★ 6. 有效的括号（Valid Parentheses）

**答案要点：**
1. **题意**：判断只包含 `'('`、`')'`、`'{'`、`'}'`、`'['`、`']'` 的字符串是否有效（左括号必须以相同类型且正确顺序闭合）。
2. **核心思路（栈匹配）**：
   - 长度为奇数可直接剪枝返回 `false`；
   - 遍历字符串：遇到左括号入栈；遇到右括号时，检查栈顶是否是对应的左括号，不匹配或栈空则立即返回 `false`；
   - 遍历结束时必须**栈为空**才有效（防止有多余未闭合左括号）。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(n)`。

**代码：**
```js
function isValid(s) {
  if (s.length % 2 === 1) return false;
  const pairs = { ')': '(', ']': '[', '}': '{' };
  const stack = [];

  for (const ch of s) {
    if (pairs[ch]) {
      if (stack.pop() !== pairs[ch]) return false;
    } else {
      stack.push(ch);
    }
  }
  return stack.length === 0;
}
```

**追问点：**
- 扩展到前端实际场景？→ HTML 标签闭合校验、模板编译器 AST 解析（Vue 模板 parser）、表达式求值都基于同类栈思想
- 最长有效括号子串（Hard）怎么做？→ 栈底存“最后一个未匹配的右括号下标”（初始压入 `-1`），遇到匹配右括号时计算 `i - stack[stack.length - 1]`，或用 DP

---

### 7. 用两个栈实现队列 & 最小栈

**答案要点：**
1. **用两个栈实现队列（FIFO）**：
   - 维护 `inStack`（负责入队）和 `outStack`（负责出队）；
   - `push(x)` 直接压入 `inStack`；
   - `pop()` / `peek()` 时，若 `outStack` 为空，把 `inStack` 所有元素依次弹出压入 `outStack`（两次后进先出 = 先进先出）；否则直接操作 `outStack` 栈顶；
   - **复杂度**：每个元素最多入栈出栈各 2 次，均摊时间复杂度 `O(1)`，空间复杂度 `O(n)`。
2. **最小栈（Min Stack，支持 `O(1)` 获取最小值）**：
   - 维护辅助栈 `minStack`（或每个元素存 `[val, curMin]` 元组），入栈时同步压入 `Math.min(val, curMin)`，出栈时同步弹出；
   - **复杂度**：`push` / `pop` / `top` / `getMin` 均为 `O(1)` 时间，空间复杂度 `O(n)`。

**代码：**
```js
// 1. 用两个栈实现队列
class MyQueue {
  constructor() {
    this.inStack = [];
    this.outStack = [];
  }
  push(x) {
    this.inStack.push(x);
  }
  _transfer() {
    if (!this.outStack.length) {
      while (this.inStack.length) this.outStack.push(this.inStack.pop());
    }
  }
  pop() {
    this._transfer();
    return this.outStack.pop();
  }
  peek() {
    this._transfer();
    return this.outStack[this.outStack.length - 1];
  }
  empty() {
    return !this.inStack.length && !this.outStack.length;
  }
}

// 2. 最小栈
class MinStack {
  constructor() {
    this.stack = [];
    this.minStack = [];
  }
  push(val) {
    this.stack.push(val);
    const prevMin = this.minStack.length ? this.minStack[this.minStack.length - 1] : Infinity;
    this.minStack.push(Math.min(val, prevMin));
  }
  pop() {
    this.stack.pop();
    this.minStack.pop();
  }
  top() {
    return this.stack[this.stack.length - 1];
  }
  getMin() {
    return this.minStack[this.minStack.length - 1];
  }
}
```

**追问点：**
- 最小栈能否不用辅助栈实现 `O(1)` 空间？→ 可以，栈内存储与当前最小值的差值 `val - min`，但需注意数值溢出；面试优先写辅助栈版更清晰不易错
- 反过来用队列实现栈怎么写？→ 单队列：`push(x)` 后将前面 `size - 1` 个元素依次出队再重新入队，`push` 为 `O(n)`，`pop` 为 `O(1)`

---

## 三、链表

### ★ 8. 反转链表（迭代 + 递归）

**答案要点：**
1. **题意**：给定单链表头节点 `head`，反转链表并返回反转后的新头节点。
2. **迭代法（面试首选）**：
   - 维护 `prev = null` 和 `curr = head`；
   - 循环中先暂存 `next = curr.next`，再断链反转 `curr.next = prev`，然后双双前移 `prev = curr; curr = next`；循环结束返回 `prev`；
   - **复杂度**：时间 `O(n)`，空间 `O(1)`。
3. **递归法**：
   - 定义 `reverse(head)` 返回以 `head` 为头的链表反转后的新头节点；
   - 先递归反转 `head.next` 拿到 `newHead`，再让 `head.next.next = head` 并断开 `head.next = null`（防成环）；
   - **复杂度**：时间 `O(n)`，空间 `O(n)`（递归调用栈）。

**代码：**
```js
// 迭代版：O(n) 时间 / O(1) 空间
function reverseList(head) {
  let prev = null;
  let curr = head;
  while (curr) {
    const next = curr.next;
    curr.next = prev;
    prev = curr;
    curr = next;
  }
  return prev;
}

// 递归版：O(n) 时间 / O(n) 空间
function reverseListRec(head) {
  if (!head || !head.next) return head;
  const newHead = reverseListRec(head.next);
  head.next.next = head;
  head.next = null;
  return newHead;
}
```

**追问点：**
- 反转链表指定区间 `[left, right]`（Reverse Linked List II）怎么做？→ 用虚拟头节点 `dummy` 找到 `left - 1` 节点，采用**头插法**把区间节点依次插到 `pre` 后面，一次遍历完成
- K 个一组翻转链表？→ 先检查剩余节点是否够 K 个，够则翻转该段并递归/迭代连接下一段，不够保持原样

---

### ★ 9. 环形链表与入环节点（快慢指针）

**答案要点：**
1. **题意**：判断单链表是否有环（I）；若有环，返回入环的第一个节点（II）。
2. **核心思路（Floyd 判圈法 / 快慢指针）**：
   - **判环**：`slow` 每次走 1 步，`fast` 每次走 2 步；若 `fast` 走到 `null` 则无环；若有环，`fast` 必在环内追上 `slow`；
   - **找入环点**：设头节点到入环点距离为 `a`，入环点到相遇点距离为 `b`，相遇点绕回入环点距离为 `c`（环长 `b + c`）。相遇时 `fast` 路程是 `slow` 的 2 倍：`a + n(b + c) + b = 2(a + b)` ⇒ `a = c + (n - 1)(b + c)`；
   - 因此相遇后，令 `ptr = head`，`ptr` 与 `slow` **同步每次走 1 步**，两者再次相遇的节点就是入环点。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(1)`（相比用 `Set` 记录访问节点，省去 `O(n)` 空间）。

**代码：**
```js
// 判断是否有环
function hasCycle(head) {
  let slow = head;
  let fast = head;
  while (fast && fast.next) {
    slow = slow.next;
    fast = fast.next.next;
    if (slow === fast) return true;
  }
  return false;
}

// 找到入环点（无环返回 null）
function detectCycle(head) {
  let slow = head;
  let fast = head;
  while (fast && fast.next) {
    slow = slow.next;
    fast = fast.next.next;
    if (slow === fast) {
      let ptr = head;
      while (ptr !== slow) {
        ptr = ptr.next;
        slow = slow.next;
      }
      return ptr;
    }
  }
  return null;
}
```

**追问点：**
- 为什么 `fast` 每次走 2 步一定不会跳过 `slow`？→ 在环内 `fast` 相对 `slow` 的速度是每步缩短 1 个节点，距离每次减 1 必然降到 0
- 快慢指针还能解决哪些链表题？→ 找链表中点、找倒数第 K 个节点（前指针先走 K 步）、判断回文链表

---

### 10. 合并两个有序链表

**答案要点：**
1. **题意**：将两个升序单链表 `list1` 和 `list2` 合并为一个新的升序链表。
2. **核心思路（虚拟头节点 Dummy Node）**：
   - 创建哨兵节点 `dummy`，避免处理头节点为空的特判；
   - 维护尾指针 `curr = dummy`，每次比较 `list1.val` 与 `list2.val`，把较小节点接到 `curr.next`，同时推进对应指针；
   - 循环结束后直接把非空的剩余链表接到 `curr.next`，返回 `dummy.next`。
3. **复杂度**：时间复杂度 `O(m + n)`，空间复杂度 `O(1)`。

**代码：**
```js
function mergeTwoLists(list1, list2) {
  const dummy = { val: 0, next: null };
  let curr = dummy;

  while (list1 && list2) {
    if (list1.val <= list2.val) {
      curr.next = list1;
      list1 = list1.next;
    } else {
      curr.next = list2;
      list2 = list2.next;
    }
    curr = curr.next;
  }
  curr.next = list1 || list2;
  return dummy.next;
}
```

**追问点：**
- 递归写法如何实现？→ 比较头节点值，较小者的 `next` 指向递归合并结果，时间 `O(m + n)` 但空间 `O(m + n)`
- 合并 K 个升序链表？→ 分治法两两归并（类似归并排序）或小顶堆，时间 `O(N log K)`

---

### ★ 11. LRU 缓存（双向链表 + 哈希表 / Map 解法）

**答案要点：**
1. **题意**：实现固定容量的 LRU（Least Recently Used，最近最少使用）缓存，要求 `get(key)` 和 `put(key, value)` 均为 `O(1)` 时间复杂度；容量满时淘汰最久未使用的 key。
2. **核心思路（两种解法）**：
   - **标准数据结构解法（哈希表 + 双向链表）**：哈希表实现 `O(1)` 查找节点；双向链表维护访问顺序（头部最新、尾部最旧），支持 `O(1)` 删除任意节点和插到头部；配合虚拟 `head`/`tail` 哨兵消除边界判断。
   - **JS 语言特性解法（`Map`）**：ES6 `Map` 严格维护**插入顺序**，访问或更新时先 `delete` 再 `set` 即可移到末尾，淘汰时删除 `map.keys().next().value`（最旧键）。代码极简，面试建议先口述双向链表原理，再问面试官是否接受 `Map` 版或手写双向链表版（手写题也可对照 [01-javascript.md](./01-javascript.md)）。
3. **复杂度**：`get` / `put` 时间复杂度均为 `O(1)`，空间复杂度 `O(capacity)`。

**代码：**
```js
// 解法一：JS Map 版（简洁，利用 Map 保序特性）
class LRUCacheMap {
  constructor(capacity) {
    this.capacity = capacity;
    this.cache = new Map();
  }
  get(key) {
    if (!this.cache.has(key)) return -1;
    const val = this.cache.get(key);
    this.cache.delete(key);
    this.cache.set(key, val); // 刷新为最新
    return val;
  }
  put(key, value) {
    if (this.cache.has(key)) this.cache.delete(key);
    this.cache.set(key, value);
    if (this.cache.size > this.capacity) {
      const oldestKey = this.cache.keys().next().value;
      this.cache.delete(oldestKey);
    }
  }
}

// 解法二：标准双向链表 + 哈希表（通用语言无关）
class Node {
  constructor(key = 0, val = 0) {
    this.key = key;
    this.val = val;
    this.prev = null;
    this.next = null;
  }
}

class LRUCache {
  constructor(capacity) {
    this.capacity = capacity;
    this.map = new Map();
    this.head = new Node(); // 哨兵头（最新）
    this.tail = new Node(); // 哨兵尾（最旧）
    this.head.next = this.tail;
    this.tail.prev = this.head;
  }
  _remove(node) {
    node.prev.next = node.next;
    node.next.prev = node.prev;
  }
  _addToHead(node) {
    node.next = this.head.next;
    node.prev = this.head;
    this.head.next.prev = node;
    this.head.next = node;
  }
  get(key) {
    const node = this.map.get(key);
    if (!node) return -1;
    this._remove(node);
    this._addToHead(node);
    return node.val;
  }
  put(key, value) {
    const exist = this.map.get(key);
    if (exist) {
      exist.val = value;
      this._remove(exist);
      this._addToHead(exist);
      return;
    }
    const node = new Node(key, value);
    this.map.set(key, node);
    this._addToHead(node);
    if (this.map.size > this.capacity) {
      const oldest = this.tail.prev;
      this._remove(oldest);
      this.map.delete(oldest.key);
    }
  }
}
```

**追问点：**
- 为什么链表节点里也要存 `key`？→ 淘汰尾节点时，需要用 `oldest.key` 从哈希表中同步删除该项
- 为什么不用单链表？→ 单链表删除已知节点时找不到前驱节点，无法做到 `O(1)`
- Vue `<KeepAlive>` 的 `max` 属性底层用了什么淘汰策略？→ 正是 LRU 缓存，内部用 `Set` 记录访问顺序

---

## 四、二叉树与图

### 12. 二叉树前/中/后序遍历（递归 + 迭代统一思路）

**答案要点：**
1. **题意**：按前序（根左右）、中序（左根右）、后序（左右根）输出二叉树所有节点值。
2. **核心思路**：
   - **递归法**：按访问根节点的时机区分前/中/后序，代码最直观；
   - **迭代统一法（空指针标记法）**：用显式栈模拟系统调用栈。出栈节点后，按目标遍历的**逆序**压入右/左/中节点，并在“中节点”后面紧跟压入一个 `null` 标记；当弹出 `null` 时，说明紧邻的下一个栈顶节点子树已处理完毕，直接弹出并收集结果。三种遍历仅调整压栈顺序，极易记忆。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(n)`（最坏链状树深度为 `n`，平衡树为 `O(log n)`）。

**代码：**
```js
// 递归法（以中序为例，调整 res.push 位置即可切换前/后序）
function inorderRec(root, res = []) {
  if (!root) return res;
  inorderRec(root.left, res);
  res.push(root.val);
  inorderRec(root.right, res);
  return res;
}

// 迭代统一写法（标记法）：order 可选 'pre' | 'in' | 'post'
function traverseIterative(root, order = 'in') {
  if (!root) return [];
  const res = [];
  const stack = [root];

  while (stack.length) {
    const node = stack.pop();
    if (node === null) {
      res.push(stack.pop().val); // 遇到标记，弹出并记录目标节点
      continue;
    }
    // 栈是后进先出，按遍历顺序的逆序压栈
    if (order === 'pre') {
      if (node.right) stack.push(node.right);
      if (node.left) stack.push(node.left);
      stack.push(node, null);
    } else if (order === 'in') {
      if (node.right) stack.push(node.right);
      stack.push(node, null);
      if (node.left) stack.push(node.left);
    } else {
      stack.push(node, null);
      if (node.right) stack.push(node.right);
      if (node.left) stack.push(node.left);
    }
  }
  return res;
}
```

**追问点：**
- 二叉搜索树（BST）的中序遍历有什么性质？→ 严格递增序列，常用于验证 BST 或找第 K 小元素
- 能否做到 `O(1)` 额外空间遍历？→ Morris 遍历（利用叶子节点空闲的 `right` 指针建临时线索，遍历后还原）

---

### ★ 13. 二叉树层序遍历（BFS）

**答案要点：**
1. **题意**：按层从上到下、每层从左到右输出二叉树节点值，返回二维数组 `number[][]`。
2. **核心思路（队列 BFS）**：
   - 根节点入队；
   - 每次循环开始前先记录**当前层节点数 `size = queue.length`**，连续处理 `size` 个节点（收集值并将左右子节点入队），即可精准分层。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(n)`（最坏满二叉树底层约 `n / 2` 个节点）。

**代码：**
```js
function levelOrder(root) {
  if (!root) return [];
  const res = [];
  let queue = [root];

  while (queue.length) {
    const level = [];
    const nextQueue = [];
    for (const node of queue) {
      level.push(node.val);
      if (node.left) nextQueue.push(node.left);
      if (node.right) nextQueue.push(node.right);
    }
    res.push(level);
    queue = nextQueue;
  }
  return res;
}
```

**追问点：**
- 为什么代码里用 `nextQueue` 而不是 `queue.shift()`？→ JS 数组的 `shift()` 是 `O(n)`，用双数组滚动或头指针 `head` 可以保证严格 `O(n)` 时间
- 常见变体？→ 锯齿形层序遍历（奇数层反转）、二叉树的右视图（每层取最后一个元素）、N 叉树层序遍历

---

### 14. 二叉树最大深度

**答案要点：**
1. **题意**：计算二叉树从根节点到最远叶子节点的最长路径上的节点数。
2. **核心思路（后序 DFS / 分治）**：
   - 空树深度为 `0`；
   - 非空树的最大深度 = `1 + Math.max(左子树最大深度, 右子树最大深度)`；
   - 也可以用层序遍历（BFS）统计层数，树极深时可避免递归栈溢出。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(h)`（`h` 为树高，最坏 `O(n)`）。

**代码：**
```js
function maxDepth(root) {
  if (!root) return 0;
  return 1 + Math.max(maxDepth(root.left), maxDepth(root.right));
}
```

**追问点：**
- 最小深度（Minimum Depth）能直接把 `Math.max` 改成 `Math.min` 吗？→ **不能！**当某侧子树为空时，根不是叶子节点，最小深度应取非空那侧的深度 + 1；求最小深度用 BFS 遇到第一个叶子就提前返回更高效
- 怎么求二叉树的直径（任意两节点间最长路径）？→ 后序遍历计算每个节点的 `leftDepth + rightDepth` 并维护全局最大值

---

### 15. 翻转二叉树

**答案要点：**
1. **题意**：将二叉树的左右子树镜像翻转，返回根节点。
2. **核心思路（前/后序 DFS）**：
   - 空节点直接返回 `null`；
   - 交换当前节点的 `left` 和 `right`，再递归翻转左右子树即可（前序、后序或 BFS 均可）。
3. **易错点**：中序遍历翻转容易出错（先翻左子树、交换后原左子树变右子树，再翻右子树会重复翻同一棵而漏掉另一棵）。
4. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(h)`。

**代码：**
```js
function invertTree(root) {
  if (!root) return null;
  [root.left, root.right] = [invertTree(root.right), invertTree(root.left)];
  return root;
}
```

**追问点：**
- 如果树深度达到 10 万层，递归爆栈怎么办？→ 改为用队列（BFS）或显式栈（DFS）迭代交换每个节点的 `left` 和 `right`

---

### 16. 对称二叉树

**答案要点：**
1. **题意**：判断一棵二叉树是否是轴对称（镜像对称）。
2. **核心思路（双指针同步递归）**：
   - 问题等价于判断根节点的左子树和右子树互为镜像：`isMirror(p, q)`；
   - 递归终止：都为 `null` 返回 `true`；仅一个为 `null` 或 `p.val !== q.val` 返回 `false`；
   - 递归比较：**外侧对标外侧** `isMirror(p.left, q.right)` 且 **内侧对标内侧** `isMirror(p.right, q.left)`。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(h)`。

**代码：**
```js
function isSymmetric(root) {
  const isMirror = (p, q) => {
    if (!p && !q) return true;
    if (!p || !q || p.val !== q.val) return false;
    return isMirror(p.left, q.right) && isMirror(p.right, q.left);
  };
  return !root || isMirror(root.left, root.right);
}
```

**追问点：**
- 迭代法怎么写？→ 用队列每次成对入队 `[p.left, q.right]`、`[p.right, q.left]`，成对弹出比对即可
- 如何判断两棵树是否完全相同（Same Tree）？→ 把对比条件改为 `isSame(p.left, q.left) && isSame(p.right, q.right)`

---

### 17. 岛屿数量（DFS / BFS）

**答案要点：**
1. **题意**：给定由 `'1'`（陆地）和 `'0'`（水域）组成的二维网格，计算岛屿的数量（水平或垂直相邻的 `'1'` 构成同一座岛）。
2. **核心思路（网格图遍历 + 原地沉岛）**：
   - 遍历网格每个格子：每当遇到 `'1'`，岛屿计数 `count++`，并立即从该点发起 **DFS（或 BFS）**，把与之相连的所有 `'1'` 原地改为 `'0'`（“沉岛”标记已访问，避免重复计数）；
   - 四方向偏移：`[1, 0]`、`[-1, 0]`、`[0, 1]`、`[0, -1]`，注意越界判断。
3. **复杂度**：时间复杂度 `O(m × n)`（每个格子最多访问常数次），空间复杂度 `O(m × n)`（最坏全陆地时 DFS 递归栈深度）。

**代码：**
```js
function numIslands(grid) {
  if (!grid.length) return 0;
  const rows = grid.length;
  const cols = grid[0].length;
  let count = 0;

  const dfs = (r, c) => {
    if (r < 0 || r >= rows || c < 0 || c >= cols || grid[r][c] !== '1') return;
    grid[r][c] = '0'; // 原地标记已访问
    dfs(r + 1, c);
    dfs(r - 1, c);
    dfs(r, c + 1);
    dfs(r, c - 1);
  };

  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      if (grid[r][c] === '1') {
        count++;
        dfs(r, c);
      }
    }
  }
  return count;
}
```

**追问点：**
- 如果不允许修改原数组 `grid` 怎么办？→ 额外维护 `visited` 二维布尔数组
- 网格非常大时 DFS 可能爆栈怎么优化？→ 改用队列做 BFS，或使用并查集（Union-Find）
- 常见变体？→ 岛屿的最大面积（DFS 返回连通块面积）、腐烂的橘子（多源 BFS 求最短扩散时间）

---

## 五、动态规划与回溯

### 18. 爬楼梯

**答案要点：**
1. **题意**：共 `n` 阶楼梯，每次可爬 1 或 2 阶，求有多少种不同方法爬到楼顶。
2. **核心思路（线性 DP + 状态压缩）**：
   - 到达第 `i` 阶只能从第 `i - 1` 阶跨 1 步，或从第 `i - 2` 阶跨 2 步；
   - 状态转移方程：`dp[i] = dp[i - 1] + dp[i - 2]`，边界 `dp[1] = 1, dp[2] = 2`（本质是斐波那契数列）；
   - 当前状态只依赖前两项，用滚动变量可将空间压到 `O(1)`。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(1)`。

**代码：**
```js
function climbStairs(n) {
  if (n <= 2) return n;
  let prev2 = 1;
  let prev1 = 2;
  for (let i = 3; i <= n; i++) {
    [prev2, prev1] = [prev1, prev1 + prev2];
  }
  return prev1;
}
```

**追问点：**
- 如果每次可以爬 `1 ~ m` 阶，且每阶有体力花费怎么办？→ 变为完全背包排列问题 / 最小花费爬楼梯：`dp[i] = cost[i] + Math.min(dp[i - 1], dp[i - 2])`
- `n` 非常大（如 `10^18`）怎么优化到 `O(log n)`？→ 矩阵快速幂

---

### ★ 19. 最大子数组和（Kadane 算法）

**答案要点：**
1. **题意**：给定整数数组 `nums`（含正负数），找出一个具有最大和的**连续非空子数组**，返回其最大和。
2. **核心思路（动态规划 / Kadane 算法）**：
   - 定义 `cur` 为**以当前元素 `nums[i]` 结尾**的最大连续子数组和；
   - 状态转移：`cur = Math.max(nums[i], cur + nums[i])`——如果前面累积和为负，不如抛弃从当前元素重新开始；
   - 同步维护全局最大值 `maxSum = Math.max(maxSum, cur)`。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(1)`。

**代码：**
```js
function maxSubArray(nums) {
  let cur = nums[0];
  let maxSum = nums[0];

  for (let i = 1; i < nums.length; i++) {
    cur = Math.max(nums[i], cur + nums[i]);
    maxSum = Math.max(maxSum, cur);
  }
  return maxSum;
}
```

**追问点：**
- 如果要返回最大子数组的起止下标？→ 当 `nums[i] > cur + nums[i]` 时更新临时起点 `tempStart = i`，更新 `maxSum` 时记录 `bestStart = tempStart, bestEnd = i`
- 变体：乘积最大子数组？→ 负负得正，需同时维护以 `i` 结尾的最大乘积 `curMax` 和最小乘积 `curMin`

---

### 20. 买卖股票的最佳时机

**答案要点：**
1. **题意**：给定每天的股票价格数组 `prices`，最多完成**一次**买入和卖出（先买后卖），求能获得的最大利润。
2. **核心思路（一次遍历贪心 / 简化 DP）**：
   - 若在第 `i` 天卖出，最大利润取决于前 `i - 1` 天里的**历史最低价 `minPrice`**；
   - 遍历过程中动态更新 `minPrice = Math.min(minPrice, price)` 和 `maxProfit = Math.max(maxProfit, price - minPrice)`。
3. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(1)`。

**代码：**
```js
function maxProfit(prices) {
  let minPrice = Infinity;
  let maxProfit = 0;

  for (const price of prices) {
    if (price < minPrice) minPrice = price;
    else maxProfit = Math.max(maxProfit, price - minPrice);
  }
  return maxProfit;
}
```

**追问点：**
- 如果允许买卖多次（股票 II）？→ 贪心累加所有正涨幅：`if (prices[i] > prices[i - 1]) profit += prices[i] - prices[i - 1]`
- 如果有冷冻期 / 手续费 / 最多 K 次交易？→ 统一股票状态机 DP：`dp[i][0]`（不持股）与 `dp[i][1]`（持股）相互转移

---

### ★ 21. 最长递增子序列（LIS，附 O(n log n) 二分贪心优化）

**答案要点：**
1. **题意**：给定整数数组 `nums`，求**严格递增子序列**（不要求连续）的最大长度。
2. **解法一：动态规划 `O(n²)`**：
   - `dp[i]` 表示以 `nums[i]` 结尾的 LIS 长度；对每个 `j < i` 且 `nums[j] < nums[i]`，更新 `dp[i] = Math.max(dp[i], dp[j] + 1)`；空间 `O(n)`。
3. **解法二：贪心 + 二分查找 `O(n log n)`（前端高频加分点）**：
   - 维护递增数组 `tails`，`tails[k]` 表示**长度为 `k + 1` 的递增子序列中最小的结尾元素**（结尾越小，后续越容易接长）；
   - 遍历 `num`：用二分查找 `tails` 中第一个 `>= num` 的位置并替换；若都比 `num` 小则追加到末尾；最终 `tails.length` 即为 LIS 长度；
   - **呼应 Vue 3 Diff**：Vue 3 快速 Diff（`getSequence`）正是用 **贪心 + 二分 + 前驱索引数组回溯**，在 `O(n log n)` 时间内找出新旧节点相对顺序不变的最长递增子序列，从而让移动 DOM 的次数最少。
4. **复杂度**：二分贪心版时间 `O(n log n)`，空间 `O(n)`。

**代码：**
```js
// 解法一：基础 DP，O(n²)
function lengthOfLIS_DP(nums) {
  const dp = new Array(nums.length).fill(1);
  let max = 0;
  for (let i = 0; i < nums.length; i++) {
    for (let j = 0; j < i; j++) {
      if (nums[j] < nums[i]) dp[i] = Math.max(dp[i], dp[j] + 1);
    }
    max = Math.max(max, dp[i]);
  }
  return max;
}

// 解法二：贪心 + 二分，O(n log n)
function lengthOfLIS(nums) {
  const tails = [];
  for (const num of nums) {
    let left = 0;
    let right = tails.length;
    while (left < right) {
      const mid = (left + right) >>> 1;
      if (tails[mid] < num) left = mid + 1;
      else right = mid;
    }
    tails[left] = num;
  }
  return tails.length;
}
```

**追问点：**
- `tails` 数组里存的就是真正的 LIS 吗？→ **不是！**比如 `[10, 9, 2, 5, 3, 7, 101, 18]`，替换操作会破坏先后位置关系，`tails` 仅保证长度正确
- Vue 3 是怎么还原出真正 LIS 下标的？→ 额外维护前驱数组 `p[i]` 记录替换前一位的真实下标，遍历结束后从 `tails` 最后一个元素沿 `p` 倒推回溯

---

### 22. 全排列（回溯）

**答案要点：**
1. **题意**：给定不含重复数字的数组 `nums`，返回其所有可能的全排列。
2. **核心思路（回溯三要素：路径、选择列表、结束条件）**：
   - 用 `path` 记录当前已选路径，`used` 布尔数组标记元素是否已使用；
   - 当 `path.length === nums.length` 时收集浅拷贝 `[...path]`；
   - 遍历所有元素：跳过已使用的，执行**做选择 → 递归深入 → 撤销选择**。
3. **复杂度**：时间复杂度 `O(n × n!)`（共 `n!` 个排列，每次拷贝耗时 `O(n)`），空间复杂度 `O(n)`（递归深度与 `used` 数组，不计结果集）。

**代码：**
```js
function permute(nums) {
  const res = [];
  const path = [];
  const used = new Array(nums.length).fill(false);

  const backtrack = () => {
    if (path.length === nums.length) {
      res.push([...path]);
      return;
    }
    for (let i = 0; i < nums.length; i++) {
      if (used[i]) continue;
      used[i] = true;
      path.push(nums[i]);
      backtrack();
      path.pop();
      used[i] = false;
    }
  };

  backtrack();
  return res;
}
```

**追问点：**
- 如果 `nums` 包含重复数字（全排列 II）如何去重？→ 先排序，在同层循环加剪枝：`if (i > 0 && nums[i] === nums[i - 1] && !used[i - 1]) continue`
- 排列、组合、子集三类回溯的区别？→ 排列靠 `used` 去重（顺序敏感）；组合和子集靠 `startIndex` 控制只往后选（顺序无关）

---

## 六、排序、二分与前端业务高频

### ★ 23. 二分查找（基础版 + 左右边界）

**答案要点：**
1. **题意**：在升序数组 `nums` 中查找 `target` 的下标（不存在返回 `-1`）；进阶：找 `target` 出现的首个位置（左边界）与最后位置（右边界）。
2. **核心思路**：
   - **基础版（左闭右闭 `[left, right]`）**：`while (left <= right)`，取 `mid = left + ((right - left) >>> 1)` 防溢出，命中直接返回，否则缩小一半区间；
   - **左边界 `lowerBound`（第一个 `>= target` 的下标）**：采用左闭右开 `[0, n)`，`while (left < right)`，若 `nums[mid] < target` 则 `left = mid + 1`，否则 `right = mid`；
   - **右边界技巧**：`target` 的右边界 = `lowerBound(nums, target + 1) - 1`，一套模板通吃所有边界题。
3. **复杂度**：时间复杂度 `O(log n)`，空间复杂度 `O(1)`。

**代码：**
```js
// 基础版：查找目标下标
function binarySearch(nums, target) {
  let left = 0;
  let right = nums.length - 1;
  while (left <= right) {
    const mid = left + ((right - left) >>> 1);
    if (nums[mid] === target) return mid;
    if (nums[mid] < target) left = mid + 1;
    else right = mid - 1;
  }
  return -1;
}

// 通用下界：返回第一个 >= target 的索引（都在左侧则返回 nums.length）
function lowerBound(nums, target) {
  let left = 0;
  let right = nums.length;
  while (left < right) {
    const mid = left + ((right - left) >>> 1);
    if (nums[mid] < target) left = mid + 1;
    else right = mid;
  }
  return left;
}

// 查找左右边界 [start, end]
function searchRange(nums, target) {
  const start = lowerBound(nums, target);
  if (start === nums.length || nums[start] !== target) return [-1, -1];
  const end = lowerBound(nums, target + 1) - 1;
  return [start, end];
}
```

**追问点：**
- 为什么推荐 `left + ((right - left) >>> 1)` 而不是 `(left + right) / 2`？→ 避免大数相加溢出（在 32 位整型语言中），且无符号右移自动向下取整
- 旋转排序数组（如 `[4,5,6,7,0,1,2]`）怎么二分？→ 每次切分 `mid` 后左右两半必有一半有序，判断 `target` 是否落在有序半边来决定收缩方向
- 前端哪里用到二分查找？→ 虚拟列表不等高滚动定位（基于累加高度前缀和数组做二分）、SourceMap 行列映射定位

---

### 24. 快速排序与归并排序（对比稳定性与复杂度）

**答案要点：**
1. **核心对比**：

| 维度 | 快速排序（Quick Sort） | 归并排序（Merge Sort） |
|---|---|---|
| 分治策略 | 先分区（Partition）再递归（自顶向下） | 先递归拆分再合并（自底向上） |
| 平均时间 | `O(n log n)` | `O(n log n)` |
| 最坏时间 | `O(n²)`（已排序且选端基准，可用随机基准规避） | 稳定 `O(n log n)` |
| 空间复杂度 | `O(log n)`（原地分区递归栈） | `O(n)`（合并需辅助数组） |
| 稳定性 | **不稳定** | **稳定** |
| 适用场景 | 内存受限、数组随机访问快（缓存局部性好） | 要求稳定排序、链表排序、外部大文件排序 |

2. **前端补充**：ES2019 起规范要求 `Array.prototype.sort` 必须**稳定**，V8 引擎采用的是 **TimSort**（归并排序 + 插入排序的混合算法），小数组走插入排序、大数组找自然有序段归并。

**代码：**
```js
// 原地快速排序（随机基准避免最坏 O(n²)）
function quickSort(nums, left = 0, right = nums.length - 1) {
  if (left >= right) return nums;
  const pivotIdx = left + Math.floor(Math.random() * (right - left + 1));
  [nums[pivotIdx], nums[right]] = [nums[right], nums[pivotIdx]];
  const pivot = nums[right];

  let i = left;
  for (let j = left; j < right; j++) {
    if (nums[j] < pivot) {
      [nums[i], nums[j]] = [nums[j], nums[i]];
      i++;
    }
  }
  [nums[i], nums[right]] = [nums[right], nums[i]];

  quickSort(nums, left, i - 1);
  quickSort(nums, i + 1, right);
  return nums;
}

// 归并排序（稳定）
function mergeSort(nums) {
  if (nums.length <= 1) return nums;
  const mid = nums.length >>> 1;
  const left = mergeSort(nums.slice(0, mid));
  const right = mergeSort(nums.slice(mid));

  const res = [];
  let i = 0;
  let j = 0;
  while (i < left.length && j < right.length) {
    res.push(left[i] <= right[j] ? left[i++] : right[j++]); // <= 保证稳定性
  }
  return res.concat(left.slice(i), right.slice(j));
}
```

**追问点：**
- 快排遇到大量重复元素怎么优化？→ 三路快排（分成 `< pivot`、`=== pivot`、`> pivot` 三段），避免重复元素反复参与递归
- Top K 问题（数组第 K 大元素）怎么在 `O(n)` 均摊时间解决？→ 快速选择（QuickSelect），每次分区后只递归包含目标下标的那一侧

---

### ★ 25. 扁平数组转树（O(n) Map 解法）

**答案要点：**
1. **题意**：将带有 `id` 和 `parentId` 的扁平列表（如菜单权限、部门组织架构）转换为嵌套 `children` 树形结构。
2. **核心思路（`Map` 一次建索引 + 一次挂节点）**：
   - 暴力递归查找子节点的时间复杂度是 `O(n²)`，大数据量会卡顿；
   - **优化方案**：先用 `Map` 建立 `id -> node` 映射（浅拷贝原对象并初始化 `children: []`，不污染原数据）；再遍历一遍，根据 `parentId` 从 `Map` 以 `O(1)` 找到父节点并 `push` 进其 `children`，找不到父节点（或 `parentId` 为根节点标识）的放入 `roots`。
3. **细节考量**：支持节点无序（子节点排在父节点之前也能正确挂载）、避免直接修改入参对象。
4. **复杂度**：时间复杂度 `O(n)`，空间复杂度 `O(n)`。

**代码：**
```js
function arrayToTree(list, { idKey = 'id', pidKey = 'parentId', childrenKey = 'children' } = {}) {
  const map = new Map();
  const roots = [];

  for (const item of list) {
    map.set(item[idKey], { ...item, [childrenKey]: [] });
  }

  for (const item of list) {
    const node = map.get(item[idKey]);
    const parent = map.get(item[pidKey]);
    if (parent) parent[childrenKey].push(node);
    else roots.push(node);
  }
  return roots;
}
```

**追问点：**
- 能否真正“单次遍历”完成？→ 可以，遇到还没出现的 `parentId` 先在 `Map` 中建占位节点，等遍历到父节点再合并属性；但两遍 `for` 本身仍是 `O(n)`，可读性好得多
- 反过来树转扁平数组怎么做？→ DFS（递归/栈）或 BFS 遍历树，拍平节点并删除 `children` 字段
- 如果后端数据有脏数据形成环引用怎么办？→ 挂载前可检测循环引用，或限制最大树深度兜底

---

### 26. 版本号比较

**答案要点：**
1. **题意**：比较两个点分版本号 `v1`、`v2`（如 `'1.01'` 与 `'1.001'`、`'1.2.10'` 与 `'1.2.2'`），`v1 > v2` 返回 `1`，`v1 < v2` 返回 `-1`，相等返回 `0`。
2. **核心思路**：
   - 按 `.` 拆分为修订号数组，逐位转为数字比较（自然忽略前导零，如 `'01'` → `1`）；
   - 遍历长度取 `Math.max(a.length, b.length)`，较短版本号缺失位补 `0`；
   - 若要极致省空间，也可用双指针边扫描边累加当前段整数值，空间降为 `O(1)`。
3. **复杂度**：拆分版时间 `O(m + n)`，空间 `O(m + n)`；双指针版空间 `O(1)`。

**代码：**
```js
function compareVersion(v1, v2) {
  const a = v1.split('.');
  const b = v2.split('.');
  const len = Math.max(a.length, b.length);

  for (let i = 0; i < len; i++) {
    const n1 = Number(a[i] || 0);
    const n2 = Number(b[i] || 0);
    if (n1 !== n2) return n1 > n2 ? 1 : -1;
  }
  return 0;
}
```

**追问点：**
- 如果包含预发布标签（SemVer，如 `1.0.0-alpha.1` vs `1.0.0-beta.1` vs `1.0.0`）怎么处理？→ 先比主版本号 `major.minor.patch`；主版本相同时，**无预发布标签 > 有预发布标签**；都有预发布标签则按 `.` 分段，纯数字按数值比、含字母按字典序比
- 对一组版本号数组排序？→ `versions.sort(compareVersion)`

---

### 27. 大数相加与千分位格式化

**答案要点：**
1. **大数相加（字符串模拟竖式加法）**：
   - JS `Number` 最大安全整数为 `2^53 - 1`（`Number.MAX_SAFE_INTEGER`），超出后精度丢失（如后端雪花 ID、高精度金额）；
   - 双指针 `i`、`j` 从两个数字字符串末尾向前遍历，维护进位 `carry`，每轮计算 `sum = d1 + d2 + carry`，当前位为 `sum % 10`，新进位为 `Math.floor(sum / 10)`，循环条件包含 `carry > 0`；
   - **复杂度**：时间 `O(max(m, n))`，空间 `O(max(m, n))`。
2. **千分位格式化**：
   - 需完整处理**负号**与**小数部分**（只对整数部分加逗号，小数部分不动）；
   - 可用正则正向先行断言 `/(?!^)(?=(\d{3})+$)/g` 替换为 `,`，或从右向左每 3 位插逗号；工程中优先使用内置 `Intl.NumberFormat`（但大数字符串不能直接转 `Number`）。
   - **复杂度**：时间 `O(n)`，空间 `O(n)`。

**代码：**
```js
// 1. 大数相加（正整数字符串）
function addStrings(num1, num2) {
  let i = num1.length - 1;
  let j = num2.length - 1;
  let carry = 0;
  const res = [];

  while (i >= 0 || j >= 0 || carry > 0) {
    const d1 = i >= 0 ? num1.charCodeAt(i--) - 48 : 0;
    const d2 = j >= 0 ? num2.charCodeAt(j--) - 48 : 0;
    const sum = d1 + d2 + carry;
    res.push(sum % 10);
    carry = Math.floor(sum / 10);
  }
  return res.reverse().join('');
}

// 2. 千分位格式化（支持负数、小数与大数字符串）
function formatThousands(val) {
  const str = String(val);
  const sign = str.startsWith('-') ? '-' : '';
  const [intPart, decPart] = (sign ? str.slice(1) : str).split('.');
  const formattedInt = intPart.replace(/(?!^)(?=(\d{3})+$)/g, ',');
  return decPart !== undefined ? `${sign}${formattedInt}.${decPart}` : `${sign}${formattedInt}`;
}
```

**追问点：**
- 大数相加如果带小数点或负数怎么扩展？→ 小数先对齐小数位数补零后相加再还原小数点；异号转为大数相减（比较绝对值大小决定符号与借位）；原生也可用 `BigInt` 处理大整数
- 正则 `/(?!^)(?=(\d{3})+$)/g` 如果字符串特别长会怎样？→ 存在回溯开销，百万位超大字符串建议改用从右向左每 3 位拼接的线性循环实现

---

## 本模块速记清单

1. **哈希与双指针**：两数之和用 `Map` 边查边存 `O(n)`；三数之和排序 + 双指针，注意外层和内层都要跳过重复值；滑动窗口维护合法区间并防 `left` 倒退。
2. **链表三板斧**：虚拟头节点 `dummy` 消特判（合并、删除）、三指针 `prev/curr/next` 原地反转、快慢指针判环与找中点/入环点。
3. **LRU 核心**：哈希表 `O(1)` 定位 + 双向链表 `O(1)` 移头删尾；JS 可用保序 `Map` 快速实现，但面试需能讲清双向链表原理。
4. **二叉树高频套路**：DFS 递归想清“子问题返回值”，迭代统一用空指针标记法，层序遍历 BFS 用双数组滚动避免 `shift()` 的 `O(n)` 退化。
5. **网格图与回溯**：岛屿类连通块题用 DFS/BFS + 原地沉岛标记；回溯牢记“路径 + 选择 + 撤销”，重复元素排序后同层剪枝。
6. **DP 与 LIS**：最大子数组和（Kadane）遇负即弃；LIS 的 `O(n log n)` 贪心 + 二分是 Vue 3 快速 Diff 减少 DOM 移动的核心算法。
7. **二分与排序**：统一用 `lowerBound`（第一个 `>= target`）模板解决左右边界；快排平均快但不稳定，归并稳定但需 `O(n)` 空间，V8 `sort` 采用稳定的 TimSort。
8. **前端业务高频**：扁平转树必写 `O(n)` `Map` 解法；版本号分段转数值比较（注意补零与 SemVer）；大数相加用双指针竖式模拟，千分位格式化别漏负号与小数位。
