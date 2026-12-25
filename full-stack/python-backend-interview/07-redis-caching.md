# Redis 数据结构、高并发缓存与分布式锁

本模块聚焦 Redis 7.x 核心底层原理、高可用集群架构、高并发缓存一致性治理与分布式锁实战，适合使用 Python（FastAPI + `redis.asyncio`）构建中大型高并发后端服务、并希望系统突破缓存设计与线上排障深水区的全栈/后端工程师。

## 目录

- **一、数据结构与底层原理**
  - ★ 1. Redis 5 种基础数据结构与 3 种进阶结构的典型实战场景
  - ★ 2. Redis 核心底层数据结构演进：SDS、listpack、quicklist 与压缩列表的淘汰
  - ★ 3. ZSet 底层跳表（SkipList）的原理是什么？为什么 Redis 用跳表而不用红黑树或 B+ 树？
  - ★ 4. Redis 为什么是单线程还能达到 10 万+ QPS？Redis 6.0+ 引入多线程改变了什么？
  - 5. Redis 哈希表（dict）的渐进式 Rehash 原理及扩容缩容触发条件
  - 6. Bitmap、HyperLogLog 与 Redis Stream 的底层实现与大厂选型细节
- **二、持久化、内存管理与高可用**
  - ★ 7. RDB、AOF 与混合持久化的区别是什么？`fork` 写时复制（COW）会带来哪些线上风险？
  - ★ 8. Redis 过期 Key 的删除策略（惰性删除 + 定期删除）及 8 种内存淘汰策略怎么选？
  - 9. Redis 主从复制的全量同步与增量同步（repl_backlog_buffer）流程解析
  - ★ 10. Redis 哨兵（Sentinel）如何实现主节点故障检测（主观/客观下线）与自动故障转移？
  - 11. Redis Cluster 集群架构：16384 哈希槽路由、MOVED/ASK 重定向与 Hash Tag
  - 12. 哨兵模式 vs Cluster 集群架构对比，以及高并发下主从复制脑裂丢数据怎么防？
- **三、缓存三大经典难题与双写一致性**
  - ★ 13. 什么是缓存穿透？如何用空值缓存与布隆过滤器（Bloom Filter）彻底解决？
  - ★ 14. 什么是缓存击穿？互斥锁（Mutex）与逻辑过期（Logical Expiration）两种方案如何权衡？
  - ★ 15. 什么是缓存雪崩？从随机 TTL、多级缓存到限流降级的全链路防护体系
  - ★ 16. 缓存与 MySQL 双写一致性全解析：Cache-Aside 为什么「先更新 DB 再删缓存」优于「先删缓存」？
  - 17. 延迟双删能彻底解决双写一致性吗？基于 Canal 订阅 Binlog 异步删缓存的终极方案
  - 18. 多级缓存架构（本地缓存 L1 + Redis L2）的设计、数据同步与失效策略
- **四、分布式锁、高级用法与线上治理**
  - ★ 19. 如何用 Redis 实现一个生产级分布式锁？（`SET NX EX` + 唯一标识 + Lua 原子释放 + 看门狗续期）
  - 20. Redlock（红锁）算法原理是什么？为什么 Martin Kleppmann 质疑它？线上怎么选？
  - 21. Redis Pipeline 管道批处理与 Lua 脚本原子性：原理、性能收益与阻塞风险
  - 22. 如何用 Redis 实现高并发限流？（固定窗口、滑动窗口 ZSet、令牌桶 Lua 实现）
  - ★ 23. 什么是 Redis 大 Key（BigKey）？如何在线上安全发现、拆分与异步删除（UNLINK）？
  - ★ 24. 什么是 Redis 热 Key（HotKey）？如何实时发现并做多级本地缓存/打散治理？
  - 25. Python `redis.asyncio` 连接池配置、超时控制与 FastAPI 生命周期集成最佳实践
  - 26. Redis 线上常见延迟毛刺（Latency Spike）排查全流程（Slowlog、fork、BigKey、Swap）
- **本模块速记清单**

---

## 一、数据结构与底层原理

### ★ 1. Redis 5 种基础数据结构与 3 种进阶结构的典型实战场景

**答案要点：**

Redis 的核心价值在于“内存级响应 + 丰富的原子数据结构”，选型直接决定内存占用、吞吐量与并发安全性。前端同学可以把它类比为一个“跨进程、带过期时间和原子操作能力的超级 Redux Store”。

| 数据结构 | 核心特性 | 典型实战场景 | 关键命令 / 避坑点 |
| :--- | :--- | :--- | :--- |
| **String** | 二进制安全，最大 512MB；支持原子自增 | 对象 JSON 缓存、全局计数器（阅读量/库存扣减）、分布式锁、Session/Token | 避免存超大 JSON；高并发计数用 `INCR`/`DECRBY` |
| **Hash** | Field-Value 映射表，支持单字段局部读写 | 用户资料、购物车（`user_id -> {sku_id: qty}`）、配置项集合 | 局部修改省带宽；注意单个 Hash 不能设置独立 Field 过期（Redis 7.4+ 才新增 `HEXPIRE`） |
| **List** | 双向链表语义，两端 O(1) 推入弹出 | 最新动态 Feed 流（`LPUSH + LTRIM`）、轻量级异步队列（`BRPOP`） | `LINDEX`/`LRANGE` 大偏移量是 O(N)，不要当随机访问数组用 |
| **Set** | 无序去重集合，支持交/并/差集运算 | 共同好友（`SINTER`）、文章标签、抽奖去重（`SPOP`/`SRANDMEMBER`） | 集合过大时 `SINTER`/`SMEMBERS` 会阻塞主线程，改用 `SSCAN` 或离线计算 |
| **ZSet** | 按 `score` 排序的唯一成员集合 | 实时排行榜（直播打赏/热搜）、延迟队列（`score=到期时间戳`）、滑动窗口限流 | `ZRANGE`/`ZREVRANGE` 很高效，但相同 score 按字典序排，榜单同分按时间排需把时间戳编码进小数位 |
| **Bitmap** | 基于 String 的按位操作数组 | 亿级用户每日签到、活跃用户统计、布隆过滤器底层 | 1 亿用户 1 天仅占约 12MB；忌稀疏大偏移（`SETBIT key 1000000000 1` 会瞬间分配 128MB） |
| **HyperLogLog** | 概率基数统计结构，固定仅占 **12KB** | 亿级页面 UV（独立访客）统计、搜索词去重计数 | 标准误差约 0.81%，不适合精确账务统计，也无法反查某个元素是否存在 |
| **Stream** | 持久化追加日志，支持消费者组与 ACK | 轻量级消息队列、订单事件流、AI 任务状态流 | 相比 List 支持多消费组、消息回溯与 `XACK`；需配置 `MAXLEN ~` 裁剪防内存爆炸 |

**代码：**

```python
import time
from redis.asyncio import Redis

async def demo_redis_structures(r: Redis) -> None:
    # 1. String：原子库存扣减与分布式计数
    await r.set("stock:sku:1001", 100, ex=3600)
    remain = await r.decrby("stock:sku:1001", 1)

    # 2. Hash：购物车单字段局部更新
    await r.hincrby("cart:user:42", "sku:1001", 2)

    # 3. ZSet：实时排行榜（增加积分并取 Top 10）
    await r.zincrby("rank:daily:20260401", 50, "user:42")
    top10 = await r.zrevrange("rank:daily:20260401", 0, 9, withscores=True)

    # 4. Bitmap：用户签到（offset 为用户 ID）
    await r.setbit("sign:20260401", 42, 1)
    dau = await r.bitcount("sign:20260401")

    # 5. HyperLogLog：页面 UV 去重估算（仅占 12KB）
    await r.pfadd("uv:article:999", "user:42", "user:43")
    uv_count = await r.pfcount("uv:article:999")

    # 6. Stream：写入事件并近似裁剪保留最近 10000 条
    await r.xadd(
        "stream:order:events",
        {"order_id": "ORD123", "status": "paid", "ts": str(int(time.time()))},
        maxlen=10000,
        approximate=True,
    )
    print(remain, top10, dau, uv_count)
```

**追问点：**
- 存一个用户信息对象，应该用 String（JSON 序列化）还是 Hash？ → 如果大多数请求需要整体读写且字段不多，用 String 存 JSON 序列化/反序列化简单，且能利用压缩；如果字段多且频繁只修改其中一两个字段（如改积分、改头像），用 Hash 避免整块覆盖和并发写丢失。注意在 Redis 7.4 之前 Hash 无法给单个 field 设 TTL，需要按字段过期时应拆成独立 Key 或使用 7.4+ 的 `HEXPIRE`。
- ZSet 实现排行榜时，如果两个用户积分相同，希望“先达到该积分的人排在前面”怎么做？ → 将 score 设计为复合浮点数：`score = 真实积分 + (MaxTimestamp - 达成时间戳) / 10^10`（注意 IEEE 754 双精度浮点数仅精确表示 53 位整数，约 $9 \times 10^{15}$，需控制整数位与小数位总精度不溢出）。
- Redis 还有哪些特种结构？ → Geo（地理位置，底层其实是 ZSet + GeoHash 编码，用于附近的人/骑手距离计算），以及 Redis Stack 模块提供的 RedisJSON、RediSearch（向量检索/全文检索）和 RedisBloom（原生布隆/布谷鸟过滤器）。

---

### ★ 2. Redis 核心底层数据结构演进：SDS、listpack、quicklist 与压缩列表的淘汰

**答案要点：**

Redis 的每一种对外数据结构（Object）都会根据元素数量和元素大小动态选择最省内存的底层编码（Encoding），Redis 7.0 最重要的底层演进就是用 **`listpack` 彻底取代了存在连锁更新缺陷的 `ziplist`**。

1. **SDS（Simple Dynamic String，简单动态字符串）**：
   - Redis 没有直接用 C 语言的 `\0` 结尾字符串，而是自定义了 SDS（含 `len`、`alloc`、`flags`、`buf[]`）。
   - **四大优势**：① **O(1) 获取长度**（直接读 `len`）；② **二进制安全**（靠 `len` 判断结束，允许存图片/Protobuf 中的 `\0`）；③ **杜绝缓冲区溢出**（修改前自动检查 `alloc - len` 并触发空间预分配，小于 1MB 翻倍，大于 1MB 每次多扩 1MB）；④ **惰性空间释放**（缩短字符串不立即 `free`，减少内存重分配开销）。
   - String 编码分三种：`int`（64 位有符号整数）、`embstr`（≤44 字节，redisObject 与 SDS 一次连续内存分配，CPU 缓存友好，但只读，修改即转 `raw`）、`raw`（>44 字节，两次内存分配）。
2. **ziplist（压缩列表）的缺陷与 listpack（紧凑列表）的替代**：
   - **ziplist 痛点**：为支持双向遍历，每个节点都保存了**前一个节点的长度 `prevlen`**（<254 字节占 1 字节，≥254 字节占 5 字节）。当某个节点变大超过 254 字节时，后一个节点的 `prevlen` 从 1 字节扩为 5 字节，可能引发后续所有节点连续扩容与内存重分配——这就是**连锁更新（Cascade Update）**，最坏复杂度飙升到 $O(N^2)$。
   - **listpack 解决方案**：每个节点只保存**当前元素自身的长度 `backlen`**（放在节点末尾，变长编码，最高位表示是否继续读取），彻底移除 `prevlen`，既支持从后向前 O(1) 解析，又从根源消除了连锁更新。Redis 7.0 起，Hash、ZSet 和 List（作为 quicklist 节点）已全面用 `listpack` 替代 `ziplist`。
3. **quicklist（快速列表）**：
   - 早期 List 在 `ziplist` 与 `linkedlist` 间切换，指针开销与连续内存拷贝难两全。`quicklist` 结合两者：外层是双向链表，每个链表节点内部是一个 `listpack`（默认单节点上限 8KB，`list-max-listpack-size -2`），中间不常访问的节点还支持 LZF 压缩（`list-compress-depth`），在内存紧凑与插入效率之间取得最佳平衡。

**代码：**

```bash
# 查看不同 Key 在 Redis 7.x 中的底层编码（OBJECT ENCODING）
127.0.0.1:6379> SET num 1024
127.0.0.1:6379> OBJECT ENCODING num
"int"

127.0.0.1:6379> SET short_str "hello_fastapi"
127.0.0.1:6379> OBJECT ENCODING short_str
"embstr"

# 长度超过 44 字节转为 raw
127.0.0.1:6379> SET long_str "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
127.0.0.1:6379> OBJECT ENCODING long_str
"raw"

# Redis 7.0+ 小 Hash / 小 ZSet 底层已使用 listpack
127.0.0.1:6379> HSET user:1 name "alice" role "backend"
127.0.0.1:6379> OBJECT ENCODING user:1
"listpack"

# List 底层为 quicklist（内部节点是 listpack）
127.0.0.1:6379> RPUSH jobs "job1" "job2"
127.0.0.1:6379> OBJECT ENCODING jobs
"listpack"   # Redis 7.0+ 极小 List 直接用 listpack，增大后升级为 quicklist
```

**追问点：**
- 为什么 `embstr` 编码的阈值是 44 字节（早期 3.0 是 39 字节）？ → Redis 内存分配器 jemalloc 按 8/16/32/64 字节对齐分配，64 字节正好是一个 CPU Cache Line 大小。`redisObject` 占 16 字节，`sdshdr8` 头部占 3 字节（`len` 1B + `alloc` 1B + `flags` 1B），结尾 `\0` 占 1 字节，剩余 `64 - 16 - 3 - 1 = 44` 字节。
- `Set` 的底层编码有哪些？ → 当所有元素都是整数且数量 ≤ `set-max-intset-entries`（默认 512）时用 `intset`（有序整数数组，二分查找，极省内存）；Redis 7.2+ 对小字符串 Set 也引入了 `listpack`；超出阈值后升级为 `hashtable`（`dict`）。注意编码升级是**不可逆**的，元素删减后不会降级回 `listpack`/`intset`。
- 修改一个 `embstr` 字符串（例如执行 `APPEND`）会发生什么？ → Redis 没有为 `embstr` 实现修改函数，因此任何修改操作都会先将其转为 `raw` 编码再执行修改，即使修改后总长度仍小于 44 字节。

---

### ★ 3. ZSet 底层跳表（SkipList）的原理是什么？为什么 Redis 用跳表而不用红黑树或 B+ 树？

**答案要点：**

当 ZSet 元素数量超过 `zset-max-listpack-entries`（默认 128）或单个元素超过 `zset-max-listpack-value`（默认 64 字节）时，底层编码会从 `listpack` 升级为 **`skiplist` + `dict`（哈希表）的双索引结构**：
- **`dict`**：存 `member -> score`，让 `ZSCORE` 单点查分达到 **$O(1)$**；
- **`skiplist`**：按 `score` 升序排列节点，支持 **$O(\log N)$** 的插入、删除、按分值/排名范围查询（`ZRANGEBYSCORE` / `ZRANK`）。两者通过指针共享相同的 `member` 与 `score` 对象，不重复占内存。

**跳表核心原理**：
- 跳表本质是**“带多级索引的有序双向链表”**。最底层（Level 1）包含所有节点且带 `backward` 后退指针；上层每一级都是下一级的稀疏索引，每层指针还记录了**跨度 `span`**（用来在 $O(\log N)$ 内直接算出某元素的精确排名 `ZRANK`）。
- 插入新节点时，通过随机抛硬币（概率 $p = 0.25$，最大层高 `ZSKIPLIST_MAXLEVEL = 32`）决定节点层高，无需像平衡树那样做复杂的左旋/右旋调整。

**为什么 Redis 选跳表而不是红黑树或 B+ 树？（核心四点）**
1. **范围查询极其高效**：ZSet 最核心的场景是排行榜分页与区间扫描（`ZRANGE` / `ZRANGEBYSCORE`）。跳表找到起点后沿底层链表顺序向后遍历即可，而红黑树需要做中序遍历且指针跳转频繁。
2. **内存占用更可控、更灵活**：平衡树每个节点固定 2 个子节点指针（+1 个父指针）；跳表在 $p=0.25$ 下，平均每个节点仅有 $1 / (1 - 0.25) \approx 1.33$ 个前向指针，比红黑树更省指针内存。
3. **实现简单且易于扩展排名（`span`）**：跳表插入删除只影响局部相邻节点的指针，没有全局旋转逻辑，代码量只有红黑树的几分之一，且天然适合维护 `span` 跨度。
4. **为什么不用 B+ 树？**：B+ 树的核心优势是把节点做成 16KB 磁盘页来减少**磁盘随机 IO**（如 MySQL InnoDB）；而 Redis 是**纯内存数据库**，不存在磁盘寻道瓶颈，B+ 树节点分裂/合并时的整页数组搬移在内存中反而增加了写开销。

