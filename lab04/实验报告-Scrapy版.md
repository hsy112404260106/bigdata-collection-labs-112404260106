# 实验四报告：古诗词采集（Scrapy版）

- 班级：数据1241
- 姓名：韩双宇
- 学号：112404260106
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3 / Scrapy 2.19.0（lxml 6.1.3、parsel 1.11.0、Twisted 26.4.0）/ MySQL 8.4.11（均沿用课程环境实际版本，未自行升级依赖）
- GitHub原作业仓库链接：（提交后填写原仓库链接）:https://github.com/hsy112404260106/bigdata-collection-labs-112404260106

对应[实验指导书](实验指导书-Scrapy版.md)。四阶段填写这一份报告，最后统一提交。截图放入 `images/`，显示文件名或Notebook单元位置，框出关键代码并用2—3句话解释。只填写真实结果；未完成时填写实际报错和原因。连接密码及认证信息打码。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：Windows 课程目录运行 `start-course.bat` 启动课程 Docker（workspace / mysql 等容器），在 JupyterLab 中新建 Terminal 操作。本实验直接请求 HTML，未启动 visual 浏览器。
- Terminal中实际工作目录：`/home/pwuser/workspace/lab04/shici`（外层工程目录，`scrapy.cfg` 所在层，所有 `scrapy` 命令都在此运行）
- `scrapy.cfg` 的位置：`lab04/shici/scrapy.cfg`（其内容 `default = shici.settings`），内层 `lab04/shici/shici/` 是同名 Python 包，不是运行命令的位置。
- 工程名与爬虫名：工程 `shici`，爬虫 `tangshi`（`scrapy startproject shici` → `scrapy genspider tangshi www.bspider.top`）。另建 `data/`、`logs/`。
- `scrapy list` 的结果：`tangshi`（仅此一个爬虫）

**截图：** 版本、工程目录和爬虫名称。

![阶段一·环境与工程](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p1_env.png)

> `p1_env.png`：Terminal 中 Python/Scrapy 版本、`ls` 看到的工程结构（`scrapy.cfg`/内层包/`data`/`logs`）、`scrapy list` 输出的 `tangshi`。证明工程由官方命令建立、运行位置正确。

### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | `div.typecont` 容器内、与 `bookMl` 平级的每个 `span`（共 320 个） | `//div[@class="typecont"]/span` | 分组容器 `typecont` 下每首诗恰好占一个 `span`，用 `/span` 直接子元素避免选中分组标题 `div.bookMl`；`[:10]` 只取前10首，控制范围。 |
| 名称 | `<a>` 标签的文字 | `./a/text()` | 诗名在 `a` 内，是当前 `span` 的孙节点文字；`./` 保证在当前行内取，不串到别的诗。 |
| 作者 | `span` 的直接文本节点「(元稹)」 | `./text()` | 作者是 `a` 之后的**兄弟文本节点**，不在 `a` 标签内部，所以不能用 `a/text()`；用 `./text()` 取到 `(元稹)`，再 `.replace("(","").replace(")","")` 去括号。 |
| 详情链接 | `a` 的 `href` 属性 | `./a/@href` | `@href` 读属性值（此处为相对地址 `/gushiwen/ts/shiwenv_...`），不含域名，第三阶段需补 `http://www.bspider.top`。 |

- 列表页实际地址、状态或跳转：`http://www.bspider.top/gushiwen/ts` → 自动 301/302 补末尾斜杠到 `/gushiwen/ts/`，HTTP 200，页面 `唐诗三百首全集_古诗文网`。
- 本轮找到的节点数：`列表节点数： 10`（整页 320 个 span，按 `[:10]` 取前 10 个）。
- 为什么作者不能用 `a/text()` 提取：真实节点是 `<span><a href="...">行宫</a>(元稹)</span>`——`a/text()` 只会得到「行宫」，作者「(元稹)」是 `a` 结束标签之后的 `span` 直接文本，属于另一个文本节点，必须靠 `./text()` 才能取到。这也正说明「名称与作者位置不同，需分别取值」。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：`response.xpath()` 作用于整张响应，若在其中直接取 `//span/a/text()` 并配 `.get()`，每轮循环都只会拿到**第一首**的「行宫」。`row` 是当前这次循环对应的那一个 `span` 节点，`row.xpath('./...')` 把查询范围限定在该节点内部，才能保证第 N 轮取到第 N 首诗的名称和作者。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

![阶段一·网页HTML节点](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p1_list_1.png)

![阶段一·列表名称作者输出](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p1_list_2.png)

