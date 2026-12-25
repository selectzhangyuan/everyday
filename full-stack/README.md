# Full-Stack 后端底层与工程基建学习总览

> **核心原则**：不求一口气啃完所有概念，只按原子任务稳扎稳打补齐前端转全栈最容易露怯的**底层机制与工程基建硬骨头**。无缝对接 [每日三件事 SOP](../00_daily_checkin_sop.md)。

---

## 1. 模块路线图

无死板日历限制，按模块逐个打通。当前已上线 **Module 01**，其余模块按需后续开启：

| 模块 | 目录 | 核心主题 | 状态 | 进度 |
| :---: | :--- | :--- | :---: | :---: |
| **01** | [`01-docker-cicd/`](01-docker-cicd/README.md) | **Docker、Docker Compose、Python 镜像与 GitLab CI/CD 实战**（含 `gpu1` 排障与本地沙箱） | **已就绪** | `[ ]` |
| **02** | `02-database-internals/` | 数据库底层：索引原理、B+ 树、事务隔离级别与锁 | 规划中 | `[ ]` |
| **03** | `03-redis-and-caching/` | Redis 数据结构、缓存穿透/击穿/雪崩与一致性 | 规划中 | `[ ]` |
| **04** | `04-concurrency-and-queues/` | 并发控制、限流熔断、异步任务队列与幂等 | 规划中 | `[ ]` |
| **05** | `05-auth-and-security/` | 认证鉴权（JWT/Session/OAuth2）与 Web 安全基线 | 规划中 | `[ ]` |

---

## 2. 每日 45 分钟 / 10 分钟保底执行流

直接沿用 [00_daily_checkin_sop.md](../00_daily_checkin_sop.md) 的晚间「先难后易」节奏：

- **🟢 标准档（45 分钟 · 正常日）**：
  1. **0–10 min**：打开当前单元，只读今天这一节的**核心原理 / 对比表**。
  2. **10–35 min**：跟着文档在本地跑 `labs/` 实验，或在 `gpu1` 上用**只读命令**对照观察真实服务。
  3. **35–45 min**：在 `logs/` 记录 1–3 条核心命令与 `#错题标签`，把**明晚第 1 步物理动作**写在便利贴上，关机收工。
- **🟡 保底档（10 分钟 · 加班/极累/不想动）**：
  - 打开当前单元末尾的「🟡 保底档」卡片，只看 **2 道场景题** 或 **读懂 1 段配置注释**，同样算今日满分，连胜 `+1`。

> **防卡死铁律**：每晚结束时不要关掉当前 Markdown 文件，便利贴只写具体动作（例如：`明天打开 lab1 README，跑第 2 步改 .env 对比 restart`），绝不写“继续学 Docker”这种抽象大词。

---

## 3. 快速直达

- **上班急救 / 查命令**：[`01-docker-cicd/00-mental-model-and-cheatsheet.md`](01-docker-cicd/00-mental-model-and-cheatsheet.md)
- **当前主攻模块**：[`01-docker-cicd/README.md`](01-docker-cicd/README.md)
- **AI 排障与陪练私教**：[`01-docker-cicd/ai-coach-prompts.md`](01-docker-cicd/ai-coach-prompts.md)
- **前端中高级面试题库（459 题 · 含 5 天冲刺计划）**：[`frontend-interview/README.md`](frontend-interview/README.md)
