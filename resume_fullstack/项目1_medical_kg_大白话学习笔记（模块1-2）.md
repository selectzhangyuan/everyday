# 项目（一）`medical_kg` 大白话学习笔记（模块 1 & 模块 2）

> **复习定位**：这份笔记只覆盖项目（一）最核心、面试收益最高的 **前两个五星模块**，全部用生活大白话写成，附真实源码入口、数据库 12 张表清单、推荐产品真数据演练和 30 秒面试口述稿。

---

# 模块一：语音服务（TTS / ASR）+ Redis Token 缓存与重试

## 一、大白话理解 4 件核心工程事

1. **ASR 接收音频（用“1MB 水瓢”分块写盘，防内存撑爆）**
   - 如果直接 `await audio_file.read()` 一把读进内存，大文件或多用户并发上传很容易把内存撑爆（OOM）。
   - 做法：用 FastAPI 的 `UploadFile` + `aiofiles`，每次只异步读取 **1MB（`1024 * 1024`）** 写入磁盘，直到读完，既省内存又不阻塞其他请求。
2. **`webm → mp3` 格式转码（给浏览器录音“做翻译”）**
   - H5 浏览器录出来的音频通常是 `webm` 格式，阿里云语音识别不认。
   - 做法：识别到源格式是 `webm` 时，用 `subprocess.run` 调用本机 `ffmpeg`，转成 **16000Hz 单声道 `mp3`** 再提交阿里云。
3. **TTS 双模式返回（直接端上桌 vs 给取餐链接）**
   - 通过入参 `get_url` 控制：
     - `get_url = False`：直接用 `FileResponse(..., media_type='audio/mpeg')` 返回音频二进制流，端上直接播放；
     - `get_url = True`：拼成 `https://.../audio_files/tts/{request_id}.mp3` 的 JSON URL 返回，方便前端或 Android 原生缓存播放。
4. **调阿里云的“三重保险”**
   - **① Redis 缓存 Token（前台便签纸）**：阿里云 Token 有效期在 24 小时内，每次申请太慢。用 `redis.set(..., ex=60*60*10)` 缓存 **10 小时**（留足安全余量），下次请求先查 Redis，没有再去阿里云 `CreateToken`。
   - **② `@refresh_decorator` 装饰器（自动补票助理）**：挂在 `_process_tts` 和 `_process_asr` 上。万一 Token 没到 10 小时提前失效导致报错，装饰器自动捕获异常 → 强制申请新 Token 覆盖写入 Redis → 替换参数里的旧 Token **重试一次**，业务代码无需到处写 `try/except`。
   - **③ HTTP 指数退避重试（礼貌重拨）**：用 `HTTPAdapter + Retry(total=3, backoff_factor=0.3, status_forcelist=(500, 502, 504))`，只针对对方网关抽风的 500/502/504 重试最多 3 次，等待时间越拉越长（避免打挂对方），4xx 参数错绝不瞎重试。

## 二、4 个必看源码入口
- `medical_kg/routers/audio.py`（L30-L55）：`/tts` 双模式返回、`/asr` 的 `UploadFile` 接收
- `medical_kg/services/audio_services.py`（L81-L141）：1MB 分块写盘、`ffmpeg` 转码、`@refresh_decorator`
- `medical_kg/utils/aliyun_token_utils.py`（L35-L65）：Redis 10 小时缓存与 `@refresh_decorator`
- `medical_kg/utils/request_utils.py`（L7-L27）：`Retry` 指数退避配置

## 三、面试 30 秒口述 & 高频追问

> **🗣️ 30 秒口述模板**：
> “语音服务这块我参与了 FastAPI 的 TTS 和 ASR 接口。ASR 接收录音时为了防止大文件撑爆内存，用了 `UploadFile` 配 `aiofiles` 按 1MB 分块异步写盘，同时针对 H5 录制的 `webm` 格式在服务端用 `ffmpeg` 转成 16k 单声道 `mp3` 再调阿里云；TTS 则用 `get_url` 参数兼容直接返回 `FileResponse` 音频流和返回静态 URL 两种模式。稳定性上做了三层保障：Redis 缓存阿里云 Token 设 10 小时过期避免频繁申请、自定义 `@refresh_decorator` 在 Token 提前失效时自动刷新并重试一次、以及 `Retry` 对 500/502/504 做指数退避重试。”

- **追问 1：为什么缓存设 10 小时而不是 24 小时？提前失效怎么办？**
  - 留足安全余量，避免卡在临过期边界失败；万一提前失效，`@refresh_decorator` 捕异常后会强制刷新 Token 覆盖 Redis 并自动重试一次。
- **追问 2：为什么只重试 500/502/504？**
  - 5xx 通常是对方服务端临时抖动或网关超时，重试大概率能成功；4xx 通常是参数错误或鉴权问题，重试多少次都没意义，反而浪费资源。

---