> `p1_list_1.png`：浏览器开发者工具里「行宫」的真实 HTML 节点，可见 `div.typecont` 容器、`a href="/gushiwen/ts/shiwenv_45c396367f59"` 与 `a` 标签外的文本 `(元稹)`——说明诗名与作者位置不同，需分别用 `./a/text()` 与 `./text()` 取值。`p1_list_2.png`：`实验核对.ipynb`「列表CSV核对」单元的真实输出，10 组名称作者（`行宫 元稹` … `哥舒歌 西鄙人`）、记录数 10、各列缺失 0，与网页逐条一致。

> **站点临时故障说明（如实记录）**：本阶段初次运行时，站点 `www.bspider.top` 曾返回 `HTTP 530 / error code: 1033`（Cloudflare 源站不可达），`phase1.log` 里出现 `response_status_count/530`。经排查为站点 DNS 的 IPv6 回源故障叠加源站短暂抽风（`curl -4` 为 200、`curl -6` 为 000），并非代码或 XPath 错误。站点恢复后按官方命令重跑，日志已刷新为 0 个 530、0 ERROR 的成功结果。指导书「常见问题」要求站点不可访问时保存真实状态码，故在此留痕。

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`（均 `scrapy.Field()`）。其中 `content` 留给第三阶段，`url` 沿用教材字段声明，本实验不赋值、不导出。**声明字段不等于已有值。**
- 本阶段实际赋值的字段：`name`、`author` 两个（第三阶段才补 `content`）。
- `yield item` 所在位置：`tangshi.py` 的 `parse()` 里 `for row in rows:` 循环体的最后一行，每首诗 `new` 一个 `ShiciItem()` 后立即 `yield`。
- 解释 `print()` 和 `yield` 的区别：`print(item)` 只把内容显示到终端，Scrapy 不会把它当作数据；`yield item` 才把这条结构化结果交给 Scrapy 的导出器/管道处理。且 `yield` 写在循环里是「每次产出一条、函数不结束」，若误用 `return` 会在第一首时就结束整个 `parse()`，只剩 1 条。

**截图：** Item定义和输出代码。

![阶段二·Item定义](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p2_item_1.png)

![阶段二·Item赋值与输出](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p2_item_2.png)

> `p2_item_1.png`：`items.py` 的 4 个 `scrapy.Field()` 声明（`name`、`author`、`content`、`url`），对应单元4 的类名 `ShiciItem`。`p2_item_2.png`：最终版 `tangshi.py` 中 `item = ShiciItem()`、逐字段赋值与 `yield item` 的位置——第二阶段原本在列表循环内 `yield item`，第三阶段按指导书「特别检查」删除，改为在 `parse_detail()` 末尾输出唯一一次（图中第 42 行），否则会产出 20 条。

### 2. CSV保存与回读

- 实际运行命令：`scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log`
- CSV路径：`lab04/shici/data/tangshi_list.csv`
- 编码与表头顺序：`utf-8-sig`（仅本次 CSV 导出用，便于表格软件识别中文；`settings.py` 仍保留 `utf-8` 供 JSON 用），表头为 `name,author`，`-O` 覆盖同名文件、不含 BOM 之外的数据行。
- CSV回读记录数（不含表头）：10
- 缺失数量与不同名称数量：`{'name': 0, 'author': 0}`，`name.nunique() == 10`。
- `phase2.log` 的 `item_scraped_count`：`10`（0 ERROR，0 个 530）。

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 | 行宫 | 元稹 | 一致 | 作者原文为 `(元稹)`，已按教材写法去掉两侧括号 |
| 中间一条 | 杂诗 | 王维 | 一致 | 同上；`typecont` 中连续多首王维作品，靠 `row` 内取值逐条对应，未串位 |
| 最后一条 | 哥舒歌 | 西鄙人 | 一致 | 同上；`[:10]` 恰好截到第 10 首 |

**截图：** 实际表头、pandas回读结果及统计。

![阶段二·CSV数据](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p2_csv_1.png)

![阶段二·CSV回读核对](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p2_csv_2.png)

> `p2_csv_1.png`：`tangshi_list.csv` 用表格软件打开的真实表头 `name,author` 与 10 行数据。`p2_csv_2.png`：`实验核对.ipynb`「列表CSV核对」单元的 pandas 回读输出——记录数 10、各列缺失 0、`name.nunique()==10`，四项 `assert` 全部通过；`phase2.log` 的 `item_scraped_count: 10` 与之一致。

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：`/gushiwen/ts/shiwenv_45c396367f59`（「行宫」的 `a/@href`）
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`（按教材方式用字符串拼接补站点域名，未用 `urljoin`）
- Request中meta的键名和保存的对象：键名 `kk`，保存的是当前这首诗的 `item`（已含 `name`、`author`）
- callback指定的方法：`self.parse_detail`
- 接收Item的位置：`parse_detail()` 里的 `item = response.meta["kk"]`
- 为什么callback后面不加括号：`callback=self.parse_detail` 传的是**函数对象**让 Scrapy 在响应到达时自行调用；写成 `self.parse_detail()` 会当场执行函数、把返回值（None）传进去，导致回调失效。
- 为什么不能用一个全局变量保存"当前诗名"：Scrapy 的请求是异步调度、并发完成的，详情页**返回顺序可能与列表顺序不同**。全局变量只能记住"最后发出的那一首"，响应乱序回来时就会张冠李戴。让每个 `Request` 通过 `meta` 携带自己的 Item，才能做到"请求和它的数据绑定"。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整 Item 只在 `parse_detail()` 末尾 `yield item` 输出一次；`parse()`（列表回调）里第二阶段的 `yield item` 已按指导书「特别检查」**删除**，改为 `yield scrapy.Request(...)`。否则会同时产出"只有名称作者"和"含正文"两组共 20 条记录。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