**代码：**

```python
import random

class SkipListNode:
    """简化版跳表节点，演示 Redis 跳表的层级前进指针与 span 跨度思想"""
    def __init__(self, score: float, member: str, level: int):
        self.score = score
        self.member = member
        self.forward: list[SkipListNode | None] = [None] * level
        self.span: list[int] = [0] * level  # 记录到 forward[i] 跨越的节点数

class MiniSkipList:
    MAX_LEVEL = 32
    P = 0.25  # 与 Redis 源码 ZSKIPLIST_P 一致

    def __init__(self):
        self.header = SkipListNode(float("-inf"), "", self.MAX_LEVEL)
        self.level = 1

    def _random_level(self) -> int:
        lvl = 1
        while random.random() < self.P and lvl < self.MAX_LEVEL:
            lvl += 1
        return lvl

    def insert(self, score: float, member: str) -> None:
        update: list[SkipListNode | None] = [None] * self.MAX_LEVEL
        rank = [0] * self.MAX_LEVEL
        curr = self.header
        # 自顶向下定位每层的前驱节点，同时累计跨度
        for i in range(self.level - 1, -1, -1):
            rank[i] = 0 if i == self.level - 1 else rank[i + 1]
            while curr.forward[i] and (
                curr.forward[i].score < score
                or (curr.forward[i].score == score and curr.forward[i].member < member)
            ):
                rank[i] += curr.span[i]
                curr = curr.forward[i]
            update[i] = curr

        lvl = self._random_level()
        if lvl > self.level:
            for i in range(self.level, lvl):
                rank[i] = 0
                update[i] = self.header
                update[i].span[i] = 0
            self.level = lvl

        node = SkipListNode(score, member, lvl)
        for i in range(lvl):
            node.forward[i] = update[i].forward[i]
            update[i].forward[i] = node
            # 更新新节点与前驱节点的跨度
            node.span[i] = update[i].span[i] - (rank[0] - rank[i])
            update[i].span[i] = (rank[0] - rank[i]) + 1
        for i in range(lvl, self.level):
            update[i].span[i] += 1
```

**追问点：**
- 为什么 Redis 跳表的晋升概率 $p$ 设为 `0.25` 而不是 `0.5`？ → 这是时间与空间的权衡。$p=0.25$ 时平均每层比上层多 4 个节点，查询比较次数略微多一点点（仍为 $O(\log N)$），但平均指针数从 `2.0` 降到了 `1.33`，大幅节省了内存。
- ZSet 允许相同的 `score` 吗？如果相同怎么排序？ → 允许。跳表比较规则是先比 `score`，若 `score` 相等则按 `member` 的字典序（二进制字节序）升序排列；这也是为什么 ZSet 底层同时需要 `member` 唯一性约束。
- 既然 `dict` 和 `skiplist` 同时存在，内存会翻倍吗？ → 不会翻倍。两者共享底层的字符串指针对象（SDS），额外增加的只是哈希表桶数组指针和跳表节点的层级指针。

---

### ★ 4. Redis 为什么是单线程还能达到 10 万+ QPS？Redis 6.0+ 引入多线程改变了什么？

**答案要点：**

先纠偏一个高频误区：**Redis 从来不是“完全单线程”的进程**。从 Redis 4.0 起，后台就有独立 BIO 线程负责异步刷盘（AOF fsync）、关闭大文件、异步释放大 Key 内存（`UNLINK`）。我们常说的“Redis 单线程”，指的是 **命令执行主循环（Event Loop）由单个主线程串行执行**。

前端类比：这和 **Node.js / 浏览器主线程 Event Loop** 如出一辙——单线程执行 JS / Redis 命令本身避免了锁竞争，高并发靠非阻塞 I/O 多路复用撑起来。

**为什么单线程还能跑出 10 万+ QPS？**
1. **纯内存操作**：数据全在内存里，纳秒级访问，相比磁盘寻道（毫秒级）快了 5 个数量级。
2. **高效的底层数据结构**：SDS、dict、listpack、跳表等大多是 $O(1)$ 或 $O(\log N)$ 复杂度。
3. **基于 epoll/kqueue 的 I/O 多路复用（Reactor 模式）**：单线程通过内核事件通知同时监听数万个 Socket 连接，只有就绪的连接才触发读写，彻底消除线程阻塞等待。
4. **无上下文切换与锁开销**：没有多线程竞争共享数据带来的加锁/解锁、死锁和 CPU 缓存行伪共享损耗。

**Redis 6.0+ 为什么要引入多线程？改了什么？**
- **瓶颈转移**：随着网卡进入万兆时代，纯内存命令执行极快，性能瓶颈不再是 CPU 计算，而是 **Socket 网络数据包的读写与 RESP 协议解析**。
- **多线程模型（Threaded I/O）**：Redis 6.0+ 引入了多个 **I/O 线程**，专门负责**并行读取 Socket 请求 + 解析命令**，以及**并行将响应写回 Socket**；但是**核心命令执行阶段依然由单主线程串行完成**！
- **结论**：Redis 6.0/7.x 依然**完全保证命令执行的原子性与线程安全**，不会因为开启多线程而引入并发读写竞态；开启后在大流量/大 Value 网络吞吐场景下 QPS 可提升 1.5~2 倍。

**代码：**

```conf
# redis.conf — Redis 6.0 / 7.x 多线程网络 I/O 生产配置建议
# 默认关闭（io-threads 1），仅在 4 核以上且网络 I/O 成为瓶颈（CPU 跑满且主要是系统态 sys）时开启
# 推荐设为物理核数的 50%~75%，不要超过 8（收益递减）
io-threads 4

# 仅设置 io-threads 默认只对“写回 Socket”启用多线程；开启下面配置才会同时对“读请求+解析”启用多线程
io-threads-do-reads yes
```

**追问点：**
- 既然命令执行是单线程，为什么还会出现并发安全问题（如超卖）？ → 单条命令（如 `DECR`）是原子的，但业务逻辑往往是“多条命令组合”（先 `GET` 库存，应用层判断 > 0，再 `DECR`），多条命令之间会穿插其他客户端请求，导致竞态条件。解决方案是改用单条原子命令、Lua 脚本或分布式锁。
- 什么情况下开启 `io-threads` 反而效果不明显甚至变慢？ → 当机器核数很少（如 2 核容器）或瓶颈在慢命令（如 `KEYS *`、BigKey、`SMEMBERS`）时，主线程执行命令本身卡住了，多开 I/O 线程反而增加线程间同步协调开销。
- Redis 8.0 在多线程方面有什么进一步演进？ → Redis 8.0 进一步优化了异步 I/O 线程架构，使 I/O 线程可以更彻底地卸载网络读写、TLS 加解密和命令解析工作，并允许主线程与 I/O 线程之间更少阻塞，吞吐进一步提升，但命令执行核心仍坚持无锁单线程模型。

---

### 5. Redis 哈希表（dict）的渐进式 Rehash 原理及扩容缩容触发条件

**答案要点：**

Redis 的整个键空间（DB 中的所有 Key）以及大 Hash、大 Set 底层都是 `dict`（拉链法解决哈希冲突的哈希表）。如果一个千万级 Key 的哈希表一次性扩容，单线程会被阻塞数秒，导致雪崩。因此 Redis 设计了**渐进式 Rehash（Incremental Rehashing）**。

**1. 扩容与缩容触发条件（负载因子 `load_factor = used / size`）：**
- **扩容条件**：
  - 当前没有执行 `BGSAVE` 或 `BGREWRITEAOF` 子进程时：`load_factor >= 1` 触发扩容；
  - 正在执行 `BGSAVE` / `BGREWRITEAOF` 时：为避免触发大量写时复制（COW）内存暴涨，阈值放宽到 `load_factor >= 5` 才强制扩容。
  - 新表大小 `ht[1]` 为第一个大于等于 `ht[0].used * 2` 的 $2^n$。
- **缩容条件**：`load_factor < 0.1` 时触发缩容，新表大小为第一个大于等于 `ht[0].used` 的 $2^n$（最小 4）。

**2. 渐进式 Rehash 核心流程：**
- 每个 `dict` 内部维护两张哈希表 `ht[0]`（旧表）和 `ht[1]`（新表），以及一个进度索引 `rehashidx`（平时为 `-1`）。
- 触发 Rehash 时，为 `ht[1]` 分配空间并将 `rehashidx = 0`。
- **化整为零迁移**：后续每次对该 `dict` 执行 **增删改查** 时，顺带将 `ht[0]` 上 `rehashidx` 索引位置的一整个桶链表迁移到 `ht[1]`，然后 `rehashidx++`；此外 Redis 定时任务 `serverCron` 也会每次花 1ms 主动搬迁，防止冷表长期迁不完。
- **迁移期间的读写路由规则**：
  - **查 / 删 / 改**：先查 `ht[0]`，找不到再查 `ht[1]`；
  - **新增（INSERT）**：**一律只写入 `ht[1]`**，确保 `ht[0]` 只减不增，最终清空。
- 迁移完成后，释放 `ht[0]`，将 `ht[1]` 设为新的 `ht[0]`，`rehashidx` 重置为 `-1`。

**代码：**

```python
# 用 Python 伪代码直观呈现 Redis dict 渐进式 Rehash 的路由与分步搬迁逻辑
class ProgressiveDict:
    def __init__(self, cap: int = 4):
        self.ht0: list[list[tuple[str, object]]] = [[] for _ in range(cap)]
        self.ht1: list[list[tuple[str, object]]] | None = None
        self.rehashidx: int = -1  # -1 表示未处于 rehash 状态
        self.used0: int = 0

    @property
    def is_rehashing(self) -> bool:
        return self.rehashidx != -1

    def _rehash_step(self, steps: int = 1) -> None:
        """每次读写顺带搬迁 1 个非空桶"""
        if not self.is_rehashing or self.ht1 is None:
            return
        empty_visits = steps * 10  # 防止连续扫描过多空桶阻塞主线程
        while steps > 0 and self.used0 > 0:
            if not self.ht0[self.rehashidx]:
                self.rehashidx += 1
                empty_visits -= 1
                if empty_visits == 0:
                    return
                continue
            for k, v in self.ht0[self.rehashidx]:
                idx = hash(k) % len(self.ht1)
                self.ht1[idx].append((k, v))
                self.used0 -= 1
            self.ht0[self.rehashidx] = []
            self.rehashidx += 1
            steps -= 1
        if self.used0 == 0:
            self.ht0, self.ht1, self.rehashidx = self.ht1, None, -1

    def set(self, key: str, value: object) -> None:
        if self.is_rehashing:
            self._rehash_step(1)
            target = self.ht1  # 新增一律写入 ht1
        else:
            target = self.ht0
        assert target is not None
        bucket = target[hash(key) % len(target)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        if target is self.ht0:
            self.used0 += 1
```

**追问点：**
- Rehash 期间如果哈希桶里全是空桶，`rehashidx` 一次扫完几百万个空桶不也会阻塞主线程吗？ → 不会！Redis 源码中设置了 `empty_visits = n * 10`（单步最多跳过 10 个空桶），达到上限立即返回，把 CPU 交还主循环。
- 为什么 `BGSAVE` 期间要把扩容负载因子从 `1` 提高到 `5`？ → `BGSAVE` 会 `fork` 出子进程，操作系统使用写时复制（COW）。如果此时触发 Rehash，主进程会大量修改旧表和新表内存页，导致几乎所有共享内存页都被复制一份，物理内存可能瞬间翻倍引发 OOM。
- `SCAN` 命令在 Rehash 期间如何避免漏扫或大量重复？ → `SCAN` 采用**高位进位加法（reverse binary iteration）**遍历游标，使得哈希表翻倍扩容或减半缩容时，原桶分裂后的新桶位置刚好落在后续待扫描路径上，保证不漏掉始终存在的 Key（但可能返回少量重复 Key，业务侧需做幂等去重）。

---

### 6. Bitmap、HyperLogLog 与 Redis Stream 的底层实现与大厂选型细节

**答案要点：**

这三种进阶结构是面试区分“初级只会 SET/GET”与“中高级会做架构裁剪”的分水岭：

1. **Bitmap（位图）**：
   - **底层**：本质就是普通 `String`（SDS），最大 512MB 即 $2^{32}$ bit（约 42.9 亿位）。
   - **优势与实战**：支持极速按位布尔运算 `BITOP AND/OR/XOR/NOT`。例如求“连续 7 天登录的用户数”，只需对 7 天的 Bitmap 执行 `BITOP AND`，再 `BITCOUNT`。
   - **大坑**：① 必须用**连续紧凑的自增整型 ID** 做 offset，千万别把雪花 ID（64 位）直接塞进 offset，会导致瞬间分配 512MB 内存甚至报错；② 极度稀疏场景（10 亿 ID 里只活跃 1 万人）用 Bitmap 反而浪费内存，应换用 **Roaring Bitmap** 或普通 Set。
2. **HyperLogLog（HLL）**：
   - **底层**：基于伯努利试验与调和平均数估算基数，内部将元素哈希值分成 $2^{14} = 16384$ 个桶（每个桶 6 bit 记录前导零最大长度），总大小固定为 $16384 \times 6 / 8 = 12\text{KB}$，且支持稀疏编码（元素少时不到 1KB）自动升级稠密编码。
   - **大厂选型**：日活/页面 UV 统计、跨天 UV 合并（`PFMERGE`），完美替代占用数 GB 的 Set。但**只写不查个体**，需要判断“某用户是否访问过”时不能用 HLL，需用 Bitmap 或布隆过滤器。
3. **Redis Stream**：
   - **底层**：基于 **Radix Tree（基数树）+ listpack** 实现的持久化消息日志。每条消息有全局递增的 ID（默认 `毫秒时间戳-序号`）。
   - **核心能力**：对比 List（无消费组、消费即删、丢消息）和 Pub/Sub（不持久化、离线即丢），Stream 完整支持 **消费者组（Consumer Group）**、**Pending 列表（PEL，记录已投递未 ACK 的消息）**、**崩溃转移（`XAUTOCLAIM`）** 与 **历史消息回溯**。
   - **选型边界**：适合中小流量、不想额外运维 Kafka/RabbitMQ 的异步解耦与轻量级事件流；但 Redis 本质仍是内存存储且主从异步复制可能丢消息，金融级高可靠、TB 级海量堆积场景依然应选 Kafka / RabbitMQ。

**代码：**

```python
from redis.asyncio import Redis

async def consume_order_stream(r: Redis, consumer_name: str) -> None:
    stream_key = "stream:orders"
    group_name = "cg:order_workers"

    # 1. 创建消费者组（mkstream=True 表示流不存在时自动创建）
    try:
        await r.xgroup_create(stream_key, group_name, id="0", mkstream=True)
    except Exception:
        pass  # 组已存在（BUSYGROUP）则忽略

    # 2. 阻塞拉取未分配的新消息（">" 表示只读从未投递给组内任何消费者的新消息）
    messages = await r.xreadgroup(
        groupname=group_name,
        consumername=consumer_name,
        streams={stream_key: ">"},
        count=10,
        block=5000,
    )
    for _, entries in messages:
        for msg_id, fields in entries:
            try:
                # 执行业务处理（需保证幂等）
                print(f"processing {msg_id}: {fields}")
                # 处理成功后显式 ACK，从 Pending List（PEL）中移除
                await r.xack(stream_key, group_name, msg_id)
            except Exception as exc:
                print(f"failed {msg_id}: {exc}")  # 留在 PEL 中，等待 XAUTOCLAIM 重试
```

**追问点：**
- 如果 Redis Stream 某个消费者挂了，它领走但还没 `XACK` 的消息怎么办？ → 这些消息会一直留在消费者组的 PEL（Pending Entries List）里。可以由监控协程定期调用 `XAUTOCLAIM`（Redis 6.2+），将空闲超过阈值（如 60 秒）的消息自动抢占转移给健康消费者重试，并检查重试次数超过上限后打入死信队列。
- `PFCOUNT` 合并多个 HyperLogLog 时为什么会有性能损耗？ → 如果合并几十个大 HLL 键，Redis 需要临时分配 12KB 缓冲区逐桶取最大值。高并发实时接口不要每次请求都 `PFCOUNT key1 key2 ... key30`，应该离线定时 `PFMERGE` 生成汇总键缓存。
- 怎么用 Bitmap 做 30 天内“连续签到 7 天”的查询？ → 后端拉取该用户所在月份的字节切片（或按天维护用户维度的 Bitmap，key 为 `sign:user:{uid}:202604`，offset 为日期 0~30），再用 `BITFIELD GET u31 0` 一次取出一个 31 位整数，在内存里通过位运算（右移判断连续 1 的个数）微秒级完成计算，极省 Redis CPU。