# 模块二：MySQL 数据库设计 + SQLAlchemy 2.0 调理方案与推荐产品查询

## 一、数据从哪来？（离线写，线上读）
- 这些病症、食疗、运动、外养、推荐产品和药材属于**医学知识库（静态配置数据）**，不是用户检测时临时写入的。
- **流程**：医学/产品团队整理成 Excel/CSV → 后端跑 `medical_kg/import_scripts/mysql_table/import_module.py` 离线脚本（`pandas` 清洗 + 事务装饰器 + 每 30 条分批入库）→ **线上检测接口只负责按条件查询并拼装给前端渲染**。

## 二、数据库 12 张核心表清单（记住 4 组！）

为什么不建 1 张大表？因为同一道食疗（如绿豆汤）或同一种药材（如黄芪）会被几十个病症复用，拆开存就能“改一处、全系统生效”，也方便按阶段配置多套组合。

```text
【① 挂号目录】                  【② 套餐搭配子表】                  【③ 单品百科总表】
t_medical_module (模块)
        │
        ▼
   t_condition (病症枢纽) ──┬─► t_food_therapy_condition       ─► t_food_therapy (食疗总表)
   拿到总钥匙 condition_id  ├─► t_exercise_therapy_condition   ─► t_exercise_therapy (运动总表)
                           ├─► t_external_nourishing_...      ─► t_external_nourishing_... (外养总表)
                           └─► t_product_info_condition       ─► t_product_info (产品总表)
                                                                        │ (多对多)
                                                                        ▼
                                                             【④ 成分拆解组】
                                                             t_product_components (中间表)
                                                                        │
                                                                        ▼
                                                                  t_medicine (药材字典表)
```

| 分组 | 表名 | 大白话名字 | 核心作用 |
|---|---|---|---|
| ① 挂号目录 | `t_medical_module` | 业务模块表 | 存业务大类（皮肤、体质、亚健康等），分配 `module_id` |
| ① 挂号目录 | `t_condition` | **病症条件枢纽表** | 把「模块 + 疾病 + 证型 + 症状」映射成唯一编号 **`condition_id`**（整套库的总钥匙） |
| ② 套餐搭配 | `t_food_therapy_condition` | 病症-食疗套餐表 | 记某 `condition_id` 在第 1/2/3 阶段配哪些食疗（逗号存 `ft_ids`） |
| ② 套餐搭配 | `t_exercise_therapy_condition` | 病症-运动套餐表 | 记某 `condition_id` 在第 1/2/3 阶段配哪些运动（逗号存 `et_ids`） |
| ② 套餐搭配 | `t_external_nourishing_therapy_condition` | 病症-外养套餐表 | 记某 `condition_id` 在第 1/2/3 阶段配哪些外养法（逗号存 `ent_ids`） |
| ② 套餐搭配 | `t_product_info_condition` | 病症-产品套餐表 | 记某 `condition_id` 在第 1/2/3 阶段配哪些产品（逗号存 `product_ids`），外加套餐别名/功效/用法 |
| ③ 单品总表 | `t_food_therapy` | 食疗总表 | 每道食疗的名称、食材、做法、功效、图片、注意事项 |
| ③ 单品总表 | `t_exercise_therapy` | 运动总表 | 每个运动的名称、动作步骤、功效、教程图、注意事项 |
| ③ 单品总表 | `t_external_nourishing_therapy` | 外养总表 | 每个外养法的名称、做法、穴位图、注意事项 |
| ③ 单品总表 | `t_product_info` | 产品总表 | 每个产品的名称、类型（护肤品/膏方/代用茶）、功效、用法、图片 |
| ④ 产品成分 | `t_medicine` | 药材字典表 | 所有中药材的标准名称（如金银花、连翘、黄芪） |
| ④ 产品成分 | `t_product_components` | 产品-药材中间表 | 桥接多对多关系，加联合唯一约束 `(product_id, medicine_id)` 防重复录入 |

> **公共基类 `Base`**：所有表均继承 `Base`，自动带 `created_time / updated_time / create_user / update_user` 审计字段。

## 三、代码 4 层分工 & 查询主线
- **Router（前台）**：接 HTTP 请求、Pydantic 校验入参、返回响应。
- **Service（配菜打包员）** → `medical_kg/services/common_services.py`（L459-L710）：编排查询顺序、补全图片域名、拼成分字符串、组合去重。
- **DAO（仓库取货员）** → `medical_kg/dao/mysql_table_dao.py`（继承 `dao/base_dao.py` 的 `BaseDao`）：只管写 SQLAlchemy 2.0 `select().join().where()` 查询。
- **Model（货架图纸）** → `medical_kg/model/mysql_table_model.py`：用 `DeclarativeBase` + `Mapped` + `mapped_column` 映射表结构。

