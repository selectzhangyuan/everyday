# 计算机网络与 HTTP 协议面试题库

覆盖网络分层与传输层协议、HTTP/HTTPS 演进、跨域与实时通信、DNS/CDN 及前端请求工程实战，面向中高级前端工程师（3-5 年）。

**目录**
- 一、网络分层与传输层协议（TCP / UDP）
  - 1. OSI 七层模型与 TCP/IP 四层模型分别是什么？各层常见协议有哪些？
  - ★ 2. TCP 三次握手与四次挥手的过程是什么？为什么握手是三次、挥手是四次？TIME_WAIT 的作用是什么？
  - 3. TCP 如何保证可靠传输？滑动窗口与拥塞控制是如何协同工作的？
  - 4. TCP 与 UDP 的核心区别是什么？各自适用哪些场景？
- 二、HTTP 协议演进与 HTTPS
  - ★ 5. 从 HTTP/1.0、1.1 到 HTTP/2、HTTP/3 的核心演进是什么？解决了哪些痛点？
  - ★ 6. HTTPS 的加密原理是什么？TLS 1.2 与 TLS 1.3 握手流程有什么区别？
  - 7. 对称加密、非对称加密、数字签名与 CA 数字证书信任链是如何协同工作的？
  - ★ 8. 常见 HTTP 状态码有哪些？301/302/307/308、401/403、502/503/504 有什么区别？
  - 9. GET 和 POST 的本质区别是什么？
  - 10. 常见的 HTTP 请求头与响应头有哪些？各自起什么作用？
  - 11. HTTP 缓存核心头部有哪些？（强缓存与协商缓存简述）
- 三、跨域与实时通信
  - ★ 12. 浏览器同源策略与跨域产生的原因是什么？主流跨域解决方案如何选型？
  - ★ 13. CORS 的简单请求与预检请求（OPTIONS）触发条件是什么？如何通过 Access-Control-Max-Age 优化？
  - 14. 跨域请求如何携带 Cookie？前后端需要满足哪些条件？
  - ★ 15. WebSocket 的协议原理是什么？如何实现稳定的心跳保活与断线重连机制？
  - ★ 16. SSE、WebSocket、短轮询与长轮询有什么区别？AI 流式输出为何多用 SSE？
- 四、DNS、CDN 与网络链路
  - ★ 17. 从输入域名到拿到 IP：DNS 解析的完整流程是什么？如何利用 dns-prefetch 优化？
  - 18. CDN 的工作原理是什么？什么是边缘缓存、回源与缓存刷新？
- 五、前端请求库与弱网容错实战
  - 19. 如何使用 AbortController 取消网络请求？有哪些进阶用法？
  - ★ 20. Axios 的核心原理是什么？企业级二次封装通常包含哪些要点？
  - 21. 原生 fetch 与 Axios 有什么区别？现代项目该如何选型？
  - 22. 前端常见的弱网与网络异常处理策略有哪些？
  - 23. 什么是正向代理与反向代理？前端开发代理和 Nginx 反向代理有什么区别？
  - 24. 前端上传大文件与下载文件时，网络层有哪些核心优化手段？
  - 25. 页面关闭或跳转时如何可靠地上报埋点或日志数据？
- 本模块速记清单

---

## 一、网络分层与传输层协议（TCP / UDP）

### 1. OSI 七层模型与 TCP/IP 四层模型分别是什么？各层常见协议有哪些？

**答案要点：**
1. **分层思想**：通过“每层只关心自身职责、向上提供服务、向下调用接口”解耦复杂的网络通信。发送端自上而下逐层加首部（封装），接收端自下而上逐层拆首部（解封装）。
2. **两套模型对应关系与核心协议**：

| OSI 七层模型 | TCP/IP 四层模型 | 核心职责 | 常见协议 / 设备 |
| --- | --- | --- | --- |
| 应用层 / 表示层 / 会话层 | **应用层** | 面向应用程序的数据格式、加密、会话与业务协议 | HTTP/HTTPS、DNS、WebSocket、SSH、SMTP、TLS |
| 传输层 | **传输层** | 端到端（进程/端口到端口）的数据传输与可靠性控制 | TCP、UDP、QUIC（基于 UDP） |
| 网络层 | **网络层** | 主机到主机的逻辑寻址（IP）与跨网路由转发 | IP（IPv4/IPv6）、ICMP、ARP、路由器 |
| 数据链路层 / 物理层 | **网络接口层** | 局域网帧传输（MAC 寻址）与物理介质比特流传输 | Ethernet（以太网）、Wi-Fi、交换机、网卡 |

3. **前端关注重点**：日常开发主要在**应用层**（HTTP/WS/DNS）与**传输层**（TCP 握手队头阻塞、UDP/QUIC 演进）交互；理解分层有助于定位问题（如 TLS 失败、TCP 连接超时、DNS 解析慢、Nginx 四层/七层负载均衡差异）。

**追问点：**
- 什么是四层负载均衡与七层负载均衡？→ 四层（如 LVS/Nginx Stream）基于 IP+端口转发 TCP/UDP 流量，性能极高但不解析 HTTP 内容；七层（如 Nginx HTTP）可解析 URL、Cookie、Header 做精细路由与 SSL 卸载。

---

### ★ 2. TCP 三次握手与四次挥手的过程是什么？为什么握手是三次、挥手是四次？TIME_WAIT 的作用是什么？

**答案要点：**
1. **三次握手（建立连接，同步双方初始序列号 ISN）**：
   - **第一次**：客户端发 `SYN=1, seq=x`（进入 `SYN_SENT`）。
   - **第二次**：服务端回 `SYN=1, ACK=1, seq=y, ack=x+1`（进入 `SYN_RCVD`）。
   - **第三次**：客户端回 `ACK=1, seq=x+1, ack=y+1`（双方进入 `ESTABLISHED`，此包可携带应用层数据）。
2. **为什么握手必须是三次（不能两次）**：
   - **验证双方收发能力**：两次握手只能证明“客发服收”和“服发客收”，服务端无法确认“客收”与“自己的 SYN 是否被客户端收到”。
   - **防止历史失效连接请求造成资源浪费**：网络拥堵导致一个滞留的旧 `SYN` 到达服务端，若两次握手服务端就直接分配资源建立连接，客户端却不会理会，导致服务端一直空等；三次握手下客户端收到旧 `SYN+ACK` 会发 `RST` 拒绝。
3. **四次挥手（释放连接）**：
   - **第一次**：主动方发 `FIN=1, seq=u`（`FIN_WAIT_1`），表示“我没数据发了，但还能收”。
   - **第二次**：被动方回 `ACK=1, ack=u+1`（`CLOSE_WAIT`，主动方进入 `FIN_WAIT_2`）。
   - **第三次**：被动方把剩余数据发完后，发 `FIN=1, ACK=1, seq=w, ack=u+1`（`LAST_ACK`）。
   - **第四次**：主动方回 `ACK=1, ack=w+1`，进入 **`TIME_WAIT`**，等待 `2MSL` 后彻底 `CLOSED`；被动方收到 `ACK` 后立即 `CLOSED`。
4. **为什么挥手需要四次**：TCP 是**全双工**通信，一方关闭发送通道（FIN）时，另一方可能还有未发送完的数据，因此被动方的 `ACK`（确认收到 FIN）和 `FIN`（自己也发完数据准备关闭）通常分开发送（若无剩余数据且开启延迟确认，偶可合并为三次）。
5. **`TIME_WAIT` 等待 `2MSL` 的两大作用**：
   - **保证最后一个 `ACK` 可靠到达**：若第四次挥手的 `ACK` 丢包，被动方会重传 `FIN`，主动方在 `2MSL` 内仍能收到并重发 `ACK`。
   - **让本连接在网络中残留的旧报文自然消亡**：防止短时间内复用相同四元组（源/目 IP 与端口）的新连接收到旧连接的延迟数据包造成数据错乱。