![阶段三·Request与meta](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p3_request.png)

> `p3_request.png`：第三阶段 `tangshi.py` 全文——`url = "http://www.bspider.top" + row.xpath('./a/@href').get()`、`yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`、`parse_detail` 里 `response.meta["kk"]` 取回与末尾唯一的 `yield item`。上方标注了指导书给出的 7 步数据流向。

### 2. 正文与JSON核对

- 正文XPath：`string(//div[@class='contson'])`
- 使用 `string(...)` 的原因：详情页真实片段是 `<div class="contson">寥落古行宫，宫花寂寞红。<br>白头宫女在，闲坐说玄宗。</div>`，中间由 `<br>` 换行分成两段文字。若用 `//div[@class='contson']/text()` 之类只能拿到 `<br>` 前半段；`string(节点)` 会取**该节点及所有后代节点的文字**并拼成一个字符串，从而把 `<br>` 前后两句一次读全。
- 正文清洗去掉哪些字符，保留哪些内容：`content.replace("\n","").replace(" ","")` 去掉换行符与空格，保留诗句标点与网站提供的异文注释（例如「山中送别」正文末尾的 `(明年一作：年年)` 原样保留），不删诗句内容。
- JSON路径：`lab04/shici/data/tangshi_detail.json`
- 实际记录数、缺失数、不同名称数量：10 条；`{'name': 0, 'author': 0, 'content': 0}`；`name.nunique() == 10`；正文长度 24~33 字，正文为空 0 条。

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 正确（元稹） | 完整 | 是，`寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。` | 与页面一致，无差异 |
| 自选：登鹳雀楼 | 正确（王之涣） | 完整 | 是，`白日依山尽，黄河入海流。欲穷千里目，更上一层楼。` | 与页面一致，无差异 |
| 自选：山中送别 | 正确（王维） | 完整 | 是，`山中相送罢，日暮掩柴扉。春草明年绿，王孙归不归？(明年一作：年年)` | 正文比其余诗长（33字），因网站附带异文注释，按指导书要求保留 |

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

![阶段三·正文HTML](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p3_json_1.png)

![阶段三·正文与JSON核对](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p3_json_2.png)

> `p3_json_1.png`：详情页 `div.contson`（id=`contson45c396367f59`）的真实 HTML，「寥落古行宫，宫花寂寞红。」与「白头宫女在，闲坐说玄宗。」被 `<br>` 分成两段——所以正文 XPath 必须用 `string(...)` 才能一次取全。`p3_json_2.png`：`实验核对.ipynb`「详情JSON核对」单元的真实统计（10 条、三字段 0 缺失、正文长度 24~33）与 10 首诗的名称—正文逐条对照，含「山中送别」末尾保留的异文注释。JSON 输出顺序与列表不同属正常（异步请求），核对按名称对应而非行号。

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | `mysql` | 课程 Docker 网络中的 MySQL **服务名** |
| port | `3306` | 容器网络内的 MySQL 端口 |
| user | `student` | 已有教学账号 |
| password | ****** | 教学账号密码（已打码，配置在 `settings.py`） |
| database | `smartpark_lab` | 已有教学数据库 |

