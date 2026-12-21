# Stage 4：GitLab Server → Runner → `gpu1` CI/CD 全链路实战

> **本单元唯一目标**：看懂公司 CI/CD 培训里的 **`GitLab Server` 和 `GitLab Runner` 到底各自干了什么**、读懂并敢改 `.gitlab-ci.yml`、知道怎么防并发部署踩踏、以及发版挂了怎么快速回滚和排障。

---

## 1. 全链路架构图（GitLab Server vs Runner）

```mermaid
sequenceDiagram
    participant Dev as 开发者电脑
    participant GL as GitLab Server<br/>(仓库/UI/变量/Registry)
    participant R as GitLab Runner<br/>(装在 gpu1 或构建机)
    participant App as gpu1 业务目录<br/>(/data/apps/dev/medical-kg_dev/)

    Dev->>GL: 1. git push origin dev
    GL->>GL: 2. 读取 .gitlab-ci.yml，创建 Pipeline & Jobs (状态: Pending)
    loop 主动轮询（不是 Server 硬推！）
        R->>GL: 3. 问：有匹配我 tags 的任务吗?
    end
    GL-->>R: 4. 下发 Job 脚本 + 代码拉取令牌 + CI/CD 变量
    R->>R: 5. 执行 script (测试 / 构建镜像 / 同步代码)
    R->>App: 6. docker compose down && up -d (或 pull + up -d)
    R->>App: 7. curl 健康检查验证可达性
    R->>GL: 8. 实时回传 Job 日志与最终状态 (Passed / Failed)
```

**破除 2 个最常见误区**：
1. **GitLab Server 不直接执行你的代码和 Docker 命令！** 它只负责存代码、解析 YAML、排任务队列、存机密变量和镜像仓库（Registry）。真正干活的是 **GitLab Runner**。
2. **Runner 是主动向 Server 轮询（Poll）拉任务的**，所以 Runner 只要能出网连上 GitLab Server 就行，不需要 GitLab Server 反向 SSH 连进来（如果走 Shell Runner 直接装在 `gpu1` 上的模式）。

---

## 2. GitLab Runner 两种 Executor 对比（培训重点）

| 维度 | **Shell Executor**（直接跑在宿主机） | **Docker Executor**（每个 Job 启临时容器） |
| :--- | :--- | :--- |
| **跑在哪里** | 直接在 Runner 所在机器（比如 `gpu1`）的 shell 上跑，默认用户是 `gitlab-runner` | 在干净的临时 Docker 容器里跑 |
| **环境隔离** | 弱（共用宿主机环境、共享缓存） | **强**（每次构建都是干净镜像） |
| **怎么操作 `gpu1` 的 Docker** | 把 `gitlab-runner` 用户加入 `docker` 组（`sudo usermod -aG docker gitlab-runner`），直接敲 `docker compose` | 需挂载 `/var/run/docker.sock`（Socket Binding）或使用 DinD（Docker-in-Docker） |
| **优点** | **最简单直观**，直接 `cd /data/apps/dev/...` 或同步代码就能重启服务，GPU/缓存现成 | 环境高度可复现，适合多人多语言标准构建 |
| **典型坑** | 权限问题（`gitlab-runner` 写不动 `yzy-dev` 建的目录！）；并发 Job 互相覆盖文件 | 网络/缓存配置稍复杂；注意 socket 权限安全 |

### 关键概念：`tags` 决定了谁来接单！
- Runner 注册时会打标签（比如 `gpu1`、`dev-shell`）。
- `.gitlab-ci.yml` 里某 Job 写了 `tags: [gpu1]`，它就会**一直等**打有 `gpu1` 标签的在线 Runner 来领。
- 如果 Job 一直卡在 **`Pending`（黄色转圈“Waiting for a runner”）**：**90% 是 `tags` 没匹配上，或者 Runner 挂了 / 未勾选 Run untagged jobs！**

---

## 3. `.gitlab-ci.yml` 核心关键字逐行字典