**追问点：**
- 服务端出现大量 `CLOSE_WAIT` 或 `TIME_WAIT` 分别说明什么？→ 大量 `CLOSE_WAIT` 通常是服务端代码收到对端关闭后忘记调用 `close()` 泄露了连接；大量 `TIME_WAIT` 通常是短连接高并发主动关闭方端口紧张，可通过 HTTP 长连接复用（Keep-Alive）或内核参数优化缓解。

---

### 3. TCP 如何保证可靠传输？滑动窗口与拥塞控制是如何协同工作的？

**答案要点：**
1. **可靠传输五大核心机制**：
   - **序列号（Seq）与确认应答（ACK）**：给每个字节编号，接收端按序重组、去重，并返回累积确认 `ACK`（表示该序号之前字节均已收到）。
   - **校验和（Checksum）**：检测首部和数据在传输中是否发生比特翻转损坏，损坏则直接丢弃触发重传。
   - **超时重传与快速重传**：发包后启动定时器，超时未收到 ACK 则重传（RTO 动态自适应估算）；若连续收到 **3 个重复 ACK**，不等超时立即触发**快速重传**（配合 SACK 选择性确认只重传丢失片段）。
   - **流量控制（滑动窗口 `rwnd`）**：接收方在 TCP 首部通告当前接收缓冲区剩余大小（`rwnd`），防止发送方发得太快撑爆接收方内存。
   - **拥塞控制（拥塞窗口 `cwnd`）**：感知并避免把公共网络链路打满丢包。
2. **拥塞控制四大算法**：
   - **慢启动**：初始 `cwnd` 较小（现代常为 10 MSS），每收到 ACK 指数级翻倍增长，直到达到慢启动阈值 `ssthresh`。
   - **拥塞避免**：超过 `ssthresh` 后转为线性增长（每 RTT 加 1 MSS）。
   - **快重传与快恢复**：若发生 3 次重复 ACK（轻度拥塞），`ssthresh = cwnd / 2`，`cwnd` 降为新阈值后直接进入拥塞避免（不回退到 1）；若发生超时重传（严重拥塞），`ssthresh = cwnd / 2`，`cwnd` 重置为 1 重新慢启动。
3. **两者协同**：发送方实际可发送的窗口大小取两者最小值：`发送窗口 = min(rwnd, cwnd)`，同时受制于接收方处理能力与网络承载能力。

**追问点：**
- 慢启动对前端首屏加载有什么影响？→ 新建 TCP 连接初始拥塞窗口（IW10 约 14KB）决定了首屏第一个 RTT 最多传约 14KB 压缩数据，因此把首屏关键 HTML/CSS 控制在 14KB 以内可显著降低 FCP 耗时。

---

### 4. TCP 与 UDP 的核心区别是什么？各自适用哪些场景？

**答案要点：**
1. **核心维度对比**：

| 对比维度 | TCP | UDP |
| --- | --- | --- |
| 连接性 | 面向连接（需三次握手、四次挥手） | 无连接（直接发包） |
| 可靠性 | 可靠（ACK、重传、按序到达、不丢不重） | 不可靠（尽最大努力交付，允许丢包乱序） |
| 流量与拥塞控制 | 有（滑动窗口 + 拥塞控制） | 无（需由应用层自行实现，如 QUIC） |
| 传输模式 | 面向字节流（无消息边界，存在粘包/拆包问题） | 面向报文（保留消息边界，一次发一个完整数据报） |
| 首部开销 | 较大（20~60 字节） | 极小（固定 8 字节） |
| 通信模式 | 仅支持一对一单播 | 支持一对一、一对多（广播/组播） |

2. **典型应用场景**：
   - **TCP**：对数据完整性要求严格的场景，如 HTTP/1.1、HTTP/2、HTTPS、WebSocket、文件传输（FTP）、电子邮件、数据库连接。
   - **UDP**：对实时性敏感、能容忍少量丢包，或希望在应用层定制传输控制的场景，如 DNS 查询、音视频通话（WebRTC）、实时游戏同步、直播推流，以及 **HTTP/3（QUIC 协议在 UDP 之上于用户态实现了可靠传输与拥塞控制）**。

**追问点：**
- 为什么 HTTP/3（QUIC）不直接改造 TCP 而要基于 UDP？→ TCP 协议栈固化在操作系统内核及全球大量中间路由/防火墙硬件中，升级周期以十年计（“协议僵化”）；基于 UDP 在用户态实现 QUIC，浏览器和服务端发版即可快速迭代。

---

## 二、HTTP 协议演进与 HTTPS

### ★ 5. 从 HTTP/1.0、1.1 到 HTTP/2、HTTP/3 的核心演进是什么？解决了哪些痛点？

**答案要点：**
1. **代际演进总览**：

| 版本 | 传输层 | 核心特性 | 解决的问题 | 遗留痛点 |
| --- | --- | --- | --- | --- |
| HTTP/1.0 | TCP | 默认短连接（每次请求建连+断连） | 基础超文本传输 | 频繁三次握手/慢启动，延迟极高 |
| HTTP/1.1 | TCP | 默认长连接 `Keep-Alive`、管线化（Pipelining）、`Host` 头、分块传输、断点续传 `Range` | 复用 TCP 连接，减少握手开销 | **HTTP 层队头阻塞**（响应必须严格按请求顺序返回）；明文头部冗余大；浏览器被迫开 6 条并发连接 |
| HTTP/2 | TCP | **二进制分帧**、**多路复用**、**HPACK 头部压缩**、流优先级、服务端推送（Server Push） | 单个 TCP 连接并行收发多个请求，彻底消除 HTTP 层队头阻塞；无需再做域名分片/雪碧图 | **TCP 层队头阻塞**（单个 TCP 丢包会卡住该连接上所有 HTTP/2 流）；TCP+TLS 握手需 2~3 RTT |
| HTTP/3 | UDP（QUIC） | **基于 UDP 的 QUIC**、各 Stream 独立丢包恢复、内置 TLS 1.3（1-RTT / 0-RTT）、**Connection ID 连接迁移**、QPACK 压缩 | 消除 TCP 层队头阻塞；4G/Wi-Fi 切换不断连；极速建连 | 部分企业防火墙拦截或限速 UDP，需通过 `Alt-Svc` 优雅降级至 HTTP/2 |

2. **HTTP/2 关键机制详解**：
   - **二进制分帧与多路复用**：把报文拆成带 `Stream ID` 的 `HEADERS` 帧和 `DATA` 帧，多个请求的帧可在同一条 TCP 连接中乱序交错传输，接收端按 `Stream ID` 重组。
   - **HPACK 头部压缩**：客户端与服务端维护静态表 + 动态表，重复头部（如 Cookie、User-Agent）只传索引号，并用哈夫曼编码压缩。
   - **服务端推送现状**：因缓存状态难判断、易浪费带宽，Chrome 等主流浏览器已移除 HTTP/2 Server Push 支持，现代替代方案是 **`103 Early Hints`** + `<link rel="preload">`。

**追问点：**
- 为什么升级到 HTTP/2 后，反而建议取消“域名分片”？→ HTTP/1.1 域名分片是为了突破单域 6 并发限制；HTTP/2 单连接即可多路复用，多域名反而增加 DNS/TLS 握手开销、破坏 HPACK 字典复用和 TCP 拥塞窗口共享。
- HTTP/3 的连接迁移是如何实现的？→ TCP 用四元组（源/目 IP+端口）标识连接，手机从 Wi-Fi 切 5G 后 IP 变化必然断连重连；QUIC 用 64 位 **Connection ID** 标识连接，IP 切换时连接无缝保持。

---

### ★ 6. HTTPS 的加密原理是什么？TLS 1.2 与 TLS 1.3 握手流程有什么区别？

**答案要点：**
1. **HTTPS 混合加密原理**：
   - 非对称加密安全但计算开销极大，对称加密速度快但密钥分发不安全。
   - 因此 HTTPS 采用**混合加密**：握手阶段用非对称算法（如 ECDHE）安全协商出一个临时对称密钥（会话密钥）并用数字证书验证服务端身份；后续应用数据全部用对称加密（如 AES-GCM / ChaCha20-Poly1305）传输，兼顾安全与性能。