- 为什么host使用服务名而不是localhost：Docker 中 `localhost` 指的是当前工作区容器本身，而 MySQL 跑在**另一个容器**（`smartpark-student-mysql-1`）里；课程 compose 网络里它以服务名 `mysql` 可被解析。因此要用 `mysql`，无需在 Windows 开放 3306，也不使用本机 root 账号。
- 建表执行结果；已有表是否保留：`CREATE TABLE IF NOT EXISTS tangshi (...)` 执行成功；本轮是首次建表（入库前查询 `COUNT(*)` 得 0）。`IF NOT EXISTS` 保证已有表时保留历史数据、不清空。实测 MySQL 版本 8.4.11。
- 表中id的作用：`INT PRIMARY KEY AUTO_INCREMENT`，由数据库自动递增生成，INSERT 时不用自己填写；同时为单元13 的 `ORDER BY id DESC LIMIT 10` 提供"取本轮最后 10 条"的依据。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

![阶段四·连接配置](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p4_dbconfig_1.png)

![阶段四·建表与入库前条数](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p4_dbconfig_2.png)

> `p4_dbconfig_1.png`：`settings.py` 的 5 个连接参数（host=`mysql`、port=3306、user=`student`、password 已打码、database=`smartpark_lab`）。`p4_dbconfig_2.png`：「数据库准备」单元用 `runpy.run_path()` 读取同一份 `settings.py` 后执行 `CREATE TABLE IF NOT EXISTS tangshi` 建表、`SELECT COUNT(*)` 得 `before_count = 0`，保证核对与爬虫配置一致。

### 2. 管道与字段对应

- 连接在哪个方法建立：`open_spider()`（爬虫启动时建立一次连接和游标，不为每首诗重连）；`close_spider()` 结束时关闭。
- 单条数据在哪个方法处理：`process_item()`，每收到一条完整 Item 执行一次参数化 INSERT。
- 管道类怎样在settings.py中启用：`ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`，`300` 是执行顺序（数字越小越先执行），不是采集数量；原第一阶段空字典 `ITEM_PIPELINES = {}` 已被替换，文件末尾没有残留的空字典覆盖它。
- `commit()` 和 `return item` 分别有什么作用：`commit()` 提交本条 INSERT、真正把数据保存进数据库；`return item` 把处理后的 Item 交回 Scrapy，使后续 `-O ...json` 导出仍能拿到它（管道不拦截数据）。

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | `item["name"]` | 第 1 个（对应第 1 个 `%s`） |
| author | `item["author"]` | 第 2 个（对应第 2 个 `%s`） |
| content | `item["content"]` | 第 3 个（对应第 3 个 `%s`） |

**截图：** 管道代码、参数化SQL及启用配置。

![阶段四·管道与SQL](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p4_pipeline.png)

> `p4_pipeline.png`：`pipelines.py` 全文（`open_spider`/`process_item`/`close_spider`），以及 `values` 三元组与 `INSERT ... VALUES(%s,%s,%s)` 的一一对应关系、启用配置。`phase4.log` 显示 `Enabled item pipelines: ['shici.pipelines.MySQLPipeline']` 且无 SQL 错误。SQL 用参数化占位符，未做字符串拼接。

### 3. 本轮入库核对

- 本轮实际运行命令：`scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log`（未再加 `ITEM_PIPELINES={}`）
- 入库前条数：0
- 入库后条数：10
- 本轮新增条数：10
- 本轮JSON路径和条数：`lab04/shici/data/tangshi_mysql.json`，10 条（三字段非空）
- 最后10条数据库记录与JSON是否逐字段一致：**一致**。`sorted(db_rows) == sorted(json_rows)` 通过（两边都按 `name,author,content` 组成元组并排序，规避请求完成顺序影响）。
- 是否出现ERROR或弃用警告，分别怎样处理：`phase4.log` 无 ERROR、无 530。`item_scraped_count: 10`。日志中出现 Scrapy 2.19 对管道方法 `spider` 参数的 `ScrapyDeprecationWarning`，按指导书说明，这属于当前课堂环境的版本提示、不等于本轮失败，未据此忽略任何真实连接/SQL/字段错误，也未修改依赖版本。
- 若误运行多次、站点变化或未达到10条，如实说明：本轮严格遵守"记录 `before_count` 后只运行一次本轮爬虫"，未重复运行，未清表凑数量。第一阶段曾遇站点 530（见第一阶段说明），恢复后重跑成功；四阶段最终日志均为 0 ERROR。**注意**：`Scrapy` 一次运行内的请求去重 ≠ MySQL 跨多次运行自动去重，`-O` 只覆盖 JSON、不清空数据库，因此重复运行同一命令会重复插入 10 条——这也是本实验坚持记录前后计数的原因。