---

## 二、持久化、内存管理与高可用

### ★ 7. RDB、AOF 与混合持久化的区别是什么？`fork` 写时复制（COW）会带来哪些线上风险？

**答案要点：**

Redis 数据全在内存中，重启即失，因此需要持久化机制将数据落盘。

| 维度 | RDB（内存快照） | AOF（追加写日志） | 混合持久化（Redis 4.0+ 默认开启） |
| :--- | :--- | :--- | :--- |
| **原理** | `BGSAVE` fork 子进程将某一时刻全量内存二进制压缩落盘 | 记录每条写命令到缓冲区，按策略刷盘（`always`/`everysec`/`no`） | AOF 重写时，前半段写入 **RDB 二进制快照**，后半段追加重写期间的 **AOF 增量命令** |
| **数据安全性** | 较差（可能丢失最后一次快照后的几分钟数据） | 高（`everysec` 最多丢 1 秒数据） | 高（同 AOF `everysec`） |
| **恢复速度** | 极快（直接加载二进制快照） | 慢（逐条重放所有历史命令） | **极快**（加载 RDB 部分 + 少量增量命令） |
| **文件体积** | 紧凑、体积小，适合冷备与主从全量同步 | 体积较大，需定期 `BGREWRITEAOF` 瘦身 | 兼具 RDB 小体积与 AOF 低丢失 |

**`fork` 与写时复制（Copy-On-Write, COW）的两大线上致命风险：**
1. **主线程瞬间阻塞（`fork` 耗时）**：`BGSAVE` 和 `BGREWRITEAOF` 都需要主线程调用系统调用 `fork()` 创建子进程。虽然 `fork` 不复制物理内存，但必须复制进程的**页表（Page Table）**。如果单个 Redis 实例内存高达 20GB+，页表本身就几十 MB，复制页表会导致主线程卡顿几十甚至数百毫秒（可通过 `INFO stats` 观察 `latest_fork_usec`）。
2. **内存翻倍触发 OOM（COW 写放大）**：`fork` 后父子进程共享只读物理内存页。一旦主进程此时有高频写请求（尤其是触发 Rehash 或修改大 Key），操作系统会触发缺页中断，把被修改的 4KB 内存页**复制一份新副本**再修改。极端写高峰时内存占用会逼近原来的 **2 倍**，直接被 Linux OOM Killer 杀掉！

**生产规避规范：**
- 单实例内存严格控制在 **10GB 以内**（大内存靠 Cluster 水平分片）；
- 服务器预留至少 30%~50% 物理内存，或关闭主节点 RDB、只在从节点做 RDB 冷备；
- 禁用 Linux 透明大页（THP，`transparent_hugepage=never`），否则单次 COW 会复制 **2MB** 大页而非 4KB 普通页，延迟和内存放大 512 倍！

**代码：**

```conf
# redis.conf — 生产推荐的混合持久化与 AOF 配置（Redis 7.x）
appendonly yes
appendfilename "appendonly.aof"
appenddirname "appendonlydir"      # Redis 7.0+ Multi-Part AOF 目录（base + incr + manifest）
appendfsync everysec               # 性能与安全最佳平衡：后台线程每秒刷盘一次

# 开启 RDB + AOF 混合持久化
aof-use-rdb-preamble yes

# 防止 AOF 重写时阻塞主线程的 fsync（代价是极端宕机可能多丢重写期间的几十秒日志）
no-appendfsync-on-rewrite yes

# AOF 自动重写触发条件：比上次重写后增长 100% 且体积 >= 64MB
auto-aof-rewrite-percentage 100
auto-aof-rewrite-min-size 64mb
```

**追问点：**
- Redis 7.0 的 Multi-Part AOF（多部分 AOF）解决了什么痛点？ → Redis 7.0 之前，AOF 重写期间主线程的新写命令要同时写入当前 AOF 缓冲区和 `aof_rewrite_buf`，重写结束还要通过管道发给子进程合并，既占双倍内存又产生额外 CPU 拷贝。7.0 把 AOF 拆分为 `base`（全量基线文件）+ 多个 `incr`（增量文件）+ `manifest`（清单文件），重写时直接新开一个 `incr` 文件即可，彻底消除了重写缓冲区的内存与 CPU 浪费。
- 为什么 AOF 是“先执行命令，再写日志”（Write After Log），而 MySQL InnoDB 是 WAL（先写 Redo Log 再改内存）？ → Redis 不做语法检查前不落盘，先执行成功再记 AOF 可以避免把语法错误或无效命令记进日志污染恢复流程，也不阻塞当前写命令的执行（但也意味着刚执行完还没刷盘就宕机会丢这 1 条数据）。
- 线上如果 `appendfsync everysec` 遇到磁盘 I/O 极其繁忙，主线程也会被阻塞吗？ → 会！主线程在写 AOF 缓冲区前会检查上一次后台线程 `fsync` 是否超过 2 秒还没完成；如果超过了，主线程会强制阻塞等待磁盘刷盘结束，这就是为什么磁盘 IO 满载会导致 Redis RT 飙升。

---

### ★ 8. Redis 过期 Key 的删除策略（惰性删除 + 定期删除）及 8 种内存淘汰策略怎么选？

**答案要点：**

先分清两个完全不同的概念：
- **过期删除策略**：处理**设置了 TTL 且已经过期**的 Key，决定何时回收它们的内存；
- **内存淘汰策略（Eviction）**：当已用内存达到 `maxmemory` 上限时，无论 Key 过没过期，决定**踢掉谁**来腾空间。

**1. 过期 Key 删除策略：惰性删除 + 定期删除组合**
- 为什么不用“定时删除（每个 Key 建一个定时器）”？ → 几百万个 Key 建几百万个定时器会把 CPU 跑满。
- **惰性删除（Lazy Expiration）**：访问 Key 时才检查是否过期，过期则删除并返回空。优点省 CPU，缺点是“已过期但再也没人访问的冷 Key”会长期赖在内存里造成内存泄漏。
- **定期删除（Active Expiration）**：Redis 默认每秒执行 10 次（`hz 10`）定时任务：从设置了过期时间的字典中**随机抽取 20 个 Key**，删除其中已过期的；如果过期比例超过 **25%**，就继续再抽 20 个，直到过期比例 < 25% 或本次执行时间达到上限（默认 25ms）立刻停止，避免阻塞正常请求。

**2. 8 种内存淘汰策略与选型建议：**

| 分类 | 策略名称 | 淘汰规则 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **不淘汰** | `noeviction`（默认） | 内存满后直接拒绝所有写命令并报错 OOM（读和删正常） | **Redis 当持久化数据库或消息队列/分布式锁使用时必选**，绝不能静默丢锁 |
| **全键空间** | `allkeys-lru` | 从所有 Key 中淘汰最近最久未使用的（近似 LRU） | 纯缓存场景，通用首选，业务有明显热点局部性 |
| **全键空间** | `allkeys-lfu` | 从所有 Key 中淘汰访问频率最低的（Redis 4.0+ 近似 LFU） | **长尾扫描多、热点极其集中的高并发缓存首选**（抗偶发批量扫描污染） |
| **全键空间** | `allkeys-random` | 从所有 Key 中随机淘汰 | 所有 Key 访问概率完全均匀 |
| **仅过期键** | `volatile-lru` / `volatile-lfu` | 仅从设置了 TTL 的 Key 中按 LRU / LFU 淘汰 | 同一个 Redis 混存了“永久配置数据”和“临时缓存数据” |
| **仅过期键** | `volatile-ttl` | 仅从设置了 TTL 的 Key 中优先淘汰剩余寿命最短的 | 优先清理快过期的缓存 |
| **仅过期键** | `volatile-random` | 仅从设置了 TTL 的 Key 中随机淘汰 | 较少使用 |

**代码：**

```conf
# redis.conf — 纯缓存集群推荐配置
maxmemory 8gb
maxmemory-policy allkeys-lfu

# 近似 LRU/LFU 每次随机采样的候选 Key 数量（默认 5，调到 10 更接近真实 LRU/LFU，略增 CPU）
maxmemory-samples 10

# 开启异步淘汰（淘汰大 Key 时交由后台线程释放，避免阻塞主线程）
lazyfree-lazy-eviction yes
lazyfree-lazy-expire yes
lazyfree-lazy-server-del yes
```

**追问点：**
- Redis 的 LRU 是严格意义上的双向链表 LRU 吗？ → 不是！维护千万级 Key 的全局双向链表不仅指针开销巨大，每次读取都要挪动节点也太耗 CPU。Redis 采用**近似 LRU**：每个 `redisObject` 记录 24 位最近访问时间戳 `lru`，淘汰时随机采样 `maxmemory-samples`（默认 5）个 Key，结合一个大小为 16 的候选池踢掉最老的那个。
- 既然有了 LRU，为什么 Redis 4.0 还要推出 LFU？ → LRU 有**缓存污染问题**：如果一个冷门 Key 平时从不访问，某天被离线脚本偶然扫了一次，LRU 会认为它是“刚用过的热数据”，反而把真正高频但刚好 1 秒前没被访问的热 Key 淘汰了。LFU 把 24 位 `lru` 字段拆成 `16 位上次衰减时间（分钟）+ 8 位对数访问频次计数器（最大 255）`，还会随时间衰减，能精准保住真正的高频热 Key。
- 从节点（Replica）会自己主动执行定期删除过期 Key 吗？ → 不会！为了保证主从数据严格一致，从节点**不会主动删除过期 Key**，而是等主节点过期删除后，生成一条 `DEL` 命令同步给从节点。但在 Redis 3.2+，客户端读从节点时如果发现 Key 逻辑上已过期，从节点会直接返回空（不返回脏数据），但依然等主节点下发 `DEL` 才真正释放内存。

---

### 9. Redis 主从复制的全量同步与增量同步（repl_backlog_buffer）流程解析

**答案要点：**

主从复制（Master-Replica）是 Redis 读写分离和高可用（哨兵/集群）的基石。同步过程默认是**异步复制**，核心分为**全量同步**与**增量同步（部分重同步）**。

**1. 两个关键元数据：**
- **`runid`（`replid`）**：主节点启动生成的 40 位随机唯一标识；
- **`offset`（复制偏移量）**：主从各自维护的已同步字节数，通过对比 `master_repl_offset` 和 `slave_repl_offset` 判断延迟；
- **`repl_backlog_buffer`（复制积压缓冲区）**：主节点维护的一个**固定大小的环形缓冲区**（默认 1MB），主节点每执行写命令，除发给从节点外，还会顺手写一份进这个环形缓冲区。

**2. 全量同步（Full Resynchronization）流程（首次接入或断连太久）：**
1. 从节点发送 `PSYNC ? -1`；
2. 主节点响应 `+FULLRESYNC <replid> <offset>`；
3. 主节点执行 `BGSAVE` 生成 RDB 快照并发送给从节点（期间的新写命令暂存在该从节点专属的 **`replication buffer`** 内存缓冲区中）；
4. 从节点清空自身旧数据，加载 RDB；
5. 主节点把 `replication buffer` 中的增量命令发给从节点重放，进入实时命令传播阶段。

**3. 增量同步（Partial Resynchronization）流程（网络短暂闪断后重连）：**
1. 从节点重连后发送 `PSYNC <old_replid> <slave_offset>`；
2. 主节点检查 `replid` 是否匹配，且 `slave_offset` 之后的数据**是否还在 `repl_backlog_buffer` 环形缓冲区里**；
3. 如果还在，回复 `+CONTINUE`，仅把断连期间缺失的增量字节流发给从节点，秒级追平；
4. 如果已被新写入的数据覆盖掉，则无奈退化为**全量同步**。

**代码：**

```conf
# redis.conf — 主节点主从复制防全量风暴关键调优
# 1. 调大复制积压缓冲区（默认仅 1MB，高写入场景几秒就被覆盖！）
# 计算公式：repl-backlog-size = 2 * 写入峰值速度(MB/s) * 允许断连恢复时间(s)
repl-backlog-size 256mb

# 2. 开启无盘复制（Diskless Replication）：主节点直接把 RDB 通过 Socket 发给从节点，不写本地磁盘
# 适合磁盘 I/O 较慢但网络带宽充足的云服务器环境
repl-diskless-sync yes
repl-diskless-sync-delay 5

# 3. 适当放宽从节点输出缓冲区限制，防止全量同步期间高写入导致主节点强行断开从节点陷入死循环
client-output-buffer-limit replica 512mb 256mb 60
```

**追问点：**
- 什么是“复制风暴”，如何避免？ → 如果一个主节点挂了 10 个从节点同时重启，主节点同时响应全量同步会占满网卡与 CPU；或者 `client-output-buffer-limit replica` 设太小，全量同步未完成就被踢掉重来，陷入无限全量同步死循环。应对方式：采用**主-从-从级联架构**分摊主节点同步压力、调大 `repl-backlog-size` 和 `client-output-buffer-limit replica`。
- `repl_backlog_buffer` 和 `replication buffer` 有什么区别？ → `repl_backlog_buffer` 是**整个主节点唯一共享**的环形缓冲区，用于断线重连后的增量补发，写满会覆盖旧数据；`replication buffer` 是主节点为**每个从节点单独分配**的客户端输出缓冲区，用于暂存全量/实时传播期间来不及发出的命令，写满会直接断开对应从节点连接。
- Redis 主从复制为什么支持“读写分离”却经常不建议盲目开启？ → 因为主从是异步复制，存在主从延迟，刚写完立刻读从节点可能读到旧值（写后读不一致）；另外如果从节点分摊了大量读请求却配置了不同策略，反而增加运维复杂度。高并发写读场景通常优先用 **Redis Cluster 水平分片**而非靠从节点扛读。

---

### ★ 10. Redis 哨兵（Sentinel）如何实现主节点故障检测（主观/客观下线）与自动故障转移？

**答案要点：**

Redis 主从架构下主节点宕机无法自动切换，**Sentinel（哨兵）** 是独立部署的监控集群（生产至少 **3 节点奇数部署**），核心职责是：**监控（Monitoring）、通知（Notification）、自动故障转移（Failover）与配置中心（Service Discovery）**。

**完整故障转移 4 步曲：**
1. **主观下线（SDOWN，Subjectively Down）**：
   - 每个哨兵每秒向主/从节点和其他哨兵发 `PING` 心跳。若某哨兵在 `down-after-milliseconds`（如 5000ms）内未收到主节点有效回复，就会单方面把主节点标记为**主观下线**（可能只是当前哨兵自身网络抖动）。
2. **客观下线（ODOWN，Objectively Down）**：
   - 发现主观下线的哨兵向其他哨兵发送 `SENTINEL is-master-down-by-addr` 询问。当确认主节点不可达的哨兵数达到配置文件中的 **`quorum`（法定人数，通常设为 `N/2 + 1`）** 时，主节点被正式判定为**客观下线**。
3. **选举 Leader 哨兵（基于 Raft 算法）**：
   - 故障转移不能多个哨兵同时执行，必须先选出一个 Leader 哨兵来统筹。发现客观下线的哨兵会拉票，每个哨兵在每个纪元（epoch）只能投一票，拿到 **超过半数哨兵票数且 `>= quorum`** 的节点当选 Leader。
4. **选新主 + 切换 + 通知客户端**：
   - **筛选健康从节点**：剔除已下线、断连时间过长（超过 `down-after-milliseconds * 10`）的从节点；
   - **三层打分选新主**：① 优先 `replica-priority`（优先级数值越小越优先，0 表示永不参选）；② 优先级相同则选 **复制偏移量 `offset` 最大**（数据最完整）的；③ 还相同则选 **`runid` 字典序最小**的；
   - **执行切换**：Leader 给新主发 `REPLICAOF NO ONE`，给其他从节点发 `REPLICAOF <new_master>`，并通过 Pub/Sub 的 `+switch-master` 频道通知客户端更新连接地址；旧主复活后自动降级为新主的从节点。

**代码：**