2. **TLS 1.2 握手流程（2-RTT，以 ECDHE 为例）**：
   - `ClientHello`（TLS 版本、客户端随机数 `ClientRandom`、支持的密码套件）。
   - `ServerHello`（选定套件、`ServerRandom`）+ `Certificate`（服务端证书）+ `ServerKeyExchange`（服务端椭圆曲线公钥参数）+ `ServerHelloDone`。
   - 客户端校验证书后，发 `ClientKeyExchange`（客户端椭圆曲线公钥）+ `ChangeCipherSpec` + `Finished`。双方各自通过 ECDHE 算出相同预主密钥并结合两个随机数导出会话密钥。
   - 服务端回 `ChangeCipherSpec` + `Finished`，握手完成开始加密通信。
3. **TLS 1.3 核心升级（1-RTT / 0-RTT）**：
   - **握手减半至 1-RTT**：客户端在 `ClientHello` 中直接通过 `key_share` 扩展猜测并附带 ECDHE 公钥参数，服务端一次回复 `ServerHello` + 证书 + 加密扩展 + `Finished` 即可派生会话密钥，服务端立即就能发加密应用数据。
   - **支持 0-RTT 会话恢复**：复用上次握手协商的 PSK（Pre-Shared Key），首个数据包即可携带加密业务数据（注意 0-RTT 存在重放风险，仅适合幂等 GET 请求）。
   - **强制前向保密（PFS）**：彻底移除了静态 RSA 密钥交换、RC4、SHA-1、CBC 等不安全算法，只保留 ECDHE/DHE 临时密钥交换，即使服务端私钥未来泄露也无法解密历史流量。

**追问点：**
- 为什么握手里除了 ECDHE 参数，还要引入 `ClientRandom` 和 `ServerRandom`？→ 增加随机熵，确保每次会话生成的对称密钥完全唯一，防止重放攻击或伪随机数缺陷。

---

### 7. 对称加密、非对称加密、数字签名与 CA 数字证书信任链是如何协同工作的？

**答案要点：**
1. **核心密码学原语分工**：
   - **对称加密（AES、ChaCha20）**：加解密同一把密钥，速度快，用于加密 HTTPS 业务报文。
   - **非对称加密（RSA、ECC/ECDSA）**：公钥加密私钥解密（用于保密/密钥交换），私钥签名公钥验签（用于身份认证与防抵赖）。
   - **单向散列/哈希（SHA-256）**：将任意数据映射为定长摘要，不可逆、抗碰撞，用于数据完整性校验。
   - **数字签名**：对数据做哈希摘要，再用发送方**私钥加密摘要**得到签名；接收方用发送方**公钥解密签名**并与自己重新计算的哈希比对，一致则证明来源真实且未被篡改。
2. **为什么需要 CA 数字证书与信任链**：
   - 若服务端直接把公钥明文发给浏览器，中间人可以替换成自己的公钥发起攻击。
   - 站点向权威机构 **CA（Certificate Authority）** 申请证书：CA 审核域名归属后，把站点域名、站点公钥、有效期等信息打包，并用 **CA 私钥签名**生成数字证书。
   - **信任链校验**：操作系统和浏览器出厂时内置了受信任的 **Root CA（根证书）** 公钥。实际校验呈链式：`站点证书` ← 由 `中间 CA 证书` 签发 ← 由 `Root CA` 签发。浏览器逐级用上级公钥验签，全部通过且检查域名匹配、未过期、未被吊销（CRL/OCSP Stapling）才信任该站点公钥。

**追问点：**
- Charles / Whistle 等抓包工具为什么能解密 HTTPS 流量？→ 抓包工具充当了“合法中间人”：你在系统中手动安装了它的根证书并设为信任，它向客户端动态伪造目标站点证书，向真实服务器充当客户端，从而两头解密重加密。

---

### ★ 8. 常见 HTTP 状态码有哪些？301/302/307/308、401/403、502/503/504 有什么区别？

**答案要点：**
1. **核心状态码速查表**：

| 分类 | 状态码 | 含义与前端常见场景 |
| --- | --- | --- |
| **2xx 成功** | `200 OK` / `204 No Content` / `206 Partial Content` | 200 常规成功；204 成功无响应体（如 DELETE/OPTIONS/埋点）；206 范围请求成功（断点续传/视频拖动） |
| **3xx 重定向** | `301` / `302` / `304` / `307` / `308` | 301 永久重定向（浏览器和 SEO 缓存）；302 临时重定向；304 协商缓存命中复用本地缓存；307/308 严格保留原请求方法和请求体 |
| **4xx 客户端错** | `400` / `401` / `403` / `404` / `405` / `429` | 400 参数语法错；401 未认证；403 无权限；404 资源不存在；405 请求方法不支持；429 触发限流（配 `Retry-After`） |
| **5xx 服务端错** | `500` / `502` / `503` / `504` | 500 服务端未捕获异常；502 网关收到上游无效响应；503 服务过载/维护不可用；504 网关等上游超时 |

2. **三组必考高频辨析**：
   - **`301/302` vs `308/307`**：
     - `301`（永久）和 `302`（临时）在历史浏览器实现中，遇到 `POST` 重定向时往往会被偷偷改成 `GET` 且丢弃 Body。
     - `308`（永久）和 `307`（临时）在规范中**严禁改变请求方法和 Body**（POST 重定向后仍是 POST）。
   - **`401 Unauthorized` vs `403 Forbidden`**：
     - `401` 是**未认证（Authentication）**：不知道你是谁（未登录或 Token 过期），前端应触发无感刷新或跳转登录。
     - `403` 是**无权限（Authorization）**：知道你是谁，但角色/权限不足（如普通用户访问管理员接口），前端应提示无权限而非死循环跳登录。
   - **`502` vs `503` vs `504`**：
     - `502 Bad Gateway`：Nginx 等网关连不上上游服务，或上游进程崩溃返回了残缺/非法响应。
     - `503 Service Unavailable`：服务端主动拒绝（熔断、限流、维护停机），通常是暂时的。
     - `504 Gateway Timeout`：上游服务正在处理（如慢 SQL/死锁），超过了网关配置的 `proxy_read_timeout`。

**追问点：**
- 为什么配置 301 永久重定向要非常谨慎？→ 浏览器会将 301 强缓存到本地磁盘，即使服务端随后撤回了重定向，已访问过的用户不清理缓存仍会被永久跳转。调试或短期跳转应优先用 302/307。

---

### 9. GET 和 POST 的本质区别是什么？

**答案要点：**
1. **规范层面的本质区别（RFC 9110）**：
   - **语义**：`GET` 用于获取指定资源；`POST` 用于向目标资源提交数据，通常会创建资源或改变服务端状态。
   - **安全性（Safe）**：`GET` 应是安全的（只读无副作用）；`POST` 不安全。
   - **幂等性（Idempotent）**：`GET` 是幂等的（执行一次和 N 次对服务端状态结果一致）；`POST` 非幂等（重复提交可能创建多笔订单）。
   - **缓存与收藏**：`GET` 默认可被浏览器、CDN 缓存，支持书签收藏与刷新回退；`POST` 默认不缓存，刷新时会提示重新提交表单。
2. **澄清两个常见面试误区**：
   - **误区 1：“GET 只能放 URL 且长度受限，POST 放 Body 且无限制”** → HTTP 协议本身**没有限制** URL 长度，也没有禁止 GET 带 Body（只是大多数客户端/代理/服务器约定忽略 GET Body，且浏览器与 Nginx 对 URL 长度有工程上限如 2KB~8KB，服务端也会通过 `client_max_body_size` 限制 POST 大小）。
   - **误区 2：“GET 发一个 TCP 包，POST 发两个 TCP 包（先 Header 收到 100-continue 再发 Body）”** → 这不是 HTTP 规范要求，只是部分旧浏览器或特定库（如 curl 发大请求体自动带 `Expect: 100-continue`）的实现差异，现代浏览器普通 POST 通常合并在同一个数据包发送，且 TCP 分片本身受 MSS 限制。

