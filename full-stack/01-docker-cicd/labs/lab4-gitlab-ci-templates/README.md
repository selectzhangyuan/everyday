# Lab 4：两套公司级 `.gitlab-ci.yml` 逐行注释范本

> **说明**：这里不直接命名为 `.gitlab-ci.yml`（避免你以后推本仓库时误触发 GitLab CI）。对照你公司真实的流程，二选一读透即可：

| 范本文件 | 适用模式 | 核心亮点 |
| :--- | :--- | :--- |
| [`gitlab-ci.shell-runner-env-mount.yml`](gitlab-ci.shell-runner-env-mount.yml) | **Shell Runner + 仅环境镜像 + 代码同步**（匹配 `gpu1` 开发机） | `rsync --delete` 保护 `.env/logs/data`、`resource_group` 防并发踩踏、`docker compose down --remove-orphans && up -d`、健康检查失败自动打印日志 |
| [`gitlab-ci.docker-registry-deploy.yml`](gitlab-ci.docker-registry-deploy.yml) | **Build 完整镜像 + Registry + 拉取部署 + 回滚**（生产标准） | `$CI_COMMIT_SHORT_SHA` 不可变镜像标签、单服务重建 `--no-deps --force-recreate`、手动确认发版、30 秒指定标签回滚 |

## 阅读自查 5 问
1. 这两份范本里，哪个字段防止了“两个人同时 push 导致部署打架”？
2. 为什么 Shell Runner 范本的 `rsync` 必须加 `--exclude='.env' --exclude='logs/'`？
3. 为什么生产范本用 `$CI_COMMIT_SHORT_SHA` 而不用 `:latest`？
4. 为什么健康检查失败时要在 `script` 末尾 `exit 1`（而不是只打印一句 warning）？
5. 如果你要把其中一份用到公司仓库，哪些值需要放到 GitLab 后台 *Settings → CI/CD → Variables* 并勾选 Masked/Protected？