**整体查数主线（记住 1 套套路）**：
1. **找病历号 `condition_id`**：`ConditionDao.get_condition_id()` 用 SQLAlchemy 2.0 联表 `t_medical_module`，并用 `if` 动态追加 `.where(...)`（像点奶茶加料，传了疾病/证型/症状才拼条件），最后 `.scalars().first()` 取值。
2. **食疗 / 运动 / 外养（三胞胎，记 1 个等于记 3 个）**：拿 `condition_id` 查阶段 1 套餐表 → `random.choice` 随机抽一套 → 按逗号拆开 ID → 查单品总表拿图文详情并补全图片链接 → 装进 `split_list` 返回前端渲染卡片。
3. **推荐产品（最具代表性！）**：看下面真数据拆解。

## 四、最具代表性案例：【推荐产品】假数据 4 步全拆解

假设用户测出 `C001 = 出油长痘`，库里数据如下：
- **套餐表 `t_product_info_condition`**：
  - 套餐 A（`C001`，阶段 1）：`控油祛痘组合` → `product_ids = "P1,P2"`
  - 套餐 B（`C001`，阶段 1）：`清热茶饮` → `product_ids = "P9"`
- **产品总表 `t_product_info`**：`P1 = 清痘精华（护肤品）`、`P2 = 舒缓面霜（护肤品）`、`P9 = 金银花茶（代用茶）`
- **成分关系**：`P1` 关联 `金银花、连翘`；`P2` 关联 `积雪草`

**后端 4 步查出最终结果**：
1. **查套餐并踢掉“代用茶”**（`ProductInfoConditionDao.get_pic_data`）：把套餐表和产品总表 `JOIN`，因为套餐表存的是逗号字符串 `"P1,P2"`，用 MySQL 的 `FIND_IN_SET(product_id, product_ids) > 0` 匹配，同时过滤 `product_type != '代用茶'` → 踢掉 `P9`，拿到 `控油祛痘组合 ("P1,P2")`。
2. **拆开 ID 查资料 + 跨中间表查中药成分**：
   - 把 `"P1,P2"` 切开，查 `t_product_info` 拿名称/图片/标签；
   - 调 `ProductComponentsDao.get_ingredients_by_product_id` 通过 `t_product_components` 关联 `t_medicine` 捞出成分列表，在 Service 层用 `"、".join(...)` 拼成 `"金银花、连翘"`。
3. **两次“聪明去重”**（用户命中多个病症时）：
   - 排序生成组合指纹放进 `combination_key_map`，一模一样的组合只留第一份；
   - 用集合子集判断（`setA < setB`），若单品 `[P1]` 已被多品套餐 `[P1, P2]` 完全包含，自动删掉单品，只保留完整组合。
4. **输出前端直接可渲染的 JSON**：
```json
{
  "regulation_type": "推荐产品",
  "combination_list": [
    {
      "name": "控油祛痘组合",
      "efficacy": "控油舒缓、改善反复长痘",
      "usage_dosage": "早晚洁面后使用",
      "data_list": [
        {
          "id": "P1",
          "name": "清痘精华",
          "tag": "护肤品",
          "image": ["https://xxx/p1.png"],
          "ingredients": "金银花、连翘"
        },
        {
          "id": "P2",
          "name": "舒缓面霜",
          "tag": "护肤品",
          "image": ["https://xxx/p2.png"],
          "ingredients": "积雪草"
        }
      ]
    }
  ]
}
```

## 五、面试 30 秒口述 & 2 个架构反思加分题

> **🗣️ 30 秒口述模板**：
> “调理方案和推荐产品数据是医学团队整理好、通过离线脚本导入 MySQL 的。库表按‘病症条件枢纽表 + 套餐搭配子表 + 单品百科总表’拆开，产品和中药材之间是标准多对多中间表。代码按 `Router → Service → DAO → Model` 分层，基于 SQLAlchemy 2.0 写动态 `JOIN` 查询：先查出病症 `condition_id`，再拉取食疗、运动、外养详情；推荐产品还会关联过滤掉代用茶、跨中间表查出中药成分拼字符串，并在 Service 层做组合去重和单品包含过滤，最后组装返回给前端渲染。”

- **追问 1：套餐表里把多个 ID 用逗号拼成字符串存（反范式），有什么优缺点？**
  - **优点**：录入多选组合省事，一条记录存一套方案，适合早期数据量不大的静态配置库。
  - **缺点**：关联过滤没法走常规索引（需要用 `FIND_IN_SET`，数据量大容易全表扫变慢），后续规模上来更规范的做法是拆成标准的“方案-单品明细中间表”。
- **追问 2：切开逗号 ID 后在 `for` 循环里单条查总表，有没有性能隐患？**
  - 属于典型的 **N+1 查询**。目前一套方案只有 1～3 个单品影响很小；后续单品变多时，可以把 DAO 改成 `where(id.in_(ids))` 一条 SQL 批量查出再在内存里组装，减少数据库往返次数。