**追问点：**
- POST 比 GET 更安全吗？→ 在明文 HTTP 下都不安全（抓包都能直接看 Body）；POST 仅能避免敏感参数暴露在浏览器地址栏、历史记录和服务器 Access Log 中。真正的传输安全必须靠 HTTPS。

---

### 10. 常见的 HTTP 请求头与响应头有哪些？各自起什么作用？

**答案要点：**
1. **高频请求头（Request Headers）**：
   - **身份与上下文**：`Authorization`（携带 Bearer Token 等凭证）、`Cookie`、`User-Agent`、`Origin`（跨域/POST 来源域）、`Referer`（来源完整 URL）。
   - **内容协商与格式**：`Accept`（期望响应 MIME 类型）、`Accept-Encoding`（支持的压缩算法 `gzip, br, zstd`）、`Accept-Language`、`Content-Type`（请求体格式：`application/json`、`multipart/form-data`、`application/x-www-form-urlencoded`）。
   - **条件与范围**：`If-None-Match`、`If-Modified-Since`（协商缓存）、`Range`（断点续传字节区间）。
2. **高频响应头（Response Headers）**：
   - **内容描述**：`Content-Type`、`Content-Encoding`（实际压缩方式）、`Content-Length`、`Transfer-Encoding: chunked`（分块流式传输）、`Content-Disposition`（控制附件下载文件名）。
   - **会话与跳转**：`Set-Cookie`、`Location`（配合 3xx 重定向或 201 新建资源地址）。
   - **缓存与安全**：`Cache-Control`、`ETag`、`Last-Modified`、`Vary`（告知缓存按哪些请求头区分版本，如 `Vary: Accept-Encoding, Origin`）、`Strict-Transport-Security`、`Content-Security-Policy`、`Access-Control-Allow-*`。

**追问点：**
- `Vary` 响应头有什么实际作用？→ 当同一 URL 会根据 `Accept-Encoding`（gzip vs br）或 `Origin` 返回不同内容时，设置 `Vary` 可以防止 CDN 或浏览器把 A 版本的缓存错误地返回给 B 版本的请求。

---

### 11. HTTP 缓存核心头部有哪些？（强缓存与协商缓存简述）

**答案要点：**
1. **核心机制速览**（完整缓存策略、Disk/Memory Cache 层级与前端部署最佳实践**详见浏览器模块**）：
   - **强缓存（不发请求，直接 200 from cache）**：
     - `Cache-Control`（HTTP/1.1 优先）：如 `max-age=31536000, immutable`（带内容哈希的静态资源）、`no-cache`（跳过强缓存，每次走协商缓存）、`no-store`（完全禁止缓存）、`public`/`private`。
     - `Expires`（HTTP/1.0 兼容）：绝对过期时间戳，受客户端本地时间偏差影响，优先级低于 `Cache-Control`。
   - **协商缓存（强缓存过期或 `no-cache` 时发请求向服务端验证，未变返回 `304 Not Modified`，变了返回 `200` 新资源）**：
     - `ETag`（响应） + `If-None-Match`（请求）：基于内容哈希/版本标识，精度高，**优先级高于 `Last-Modified`**。
     - `Last-Modified`（响应） + `If-Modified-Since`（请求）：资源最后修改时间，精度仅到秒且文件重生成未改内容也会失效。
2. **常见工程搭配**：入口 `index.html` 配 `Cache-Control: no-cache` + `ETag`；带内容哈希的 JS/CSS/图片配 `Cache-Control: public, max-age=31536000, immutable`。

**追问点：**
- `Cache-Control: no-cache` 和 `no-store` 的区别？→ `no-cache` **允许存储缓存**，只是每次使用前必须向服务端发请求协商校验（可命中 304）；`no-store` 彻底禁止浏览器和中间代理落盘或缓存响应，适合隐私敏感接口。

---
## 三、跨域与实时通信

### ★ 12. 浏览器同源策略与跨域产生的原因是什么？主流跨域解决方案如何选型？

**答案要点：**
1. **同源策略（SOP）**：两个 URL 的**协议（Scheme）、域名（Host）、端口（Port）**三者完全相同才算同源。同源策略是浏览器核心安全边界，主要限制跨域的 DOM 访问（iframe）、Storage/Cookie 读取以及 XHR/`fetch` 响应读取（注意：`<script>`、`<img>`、`<link>` 等标签默认允许跨域加载，且浏览器往往会把简单跨域请求发到服务端，只是拦截前端 JS 读取响应）。
2. **主流跨域方案对比与选型**：

| 方案 | 实现原理 | 优缺点 | 适用场景 |
| --- | --- | --- | --- |
| **CORS（首选标准）** | 服务端返回 `Access-Control-Allow-Origin` 等响应头授权 | 支持所有 HTTP 方法与凭证，标准可控；需后端配置，非简单请求多一次预检 | **绝大多数前后端分离生产环境** |
| **Nginx 反向代理** | 前端和接口统一走同一域名，由 Nginx 按路径转发到后端服务 | 浏览器视角完全同源，无预检开销、Cookie 天然共享 | **生产环境最省心、性能最优方案** |
| **开发代理（Vite/Webpack proxy）** | 本地 Dev Server 拦截 `/api` 并由 Node 层代发请求（服务端无同源限制） | 零后端改动、开发体验好；**仅限本地开发，上线无效** | 本地开发联调 |
| **WebSocket** | 基于 HTTP 握手升级后，协议本身不受同源策略限制（服务端应校验 `Origin`） | 全双工实时通信；不适合常规 REST 请求 | 聊天室、行情推送、协同编辑 |
| **`window.postMessage`** | HTML5 跨窗口安全消息传递 API | 解决主页面与跨域 iframe / 新开标签页双向通信 | 微前端/嵌入页/跨窗口通信 |
| **JSONP（已淘汰）** | 动态创建 `<script src="...?callback=fn">` 利用标签无跨域限制 | 仅支持 GET、无法捕获精确 HTTP 错误、存在 XSS 与 CSRF 风险 | 仅用于兼容极老旧无 CORS 遗留接口 |

**追问点：**
- 为什么浏览器不直接阻止跨域请求发出去，而是等响应回来再拦截？→ 对于简单请求，为兼容 Web 早期大量合法跨站表单提交，浏览器允许发出；对于会触发预检的非简单请求，浏览器会先发 `OPTIONS` 询问，预检不通过则**不会**发送真实请求。

---

### ★ 13. CORS 的简单请求与预检请求（OPTIONS）触发条件是什么？如何通过 Access-Control-Max-Age 优化？

**答案要点：**
1. **简单请求（同时满足以下全部条件，直接发真实请求，不触发 OPTIONS）**：
   - **方法**仅限：`GET`、`HEAD`、`POST`。
   - **自定义请求头**仅限 CORS 安全列表头（如 `Accept`、`Accept-Language`、`Content-Language`、`Content-Type`），**不能**带 `Authorization`、`X-Requested-With` 等自定义头。
   - **`Content-Type`** 仅限三类：`text/plain`、`multipart/form-data`、`application/x-www-form-urlencoded`（注意：**`application/json` 不是简单请求，一定会触发预检**）。
2. **预检请求（Preflight Request）流程**：
   - 不满足上述任一条件（如 `PUT`/`DELETE`、带 `Authorization`、传 `application/json`）时，浏览器自动先发一次 `OPTIONS` 请求，附带 `Origin`、`Access-Control-Request-Method`、`Access-Control-Request-Headers`。
   - 服务端返回 `204` 及 `Access-Control-Allow-Origin` / `Allow-Methods` / `Allow-Headers` 校验通过后，浏览器再发真正的业务请求。