```python
from redis.asyncio.sentinel import Sentinel

async def create_sentinel_clients() -> tuple:
    """Python redis.asyncio 连接哨兵集群：客户端自动感知主从切换，无需硬编码主节点 IP"""
    sentinel = Sentinel(
        [
            ("10.0.1.11", 26379),
            ("10.0.1.12", 26379),
            ("10.0.1.13", 26379),
        ],
        socket_timeout=0.5,
        sentinel_kwargs={"password": "sentinel_secret_pass"},
    )
    # 自动获取当前 Master 连接池（切换主节点后自动重连新 Master）
    master = sentinel.master_for(
        "mymaster",
        password="redis_secret_pass",
        socket_timeout=1.0,
        decode_responses=True,
    )
    # 若需读从节点，可获取 Replica 客户端
    replica = sentinel.slave_for(
        "mymaster",
        password="redis_secret_pass",
        socket_timeout=1.0,
        decode_responses=True,
    )
    return master, replica
```

**追问点：**
- 为什么哨兵集群至少要部署 **3 个节点**而不是 2 个？ → Leader 选举要求票数 **严格大于总节点数的一半（`N/2 + 1`）**。如果只部署 2 个哨兵，半数以上是 2 票，只要任意 1 个哨兵挂掉就永远凑不够 2 票，丧失容错能力；3 节点允许挂 1 个仍能选出 Leader，且奇数节点相比偶数节点容错率更高且更省机器。
- 哨兵故障转移期间，业务请求会怎样？ → 在检测超时（`down-after-milliseconds`）+ 选主切换的几秒到十几秒窗口期内，写请求会短暂失败（连接拒绝或 `READONLY` 报错）。业务代码需要做好合理超时、幂等重试与降级兜底。
- 哨兵能解决单机内存瓶颈和写性能瓶颈吗？ → 不能！哨兵模式本质上依然只有一个主节点对外提供写服务，所有数据全量存在单台机器内存里。突破单机内存和写 QPS 上限必须使用 **Redis Cluster**。

---

### 11. Redis Cluster 集群架构：16384 哈希槽路由、MOVED/ASK 重定向与 Hash Tag

**答案要点：**

Redis Cluster 是官方去中心化分布式分片集群方案，同时解决**高可用（每个分片配主从）**与**水平扩展（数据分散在多个主节点，写 QPS 线性增长）**。

**1. 16384 个哈希槽（Hash Slot）：**
- Cluster 将整个键空间划分为 **16384（$2^{14}$）个槽**，均匀分配给各个 Master 节点。
- 路由公式：`slot = CRC16(key) % 16384`（实际位运算 `& 16383`）。
- **为什么是 16384 而不是 65536？**
  1. 节点间通过 Gossip 协议每秒互发心跳包，消息头里携带一个表示本节点负责哪些槽的 **Bitmap**：16384 bit 仅占 **2KB**，而 65536 bit 要占 8KB，会显著浪费集群带宽；
  2. Redis Cluster 官方建议节点数不超过 1000 个，16384 个槽已经足够把数据均匀打散到几百个节点上；
  3. 槽位太少（如 1024）会导致扩缩容粒度太粗、数据倾斜。

**2. 智能客户端（Smart Client）与重定向机制：**
- 客户端启动时缓存一份本地 `Slot -> Node` 路由表，绝大多数请求直接精准发往目标节点（1 跳直达）。
- **`MOVED` 重定向（永久迁移）**：如果槽已经迁移到新节点，旧节点返回 `MOVED <slot> <new_ip>:<new_port>`，客户端立刻刷新本地路由表并重发请求。
- **`ASK` 重定向（正在迁移中）**：如果某个槽正处于迁移半途，旧节点找不到该 Key 时返回 `ASK <slot> <target_ip>:<port>`；客户端**不更新本地路由表**，仅对本次请求先向目标节点发 `ASKING` 再发原命令。

**3. 跨槽多 Key 操作限制与 Hash Tag：**
- 在 Cluster 下，`MGET`、`MSET`、`SINTER`、事务或 Lua 脚本涉及多个 Key 时，要求这些 Key **必须落在同一个 Slot**，否则报错 `CROSSSLOT Keys in request don't hash to the same slot`。
- **Hash Tag 解决方案**：在 Key 中用大括号 `{...}` 包裹公共标签，Redis 只会对 `{}` 内的子串计算 CRC16。例如 `order:{user_42}:info` 和 `order:{user_42}:items` 必定落入同一个槽！但切忌把所有业务 Key 都用同一个大标签，否则会导致**严重的数据倾斜与单分片热点**。

**代码：**

```python
from redis.asyncio.cluster import RedisCluster, ClusterNode

async def demo_cluster_hash_tag() -> None:
    nodes = [
        ClusterNode("10.0.2.11", 6379),
        ClusterNode("10.0.2.12", 6379),
        ClusterNode("10.0.2.13", 6379),
    ]
    # RedisCluster 是 Smart Client，自动维护槽位映射与处理 MOVED/ASK 重定向
    async with RedisCluster(startup_nodes=nodes, decode_responses=True) as rc:
        uid = "user_42"
        # 使用 Hash Tag {user_42} 保证两个 Key 路由到同一 Slot，从而支持 MSET/MGET 和 Lua 原子操作
        k1 = f"profile:{{{uid}}}"
        k2 = f"balance:{{{uid}}}"
        await rc.mset({k1: '{"name":"Alice"}', k2: "100"})
        res = await rc.mget([k1, k2])
        print(res)
```

**追问点：**
- 如果 Redis Cluster 中有一个主节点和它所有的从节点同时挂了，整个集群还能提供服务吗？ → 取决于配置 `cluster-require-full-coverage`：默认 `yes`（只要有任意 1 个槽不可用，整个集群全部拒绝服务，保证一致性）；生产高可用场景通常改为 **`no`**，让剩余健康的槽位继续对外提供服务，把故障爆炸半径控制在单分片内。
- Redis Cluster 扩容加节点时，迁移槽数据会阻塞线上服务吗？ → 迁移以**单个 Key** 为粒度使用 `MIGRATE` 命令逐个搬移，小 Key 基本无感；但如果槽里存在 **BigKey（如几百 MB 的 Hash）**，`MIGRATE` 同步序列化传输会阻塞源节点和目标节点数秒，因此集群扩缩容前必须先清理 BigKey。
- 跨分片的 `MGET` 在业务中实在避不开怎么办？ → 客户端（如 `redis-py` 的 `RedisCluster`）内部会按 Slot 把 Key 分组，并发向不同分片节点发起多路 `MGET`（或 Pipeline），最后按原顺序聚合返回；但注意这样失去了跨 Key 原子性。

---

### 12. 哨兵模式 vs Cluster 集群架构对比，以及高并发下主从复制脑裂丢数据怎么防？

**答案要点：**

**1. 哨兵模式（Sentinel）vs Redis Cluster 架构选型对比：**

| 对比维度 | 主从 + 哨兵（Sentinel） | Redis Cluster（官方分片集群） |
| :--- | :--- | :--- |
| **数据分布** | 全量数据存在单台主节点（从节点全量拷贝） | 按 16384 槽水平分片到多个主节点 |
| **写性能与内存上限** | 受单机内存（建议 ≤10GB）和单核写 QPS 限制 | 随主分片数线性扩展，轻松支撑百 GB 内存与百万 QPS |
| **多 Key 命令 / 事务 / Lua** | 100% 原生无限制 | 必须落在同一 Slot（依赖 Hash Tag） |
| **最小高可用部署成本** | 1 主 1 从 + 3 哨兵（可与业务或轻量节点混布） | 至少 3 主 3 从 = 6 个 Redis 实例 |
| **多库（SELECT 0~15）** | 支持 | 仅支持 `db0` |
| **选型建议** | 数据量 < 10GB、写 QPS < 5 万、重度依赖多 Key 事务的中小型系统 | 数据量 > 10GB 或高并发写入、要求平滑在线扩容的中大型系统 |

**2. 主从复制脑裂（Split-Brain）现象与防护：**
- **脑裂是怎么发生的？**
  主节点因为网络分区（如机房交换机抖动）与哨兵和从节点失联，但**主节点进程本身没死，且旧客户端依然连着旧主在疯狂写入**。此时哨兵判定旧主下线，把某个从节点提拔成了新主。网络恢复后，哨兵会把旧主强制降级为新主的从节点并触发全量同步——**旧主清空自身数据，分区期间写入旧主的所有数据永久丢失！**
- **两大核心防护参数（`redis.conf`）：**
  - `min-replicas-to-write 1`：主节点必须至少连接着 1 个健康从节点，否则拒绝接受写请求；
  - `min-replicas-max-lag 10`：从节点与主节点的数据复制心跳延迟不得超过 10 秒。
- **原理**：一旦旧主发生网络孤立，最多 10 秒后它就会发现自己满足不了上述两个条件，**主动拒绝客户端写入**，从而把脑裂期间可能丢失的数据窗口压缩到极短（需权衡：`min-replicas-max-lag` 设得过小会在网络轻微抖动时误拒正常写请求）。

**代码：**

```conf
# redis.conf — 防脑裂与最小化异步复制丢数据配置（Redis 5.0+ 关键词为 replicas）
# 至少有 1 个从节点在线且复制延迟不超过 5 秒，主节点才允许写入
min-replicas-to-write 1
min-replicas-max-lag 5

# 注意：若只有 1 主 1 从架构，当唯一从节点正常维护重启时，开启上述配置会导致主节点拒绝写入！
# 因此生产防脑裂通常配合 1 主 2 从（允许 1 个从节点维护/宕机）使用。
```

**追问点：**
- 加上 `min-replicas-to-write` 就能保证主从切换 100% 不丢数据吗？ → 不能！因为 Redis 主从复制本质仍是异步的，在 `min-replicas-max-lag` 检测生效前的几秒内，或者主节点刚写完还没发给从节点就突然断电，依然可能丢失极少量数据。所以 Redis **只适合做缓存和可重建状态**，强一致账务数据必须落 MySQL。
- 哨兵集群发生“异步复制丢锁”怎么办？ → 如果业务用 Redis 做分布式锁，在旧主加锁成功但还没同步给从节点时旧主宕机，新主上台后没有这把锁，就会导致另一个客户端重入加锁（双持锁）。强金融一致性场景不要依赖 Redis 锁，改用 **MySQL 悲观锁/乐观锁** 或 **etcd / ZooKeeper（CP 强一致共识）**。
- 云厂商（阿里云/AWS ElastiCache）的“代理集群模式（Proxy Cluster）”和直连 Cluster 有何区别？ → Proxy 模式在客户端和后端分片间加了一层无状态代理（类似 Twemproxy/Codis），客户端像连单机一样连接，无需升级 Smart Client；缺点是增加了一次网络转发开销（RT 多 0.2~0.5ms）。直连模式性能最优，现代 Python 客户端 `redis.asyncio.cluster` 支持非常成熟，一般优先直连。

---

## 三、缓存三大经典难题与双写一致性

### ★ 13. 什么是缓存穿透？如何用空值缓存与布隆过滤器（Bloom Filter）彻底解决？

**答案要点：**

**定义**：大量请求查询**缓存和数据库中都不存在的数据**（例如恶意刷不存在的负数 ID、随机 UUID 商品详情），请求每次都穿透 Redis 直接打到 MySQL，导致数据库 CPU 飙升甚至宕机。

**三层防御体系（从轻量到彻底）：**
1. **入口参数强校验与鉴权**：在 FastAPI/Pydantic 层拦截非法 ID（如非正整数、非法 UUID 格式、未登录恶意爬虫），配合 WAF / 限流挡掉第一波异常流量。
2. **缓存空对象（Cache Null）**：
   - **做法**：查 DB 返回空时，依然往 Redis 写入一个特殊空标记（如 `"__NULL__"`），并设置**较短的 TTL（如 30~120 秒）**。
   - **优缺点**：实现极简单、零额外组件；但如果攻击者每次随机生成海量不重复的垃圾 ID，会消耗大量 Redis 内存（可配合独立命名空间或短 TTL 缓解），且该 ID 后续真的新增数据时会有短时间脏空值（新增数据时需主动删除该空 Key）。
3. **布隆过滤器（Bloom Filter）**：
   - **原理**：一个极省内存的 **Bit 数组 + $k$ 个独立哈希函数**。写入数据时把所有合法 Key 映射的 $k$ 个 bit 置为 `1`。查询时只要有任意 1 位为 `0`，就 **100% 确定数据不存在**，直接拦截返回；全为 `1` 时表示“**可能存在**”（存在极低可控误判率，如 0.1%~1%），再放行查缓存和 DB。
   - **内存优势**：存 1000 万个 ID、误判率 1%，布隆过滤器仅需约 **11.4 MB**！
   - **局限与应对**：标准布隆过滤器**不支持删除**（删一个元素把 bit 置 0 会误伤共享该位的其他元素）。若业务有高频删除需求，可使用 **Counting Bloom Filter（计数布隆）**、**布谷鸟过滤器（Cuckoo Filter）** 或定期离线重建。生产推荐直接使用 Redis 官方模块 **RedisBloom（`BF.RESERVE` / `BF.ADD` / `BF.EXISTS`）**。

**代码：**

```python
import json
from redis.asyncio import Redis

NULL_SENTINEL = "__NULL__"

async def get_product_safe(r: Redis, product_id: int, fetch_from_db) -> dict | None:
    # 1. 参数合法性拦截
    if product_id <= 0:
        return None

    # 2. 布隆过滤器前置拦截（需安装 RedisBloom 模块；返回 0 则 100% 不存在）
    exists = await r.execute_command("BF.EXISTS", "bf:products", str(product_id))
    if not exists:
        return None

    # 3. 查询缓存（兼容空值占位符防极少数布隆误判穿透）
    cache_key = f"product:{product_id}"
    cached = await r.get(cache_key)
    if cached is not None:
        return None if cached == NULL_SENTINEL else json.loads(cached)

    # 4. 查 DB 并回填（不存在则写入短 TTL 空值）
    record = await fetch_from_db(product_id)
    if record is None:
        await r.set(cache_key, NULL_SENTINEL, ex=60)
        return None

    await r.set(cache_key, json.dumps(record), ex=1800)
    return record
```

**追问点：**
- 什么时候选“缓存空对象”，什么时候选“布隆过滤器”？ → 如果不存在的 Key 集合比较固定（比如少量下架商品被反复刷），用**缓存空对象**就足够简单高效；如果面临海量随机 ID 恶意扫库攻击、且合法 Key 集合相对可控（如全站 SKU、用户 ID），必须上**布隆过滤器 + 短 TTL 空值**组合拳。
- 布隆过滤器的 bit 数组大小 $m$ 和哈希函数个数 $k$ 怎么影响误判率？ → 当预期元素数 $n$ 确定时，$m$ 越大误判率越低；最优哈希函数个数 $k \approx \frac{m}{n} \ln 2$。哈希函数太少冲突多，太多会把 bit 数组很快填满成全 1 导致全部误判。工程上直接用 `BF.RESERVE key 0.001 10000000` 让 RedisBloom 自动计算最优参数。
- 新增一条商品数据到 MySQL 后，如何保证布隆过滤器实时更新？ → 在商品创建事务提交后（或通过 Canal 订阅 Binlog）异步执行 `BF.ADD bf:products <id>`，同时 `DEL product:<id>` 清理掉可能残留的空值缓存。

---

### ★ 14. 什么是缓存击穿？互斥锁（Mutex）与逻辑过期（Logical Expiration）两种方案如何权衡？

**答案要点：**

**定义**：某一个**超高并发的热点 Key**（如秒杀爆款商品、微博热搜第一名）在某个瞬间**刚好过期失效**，成千上万个并发请求同时发现缓存未命中，瞬间全部砸向 MySQL 重建缓存，把数据库直接打挂。前端类比：类似 React 页面里几十个组件同时 mount 且没做请求合并（Request Deduplication），把同一个后端接口打爆。

**两大主流解决方案与深度权衡：**