| 关键字 | 作用（人话翻译） | 实战注意点 |
| :--- | :--- | :--- |
| `stages:` | 定义流水线大阶段顺序（如 `test` → `build` → `deploy`） | 同一 stage 的多个 job 默认并行；上一 stage 全过才进下一 stage |
| `variables:` | 定义环境变量（非敏感配置，如目录路径、镜像名） | **密码/Token 绝不写进 YAML！** 放 GitLab 后台 *Settings → CI/CD → Variables*（勾 Masked/Protected） |
| `rules:` | 决定什么时候触发这个 job（如只在 `dev` 分支或打 tag 时跑） | 替代旧版 `only/except`，更清晰 |
| `before_script:` / `script:` / `after_script:` | 执行前准备 / 核心命令 / 收尾（不管成功失败都会跑） | `script` 里任意一行退出码非 0，job 立即标红失败 |
| `cache:` | 跨 Pipeline 缓存依赖下载（如 `.cache/pip`、`uv` 缓存） | 加速构建，但不保证绝对存在 |
| `artifacts:` | 把本 stage 的产物（如测试报告、wheel 包、build 产物）传给下一 stage | 有过期时间 `expire_in`，别拿来传几十 GB 模型 |
| **`resource_group:`** ⭐ | **部署互斥锁！** 同一时间只允许 1 个 job 部署到 `gpu1` | **强烈建议加上**，防止两个人连着 push 导致 `docker compose down/up` 打架！ |
| `when: manual` | 需要人在 GitLab 网页上手动点一下“播放键”才执行 | 适合**生产发版**或**一键回滚 Job** |
| `environment:` | 关联部署环境名称与访问 URL | 方便在 GitLab UI 里看当前环境跑的是哪个 commit |

---

## 4. 两种公司真实部署流对比（完整范本见 `lab4`）

### 流派 1：Shell Runner + 环境镜像 + 代码同步（匹配 `gpu1` 开发机）
- **文件范本**：[`labs/lab4-gitlab-ci-templates/gitlab-ci.shell-runner-env-mount.yml`](labs/lab4-gitlab-ci-templates/gitlab-ci.shell-runner-env-mount.yml)
- **流程**：`git push dev` → Shell Runner 直接把代码 `rsync`（**保护 `.env`、`logs/`、`data/` 不被 `--delete` 删掉！**）到 `/data/apps/dev/medical-kg_dev/` → `docker compose down && docker compose up -d` → 轮询 `curl /health` 验收，失败就打印最近 80 行 `docker compose logs` 让错误直接在 GitLab 日志里看得见！

### 流派 2：Build 不可变镜像 + Registry + 拉取部署 + 秒级回滚（生产标准）
- **文件范本**：[`labs/lab4-gitlab-ci-templates/gitlab-ci.docker-registry-deploy.yml`](labs/lab4-gitlab-ci-templates/gitlab-ci.docker-registry-deploy.yml)
- **流程**：`test` → `docker build -t $IMAGE:$CI_COMMIT_SHORT_SHA` → `docker push` 到 GitLab Container Registry → 部署机 `export IMAGE_TAG=$CI_COMMIT_SHORT_SHA && docker compose pull && docker compose up -d` → 轮询 `curl /health` → **配一个 `when: manual` 的 `rollback` job**，发版出事直接切回上一个 commit tag，30 秒恢复！

> **为什么千万不要只用 `:latest` 标签部署生产？**  
> 用 `:latest` 你根本不知道线上跑的是哪次提交，而且很难回滚；**永远用 `$CI_COMMIT_SHORT_SHA`（或 Git Tag `v1.2.3`）给镜像打不可变版本标签**！

---

## 5. CI/CD 高频翻车排查表（5 分钟自救）

| GitLab 上的现象 | 常见根因 | 排查 / 解法 |
| :--- | :--- | :--- |
| Job 永远 **`Pending`** | `tags` 不匹配 / Runner 离线 / 没开 untagged | 查 *Settings → CI/CD → Runners* 状态和 tag 列表；或在 `gpu1` 跑 `sudo gitlab-runner status` |
| `permission denied while trying to connect to the Docker daemon socket` | `gitlab-runner` 用户不在 `docker` 组 | `sudo usermod -aG docker gitlab-runner && sudo systemctl restart gitlab-runner`（请管理员操作） |
| `rsync: Permission denied` 写不进 `/data/apps/dev/...` | 目录归 `yzy-dev` 所有，而 Runner 是 `gitlab-runner` | 统一部署目录属组与权限，或改用专用 `deploy` 目录，避免多人混写 |
| Pipeline 显示 **Passed 绿勾**，但浏览器访问还是挂的 | CI 只跑了 `up -d`，**没做 `curl /health` 验收** | 在 deploy job 末尾加健康检查循环，失败则 `exit 1` 并自动 `docker compose logs --tail=80` |
| 新代码 push 上去了，重启后还是旧代码 | 用了 `docker restart` 或 `rsync` 排除规则写错，或镜像没 `pull` | 检查 deploy 脚本里是不是 `docker compose down && up -d` / `docker compose pull` |
| 两个人同时 push，容器报错或名字冲突 | 没加 `resource_group` 导致并发部署互踩 | 给 deploy job 加 `resource_group: gpu1-medical-kg-dev` |
| CI 日志里打印出明文密码/Token | 把变量直接 `echo` 或没设 Masked | 立刻去后台吊销/轮换该密钥，改为 GitLab *Masked + Protected* CI Variable |