3. **`Access-Control-Max-Age` 性能优化**：
   - 每次非简单请求都多一次 `OPTIONS` 会增加一个完整 RTT，显著拖慢弱网接口响应。
   - 服务端在预检响应中设置 **`Access-Control-Max-Age: 7200`**（单位秒），浏览器会按 `(Origin, URL, Method, Headers)` 维度缓存预检结果，有效期内相同请求直接跳过 `OPTIONS`。
   - **注意浏览器上限**：不同浏览器有硬上限（Chromium 最高 7200 秒即 2 小时，Firefox 最高 86400 秒，Safari 最高 600 秒），设更大也会被浏览器截断；且 DevTools 勾选 “Disable cache” 会导致预检缓存失效。

**追问点：**
- 为什么生产环境用 Nginx 同域反代比 CORS 更省 RTT？→ 走同域反代后请求变成同源请求，完全不需要发 `OPTIONS` 预检，也避免了跨站 Cookie 的 `SameSite=None` 限制。

---

### 14. 跨域请求如何携带 Cookie？前后端需要满足哪些条件？

**答案要点：**
1. **必须同时满足以下四项条件，缺一不可**：
   - **前端显式开启凭证模式**：`fetch(url, { credentials: 'include' })` 或 Axios 配置 `withCredentials: true`。
   - **后端响应允许凭证**：返回 `Access-Control-Allow-Credentials: true`。
   - **后端 `Allow-Origin` 必须是精确源**：`Access-Control-Allow-Origin` 必须设为具体的请求源（如 `https://app.example.com`），**严禁为 `*`**（`Allow-Headers` 与 `Allow-Methods` 同样建议显式列出而非 `*`）。
   - **Cookie 自身属性满足跨站要求**：如果前后端属于**跨站**（不同主域，如 `a.com` 调 `b.com`），服务端种下的 Cookie 必须设置 **`SameSite=None; Secure`**，且必须走 **HTTPS**（现代浏览器对逐步收紧第三方 Cookie 也有影响，生产建议尽量通过同主域或反向代理规避跨站 Cookie）。

**追问点：**
- 如果前端 `app.example.com` 请求后端 `api.example.com`，需要设置 `SameSite=None` 吗？→ 不需要！两者同属 `example.com`（同站不同源），属于“跨域但同站”，`SameSite=Lax` 即可携带，但仍需满足前三项 CORS 凭证配置。

---

### ★ 15. WebSocket 的协议原理是什么？如何实现稳定的心跳保活与断线重连机制？

**答案要点：**
1. **协议原理**：
   - WebSocket 是基于 TCP 的**全双工、持久连接**应用层协议（`ws://` / `wss://`）。
   - **握手复用 HTTP**：客户端发标准 HTTP GET 请求，带 `Connection: Upgrade`、`Upgrade: websocket`、`Sec-WebSocket-Key` 等头；服务端校验通过返回 **`101 Switching Protocols`** 与 `Sec-WebSocket-Accept`，随后复用同一条 TCP 连接切换为轻量级二进制/文本数据帧双向通信，无 HTTP 头部冗余开销。
2. **为什么必须实现心跳与重连**：
   - TCP 连接在移动网络切换、NAT 网关超时回收、路由器静默丢包时会出现“**连接假死**”（两端都没收到 FIN/RST，`readyState` 仍为 `OPEN`）。
   - **心跳机制**：客户端定时发送应用层 `ping`（如每 30 秒），如果在超时时间内（如 10 秒）未收到服务端 `pong` 或任意业务消息，则判定链路假死，主动 `ws.close()` 触发重连。
   - **断线重连机制**：采用**指数退避 + 随机抖动**（如 1s → 2s → 4s → 上限 30s），避免服务端重启时百万客户端同时重连打垮服务器（惊群效应）；区分用户主动关闭与异常断开；结合 `online` 事件和 `visibilitychange` 快速恢复。

**代码：**
```js
class RobustWebSocket {
  constructor(url, { heartbeatMs = 30000, timeoutMs = 10000, maxRetry = 8 } = {}) {
    this.url = url;
    this.heartbeatMs = heartbeatMs;
    this.timeoutMs = timeoutMs;
    this.maxRetry = maxRetry;
    this.retryCount = 0;
    this.manualClose = false;
    this.connect();
  }

  connect() {
    this.ws = new WebSocket(this.url);
    this.ws.onopen = () => {
      this.retryCount = 0;
      this.startHeartbeat();
    };
    this.ws.onmessage = (e) => {
      this.resetHeartbeatTimeout();
      if (e.data === 'pong') return;
      this.onMessage?.(e.data);
    };
    this.ws.onclose = () => {
      this.stopHeartbeat();
      if (!this.manualClose) this.reconnect();
    };
    this.ws.onerror = () => this.ws.close();
  }

  startHeartbeat() {
    this.stopHeartbeat();
    this.pingTimer = setInterval(() => {
      if (this.ws.readyState === WebSocket.OPEN) {
        this.ws.send('ping');
        this.pongTimer = setTimeout(() => this.ws.close(), this.timeoutMs);
      }
    }, this.heartbeatMs);
  }

  resetHeartbeatTimeout() {
    clearTimeout(this.pongTimer);
  }

  stopHeartbeat() {
    clearInterval(this.pingTimer);
    clearTimeout(this.pongTimer);
  }

  reconnect() {
    if (this.retryCount >= this.maxRetry) return;
    const baseDelay = Math.min(1000 * 2 ** this.retryCount, 30000);
    const jitter = Math.random() * 1000;
    this.retryCount++;
    this.reconnectTimer = setTimeout(() => this.connect(), baseDelay + jitter);
  }

  close() {
    this.manualClose = true;
    clearTimeout(this.reconnectTimer);
    this.stopHeartbeat();
    this.ws?.close();
  }
}
```

**追问点：**
- 浏览器原生 WebSocket 协议层自带 Ping/Pong 控制帧，为什么前端还要自己写应用层心跳？→ 浏览器 JS `WebSocket` API **没有暴露发送/监听协议层 Ping/Pong 帧的接口**，前端无法感知底层探活结果，因此必须用应用层消息做心跳检测。

---

### ★ 16. SSE、WebSocket、短轮询与长轮询有什么区别？AI 流式输出为何多用 SSE？

**答案要点：**
1. **四种实时通信方案对比**：

| 对比维度 | 短轮询（Short Polling） | 长轮询（Long Polling） | SSE（Server-Sent Events） | WebSocket |
| --- | --- | --- | --- | --- |
| 通信方向 | 客户端定时拉取 | 客户端挂起等待响应 | **服务端 → 客户端单向推送** | **双向全双工** |
| 底层协议 | HTTP | HTTP | 标准 HTTP（`text/event-stream`） | 独立协议（`ws/wss`） |
| 断线重连 | 靠定时器继续发 | 请求结束再发起 | 原生 `EventSource` **内置自动重连**与 `Last-Event-ID` 续传 | 需手动实现心跳与重连 |
| 数据格式 | 任意 | 任意 | UTF-8 文本流 | 文本 + 二进制（ArrayBuffer/Blob） |
| 运维/代理友好度 | 高 | 中（占用连接） | **极高**（天然复用 HTTP/2 多路复用、防火墙/网关无障碍） | 中（需网关配置 Upgrade 与长连接超时） |
| 典型场景 | 极低频状态检查 | 扫码登录、旧端兼容推送 | **AI 大模型流式回复、站内通知、日志流、股票行情** | 即时聊天、多人在线协同、实时游戏 |

2. **AI 大模型（LLM）流式输出为何普遍选 SSE（或 `fetch` 流式解析 SSE）**：
   - **语义完美匹配**：用户输入一个 Prompt 后，主要是服务端持续逐 Token 推送生成结果，属于典型的“单向流式响应”，不需要 WebSocket 的双向状态维护成本。
   - **工程成本低**：完全跑在标准 HTTP 上，无需维护独立 WS 集群、心跳保活和粘性会话；配合 HTTP/2 天然消除原生 `EventSource` 在 HTTP/1.1 下的 6 并发限制。
   - **实务细节**：浏览器原生 `EventSource` 仅支持 `GET` 且不能自定义 `Authorization` 请求头，因此生产中 AI 对话常使用 **`fetch` POST + `response.body.getReader()`（`ReadableStream`）** 手动按 `data: ...\n\n` 解析 SSE 格式（或用 `@microsoft/fetch-event-source`）。