| 维度 | 方案一：分布式互斥锁（Mutex / Singleflight） | 方案二：逻辑过期（永不过期 + 异步重建） |
| :--- | :--- | :--- |
| **核心原理** | 缓存失效时，只有抢到 Redis 分布式锁（`SET NX EX`）的 **1 个线程**去查 DB 重建缓存；其余线程短暂 `sleep` 后重试读缓存（注意拿到锁后做 **Double-Check**） | Redis 中 Key **不设物理 TTL（永不过期）**，把 `expire_at` 写进 Value 的 JSON 里。读线程发现已逻辑过期后，**先直接返回旧数据**，同时抢锁异步起一个后台协程去更新缓存 |
| **一致性** | **强一致**：等待重建完成后返回最新数据 | **最终一致**：异步重建的几十毫秒内，并发请求会读到旧数据 |
| **响应延迟 / 吞吐** | 有等待耗时，极端情况（DB 重建慢）可能导致大量等待协程堆积超时 | **极高吞吐、零等待毛刺**，前端用户体验最丝滑 |
| **复杂度** | 中等（需防死锁、注意锁超时与重试上限） | 较高（需提前预热热点 Key，无法自动淘汰冷数据需依赖 LFU/定期清理） |
| **典型场景** | 对数据一致性要求高的热点详情、库存/价格快照 | 电商首页活动页、热搜榜单、爆款静态展示信息 |

**代码：**

```python
import asyncio
import json
import time
from redis.asyncio import Redis

async def get_hot_item_with_mutex(r: Redis, item_id: int, fetch_db) -> dict | None:
    """方案一：互斥锁 + Double-Check 解决缓存击穿"""
    cache_key = f"item:{item_id}"
    lock_key = f"lock:rebuild:{cache_key}"

    for _ in range(5):  # 最多重试 5 次，防止无限阻塞
        data = await r.get(cache_key)
        if data is not None:
            return json.loads(data)

        # 尝试抢占重建锁（5 秒过期防死锁）
        if await r.set(lock_key, "1", nx=True, ex=5):
            try:
                # Double-Check：防止刚拿到锁时前一个释放锁的协程已经回填完毕
                data = await r.get(cache_key)
                if data is not None:
                    return json.loads(data)

                record = await fetch_db(item_id)
                if record is not None:
                    await r.set(cache_key, json.dumps(record), ex=1800)
                return record
            finally:
                await r.delete(lock_key)
        # 没抢到锁：短暂退避后重新查缓存
        await asyncio.sleep(0.05)

    return None  # 超时走降级兜底


async def get_hot_item_logical_expire(r: Redis, item_id: int, fetch_db) -> dict | None:
    """方案二：逻辑过期 + 异步重建（高并发读零等待）"""
    cache_key = f"hot_item:{item_id}"
    raw = await r.get(cache_key)
    if raw is None:
        return None  # 热点数据需提前预热，未预热走降级或互斥重建

    payload = json.loads(raw)
    if payload["expire_at"] > time.time():
        return payload["data"]

    # 已逻辑过期：抢锁触发后台异步刷新，当前请求立即返回旧值
    lock_key = f"lock:logical:{cache_key}"
    if await r.set(lock_key, "1", nx=True, ex=10):
        async def _rebuild() -> None:
            try:
                fresh = await fetch_db(item_id)
                if fresh is not None:
                    new_payload = {"data": fresh, "expire_at": time.time() + 1800}
                    await r.set(cache_key, json.dumps(new_payload))
            finally:
                await r.delete(lock_key)

        asyncio.create_task(_rebuild())

    return payload["data"]
```

**追问点：**
- 单进程内有没有比 Redis 分布式互斥锁更轻量的防击穿手段？ → 有！可以用 **进程内 Singleflight（单飞模式）**：在单个 FastAPI/Uvicorn Worker 进程内维护一个 `dict[key, asyncio.Future]`，同一时刻几百个协程查同一个 Key 时，只放行 1 个协程去查 Redis/DB，其余协程直接 `await` 同一个 `Future` 共享结果。这样即使 100 个容器同时击穿，打到 DB 的请求也从 10 万次骤降到最多 100 次，若再叠加分布式锁则降到 1 次。
- 互斥锁方案中，如果拿到锁的线程查 DB 卡住了 6 秒（超过了锁的 5 秒 TTL），发生并发重建怎么办？ → 释放锁时必须校验唯一请求 ID（Lua 原子释放），避免把别人新加的锁误删；同时给 DB 查询加严格超时（如 2 秒）确保小于锁 TTL。
- 逻辑过期方案如果热点商品下架了，一直留在 Redis 不占内存吗？ → 线上通常不是完全不设物理 TTL，而是设一个**远大于逻辑过期时间的物理兜底 TTL**（如逻辑过期 10 分钟、物理 TTL 24 小时），配合 `allkeys-lfu` 自动淘汰冷掉的历史爆款。

---

### ★ 15. 什么是缓存雪崩？从随机 TTL、多级缓存到限流降级的全链路防护体系

**答案要点：**

**定义**：与缓存击穿（单个热 Key 失效）不同，**缓存雪崩**是指**大量缓存 Key 在同一时刻集中过期**，或者 **Redis 集群整个宕机不可用**，导致全站海量流量瞬间穿透到数据库，引发数据库连接池打满、响应超时、微服务级联拖垮（雪崩效应）。

**两类诱因的立体防护体系：**

**场景 A：大量 Key 集中同时过期（如凌晨批量刷表缓存设置了固定 `ex=3600`）**
1. **TTL 离散化（随机抖动）**：在基础过期时间上叠加随机偏移量，如 `base_ttl + random.randint(0, 300)`，把过期高峰平滑打散。
2. **后台定时刷新 / 逻辑永不过期**：核心首页、类目树等全局高频数据由定时任务在到期前主动刷新缓存，业务读链路永远不触发集中失效。
3. **互斥锁 / Singleflight 削峰**：即使部分同时失效，也保证每个 Key 仅放行 1 个请求回源。

**场景 B：Redis 节点/集群整体宕机（硬件/网络故障）**
1. **事前（高可用架构）**：Redis Sentinel 或 Redis Cluster 跨可用区（跨机房）多主多从部署，杜绝单点故障；开启 RDB+AOF 持久化保证重启后快速恢复热数据。
2. **事中（多级缓存 + 熔断限流降级）**：
   - **本地缓存兜底（L1 Cache）**：在 FastAPI 进程内引入短 TTL（如 5~30 秒）的进程内 LRU 缓存（`cachetools`），即便 Redis 宕机也能抗住绝大部分热点读请求；
   - **熔断与限流（Circuit Breaker & Rate Limit）**：一旦检测到 Redis 连续超时/报错达到阈值，立刻触发熔断避免线程池被阻塞；对回源 DB 的流量施加严格令牌桶限流，保住 MySQL 不死；非核心接口（如推荐列表、评论数）直接降级返回默认静态数据或空列表。
3. **事后（快速恢复与缓存预热）**：故障恢复后，先通过预热脚本将 Top N 核心热点数据灌入 Redis，再逐步放开限流开关，切忌直接把全量流量瞬间切回空 Redis。

**代码：**

```python
import json
import random
from cachetools import TTLCache
from redis.asyncio import Redis
from redis.exceptions import RedisError

# 进程内 L1 本地缓存（最多 2000 条，兜底 TTL 15 秒，防 Redis 抖动瞬间打死 DB）
local_l1_cache: TTLCache[str, dict] = TTLCache(maxsize=2000, ttl=15)

async def set_cache_with_jitter(r: Redis, key: str, value: dict, base_ttl: int = 1800) -> None:
    """写入缓存时附加 0~20% 随机抖动，防止批量 Key 同时过期引发雪崩"""
    jitter = random.randint(0, max(1, int(base_ttl * 0.2)))
    await r.set(key, json.dumps(value), ex=base_ttl + jitter)

async def get_with_multilevel_fallback(r: Redis, key: str, fetch_db, fallback_value: dict) -> dict:
    # 1. 优先命中 L1 本地缓存
    if key in local_l1_cache:
        return local_l1_cache[key]

    # 2. 查询 L2 Redis，捕获连接异常避免级联失败
    try:
        raw = await r.get(key)
        if raw is not None:
            data = json.loads(raw)
            local_l1_cache[key] = data
            return data
    except RedisError:
        # Redis 异常时记录指标并降级（生产应接入熔断器限制回源 DB 并发数）
        return fallback_value

    # 3. 正常未命中回源 DB（生产需配合 Singleflight/互斥锁）
    record = await fetch_db()
    if record is not None:
        local_l1_cache[key] = record
        await set_cache_with_jitter(r, key, record)
        return record
    return fallback_value
```

**追问点：**
- 穿透、击穿、雪崩一句话怎么精准区分？ → **穿透**是查“根本不存在的 Key”；**击穿**是“单个超级热点 Key 过期”；**雪崩**是“大面积 Key 同时过期或 Redis 整体挂了”。
- 缓存预热在系统上线前怎么做？ → ① 数据量小：服务启动 `lifespan` 阶段异步加载；② 数据量大：编写独立离线预热脚本，结合历史访问日志或埋点筛选 Top 10 万热 Key，分批通过 Redis Pipeline 限速灌入（切忌无节制并发把生产 DB 和 Redis 网卡打满）。
- 为什么说“熔断”比“无限重试”更重要？ → 当 Redis 宕机且响应超时为 2 秒时，如果业务代码没有熔断而是傻等超时 + 重试 3 次，每个接口耗时就会变成 6 秒，瞬间耗尽 Uvicorn/FastAPI 的并发连接和工作线程，导致原本不依赖 Redis 的其他正常接口也被连带拖垮。

---

### ★ 16. 缓存与 MySQL 双写一致性全解析：Cache-Aside 为什么「先更新 DB 再删缓存」优于「先删缓存」？

**答案要点：**

缓存与数据库是两个独立存储，跨系统无法共用本地事务，因此高并发场景下我们追求的是**高概率强一致 + 最终一致**。业界最主流的缓存模式是 **Cache-Aside（旁路缓存）**：
- **读**：先读缓存；未命中则读 DB，然后回填缓存；
- **写**：**先更新 DB，再删除缓存**（注意是**删除**而不是更新缓存！）。

**问题 1：为什么写操作是“删缓存”而不是“更新缓存”？**
1. **避免并发写乱序覆盖（致命）**：线程 A 先改 DB=1，线程 B 后改 DB=2；如果网络抖动导致线程 B 先更新缓存=2、线程 A 后更新缓存=1，缓存里就会**永久残留旧脏值 1**！
2. **避免无效计算（懒加载思想）**：如果一个高频写、极少读的字段（如商品库存/复杂聚合视图）每次写都同步算一遍塞进缓存，纯属浪费 CPU 和带宽；删掉等真正有人读时再加载更省资源。

**问题 2：为什么「先更新 DB，再删缓存」远优于「先删缓存，再更新 DB」？**
- **「先删缓存，再更新 DB」的并发漏洞（极易触发！）**：
  1. 写请求 A 删除缓存；
  2. 读请求 B 立刻到达，缓存未命中，去 DB 读到**旧值**，并把旧值写回缓存；
  3. 写请求 A 完成 DB 更新（写入新值）。
  👉 **结果**：DB 是新值，缓存是旧值！因为**读请求比写请求快得多**，这种时序在高并发下非常容易发生。
- **「先更新 DB，再删缓存」的并发漏洞（概率极低！）**：
  1. 读请求 A 刚好遇到缓存失效，去 DB 读到了**旧值**；
  2. 写请求 B 更新 DB 为**新值**，并顺手删除了缓存；
  3. 读请求 A 此时才把步骤 1 读到的**旧值**回填进缓存。
  👉 **为什么说它概率极低？** 因为要触发这个 bug，必须同时满足：**缓存恰好失效 + 写请求在读请求查完 DB 之后发生 + 写 DB 加删缓存的总耗时竟然比读请求回填内存还快**！而现实中 DB 写操作（加锁、写日志、刷盘）比内存读慢一个数量级，因此实际发生概率微乎其微。

**问题 3：如果“先更新 DB 成功，第二步删缓存因网络超时失败”怎么办？**
- 兜底防线：① 所有缓存都必须设置合理的 **TTL 过期时间**（最终一致性底线）；② 对删缓存失败引入 **本地/MQ 异步重试**；③ 高一致性核心业务采用 **Canal 监听 MySQL Binlog 异步删缓存**。

**代码：**

```python
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

async def update_user_nickname(
    db: AsyncSession,
    r: Redis,
    user_model,
    user_id: int,
    new_nickname: str,
) -> None:
    """Cache-Aside 标准写法：先提交 DB 事务，确认落盘后再删缓存"""
    stmt = (
        update(user_model)
        .where(user_model.id == user_id)
        .values(nickname=new_nickname)
    )
    await db.execute(stmt)
    await db.commit()  # 关键：必须在事务真正 commit 成功后再删缓存，避免未提交前被并发读回填旧值！

    cache_key = f"user:profile:{user_id}"
    try:
        await r.delete(cache_key)
    except Exception:
        # 生产环境将 cache_key 投递到异步重试队列（如 Celery/MQ）保证最终删除成功
        raise
```

**追问点：**
- 为什么必须在 `db.commit()` **之后**删缓存，而不是在事务内部删？ → 如果在事务 `commit` 之前就删了缓存，此时其他并发读请求进来未命中缓存，由于 MySQL MVCC 隔离性读到的还是事务提交前的**旧数据**，并立刻回填进缓存；等本事务提交后，缓存里就躺着脏旧数据了！
- 除了 Cache-Aside，还有哪些缓存读写模式？ → **Read/Write-Through（读写穿透）**：应用只和缓存层交互，由缓存中间件代理同步读写 DB；**Write-Behind / Write-Back（异步回写）**：写请求只改缓存立刻返回，由后台异步批量刷入 DB（吞吐极高但宕机会丢数据，适合点赞计数/播放量统计）。
- 如果业务实在连 1 毫秒的脏数据都不能容忍（如金融余额、扣库存）怎么办？ → **直接不走缓存读，强一致读写全部直连主库**；或者用分布式读写锁强行串行化同一 Key 的读写（但会牺牲极大并发性能，一般不推荐）。

---

### 17. 延迟双删能彻底解决双写一致性吗？基于 Canal 订阅 Binlog 异步删缓存的终极方案

**答案要点：**

**1. 延迟双删的原理与局限性：**
- **流程**：① 先删缓存 → ② 更新 DB → ③ `sleep(N ms)` → ④ 再删一次缓存。目的是兜底清理掉在“①~②期间”被并发读请求写回缓存的旧值。
- **为什么面试官常说延迟双删是“伪银弹”？**
  1. **休眠时间 `N` 根本无法精准估算**：设短了（如 50ms），慢 SQL 读请求或主从复制延迟还没完，第二次删了个寂寞；设长了（如 2s），同步休眠会严重拖垮接口吞吐（即使改成异步定时删，这 2 秒内依然存在脏读窗口）；
  2. **第二次删缓存依然可能失败**（网络抖动/进程重启），仍需重试机制；
  3. **多了一次删除代码侵入业务**。因此现代架构很少在主链路硬编码 `sleep` 延迟双删，而是演进为 **Binlog 订阅异步删缓存**。

**2. 基于 Canal 订阅 MySQL Binlog 异步删缓存（大厂终极解耦方案）：**
- **架构链路**：`业务更新 MySQL` → `MySQL 写 Binlog（Row 模式）` → `Canal 伪装成 MySQL 从库实时拉取 Binlog` → `投递到 Kafka/RabbitMQ` → `消费端解析变更的主键 ID 并执行 Redis DEL（失败自动重试直至 ACK）`。
- **四大核心优势**：
  1. **业务零侵入**：开发只需专注写好 MySQL 事务，无论哪个微服务、甚至 DBA 后台手动改表，缓存都会自动联动失效；
  2. **天然高可靠重试**：依托 MQ 的持久化与手动 ACK，即使 Redis 短暂不可用，消费端也能不断退避重试直到删除成功，彻底解决“更新 DB 成功但删缓存失败”难题；
  3. **天然避免未提交删缓存**：MySQL 只有在事务真正 `COMMIT` 后才会把事件写入 Binlog；
  4. **天然克制 MySQL 主从延迟导致的脏写**：由于 Binlog 异步同步链路自带几十毫秒自然延迟，如果再配合“写后读主库/主库更新后顺手删一次 + Binlog 兜底再删一次”，几乎完美杜绝双写不一致。

**代码：**