---

## 6. 无时间限制 · 原子学习块（建议 2 块）

### 原子块 4.1（45 min）：逐行吃透两套 `.gitlab-ci.yml` 范本
- **0–10 min**：精读本页第 1–3 节，搞懂 Server 与 Runner 分工以及 `tags`、`resource_group`、`artifacts` vs `cache`。
- **10–35 min**：打开 [`labs/lab4-gitlab-ci-templates/`](labs/lab4-gitlab-ci-templates/) 里的两份带中文逐行注释范本，逐段对照本页第 4 节理解：
  1. 找出 Shell Runner 范本里 **`rsync` 为什么必须 `--exclude='.env' --exclude='logs/'`**。
  2. 找出两份范本里 **发版后健康检查失败时，怎么自动把 `docker compose logs` 打回 GitLab 页面**。
- **35–45 min**：画一张草图或写 3 句话总结：你现在最想确认公司项目里的 3 个问题（用的是 Shell 还是 Docker Runner？部署目录归哪个用户？有没有健康检查和回滚机制？）。

### 原子块 4.2（45 min）：对照阅读公司真实 `.gitlab-ci.yml`
- **0–10 min**：复习本页第 5 节 CI/CD 翻车排查表。
- **10–35 min**：打开公司仓库里的 `.gitlab-ci.yml`（如果涉及敏感信息先脱敏，再丢给 AI 私教发暗号 **`读YAML`** 辅助体检），对照检查 6 件事：
  1. 用了哪几个 `tags`？对应哪个 Runner？
  2. 有没有硬编码密码/Token？
  3. 有没有 `resource_group` 锁？
  4. 部署命令是 `down && up -d`、`up -d --force-recreate` 还是危险的 `down -v`？
  5. 有没有 `curl /health` 验收？
  6. 出错时怎么回滚到上一个版本？
- **35–45 min**：把结果记到 `logs/`，在 `README.md` 里把 Module 01 的 Stage 0–4 全部打勾 🎉。

---

## 7. 🟡 保底档（10 分钟极简打卡）

1. **Q1**：你刚 `git push` 触发了一条 Pipeline，结果任务一直卡在黄色 `Pending` 五分钟不动，点开里面一行日志都没有。最先检查哪 2 件事？
   <details><summary>点我看答案</summary>① 检查 Job 的 <code>tags</code> 是否和在线 Runner 的 tags 完全匹配；② 检查对应 Runner 是否在线（<code>gitlab-runner status</code> / GitLab 后台 Runners 页面）。</details>
2. **Q2**：在 Shell Runner 部署脚本里，如果写 `rsync -av --delete ./ /data/apps/dev/medical-kg_dev/` 却忘了加 `--exclude`，会发生什么灾难？
   <details><summary>点我看答案</summary><code>--delete</code> 会把服务器上独有、但 Git 仓库里没有的 <code>.env</code>（密码配置）、<code>logs/</code>（日志）、以及本地上传数据文件全部删光！</details>

---

## 8. 本阶段过关标准

- [ ] 能向同事清楚解释 GitLab Server 与 GitLab Runner 的分工（轮询机制）
- [ ] 分得清 Shell Executor 和 Docker Executor 的优缺点与权限坑
- [ ] 能看懂 `.gitlab-ci.yml` 里的 `stages`、`tags`、`rules`、`resource_group`、`cache`、`artifacts`、`when: manual`
- [ ] 知道如何安全做 `rsync` 部署、如何加发版后健康检查、以及怎么通过 `$CI_COMMIT_SHORT_SHA` 秒级回滚