**追问点：**
- 使用 SSE 通过 Nginx 反向代理时，为什么经常发现消息被攒成一大块才吐出来，不是逐字流式显示？→ Nginx 默认开启 `proxy_buffering on`，会等缓冲区满才发给客户端；SSE 接口所在 location 需配置 `proxy_buffering off; proxy_cache off;` 并返回头 `X-Accel-Buffering: no`。

---

## 四、DNS、CDN 与网络链路

### ★ 17. 从输入域名到拿到 IP：DNS 解析的完整流程是什么？如何利用 dns-prefetch 优化？

**答案要点：**
1. **完整查询链路（先本地逐级缓存，未命中再向公网分级查询）**：
   - **浏览器 DNS 缓存** → **操作系统缓存 & 本地 `hosts` 文件** → **路由器缓存**。
   - 若均未命中，向 **Local DNS（递归解析器，如运营商 DNS / `8.8.8.8` / `223.5.5.5`）** 发起**递归查询**（客户端只发一次，坐等最终 IP）。
   - Local DNS 若也无缓存，则代表客户端向层级域名服务器发起**迭代查询**：
     1. 问**根域名服务器（`.`）** → 返回顶级域（如 `.com`）服务器地址。
     2. 问**顶级域名服务器（TLD，如 `.com`）** → 返回该域名的权威服务器地址。
     3. 问**权威域名服务器（Authoritative DNS，如 `example.com`）** → 返回最终记录（`A` IPv4 / `AAAA` IPv6 / `CNAME` 别名）。
   - Local DNS 缓存该记录（按 TTL 过期）并返回给客户端。
2. **前端 `dns-prefetch` 与 `preconnect` 优化**：
   - `<link rel="dns-prefetch" href="https://cdn.example.com">`：提前在后台异步完成第三方域名的 DNS 解析，耗时省去约 20~120ms，开销极低。
   - `<link rel="preconnect" href="https://api.example.com" crossorigin>`：比 `dns-prefetch` 更进一步，提前完成 **DNS + TCP 握手 + TLS 握手**，适合首屏必定立刻请求的关键跨域接口/字体/CDN。
   - **注意事项**：同源域名不需要加；`preconnect` 占用 Socket 和 CPU 资源，一个页面控制在 **2~4 个最关键域名**，多余的或稍后才用到的只用 `dns-prefetch`。

**追问点：**
- 为什么 DNS 查询默认用 UDP，但有时会切换为 TCP？→ DNS 常规查询报文极小，用 UDP 省去三次握手延迟低；当响应包过大超过 UDP 负载限制（如返回大量记录或 DNSSEC，收到截断标志 `TC=1`）或主从区域传送（AXFR）时，会回退使用 TCP。现代隐私场景还采用 **DoH（DNS over HTTPS）** / **DoT** 防止 DNS 劫持与窃听。

---

### 18. CDN 的工作原理是什么？什么是边缘缓存、回源与缓存刷新？

**答案要点：**
1. **工作原理**：CDN（Content Delivery Network，内容分发网络）在全球各地部署大量边缘缓存节点，将静态资源（JS/CSS/图片/视频）缓存在离用户物理和网络拓扑最近的地方，大幅降低 RTT 并分担源站压力。
2. **调度流程**：
   - 站点将静态域名通过 **CNAME** 指向 CDN 厂商域名。
   - 用户请求域名时，CDN 的 **GSLB（全局负载均衡 / 智能 DNS）** 根据用户 Local DNS IP / EDNS Client Subnet、节点健康度与实时负载，返回最优的**边缘节点 IP**。
3. **边缘缓存、回源与刷新机制**：
   - **边缘命中（Cache HIT）**：边缘节点有未过期缓存，直接毫秒级返回给用户。
   - **回源（Cache MISS）**：边缘节点无缓存或已过期，逐级向二级节点/中心源站（如 OSS/业务服务器）拉取内容，缓存到本地后再返回给用户。
   - **缓存更新与预热**：最佳实践是给静态资源加**内容哈希指纹（如 `app.a1b2c3.js`）+ 长 `max-age`**，发版天然换 URL 无需刷新；若覆盖同名文件（如 `index.html`），需调用 CDN API 执行**主动刷新（Purge）**；大促或大文件上线前执行**缓存预热（Prefetch）**提前将热点文件推送到全国边缘节点，防止瞬间海量请求穿透引发**回源风暴**（同时可开启 CDN 回源合并/请求折叠）。

**追问点：**
- 为什么前端静态资源通常放在与主站不同的独立 CDN 域名（如 `static.cdn-example.com`）？→ 1）**避免携带主站无用 Cookie**，减少每次静态资源请求的上行头部带宽（若放子域 `static.example.com` 且主站 Cookie 设了 `Domain=.example.com`，仍会带上 Cookie，因此大型站点常注册完全独立无 Cookie 域名）；2）避免主站源站带宽被打满。

---

## 五、前端请求库与弱网容错实战

### 19. 如何使用 AbortController 取消网络请求？有哪些进阶用法？

**答案要点：**
1. **核心用法**：`AbortController` 是浏览器与 Node.js 标准取消信号 API，通过 `controller.signal` 传递给 `fetch`、Axios（`signal` 配置项）甚至 `addEventListener`；调用 `controller.abort(reason)` 后，底层立即中止传输并将 Promise reject 为 `AbortError`（Axios 为 `CanceledError`）。
2. **三大高频业务场景**：
   - **搜索联想 / Tab 切换防竞态（Race Condition）**：发起新请求前先取消上一次未完成的请求，避免“先发后到”的旧响应覆盖新结果。
   - **组件卸载清理**：在 React `useEffect` cleanup 或 Vue `onUnmounted` 中调用 `controller.abort()`，防止组件销毁后仍更新状态或浪费带宽。
   - **现代组合信号（ES / Web Standard 进阶 API）**：
     - **`AbortSignal.timeout(ms)`**：一行实现原生 `fetch` 超时取消，无需手写 `setTimeout`。
     - **`AbortSignal.any([signalA, signalB])`**：组合多个取消条件（如“用户手动取消”或“超时 5 秒”任一触发即中止）。

**代码：**
```js
let currentController = null;

async function searchWithAbort(keyword) {
  currentController?.abort('superseded');
  currentController = new AbortController();

  // 组合：新搜索取消 OR 5 秒超时取消
  const combinedSignal = AbortSignal.any([
    currentController.signal,
    AbortSignal.timeout(5000),
  ]);

  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(keyword)}`, {
      signal: combinedSignal,
    });
    return await res.json();
  } catch (err) {
    if (err.name === 'AbortError' || err.name === 'TimeoutError') return null;
    throw err;
  }
}
```

**追问点：**
- 取消前端请求后，服务端的代码会立刻停止执行吗？→ TCP 连接断开后，Node/Go 等服务端只有在监听了请求关闭事件（如 `req.on('close')` / `ctx.Done()`）并透传给数据库/下游时才会提前中止；对于非幂等写操作，如果请求已发出，服务端可能仍已完成落库，前端不能假设取消就一定没生效。

---

### ★ 20. Axios 的核心原理是什么？企业级二次封装通常包含哪些要点？

**答案要点：**
1. **Axios 核心原理**：
   - **适配器模式（Adapter）**：核心调度逻辑与底层传输解耦，浏览器端默认走 `xhr`（也支持 `fetch` adapter），Node.js 端走原生 `http`/`https` 模块，实现同一套 API 同构运行。
   - **Promise 链式拦截器管道**：将 `[请求拦截器们, dispatchRequest, 响应拦截器们]` 组装成一条 `chain` 数组，从 `Promise.resolve(config)` 开始依次 `.then(fulfilled, rejected)` 串联执行。
   - **执行顺序细节**：请求拦截器是 `unshift` 插入的，因此**后注册的先执行（LIFO）**；响应拦截器是 `push` 插入的，因此**先注册的先执行（FIFO）**。
2. **企业级二次封装六大核心要点**：
   - **多实例隔离**：用 `axios.create()` 隔离不同后端域/超时时间/鉴权策略，避免污染全局默认配置。
   - **鉴权与无感刷新**：请求拦截器注入 Token，响应拦截器统一处理 `401` 双 Token 无感刷新队列。
   - **统一错误与业务码解包**：区分网络层错误（断网/超时）、HTTP 状态码错误（403/500）与业务自定义错误码，统一 toast 提示并支持单次请求 `silent: true` 静默。
   - **自动取消重复请求**：基于 `method + url + params + data` 生成请求指纹存入 `Map<key, AbortController>`，重复请求未结束前自动取消旧请求（或复用同一 Promise 去重）。
   - **幂等接口失败重试**：仅对 `GET`/幂等请求在网络超时或 `502/503/504` 时执行带退避延迟的自动重试（`POST` 写请求严禁盲目重试）。
   - **TypeScript 泛型收敛**：封装 `request<T>(config): Promise<T>`，让业务层直接拿到解包后的强类型业务数据。

**代码：**
```ts
import axios, { type AxiosRequestConfig } from 'axios';