```python
# 消费 Canal -> Kafka 推送的 MySQL Binlog 变更消息，实现幂等异步删缓存
import json
from redis.asyncio import Redis

async def handle_canal_binlog_event(r: Redis, message_value: bytes) -> None:
    """
    Canal JSON 典型消息结构：
    {"database": "shop", "table": "products", "type": "UPDATE", "data": [{"id": 1001, ...}]}
    """
    event = json.loads(message_value.decode("utf-8"))
    if event.get("table") != "products":
        return
    if event.get("type") not in {"UPDATE", "DELETE", "INSERT"}:
        return

    rows = event.get("data") or []
    keys_to_delete = [f"product:{row['id']}" for row in rows if "id" in row]
    if not keys_to_delete:
        return

    # 使用 Pipeline + UNLINK 异步批量删除（避免 BigKey 阻塞，失败抛出异常由 MQ 重试）
    async with r.pipeline(transaction=False) as pipe:
        for key in keys_to_delete:
            pipe.unlink(key)
        await pipe.execute()
```

**追问点：**
- Canal 方案有哪些缺点或注意事项？ → ① **架构链路变长、运维变重**（多维护 Canal + MQ）；② **存在几十到几百毫秒的异步延迟**（如果用户修改完自己昵称立刻刷新页面，可能会短暂看到旧昵称，解决办法是修改接口同时同步删一次缓存，或者前端乐观更新）；③ 消费端必须按主键 ID 分区保序，防止同一条记录的乱序删除。
- 如果系统规模不大，不想引入 Canal，如何低成本做到可靠删缓存？ → 在业务代码中“先提交 DB，再同步删缓存”；如果同步 `DEL` 抛异常，把 `cache_key` 丢入本地进程队列或已有的 Celery/Redis 队列异步重试 3~5 次即可，兼顾简洁与 99.99% 可靠性。
- MySQL 主从读写分离架构下，写完主库立刻读从库导致把旧数据回填进缓存怎么办？ → ① 强制缓存回源的读操作直连主库（或对刚写过的 Key 打一个几秒的标记走主库）；② 通过 Canal 订阅**从库**的 Binlog 来触发删缓存，确保从库已经追平最新数据后再清理缓存！

---

### 18. 多级缓存架构（本地缓存 L1 + Redis L2）的设计、数据同步与失效策略

**答案要点：**

在单接口 QPS 达到数万甚至数十万的场景（如电商大促商品页、热点配置中心），即使 Redis 是纯内存，**网络 RTT（0.5~1ms）+ 序列化开销 + Redis 单分片网卡带宽**也会成为瓶颈。此时需要引入 **多级缓存架构**：

```text
客户端请求 -> [L0 浏览器/CDN] -> [L1 应用进程内本地缓存] -> [L2 Redis 分布式集群] -> [MySQL DB]
```

**1. 本地缓存（L1）选型与核心特点：**
- **Python 生态**：常用 `cachetools`（支持 `TTLCache` / `LRUCache` / `LFUCache`）或高性能无锁内存缓存库；注意 Uvicorn 多 Worker（多进程）模式下，**每个 Worker 进程各自维护一份独立的内存字典**！
- **优势**：微秒级（~10μs）响应、零网络开销、扛住极端热 Key 流量并在 Redis 故障时兜底。
- **致命痛点**：**多实例/多 Worker 间数据不一致**（容器 A 更新了数据，容器 B 进程内存里还是旧值）+ 占用应用容器堆内存（必须严格限制 `maxsize` 防止 OOM）。

**2. L1 + L2 分布式数据同步与失效三大策略：**
1. **短 TTL 自然过期（最简单，80% 场景够用）**：给 L1 设置极短过期时间（如 **5~30 秒**），L2 设较长过期时间（如 30 分钟）。适合对几秒延迟不敏感的热点配置、榜单、内容展示。
2. **Redis Pub/Sub 或 MQ 广播主动失效（实时性高）**：数据更新写 DB 并删除 L2 Redis 后，往指定频道发布一条失效广播消息（`PUBLISH cache:invalidate "product:1001"`）。所有 FastAPI Worker 进程后台订阅该频道，收到后立即 `local_cache.pop("product:1001", None)`，百毫秒内全集群同步失效！
3. **版本戳校验（进阶）**：L2 仅存极小的版本号，或通过长连接推送变更配置（如 Nacos/Apollo 配置中心模型）。

**代码：**

```python
import asyncio
import json
from cachetools import TTLCache
from redis.asyncio import Redis

class TwoLevelCache:
    """L1（进程内 TTLCache）+ L2（Redis）+ Pub/Sub 跨进程主动失效"""
    CHANNEL = "cache:invalidate:channel"

    def __init__(self, redis: Redis, l1_maxsize: int = 5000, l1_ttl: int = 30):
        self.redis = redis
        self.l1: TTLCache[str, dict] = TTLCache(maxsize=l1_maxsize, ttl=l1_ttl)

    async def get(self, key: str) -> dict | None:
        if key in self.l1:
            return self.l1[key]
        raw = await self.redis.get(key)
        if raw is not None:
            val = json.loads(raw)
            self.l1[key] = val
            return val
        return None

    async def invalidate(self, key: str) -> None:
        """数据更新后：删 L2 -> 删本机 L1 -> 广播通知其他 Worker/容器删 L1"""
        await self.redis.delete(key)
        self.l1.pop(key, None)
        await self.redis.publish(self.CHANNEL, key)

    async def start_invalidation_listener(self) -> None:
        """在 FastAPI lifespan 中作为后台协程启动"""
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(self.CHANNEL)
        try:
            async for msg in pubsub.listen():
                if msg["type"] == "message":
                    key = msg["data"]
                    if isinstance(key, bytes):
                        key = key.decode("utf-8")
                    self.l1.pop(key, None)
        except asyncio.CancelledError:
            await pubsub.unsubscribe(self.CHANNEL)
            await pubsub.close()
```

**追问点：**
- Redis Pub/Sub 广播失效有个致命缺点：如果某台容器网络闪断 1 秒，没收到广播怎么办？ → 因为 Pub/Sub 是“发后即忘、不持久化”的，所以**本地缓存 L1 依然必须设置兜底短 TTL**（如 30~60 秒）！两者结合既能平时毫秒级失效，又能在网络闪断时自动自愈。
- 本地缓存 `TTLCache` 在 Python `asyncio` 单线程事件循环里需要加锁吗？ → 纯 `asyncio` 单线程协程里，`dict` 的 `get`/`set`/`pop` 之间没有 `await` 让出控制权，因此是协程安全的；但如果代码混用了线程池（`run_in_executor` 或同步路由 `def`），就必须加 `threading.RLock()`。
- 如果多级缓存存的是可变 Python 对象（如 `dict`），业务方从 L1 拿到后直接 `user["vip"] = True` 修改会有什么隐患？ → 会**直接污染本地缓存里的原对象**（因为本地缓存返回的是同一份内存引用，不像 Redis 每次反序列化都会生成新对象）！解决方案是返回只读对象（如冻结 Pydantic 模型 `frozen=True`）或深拷贝/浅拷贝后再返回。

---

## 四、分布式锁、高级用法与线上治理

### ★ 19. 如何用 Redis 实现一个生产级分布式锁？（`SET NX EX` + 唯一标识 + Lua 原子释放 + 看门狗续期）

**答案要点：**

单机进程内的 `asyncio.Lock` 或 `threading.Lock` 锁不住多容器部署的多个 Python 进程，分布式锁用于保证跨节点的互斥执行（如防重复扣款、防并发超卖、定时任务防多实例重复跑）。

实现一把**无致命漏洞**的生产级 Redis 分布式锁，必须严格满足 **4 大核心铁律**：
1. **原子加锁 + 过期时间防死锁**：必须用一条原子命令 `SET lock_key <unique_val> NX EX <ttl>`。切忌早期先 `SETNX` 再 `EXPIRE` 的两步写法——若进程在两步之间崩溃，锁永不过期造成死锁！
2. **唯一请求标识防误删他人锁**：Value 必须写入全局唯一标识（如 `uuid4()` 或 `host:pid:task_id`）。场景：协程 A 拿到锁（TTL 10s），结果业务耗时 12s，第 10s 锁自动过期被协程 B 抢走；第 12s 协程 A 执行完如果直接 `DEL lock_key`，就会把 **B 的锁误删**，引发连锁并发灾难！
3. **Lua 脚本实现「校验归属 + 删除」原子释放**：先 `GET` 比对 Value 再 `DEL` 不是原子的（比对成功瞬间锁刚好过期被 B 抢走，紧接着 `DEL` 还是删了 B 的锁）。必须把 `GET + 比较 + DEL` 打包进一段 **Lua 脚本**，借助 Redis 单线程原子执行。
4. **看门狗（Watchdog）后台自动续期**：针对执行时间不确定的长任务，拿到锁后启动一个后台协程，每隔 `TTL / 3` 秒用 Lua 脚本检查锁是否仍归自己所有，如果是则执行 `PEXPIRE` 重置过期时间；业务结束或异常退出时取消看门狗并释放锁。若进程突然被 `kill -9` 强杀，看门狗随进程消亡，锁到 TTL 后自动释放，永不死锁！

**代码：**

```python
import asyncio
import uuid
from redis.asyncio import Redis

# Lua 原子释放：仅当 Value 匹配当前持有者时才删除
RELEASE_LUA = """
if redis.call("GET", KEYS[1]) == ARGV[1] then
    return redis.call("DEL", KEYS[1])
else
    return 0
end
"""

# Lua 原子续期：仅当锁仍归当前持有者时才延长 TTL
RENEW_LUA = """
if redis.call("GET", KEYS[1]) == ARGV[1] then
    return redis.call("PEXPIRE", KEYS[1], ARGV[2])
else
    return 0
end
"""

class RedisDistributedLock:
    """生产级异步 Redis 分布式锁（支持 async with 与看门狗自动续期）"""
    def __init__(self, redis: Redis, name: str, ttl_ms: int = 10_000, auto_renew: bool = True):
        self.redis = redis
        self.key = f"dlock:{name}"
        self.ttl_ms = ttl_ms
        self.auto_renew = auto_renew
        self.token = uuid.uuid4().hex
        self._watchdog_task: asyncio.Task | None = None

    async def acquire(self, wait_timeout: float = 0.0, retry_interval: float = 0.05) -> bool:
        deadline = asyncio.get_running_loop().time() + wait_timeout
        while True:
            ok = await self.redis.set(self.key, self.token, nx=True, px=self.ttl_ms)
            if ok:
                if self.auto_renew:
                    self._watchdog_task = asyncio.create_task(self._watchdog())
                return True
            if asyncio.get_running_loop().time() >= deadline:
                return False
            await asyncio.sleep(retry_interval)

    async def _watchdog(self) -> None:
        interval = (self.ttl_ms / 1000) / 3
        try:
            while True:
                await asyncio.sleep(interval)
                renewed = await self.redis.eval(RENEW_LUA, 1, self.key, self.token, self.ttl_ms)
                if not renewed:
                    break  # 锁已失效或被释放，终止续期
        except asyncio.CancelledError:
            pass

    async def release(self) -> bool:
        if self._watchdog_task:
            self._watchdog_task.cancel()
            await asyncio.gather(self._watchdog_task, return_exceptions=True)
            self._watchdog_task = None
        res = await self.redis.eval(RELEASE_LUA, 1, self.key, self.token)
        return bool(res)

    async def __aenter__(self):
        if not await self.acquire(wait_timeout=3.0):
            raise TimeoutError(f"Acquire lock failed: {self.key}")
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.release()
```

**追问点：**
- 如何实现**可重入**分布式锁？ → 把 String 换成 **Hash** 结构：Key 为锁名，Field 为 `唯一客户端+协程 ID`，Value 为重入计数 `count`。加锁 Lua 判断不存在或 Field 为自己时 `HINCRBY +1` 并刷新 TTL；解锁 Lua `HINCRBY -1`，减到 `0` 时才 `DEL` 整个 Key（Java Redisson 的底层原理正是如此）。
- 看门狗如果遇到业务死循环，岂不是会无限续期导致死锁？ → 生产级看门狗应增加**最大续期次数或最大持有总时长上限**（如最多续期 10 次或总长不超过 5 分钟），同时记录告警日志，避免 bug 协程永久霸占资源。
- 如果不用自己手写，Python `redis-py` 自带分布式锁吗？ → 自带 `r.lock("name", timeout=10)`，内部已经实现了 UUID token 与 Lua 原子释放，但**默认不带看门狗自动续期**（需手动调用 `lock.extend()` 或自己封装看门狗协程）。

---

### 20. Redlock（红锁）算法原理是什么？为什么 Martin Kleppmann 质疑它？线上怎么选？

**答案要点：**

**1. 为什么提出 Redlock？**
在 Redis 主从 + 哨兵架构下，客户端 A 刚在 Master 节点加锁成功，**还没来得及异步同步到 Replica**，Master 就宕机了。哨兵把 Replica 提拔为新 Master，客户端 B 过来对同一个 Key 竟然也加锁成功——这就是**主从异步复制丢锁问题**。

**2. Redlock 算法原理（Redis 作者 Antirez 提出）：**
- 部署 **$N$ 个完全独立的 Redis 主节点**（无主从复制关系，通常 $N = 5$）；
- 客户端记录当前开始时间 `T1`，依次向 5 个节点用相同的 Key、随机 Value 和很短的连接超时（如 50ms）执行 `SET NX PX`；
- 记录结束时间 `T2`，计算加锁总耗时 `elapsed = T2 - T1`；
- **加锁成功的两个充分必要条件**：① 必须在**超过半数节点（≥ 3 个）**加锁成功；② `elapsed < 锁的 TTL`；且锁的实际有效时间缩减为 `TTL - elapsed`；
- 若失败，必须向**所有 5 个节点**（含超时未响应的）发送 Lua 解锁请求清理残留锁。

**3. 分布式系统权威 Martin Kleppmann 对 Redlock 的经典质疑：**
1. **严重依赖物理时钟（Clock Drift）**：Redlock 不是纯粹的异步共识算法，如果某个 Redis 节点发生时钟跳跃（如 NTP 校时快进 10 秒），锁提前过期被 B 抢走，安全性立刻崩塌；
2. **无法抵御客户端 GC/进程 STW 暂停**：客户端 A 拿到锁后发生长时间 STW（或网络延迟），醒来时锁已过期并被 B 拿走，A 继续把脏写发到存储层造成数据损坏（必须依赖存储层校验单调递增的 **Fencing Token 栅栏令牌**，而 Redlock 无法原生提供）；
3. **节点崩溃重启延迟问题（Delayed Restart）**：若 5 个节点没开启 `fsync=always`，某个已加锁节点重启后丢了锁，立刻恢复服务会导致另一个客户端凑够 3 票破坏互斥性。

**4. 生产线上怎么选？（中高级面试高分总结）**
- **性能效率型锁**（目的只是减少重复计算/防并发击穿，极小概率双持锁可容忍）：直接用**单集群 Redis 分布式锁（`SET NX EX` + Lua + 看门狗）**，简单高效，**99% 业务选它**；
- **金融正确性/强一致互斥锁**（绝对不允许双持锁，如核心账务/分布式调度选主）：**不要用 Redlock**（运维 5 套独立集群成本高且仍有理论争议），直接上 **etcd（Raft 共识 + Lease + Revision 作为天然 Fencing Token）**、**ZooKeeper**，或直接利用 **MySQL 悲观锁/乐观锁/唯一索引**在数据最终落盘处兜底！

**代码：**

```text
【Fencing Token（栅栏令牌）防 STW 脏写示意图】

Client A ──获取锁(token=33)──► 发生长时间 STW 暂停（锁过期）
Client B ──获取锁(token=34)──► 写入 DB (携带 token=34) ──► DB 记录 max_token=34（成功）
Client A ──STW 恢复──────────► 写入 DB (携带旧 token=33) ──► DB 校验 33 < 34 ──► 直接拒绝！
```

**追问点：**
- 什么是 Fencing Token（栅栏令牌）？业务里怎么落地？ → 每次成功获取分布式锁时，由强一致发号器（如 etcd 的全局递增 Revision、MySQL 自增序列）返回一个严格单调递增的整数令牌。写数据库时在 SQL 中带上 `WHERE version < :token`（或由存储层拒绝比当前最大 token 小的请求），从而在最终数据落盘层彻底杜绝过期持有者的脏写。
- 为什么 Redis Cluster 里不能直接用 Redlock？ → Redlock 明确要求 $N$ 个节点是**完全独立、互不通信的 Master**；而 Redis Cluster 的同一 Key 通过哈希槽固定只会路由到某 1 个分片上，根本无法同时写到 5 个独立 Master。
- 锁的“性能效率目的（Efficiency）”和“正确性目的（Correctness）”怎么区分？ → 如果偶发同时执行两次只会多花一点算力（如两次缓存重建、重复发一次无害查询），叫效率锁，用 Redis 锁足矣；如果同时执行两次会导致重复扣钱、超卖资损，叫正确性锁，必须依赖数据库唯一约束/乐观锁版本号或 etcd + Fencing Token 兜底。