**截图：** 前后计数与逐字段比较结果。

![阶段四·入库核对](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab04/images/p4_verify.png)

> `p4_verify.png`：`实验核对.ipynb`「本轮入库核对」单元的真实输出（入库前 0 / 入库后 10 / 新增 10 / 逐字段一致），以及 `sorted(db_rows) == sorted(json_rows)` 的核对方法和 `phase4.log` 统计。单元执行顺序为：数据库准备（记录 `before_count`）→ Terminal 跑本轮爬虫 → 入库核对，全程在一个内核内，未把入库后数量补记为入库前数量。

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：代码在 `shici/spiders/tangshi.py` 的 `parse()` 中：`rows = response.xpath('//div[@class="typecont"]/span')[:10]` 先拿到 10 个诗词节点，循环里 `name = row.xpath('./a/text()').get()`、`author = row.xpath('./text()').get()` 在**当前行内**取值。`response.xpath()` 的查询范围是整张列表页响应，若直接在里面用 `.get()` 取 `//span/a/text()`，每次循环都只会返回全页第一个匹配（永远是「行宫」）；`row` 是 `rows` 里的某一个 `span` 元素，`row.xpath('./...')` 把范围限定在该元素内部，第 N 次循环就取第 N 首诗。所以"整页定位用 response，逐首取值用 row"，配合 `[:10]` 与 `./` 前缀，才能做到 10 首名称、作者一一对应不串位。作者用 `./text()` 而非 `a/text()`，是因为 `(元稹)` 是 `span` 的直接文本、不在 `a` 标签里。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：`parse()` 里先造好只含 `name`、`author` 的 `item`，取 `href` 补成绝对地址后 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`——通过 `meta` 把当前 Item **绑定在这条请求上**一起交给 Scrapy 调度。响应回来后 Scrapy 调用 `parse_detail(self, response)`，函数第一行 `item = response.meta["kk"]` 用同名键取回属于本请求的 Item，再 `response.xpath("string(//div[@class='contson'])").get()` 补入 `content`，最后 `yield item` 输出完整的一首诗。完整 Item **只在 `parse_detail()` 末尾输出一次**，列表回调里第二阶段的 `yield item` 已删除（否则会输出 20 条、一半没有正文）。这样即使 10 个详情请求乱序完成，每首诗的数据也不会串，因为数据跟着请求走而不是放在全局变量里。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：正文在 `div.contson` 里，真实 HTML 是「寥落古行宫，宫花寂寞红。`<br>`白头宫女在，闲坐说玄宗。」——`<br>` 把正文拆成两段文本节点。`string(//div[@class='contson'])` 取该节点**及所有后代节点**的文字并合并成一个字符串，因此 `<br>` 前后两句都能拿到；若用 `text()` 类写法只能取到前半段。清洗 `content.replace("\n","").replace(" ","")` 只去换行与空格，保留标点和异文注释。验证方法：在 `实验核对.ipynb`「详情JSON核对」单元里 `assert detail_df["content"].str.strip().ne("").all()` 检查非空，并打印 `name + content` 逐条对照网页——本轮 10 首正文长度 24~33 字，抽查「行宫」「登鹳雀楼」「山中送别」均能看到两句完整诗句（如「…宫花寂寞红。白头宫女在，闲坐说玄宗。」），确认没有只截一半，也不是页面标题或导航文字；「山中送别」末尾的 `(明年一作：年年)` 也按指导书保留。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：`pipelines.py` 的 `process_item()` 里 `values = (item["name"], item["author"], item["content"])`，`sql = "INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)"`，`self.db_cur.execute(sql, values)` 让驱动把元组三个值按顺序绑定到三个 `%s`：`name→第1个`、`author→第2个`、`content→第3个`，再 `self.db_conn.commit()` 提交，`return item` 交回 Scrapy。用参数化而非字符串拼接，诗句里的引号、括号都不会破坏 SQL。关于重复：Scrapy 的**去重只发生在一次运行内**（对同一 URL 的请求去重），MySQL 不会因为诗名相同就自动跳过——每运行一次 `scrapy crawl`，管道就对 10 条 Item 各执行一次 INSERT，所以重复运行会再插入 10 条。`-O` 只覆盖**输出文件**（CSV/JSON），作用不到数据库，不会清空 `tangshi` 表。这就是单元11 必须先记录 `before_count`、单元13 用 `after_count - before_count == 10` 判断"本轮"新增，而不是看全表总数是否恰好 10 的原因；也是核对前只运行一次本轮爬虫、且不清表凑数量的原因。

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 首次 `scrapy crawl tangshi` 返回 530、打印不出诗名 | `phase1.log` 中 `Ignoring response <530 http://www.bspider.top/gushiwen/ts>`、`response_status_count/530: 1`，响应体 `error code: 1033` | 未改动采集代码。用 `curl -4`（200）/`curl -6`（000）与 `--resolve` 指定 IPv4 对比，确认是站点 Cloudflare 隧道 IPv6 回源故障叠加源站短暂抽风，属外部站点问题 | 站点恢复后按官方命令重跑，`列表节点数： 10` 与 10 组名称作者全部打印；清空后重建的 `phase1.log` 为 0 个 530、0 ERROR |
| 初期 lab04/shici 目录残缺（只有 `tangshi.py` 原始框架，无 `scrapy.cfg`/内层包） | `ls` 只见 `tangshi.py`，`scrapy list` 无法工作，指导书要求的工程结构不存在 | 备份残缺目录到 `/tmp/shici_broken_backup` 后，用官方 `scrapy startproject shici` + `scrapy genspider tangshi www.bspider.top` 重建，符合单元1「自己建立工程」 | `scrapy.cfg`、内层包、`spiders/tangshi.py`、`data/`、`logs/` 齐全，`scrapy list` 输出 `tangshi` |

- 是否使用AI；用于哪些位置：使用了 AI（课程允许）辅助：① 解释 530 报错与 IPv4/IPv6 定位；② 讨论并核对 XPath（`typecont/span`、`./text()`、`string(contson)`）；③ 对照指导书检查四阶段 `____` 补全是否正确；④ 整理实验报告文字与截图版式。**网站对照、条数核对、字段核对均以本人环境真实运行结果为准**，未用手工输入或 AI 生成的诗词冒充采集结果。
- 对AI建议怎样进行网页、代码或数据核对：网页侧——用浏览器开发者工具核实 `typecont`/`span`/`a`/`(元稹)` 与 `contson`/`<br>` 的真实结构，并在容器内用 `curl` 实测状态码与用 `scrapy.Selector` 实测各 XPath 的命中数（320 个 span、前 10 首名称/作者/href、`string(contson)` 长度）。代码侧——四个阶段各自在 Terminal 真实运行 `scrapy crawl`，检查 `phase1~4.log` 的 `item_scraped_count: 10` 与 ERROR/530。数据侧——`实验核对.ipynb` 用 pandas/json 回读并 `assert` 10 条、字段非空、名称去重，数据库侧用 `before_count`/`after_count` 与 `sorted(db_rows)==sorted(json_rows)` 逐字段核对，全部真实通过。

## 提交自查

- [x] 四阶段代码已补全，工程文件已保存（`shici/` 下 `scrapy.cfg`、爬虫、Item、配置、Pipeline 齐全）。
- [x] CSV、两份JSON和必要日志完整（`data/` 3 份数据、`logs/phase1~4.log` 4 份日志 + 各阶段代码快照）。
- [x] Notebook保留真实统计与核对输出，未用手工数据冒充结果（`实验核对.ipynb` 5 个代码单元均有真实输出）。
- [x] 截图与四阶段对应，解释了关键代码（`images/` 下 14 张本人真实屏幕截图，其中 4 张单图、5 组各拆 2 张）。
- [x] 保留已有数据库数据，没有清表凑数量（`IF NOT EXISTS`，本轮新增 10 条）。
- [x] 密码与认证信息已遮挡，未混入教师答案和无关文件（`p4_dbconfig.png` 中密码已打码）。
- [ ] 上传到原GitHub作业仓库，并向学习通提交原仓库链接。（待本人操作）

未完成项及原因：班级、GitHub 仓库链接、以及最终上传 GitHub / 学习通提交需本人补齐与操作。`images/` 内 14 张为本人用 `Win+Shift+S` 在 JupyterLab/Terminal/浏览器真实框选的屏幕截图：其中 `p1_env`、`p3_request`、`p4_pipeline`、`p4_verify` 为单张；`p1_list`、`p2_item`、`p2_csv`、`p3_json`、`p4_dbconfig` 因跨窗口拆为 `_1`/`_2` 两张。密码已在 `p4_dbconfig_1.png` 中打码。