const pendingMap = new Map<string, AbortController>();
const getReqKey = (c: AxiosRequestConfig) =>
  [c.method, c.url, JSON.stringify(c.params), JSON.stringify(c.data)].join('&');

const http = axios.create({ baseURL: '/api', timeout: 10000 });

http.interceptors.request.use((config) => {
  const key = getReqKey(config);
  pendingMap.get(key)?.abort('duplicate_request');
  const controller = new AbortController();
  config.signal = config.signal ?? controller.signal;
  pendingMap.set(key, controller);
  return config;
});

http.interceptors.response.use(
  (res) => {
    pendingMap.delete(getReqKey(res.config));
    return res.data;
  },
  async (err) => {
    if (err.config) pendingMap.delete(getReqKey(err.config));
    if (axios.isCancel(err)) return Promise.reject(err);

    // 仅对 GET 的超时或 5xx 做最多 2 次指数退避重试
    const cfg = err.config as AxiosRequestConfig & { _retryCount?: number };
    const status = err.response?.status;
    const canRetry = cfg?.method === 'get' && (!status || status >= 502);
    if (canRetry && (cfg._retryCount ?? 0) < 2) {
      cfg._retryCount = (cfg._retryCount ?? 0) + 1;
      await new Promise((r) => setTimeout(r, 300 * 2 ** cfg._retryCount!));
      return http(cfg);
    }
    return Promise.reject(err);
  }
);
```

**追问点：**
- 取消重复请求时，应该“取消旧请求保留新请求”还是“阻止新请求复用旧请求”？→ 看场景：**搜索联想/筛选切换**参数变了，应取消旧请求保留新请求；**多个组件挂载同时拉取同一个公共字典接口**，参数完全相同，应做 **In-flight 请求合并（共享同一个 Promise）**而非互相取消。

---

### 21. 原生 fetch 与 Axios 有什么区别？现代项目该如何选型？

**答案要点：**
1. **核心维度对比**：

| 对比维度 | 原生 `fetch` | Axios |
| --- | --- | --- |
| 4xx / 5xx 错误处理 | **不会 reject**（只要收到 HTTP 响应即 resolve，需手动检查 `res.ok`）；仅网络故障或被 abort 时 reject | 非 2xx 状态码自动 reject，统一进 `catch` |
| 数据序列化 | 需手动 `JSON.stringify` 请求体并调用 `await res.json()` | 自动序列化请求体并自动解析 JSON 响应 |
| 凭证（Cookie） | 同源默认携带（`same-origin`），跨域需 `credentials: 'include'` | 跨域需 `withCredentials: true` |
| 拦截器与重试 | 无原生拦截器，需自行封装（或用 `ky`/`ofetch`） | 内置完善的请求/响应拦截器机制 |
| 超时与取消 | 原生支持 `AbortController` + `AbortSignal.timeout()` | 原生支持 `timeout` 配置与 `signal` |
| 上传/下载进度 | 下载可用 `ReadableStream` 读取进度；**上传进度原生支持受限** | 基于 XHR 原生支持 `onUploadProgress` / `onDownloadProgress` |
| 流式响应（AI/SSE） | **原生一等公民支持 `response.body` (`ReadableStream`)** | 默认 XHR 缓冲完整响应（需切 `adapter: 'fetch'` 才支持流式） |
| 体积与运行环境 | 0KB，浏览器 / Node 18+ / Edge Workers 全原生支持 | 约 13KB gzip，Edge Runtime 需额外适配 |

2. **现代选型建议**：
   - 中后台常规 CRUD、需要上传进度条和成熟拦截器生态 → **Axios** 或轻量 fetch 封装库（如 `ky`、`ofetch`）。
   - Next.js / Edge Runtime / AI 流式输出 / 极致包体积要求（SDK、微组件）→ 直接基于原生 **`fetch`** 封装薄层，配合 TanStack Query / SWR 管理缓存与重试。

**追问点：**
- 为什么 `fetch` 的 `res.json()` 不能被调用两次？→ `Response.body` 是一个一次性消费的 `ReadableStream`，读完即锁定消耗；若日志监控和业务代码都需要读响应体，需先调用 `res.clone()` 再读取。

---

### 22. 前端常见的弱网与网络异常处理策略有哪些？

**答案要点：**
1. **请求层容错**：
   - **合理超时与差异化配置**：普通接口设 8~15s 超时，文件上传/AI 生成接口单独放宽或改用分片/流式。
   - **幂等重试 + 指数退避 + 抖动**：仅针对 `GET` 或带幂等键的接口，在断网恢复、超时、502/503/504 时重试（4xx 客户端错不重试）。
   - **请求优先级与并发池**：弱网下高优首屏接口优先发，低优埋点/预加载延迟到 `requestIdleCallback`；批量接口（如大文件分片、多图上传）限制最大并发数（如 3~6 个）避免互相抢带宽全部超时。
2. **缓存与离线兜底**：
   - **SWR（Stale-While-Revalidate）体验策略**：优先展示本地缓存（Memory / IndexedDB / TanStack Query 持久化）保证秒开，后台静默刷新；弱网失败时保留旧数据并提示“当前离线/数据可能不是最新”。
   - **PWA / Service Worker**：静态资源走 Cache First，关键页面支持离线可访问。
   - **网络状态监听**：结合 `navigator.onLine`、`online`/`offline` 事件与 `navigator.connection`（降级图片清晰度、关闭视频自动播放）。
3. **交互与防重复提交**：
   - 骨架屏 + 超时友好重试按钮，避免永久白屏或无限 loading；
   - 表单提交加按钮 loading 锁并携带前端生成的 `Idempotency-Key`，防止用户在弱网下狂点按钮或重试产生重复订单。

**追问点：**
- `navigator.onLine === true` 就一定代表能正常上网吗？→ 不一定。`navigator.onLine` 仅反映设备是否连上了局域网/Wi-Fi，如果连上了需要认证的公共 Wi-Fi 或路由器断外网，它依然返回 `true`；真实网络可达性仍需结合接口超时与心跳探活判断。

---

### 23. 什么是正向代理与反向代理？前端开发代理和 Nginx 反向代理有什么区别？

**答案要点：**
1. **正向代理 vs 反向代理**：
   - **正向代理（代理客户端）**：位于客户端侧，替客户端访问目标服务器，**隐藏真实客户端**（如公司出口代理、VPN、开发时的本地 proxy）。
   - **反向代理（代理服务端）**：位于服务端侧，客户端以为自己在直接访问目标网站，实则由代理按规则转发到内网多台真实服务，**隐藏真实服务器**（如 Nginx、Cloudflare、API Gateway）。
2. **Vite/Webpack 开发代理 vs 生产 Nginx 反向代理**：
   - **开发代理**：仅在本地 `vite dev` 运行期生效，由 Node 进程转发 `/api` 解决本地联调跨域；打包生成静态 `dist` 后不存在任何 Node 代理进程。
   - **生产 Nginx 反向代理**：运行在生产服务器入口，除消除跨域外，还承担 **HTTPS/TLS 卸载、HTTP/2 & HTTP/3 终端、Gzip/Brotli 压缩、静态资源缓存、SPA `try_files` History 路由兜底、负载均衡与限流**。

**代码：**
```nginx
server {
  listen 443 ssl http2;
  server_name app.example.com;

  # SPA History 路由兜底
  location / {
    root /var/www/dist;
    try_files $uri $uri/ /index.html;
  }

  # 反向代理后端接口（浏览器同源无跨域）
  location /api/ {
    proxy_pass http://backend_upstream/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
```

**追问点：**
- Nginx 配置 `proxy_pass http://backend/` 末尾带斜杠 `/` 和不带斜杠有什么区别？→ `location /api/` 匹配 `/api/users` 时：末尾**带 `/`** 会剥离 `/api/`，转发为 `/users`；**不带 `/`** 会保留完整路径，转发为 `/api/users`。这是线上 404 的超高频坑点。

---

### 24. 前端上传大文件与下载文件时，网络层有哪些核心优化手段？

**答案要点：**
1. **大文件上传核心链路**：
   - **分片切割**：用 `file.slice(start, end)` 按固定片大小（如 2MB~5MB，弱网可动态调小）切分为多个 `Blob`，带上 `fileHash` 与 `chunkIndex` 并发上传。
   - **Web Worker 计算内容 Hash + 抽样优化**：在 Worker 线程增量计算 SHA-256/MD5，避免阻塞主线程卡顿；超大文件（GB 级）可用首尾全量 + 中间抽样做快速指纹（结合完整校验）。
   - **秒传与断点续传**：上传前先调 `/verify` 询问服务端：若文件已存在直接**秒传**；若已上传部分分片，返回已传列表 `uploadedChunks`，前端只传缺失分片实现**断点续传**；全部分片完成后发 `/merge` 通知服务端合并。
   - **并发池与失败重传**：控制并发数（如 4~6 个），单个分片失败独立重试而不重传整文件。
2. **大文件下载核心优化**：
   - **分片与断点续传下载**：先发 `HEAD` 请求获取 `Content-Length` 与 `Accept-Ranges: bytes`，再通过请求头 **`Range: bytes=0-2097151`** 触发服务端返回 **`206 Partial Content`** 并发拉取各分片。
   - **流式落盘防内存溢出**：传统 `response.blob()` 会把整文件塞进浏览器内存导致大文件崩溃；现代 Chrome 可结合 `ReadableStream` + File System Access API（`showSaveFilePicker`）或 `<a>` 直接触发浏览器原生流式下载（配合服务端 `Content-Disposition: attachment; filename*=UTF-8''...`）。

**追问点：**
- 服务端设置 `Content-Disposition` 下载文件名时，中文为什么容易乱码？→ HTTP 头部只安全支持 ASCII，兼容写法应同时提供 ASCII 降级名与 RFC 5987 编码：`Content-Disposition: attachment; filename="report.pdf"; filename*=UTF-8''%E6%8A%A5%E5%91%8A.pdf`。

---

### 25. 页面关闭或跳转时如何可靠地上报埋点或日志数据？

**答案要点：**
1. **为什么普通异步 XHR / `fetch` 在 `pagehide`/`beforeunload` 不可靠**：
   - 页面进入卸载阶段时，浏览器会立即中止尚未完成的普通异步网络请求，导致关键停留时长、退出埋点或异常日志大量丢失；而同步 XHR 阻塞页面跳转体验极差，已被现代浏览器逐步禁用。
2. **两种现代可靠上报方案**：
   - **`navigator.sendBeacon(url, data)`（首选）**：
     - 浏览器将其放入独立于页面生命周期的底层队列，**异步非阻塞**发送 POST 请求，即使页面已关闭浏览器仍会尽力发完。
     - 局限：仅支持 POST、无法自定义任意 Header（如 `Authorization`）、无法读取响应体、单次载荷受浏览器总配额限制（通常 **64KB**）。
   - **`fetch(url, { method: 'POST', keepalive: true, ... })`**：
     - 同样可在页面卸载后继续完成传输，且支持**自定义 Header（如 Bearer Token）**、多种 HTTP 方法与 JSON 请求体；同样受约 64KB 请求体上限约束。
3. **触发时机最佳实践**：
   - 移动端浏览器（尤其 iOS Safari）常常不触发 `unload` / `beforeunload`，且监听 `unload` 会破坏浏览器的 **bfcache（往返缓存）**。
   - 现代标准推荐在 **`visibilitychange`（`document.visibilityState === 'hidden'`）** 时机触发上报（兼容切后台、锁屏、关标签页），辅以 `pagehide` 兜底。

**代码：**
```js
function flushAnalytics(payload) {
  const url = '/api/telemetry';
  const body = JSON.stringify(payload);

  // 需要自定义鉴权头时用 fetch + keepalive，否则优先 sendBeacon
  if (navigator.sendBeacon) {
    const blob = new Blob([body], { type: 'application/json' });
    navigator.sendBeacon(url, blob);
  } else {
    fetch(url, { method: 'POST', body, headers: { 'Content-Type': 'application/json' }, keepalive: true });
  }
}

document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') {
    flushAnalytics({ event: 'page_leave', ts: Date.now() });
  }
});
```

**追问点：**
- 为什么 `sendBeacon` 传 `new Blob([json], { type: 'application/json' })` 时可能会触发 CORS 预检失败？→ `application/json` 不是 CORS 简单请求，若上报域名跨域且服务端未正确配置预检响应头，会直接被浏览器拦截；跨域埋点常用 `text/plain` 发送 JSON 字符串或由后端解析以规避预检。

---

## 本模块速记清单

1. **TCP 建连与断连**：三次握手防历史滞留 SYN 且确认双向收发能力；四次挥手因全双工半关闭；`TIME_WAIT` 等 `2MSL` 保末包可靠到达并清旧报文。
2. **TCP 可靠核心**：序列号+ACK、超时/3 重复 ACK 快重传、接收方滑动窗口（流量控制）与慢启动/拥塞避免（拥塞控制）取最小值 `min(rwnd, cwnd)`。
3. **HTTP 演进主线**：1.1 长连接但有 HTTP 队头阻塞 → HTTP/2 二进制分帧+多路复用+HPACK 但有 TCP 队头阻塞 → HTTP/3（QUIC/UDP）独立流消队头阻塞 + 0-RTT + 连接迁移。
4. **HTTPS 与 TLS 1.3**：CA 证书链防公钥篡改，非对称协商会话密钥，对称加密传数据；TLS 1.3 握手缩至 1-RTT/0-RTT 且强制前向保密。
5. **高频状态码辨析**：`307/308` 严禁改 POST 为 GET；`401` 未登录 vs `403` 无权限；`502` 上游无效响应 vs `503` 不可用/维护 vs `504` 网关超时。
6. **跨域与预检优化**：生产首选 Nginx 同域反代或严格白名单 CORS；带自定义头或 `application/json` 会触发 `OPTIONS`，用 `Access-Control-Max-Age` 缓存预检。
7. **实时推送选型**：双向高频交互用 WebSocket（配应用层心跳与指数退避重连）；服务端单向流式推送（如 AI 回复）优先 SSE（或 `fetch` + `ReadableStream`）。
8. **链路提速双器**：关键第三方域用 `preconnect`/`dns-prefetch` 省握手；静态资源加哈希指纹上 CDN 长缓存，用独立无 Cookie 域名省带宽。
9. **前端请求工程化**：`AbortController` + `AbortSignal.timeout/any` 控竞态与超时；Axios 封装聚焦去重、幂等退避重试、无感刷新与统一错误收敛。
10. **弱网与卸载兜底**：`fetch` 需手动判 `res.ok`；大文件走分片+Worker Hash+断点续传；页面离开埋点用 `visibilitychange` 触发 `sendBeacon` 或 `fetch(keepalive)`。