---

### 21. Redis Pipeline 管道批处理与 Lua 脚本原子性：原理、性能收益与阻塞风险

**答案要点：**

**1. Pipeline（管道批处理）：消除网络 RTT 乘法效应**
- **原理**：Redis 默认是“请求-响应”串行模式，发 1000 条命令需要 1000 次网络往返（假设 RTT=0.5ms，总耗时 500ms）。Pipeline 允许客户端把 1000 条命令在本地缓冲区**打包成一次 TCP 发送**，Redis 依次执行完后再一次性把结果打包返回，耗时从 500ms 锐减到 **1~2ms**（性能提升 10~100 倍）。
- **核心注意**：
  - Pipeline **不保证原子性**（多个客户端的命令在服务端执行时可能交错穿插）；
  - 单次 Pipeline **不要塞太多命令**（建议每批 **500~2000 条**），否则客户端与服务端缓冲区瞬间膨胀，且集中发送大包会长时间霸占 Redis 主线程导致其他请求超时；
  - 在 Redis Cluster 下，普通 Pipeline 涉及跨槽 Key 时需要客户端按槽分组并发发送（`redis-py` 的 `RedisCluster.pipeline()` 已内置分组路由）。

**2. Lua 脚本：服务端原生原子组合命令**
- **原理**：Redis 内嵌 Lua 解释器，整个脚本作为**单条命令**在主线程中不可分割地连续执行，期间绝不会穿插任何其他客户端请求——天然具备**原子性**，同时减少多次网络往返（类似数据库存储过程）。
- **最佳实践与风险红线**：
  - **用 `EVALSHA` 替代 `EVAL`**：提前通过 `SCRIPT LOAD` 把脚本缓存在 Redis 内存里，调用时只传 40 字节的 SHA1 摘要，省网络带宽（`redis-py` 的 `register_script()` 会自动优先发 `EVALSHA`，遇 `NOSCRIPT` 自动降级 `EVAL` 缓存）；
  - **必须通过 `KEYS[]` 传所有键名**：不要在 Lua 脚本内部拼接硬编码 Key，否则 Redis Cluster 无法提前校验所有 Key 是否在同一个 Slot，还会破坏主从同步；
  - **严禁写慢 Lua 脚本**：Lua 执行期间会**完全阻塞整个 Redis 主线程**！严禁在 Lua 中写死循环、遍历大集合或耗时超过几毫秒的逻辑（超过 `lua-time-limit` 默认 5 秒会拒绝其他正常命令）。

**代码：**

```python
from redis.asyncio import Redis

# 实战：利用 Lua 脚本原子实现「防超卖库存扣减」（检查库存 >= 扣减量 -> 扣减，单次原子完成）
DEDUCT_STOCK_LUA = """
local stock = tonumber(redis.call("GET", KEYS[1]))
local qty = tonumber(ARGV[1])
if not stock then
    return -1  -- 商品缓存不存在
end
if stock < qty then
    return 0   -- 库存不足
end
redis.call("DECRBY", KEYS[1], qty)
return stock - qty
"""

async def batch_and_atomic_demo(r: Redis) -> None:
    # 1. Pipeline 批量写入（transaction=False 表示纯管道，不包 MULTI/EXEC，吞吐最高）
    async with r.pipeline(transaction=False) as pipe:
        for sku_id in range(1, 501):
            pipe.set(f"stock:sku:{sku_id}", 100, ex=3600)
        await pipe.execute()

    # 2. register_script 自动使用 EVALSHA，兼顾原子性与网络效率
    deduct_script = r.register_script(DEDUCT_STOCK_LUA)
    remain = await deduct_script(keys=["stock:sku:1"], args=[3])
    print("remaining stock:", remain)
```

**追问点：**
- Redis 事务（`MULTI / EXEC`）和 Lua 脚本有什么区别？为什么线上优先用 Lua？ → ① `MULTI/EXEC` **不支持条件分支**（你无法在事务里先 `GET` 一个值再根据它的大小决定要不要 `DECRBY`），而 Lua 支持完整 `if/else` 逻辑；② `MULTI/EXEC` **不支持回滚**（运行时错误如对 String 执行 `INCR` 只会该条报错，其余命令照常执行）；③ Lua 一次网络交互即可完成，且可通过 `EVALSHA` 复用。
- 如果线上不小心跑了一个死循环 Lua 脚本把 Redis 卡死了怎么办？ → 如果脚本尚未执行写命令，另开终端执行 **`SCRIPT KILL`** 立即终止脚本；如果脚本已经执行了写命令（为防破坏原子性 Redis 拒绝 `SCRIPT KILL`），只能执行 **`SHUTDOWN NOSAVE`** 强杀重启（从 RDB/AOF 恢复）。
- Redis 7.0 推出的 **Redis Functions** 和传统 Lua 脚本有什么区别？ → 传统 Lua 脚本缓存仅存在于内存，主从切换或重启后客户端得重新加载，且脚本逻辑散落在各业务代码里；Redis 7.0 Functions 支持把脚本持久化到 RDB/AOF 并自动同步给从节点，像真正的“服务端函数库”一样统一管理与调用。

---

### 22. 如何用 Redis 实现高并发限流？（固定窗口、滑动窗口 ZSet、令牌桶 Lua 实现）

**答案要点：**

面对突发爬虫、秒杀流量或大模型 API 配额保护，网关与后端常利用 Redis 做分布式精准限流。常见四大算法对比：

| 算法 | 核心原理 | 优点 | 缺点 |
| :--- | :--- | :--- | :--- |
| **固定窗口计数器** | `INCR key` + 首次 `EXPIRE` | 实现最简单，极省内存 | **临界突发漏洞**：第 59 秒末放 100 次、第 61 秒初放 100 次，2 秒内通过了 200 次（2 倍突发） |
| **滑动时间窗口** | 用 **ZSet** 存每次请求时间戳，清理窗口外旧记录后统计 `ZCARD` | 彻底消除临界突发，精度高 | 需存储窗口内每一次请求成员，高 QPS（如 10 万/秒）下内存占用较大 |
| **漏桶（Leaky Bucket）** | 请求进队列，按固定恒定速率流出 | 流量整形极其平滑，保护脆弱下游 | **无法应对合理短时突发流量**，队列满即丢弃 |
| **令牌桶（Token Bucket）** | 按固定速率往桶里放令牌（上限为桶容量），请求需拿 1 个令牌 | **既控平均速率，又允许适度短时突发**，业界最常用 | 需维护剩余令牌数与上次补充时间（用 Hash + Lua 原子计算，极省内存！） |

**代码：**

```python
import time
import uuid
from redis.asyncio import Redis

# 1. 滑动窗口限流（ZSet + Lua，适合用户级/API Key 级中小 QPS 精准限流，如 60 次/分钟）
SLIDING_WINDOW_LUA = """
local key = KEYS[1]
local now_ms = tonumber(ARGV[1])
local window_ms = tonumber(ARGV[2])
local limit = tonumber(ARGV[3])
local member = ARGV[4]

-- 清理窗口之外的过期请求记录
redis.call("ZREMRANGEBYSCORE", key, 0, now_ms - window_ms)
local current = redis.call("ZCARD", key)
if current >= limit then
    return 0
end
redis.call("ZADD", key, now_ms, member)
redis.call("PEXPIRE", key, window_ms)
return 1
"""

# 2. 令牌桶限流（Hash + Lua 惰性计算，极省内存，适合百万级高并发接口限流）
TOKEN_BUCKET_LUA = """
local key = KEYS[1]
local capacity = tonumber(ARGV[1])      -- 桶最大容量（允许的最大瞬时突发）
local rate = tonumber(ARGV[2])          -- 每秒生成令牌数
local now_ms = tonumber(ARGV[3])
local requested = tonumber(ARGV[4])

local data = redis.call("HMGET", key, "tokens", "last_ms")
local tokens = tonumber(data[1])
local last_ms = tonumber(data[2])

if not tokens then
    tokens = capacity
    last_ms = now_ms
else
    -- 按经过的时间惰性补充令牌，不超过桶容量
    local delta = math.max(0, now_ms - last_ms) / 1000.0
    tokens = math.min(capacity, tokens + delta * rate)
    last_ms = now_ms
end

if tokens < requested then
    redis.call("HMSET", key, "tokens", tokens, "last_ms", last_ms)
    redis.call("PEXPIRE", key, math.ceil((capacity / rate) * 1000) * 2)
    return 0
end

tokens = tokens - requested
redis.call("HMSET", key, "tokens", tokens, "last_ms", last_ms)
redis.call("PEXPIRE", key, math.ceil((capacity / rate) * 1000) * 2)
return 1
"""

async def allow_request_token_bucket(
    r: Redis, user_id: str, capacity: int = 20, rate: float = 5.0
) -> bool:
    script = r.register_script(TOKEN_BUCKET_LUA)
    now_ms = int(time.time() * 1000)
    allowed = await script(
        keys=[f"rl:tb:{user_id}"],
        args=[capacity, rate, now_ms, 1],
    )
    return bool(allowed)
```

**追问点：**
- 为什么令牌桶限流不用后台定时器每秒往 Redis 加令牌，而是采用“惰性计算”？ → 如果有 100 万个用户限流 Key，后台每秒写 100 万次 Redis 直接把集群打垮了。惰性计算只在请求真正到达时，根据 `(now - last_ts) * rate` 现场推算新生成的令牌数，既零后台开销又能精准到毫秒级。
- 滑动窗口 ZSet 中，为什么 `member` 不能直接用 `now_ms` 时间戳本身？ → 高并发下同一毫秒可能到达多个请求，如果 `member` 也是 `now_ms`，ZSet 会因为成员去重把后来的覆盖掉，导致漏统计！必须用 `f"{now_ms}:{uuid4().hex[:8]}"` 保证每次请求成员唯一。
- 如果连 Redis 都被超大恶意流量打爆了（每次请求都过一次 Redis 限流也扛不住）怎么办？ → 采用**“本地限流 + 分布式限流”两级架构**，或由应用节点**批量向 Redis 预取令牌配额**（比如每次向 Redis 申请 100 个令牌缓存在本地内存，本地扣完再去 Redis 领下一批），将 Redis QPS 降低 100 倍！

---

### ★ 23. 什么是 Redis 大 Key（BigKey）？如何在线上安全发现、拆分与异步删除（UNLINK）？

**答案要点：**

**1. 什么是 BigKey？（业界经验红线）**
- 并非 Key 名字长，而是 **Key 对应的 Value 体积过大或元素过多**：
  - **String 类型**：单个 Value > **10KB**（严控 > 1MB）；
  - **集合类型（Hash / List / Set / ZSet）**：元素数量 > **5000 ~ 10000 个**，或整体占用内存 > **10MB**。

**2. BigKey 的 5 大线上灾难：**
1. **主线程阻塞（RT 毛刺）**：操作 `HGETALL`/`SMEMBERS`/`DEL` 一个百万元素的集合，会卡死单线程几百毫秒甚至几秒；
2. **打满网卡带宽**：一个 5MB 的 String 只要 200 QPS 就吃满千兆网卡（1GB/s），导致同实例其他正常小 Key 全部超时；
3. **Redis Cluster 内存与流量严重倾斜**：单个大 Key 只能落在一个 Slot，导致某一个分片率先 OOM；
4. **主从同步与持久化风险**：过期自动删除、淘汰或 `MIGRATE` 槽迁移大 Key 时引发严重卡顿与 COW 内存飙升；
5. **序列化反序列化打爆 Python CPU**：单次反序列化几十 MB JSON 会直接卡死 FastAPI 的 `asyncio` 事件循环！

**3. 线上如何安全发现 BigKey？**
- **离线分析（最安全，零影响线上）**：用 **`rdbtools`** 分析从节点的 RDB 快照文件，精确导出内存占用 Top 100 的 Key；
- **在线温和扫描**：使用 `redis-cli --bigkeys -i 0.1`（底层是 `SCAN` + `-i 0.1` 每扫 100 条休眠 0.1 秒，**必须在从节点执行**），或配合 `MEMORY USAGE <key> SAMPLES 5` 采样估算单 Key 精确内存；
- **监控慢日志**：通过 `SLOWLOG GET 20` 捕获耗时异常的大 Key 命令。

**4. 如何根治拆分与安全删除？**
- **业务拆分（治本）**：
  - **大 String**：拆分成多个独立字段或启用 ZSTD/LZ4 压缩后再存；
  - **大 Hash / Set**：按 `hash(field) % 100` 水平拆分为 100 个小桶（`big_hash:0` ~ `big_hash:99`），单桶控制在几千以内；
  - **大 List / Stream**：强制 `LTRIM` / `MAXLEN ~` 截断历史冷数据。
- **安全删除（严禁直接 `DEL`！）**：
  - Redis 4.0+ 对大 String 或集合使用 **`UNLINK key`**（异步非阻塞释放，主线程仅将其从键空间摘除，由后台 LazyFree 线程慢慢回收内存）；
  - 超大集合（几百万元素）最稳妥的方式是**渐进式分批删**：用 `HSCAN`/`SSCAN`/`ZSCAN` 每次取 500 个字段执行 `HDEL`/`SREM`/`ZREM`，删空后再 `UNLINK`，同时在 `redis.conf` 开启 `lazyfree-lazy-expire yes` 与 `lazyfree-lazy-eviction yes`。

**代码：**

```python
from redis.asyncio import Redis

async def safe_delete_big_hash(r: Redis, key: str, batch_size: int = 500) -> int:
    """生产级安全清理百万级 BigKey Hash：渐进式分批 HDEL + 最终 UNLINK，避免阻塞主线程"""
    cursor = 0
    deleted_fields = 0
    while True:
        cursor, data = await r.hscan(key, cursor=cursor, count=batch_size)
        if data:
            fields = list(data.keys())
            await r.hdel(key, *fields)
            deleted_fields += len(fields)
        if cursor == 0:
            break
    # 最后异步摘除空 Key
    await r.unlink(key)
    return deleted_fields
```

**追问点：**
- 为什么 `UNLINK` 一个 500MB 的 String 很安全，但有时删超大 Hash 还是建议渐进式分批删？ → `UNLINK` 虽然把内存释放丢给了后台 BIO 线程，但主线程摘除后如果后台回收速度赶不上新写入速度，或老版本存在内存碎片瞬时波动；分批 `HSCAN + HDEL` 可控速率、平滑释放，且在不支持 `UNLINK` 的低版本或某些云代理网关下同样安全。
- `redis-cli --bigkeys` 有什么盲区？ → 它统计的是集合的**元素个数最多**（对 String 是字节数最大），而不是实际占用内存最大！如果一个 Hash 只有 200 个字段，但每个字段的值都是 1MB（总计 200MB），`--bigkeys` 可能漏掉它！Redis 4.0+ 可以改用 `redis-cli --memkeys` 或离线分析 RDB 彻底规避盲区。
- 怎么在代码开发阶段就预防 BigKey 诞生？ → ① 制定 Key 规范与监控告警（拦截单次写入超过 100KB 的值）；② 在 Redis 客户端封装层对写操作做字节大小统计打点；③ 对无界增长的 List/Set/ZSet 必须在代码 Review 中强制检查裁剪逻辑（`LTRIM`/`ZREMRANGEBYRANK`）。

---

### ★ 24. 什么是 Redis 热 Key（HotKey）？如何实时发现并做多级本地缓存/打散治理？

**答案要点：**

**1. 什么是 HotKey？**
某一个或极少数 Key 在短时间内承受了**极高频率的访问**（例如明星官宣微博、头部主播直播间秒杀商品、全局公共配置 Key，单 Key QPS 飙升至几万甚至几十万）。
- **危害**：哪怕开启了 Redis Cluster 几十个分片，**同一 Key 只能落在某一个分片上**，导致该单分片 CPU 100% 或网卡被打满，拖垮这个分片上的所有其他业务 Key，甚至触发主从切换引发连环雪崩！

**2. 如何实时发现 HotKey？**
1. **Redis 原生命令**：`redis-cli --hotkeys -i 0.1`（前提是 Redis 淘汰策略设为 `allkeys-lfu` 或 `volatile-lfu`，利用对象的 LFU 计数器扫描热点，但全量扫大库较慢）；
2. **业务/网关层实时统计（最精准、零 Redis 损耗）**：在 API 网关、Nginx 或 Python 客户端拦截器里，用 **滑动窗口 + Count-Min Sketch（或局部 LRU 计数器）** 统计高频 Key，超过阈值立刻上报（大厂常见组件如京东 **JD-HotKey**）；
3. **Proxy 代理层 / 网络抓包旁路分析**：在云厂商 Proxy 层直接统计命令频次，或用 `redis-faina` / eBPF 旁路抓包分析，不消耗 Redis 本身 CPU（严禁在线上高并发主节点长时间开 `MONITOR`，会让吞吐暴跌 50% 以上！）。

**3. HotKey 的三大治本方案：**
1. **升级为多级本地缓存（最有效、性价比最高）**：一旦检测到（或预判到如大促商品）某个 Key 是热 Key，立刻将其推送到所有应用服务器的 **进程内本地缓存（L1 `TTLCache`）**，将 99% 的读请求直接拦截在应用内存里，Redis 压力瞬间归零！
2. **热 Key 读写分离 + 多副本打散（Sharding Replication）**：
   - 将热 Key `hot:product:1` 复制 $N$ 份，分别加上随机后缀 `hot:product:1#0` ~ `hot:product:1#9`，让它们通过 CRC16 均匀分散到 Redis Cluster 的不同分片上；
   - 读请求随机选一个副本 `f"hot:product:1#{random.randint(0, 9)}"`，把单分片流量稀释 10 倍；代价是更新时需要同步更新/删除全部 $N$ 个副本。
3. **热 Key 拆分与限流保护**：如果是写入型热 Key（如亿级直播间实时点赞数、秒杀扣库存），不能靠副本读解决，必须**把库存拆分成 10 个子库存分桶**（分段锁思想，扣减时随机路由一个子桶，某桶扣完再试其他桶），或采用客户端/网关聚合批量上报（如每 100ms 合并点赞数后再 `INCRBY` 一次）。

**代码：**

```python
import random
from redis.asyncio import Redis

SHARD_COUNT = 10  # 将单个超级热点读 Key 打散成 10 个副本，分散到 Cluster 不同分片

async def write_hot_key_replicas(r: Redis, base_key: str, value: str, ttl: int = 300) -> None:
    """写入/更新热 Key 时，同步刷新全部 N 个分片副本"""
    for i in range(SHARD_COUNT):
        # 注意：此处不能加相同 Hash Tag，要让每个副本落到不同的 Cluster Slot
        await r.set(f"{base_key}#replica:{i}", value, ex=ttl + random.randint(0, 30))

async def read_hot_key_replica(r: Redis, base_key: str) -> str | None:
    """读取时随机命中一个副本，将单分片读 QPS 稀释 10 倍"""
    idx = random.randrange(SHARD_COUNT)
    return await r.get(f"{base_key}#replica:{idx}")
```

**追问点：**
- 为什么前面讲 Hash Tag 要把 Key 放进同一个 Slot，这里打散热 Key 又绝对不能用相同的 Hash Tag？ → 目标正好相反！Hash Tag 是为了**聚拢**关联 Key 以支持 `MGET`/Lua 原子操作；而热 Key 副本打散是为了让同一份数据的 10 个副本**尽可能均匀分散**到 Cluster 的不同物理主节点，从而成倍放大读吞吐。
- 突发不可预知的热点（比如某条普通动态突然上热搜）来不及人工预热怎么办？ → 引入**自动热点探测与动态本地缓存机制**：应用层统计近 5 秒内访问次数超过阈值（如单机 > 500 次/秒）的 Key，自动将其提升放入 L1 本地缓存（TTL 10 秒），无需人工介入即可扛住突发洪峰。
- 读热点和写热点治理本质区别是什么？ → **读热点**靠“缓存前置（L1 本地缓存）+ 副本打散”；**写热点**（如热点账号扣余额、爆款秒杀扣库存）无法靠缓存兜住，必须靠“**写聚合（攒批）**”或“**分桶拆分（库存分片/分段计数）**”来横向扩展写能力。

---

### 25. Python `redis.asyncio` 连接池配置、超时控制与 FastAPI 生命周期集成最佳实践

**答案要点：**

在 Python 异步后端（FastAPI + Uvicorn）中，**最致命的新手错误**是：① 使用同步 `redis.Redis` 阻塞整个 `asyncio` 事件循环；② 每次请求都新建和关闭 Redis 连接（浪费大量 TCP 三次握手、打满端口并产生大量 `TIME_WAIT`）；③ 不配置 `socket_timeout`，导致网络黑洞时请求无限挂起耗尽资源。

**生产级 `redis.asyncio` 5 大最佳实践：**
1. **全局单例连接池 + FastAPI `lifespan` 托管**：在应用启动时创建唯一的 `ConnectionPool` 与 `Redis` 客户端实例，挂在 `app.state` 上通过依赖注入共享；应用优雅停机时调用 `await redis.aclose()` 释放所有连接（注意 `redis-py` 5.x 已用 `aclose()` 替代旧版 `close()`）。
2. **显式配置连接超时与读写超时**：务必设置 `socket_connect_timeout`（如 `1.0s`）和 `socket_timeout`（如 `0.5s ~ 1.0s`），遵循“快速失败”原则。
3. **开启健康检查与 TCP Keepalive**：配置 `health_check_interval=30` 和 `socket_keepalive=True`，防止云负载均衡（SLB/NAT 网关）静默回收空闲 TCP 连接，导致下一次复用时抛出 `ConnectionResetError`。
4. **合理设置 `max_connections`**：结合 Uvicorn Worker 进程数规划（总最大连接数 = `容器数 × Worker 数 × max_connections`），防止超出 Redis 服务端 `maxclients`（默认 10000）限制。
5. **启用 `hiredis` C 扩展加速 RESP 协议解析**：生产安装 `redis[hiredis]`，当批量读取大数组或 Pipeline 返回几千条结果时，解析性能可比纯 Python 解析器快 **5~10 倍**！

**代码：**

```python
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import Depends, FastAPI, Request
from redis.asyncio import ConnectionPool, Redis
from redis.backoff import ExponentialBackoff
from redis.exceptions import BusyLoadingError, ConnectionError, TimeoutError
from redis.retry import Retry

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动阶段：创建全局异步连接池（支持指数退避自动重试瞬时抖动）
    pool = ConnectionPool.from_url(
        "redis://:secret@10.0.1.10:6379/0",
        max_connections=100,
        decode_responses=True,
        socket_connect_timeout=1.0,
        socket_timeout=0.5,
        socket_keepalive=True,
        health_check_interval=30,
        retry=Retry(ExponentialBackoff(cap=0.5, base=0.05), retries=2),
        retry_on_error=[ConnectionError, TimeoutError, BusyLoadingError],
    )
    redis_client = Redis(connection_pool=pool)
    await redis_client.ping()  # 启动探活，配置错误尽早暴露
    app.state.redis = redis_client
    try:
        yield
    finally:
        # 优雅停机：关闭客户端与底层连接池
        await redis_client.aclose()
        await pool.aclose()

app = FastAPI(lifespan=lifespan)

async def get_redis(request: Request) -> AsyncGenerator[Redis, None]:
    yield request.app.state.redis

@app.get("/health/redis")
async def health_check(r: Redis = Depends(get_redis)):
    pong = await r.ping()
    return {"redis_ok": pong}
```

**追问点：**
- 如果使用 `BLPOP` 或 `XREADGROUP ... block=5000` 这类阻塞式命令，能否和普通短查询共用同一个 `socket_timeout=0.5` 的连接池？ → **绝对不能！** 阻塞命令等待超过 0.5 秒就会直接触发 `TimeoutError` 断连！必须为阻塞消费任务创建**独立连接池**（将 `socket_timeout` 设为 `None` 或大于 `block` 时间，例如 `block=5000ms` 对应 `socket_timeout=8.0`）。
- 为什么 `redis.asyncio.Redis` 实例在多协程间是安全的，不需要每次请求 `new` 一个？ → `Redis` 实例本身是无状态的轻量封装，每次执行命令时它会自动向内部 `ConnectionPool` 借用一条空闲 TCP 连接，命令返回后立即归还池中；真正有状态的仅有 `Pipeline` 和 `PubSub` 对象，这两者绝不能跨协程共享。
- 生产环境开启 `retry_on_error=[TimeoutError]` 是否有副作用？ → **有！** 对于非幂等写命令（如 `INCR` 扣款/计数、`LPUSH` 入队），网络超时可能服务端实际已经执行成功，只是响应丢了，自动重试会导致重复执行！因此全局读连接池可开启重试，涉及非幂等写的客户端应谨慎关闭对 `TimeoutError` 的自动重试或用 Lua 携带幂等令牌。

---

### 26. Redis 线上常见延迟毛刺（Latency Spike）排查全流程（Slowlog、fork、BigKey、Swap）

**答案要点：**

线上经常遇到“Redis 平时 RT 只有 0.3ms，但时不时突然飙升到 200ms 甚至超时”。中高级后端必须具备系统化的 **6 步排查法**：

1. **第一步：测基线延迟（排除网络问题）**
   - 在客户端机器和 Redis 本机分别执行 `redis-cli --intrinsic-latency 10`（测宿主机内核/虚拟化本身延迟）和 `redis-cli --latency-history`；如果本机稳如直线、客户端抖动，则是网络/宿主机软中断/客户端 GC 问题。
2. **第二步：查慢查询日志（最常见元凶）**
   - 执行 `SLOWLOG GET 20`（注意 `slowlog` 只统计**命令执行本身耗时**，不含网络排队和传输时间！）。重点揪出 `KEYS *`、`FLUSHALL`、未分批的 `HGETALL`/`SMEMBERS`/`SORT`、`SUNION` 和复杂 Lua 脚本。
3. **第三步：查 BigKey 读写与集中过期淘汰**
   - 即使 `SLOWLOG` 没超阈值，读取 5MB BigKey 会卡死网络发包；同时检查 `INFO stats` 里的 `expired_keys` 和 `evicted_keys` 是否在毛刺时刻突发暴增（大量 Key 同一秒集中过期会导致定期删除循环跑满 25ms 阻塞主线程！）。
4. **第四步：查持久化 `fork` 阻塞与 AOF 刷盘**
   - 查看 `INFO stats` 的 `latest_fork_usec`（微秒）；如果超过 20000（20ms），说明实例内存过大或开启了透明大页 THP 导致 `BGSAVE`/`BGREWRITEAOF` 的 `fork` 卡顿；同时看磁盘 `iostat -x 1` 是否打满导致 AOF `fsync` 拖死主线程。
5. **第五步：查内存碎片率与操作系统 Swap**
   - 检查 `INFO memory` 的 `mem_fragmentation_ratio`（> 1.5 表示碎片过高，可开启 `activedefrag yes` 自动整理；**< 1.0 说明 Redis 内存已被系统换出到磁盘 Swap**，读 Swap 会瞬间把微秒级内存拖慢成几十毫秒磁盘读！）。
6. **第六步：开启 Redis 内置延迟医生**
   - 开启 `CONFIG SET latency-monitor-threshold 10`（记录所有 > 10ms 的内部事件），随后执行 `LATENCY DOCTOR` 直接输出官方诊断报告！

**代码：**

```bash
# 1. 开启延迟监控（记录超过 10ms 的阻塞事件）并输出官方诊断报告
redis-cli CONFIG SET latency-monitor-threshold 10
redis-cli LATENCY LATEST
redis-cli LATENCY DOCTOR

# 2. 查看最近 20 条慢查询（默认阈值 10000 微秒 = 10ms，生产建议调低到 5000 微秒）
redis-cli CONFIG SET slowlog-log-slower-than 5000
redis-cli SLOWLOG GET 20

# 3. 检查 fork 耗时、内存碎片率、过期与淘汰突刺
redis-cli INFO stats | grep -E "latest_fork_usec|expired_keys|evicted_keys"
redis-cli INFO memory | grep -E "used_memory_human|used_memory_rss_human|mem_fragmentation_ratio"

# 4. Linux 检查 Redis 进程是否使用了磁盘 Swap（VmSwap 必须为 0 kB！）
grep -i VmSwap /proc/$(pidof redis-server)/status

# 5. 检查是否禁用了 Linux 透明大页（应显示 [never]）
cat /sys/kernel/mm/transparent_hugepage/enabled
```

**追问点：**
- 为什么说 `SLOWLOG` 里明明干干净净，客户端却还是报 Redis 超时？ → 三个经典原因：① **BigKey 网络传输耗时**（`SLOWLOG` 不计网络读/写时间）；② **客户端连接池耗尽排队**或客户端自身 CPU/事件循环卡顿；③ **Redis 发生 `fork` 阻塞、内存淘汰阻塞或 AOF fsync 阻塞**（这些发生在命令执行之外，需用 `LATENCY DOCTOR` 抓出）。
- 生产环境能不能直接禁止危险慢命令（如 `KEYS`、`FLUSHDB`、`FLUSHALL`）？ → **必须禁止！** 可以在 `redis.conf` 中使用 `rename-command KEYS ""` 彻底禁用（Redis 6.0+ 更推荐用 **ACL 权限控制** `ACL SETUSER app_user -keys -flushall -flushdb` 按账号禁用危险命令）。
- 内存碎片率 `mem_fragmentation_ratio` 为什么会飙升到 2.0 以上？怎么处理？ → 大量不同大小的 Key 频繁修改和删除会导致内存页出现空洞，操作系统无法收回整页。Redis 4.0+ 可在线开启 **`CONFIG SET activedefrag yes`**，利用后台周期性温和内存整理回收碎片，同时严格控制整理耗时比例避免影响线上 QPS。

---

## 本模块速记清单

1. **底层编码演进**：Redis 7.0+ 已全面用 **`listpack`** 淘汰存在连锁更新缺陷的 `ziplist`；ZSet 底层是 **`dict`（O(1)查分）+ `skiplist`（O(log N)范围查询且实现简单、指针省内存）**。
2. **单线程与多线程**：Redis 6.0/7.x 引入多线程仅加速 **Socket 网络读写与协议解析**，**核心命令执行仍是单主线程串行**，因此天然保证单条命令与 Lua 脚本的原子性。
3. **持久化与 `fork` 红线**：生产标配 **混合持久化 + `appendfsync everysec`**；单实例严控在 10GB 以内且必须**关闭 Linux 透明大页（THP）**，严防 `fork` 阻塞与写时复制（COW）引发内存翻倍 OOM。
4. **过期与淘汰**：过期靠**惰性删除 + 定期随机抽样删除**；纯缓存首选 **`allkeys-lfu`** 抗扫描污染，存分布式锁/队列必用 **`noeviction`**，并开启 `lazyfree` 异步释放。
5. **高可用架构选型**：<10GB 选 **Sentinel（至少 3 节点奇数部署）**，大容量高写 QPS 选 **Redis Cluster（16384 槽 + Hash Tag 解决跨槽多 Key）**；防脑裂配 `min-replicas-to-write` 与 `min-replicas-max-lag`。
6. **缓存三大难题**：**穿透**（查不存在）靠参数校验 + 空值缓存 + **布隆过滤器**；**击穿**（单热 Key 失效）靠**互斥锁/Singleflight** 或 **逻辑过期**；**雪崩**（大面积失效/宕机）靠 **随机 TTL + L1 本地缓存 + 限流熔断降级**。
7. **双写一致性铁律**：Cache-Aside 坚持**「先提交 DB 事务，再删缓存」**（而非更新缓存或先删缓存）；高一致性场景用 **Canal 订阅 MySQL Binlog 异步删缓存** 实现业务解耦与可靠重试。
8. **生产级分布式锁四要素**：`SET key unique_val NX PX`（原子防死锁）+ **唯一 Token**（防误删他人锁）+ **Lua 脚本原子释放** + **看门狗后台续期**；强金融正确性不迷信 Redlock，直接用 etcd/DB 约束兜底。
9. **大 Key 与热 Key 治理**：**BigKey** 用离线 RDB 分析发现，按业务拆分，删除必须用 **`UNLINK` 或 `HSCAN` 渐进分批删**；**HotKey** 靠**多级 L1 本地缓存**和**多副本后缀打散**解决读热点，靠分桶/攒批解决写热点。
10. **Python 异步工程规范**：FastAPI `lifespan` 托管全局 `redis.asyncio` 单例连接池，必配 `socket_timeout`、`health_check_interval` 与 `hiredis`；延迟毛刺排查牢记 **Slowlog → BigKey → fork/Swap → `LATENCY DOCTOR`** 四板斧。
