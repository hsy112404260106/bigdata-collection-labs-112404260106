# 实验三报告：QQ邮箱采集（Selenium版）

- 班级：数据1241
- 姓名：韩双宇
- 学号：112404260106
- 第1—2课时实验日期：2026-11-20
- 第3—4课时实验日期：2026-11-20
- 第5—6课时实验日期：2026-11-20
- 第7—8课时实验日期：2026-11-20
- 所用工具：Selenium
- 工具版本与运行环境：Selenium 4.53.0；Chrome for Testing 151.0.7922.34 + chromedriver 151.0.7922.138（版本配对）；运行于课程 Docker 容器的 JupyterLab（Python 3.12），浏览器画面经 L07/L08 visual 环境转发到本地浏览器（127.0.0.1:16080）
- 实验Notebook文件名：`qqmail_lab03.ipynb`
- GitHub原作业仓库链接：https://github.com/hsy112404260106/bigdata-collection-labs-112404260106
- 数据来源：自备个人QQ邮箱真实邮件（提交内容全部脱敏；验证码、账号、姓名等敏感信息未上传原始版本）

> 四个阶段写在同一份报告中，最后统一提交一次。截图放在 `images/`，关键代码显示文件名、行号或单元位置，用红框标出，每项附2—3句话解释。只填写真实结果；未完成写明原因。截图、CSV和Notebook输出提交前脱敏，不展示登录凭据。

对应[学生指导书](实验指导书-Selenium版.md)。单元1—2为第一阶段，3—6为第二阶段，7—9为第三阶段，10—12为第四阶段；单元13为选做。

## 第一阶段：扫码登录（第1—2课时）

### 1. 环境和运行方式

- 使用的启动脚本：`start-course-visual.bat`（课程 Docker 环境 + 浏览器画面转发）
- 运行位置：Docker内JupyterLab的Notebook代码单元
- 自己新建的Notebook文件名：`qqmail_lab03.ipynb`
- 所选工具版本：Selenium 4.53.0；浏览器 Chrome for Testing 151.0.7922.34；驱动 chromedriver 151.0.7922.138（与指导书要求路径一致：`~/.cache/selenium/chromedriver/linux64/151.0.7922.138/`）
- 启动或依赖问题及处理：容器内最初没有 selenium 和 chromedriver，用 pip（清华镜像）安装 selenium 4.53.0，并按浏览器 151.0.7922.34 版本从 Chrome for Testing 官方二进制源下载配对的 chromedriver 151.0.7922.138 放入指导书指定路径。

**截图：** 环境成功运行和工具版本，注意遮挡可视化连接中的认证信息。

![环境与工具版本](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/env_versions.png)

### 2. 扫码与登录判断

- 人工完成的操作：首次运行时用手机QQ扫描浏览器画面中的登录二维码并确认；扫码成功后程序把登录会话（cookies）保存在本地 `private_data/cookies_probe.json`（该目录在 `.gitignore` 中，不上传）。之后的正式运行直接恢复会话，无需再扫码。
- 登录成功控件的定位方式和选择器：侧栏收件箱入口 `[data-sidebar-dir-id="1"]`（`data-sidebar-dir-id="1"` 对应收件箱，与界面语言无关）；辅助判据为 URL 进入 `#/list/1` 片段。
- 等待条件与最长等待时间：`EC.element_to_be_clickable(inbox)` + `wait.until(lambda d: "#/list/1" in d.current_url)`，`WebDriverWait` 最长 20 秒。
- 本次实际结果：恢复会话后直接进入 `https://wx.mail.qq.com/home/index?sid=****#/list/1`，输出「登录成功」。

**截图：** 登录判断代码和真实成功输出；若失败，附实际报错。

![登录判断代码与输出](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/login_judge.png)

![登录成功画面（账号已脱敏）](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/stage1_login.png)

说明：程序如何区分“页面已打开”和“已经登录”？

答：未登录时 `mail.qq.com` 停留在二维码登录页，URL 不含 `#/list/1`，侧栏也没有收件箱节点；已登录后 URL 会带上 `/home/index?sid=…#/list/1` 且侧栏出现 `[data-sidebar-dir-id="1"]`。程序以「侧栏收件箱节点可点击 + URL 片段匹配」为登录判定，两者都成立才算登录成功——页面 merely 打开（还在登录页）时两个条件都不满足，`WebDriverWait` 会一直等到超时。

## 第二阶段：采集10封邮件并保存CSV（第3—4课时）

### 1. 页面分析与字段提取

| 目标 | 实际使用的定位方式 | 取值方法 |
|---|---|---|
| 一封普通邮件 | `div.mail-list-page-item[data-mailid]` | `find_elements` 取整批，`get_attribute("data-mailid")` 取唯一ID |
| 发件人 | 行内 `.cmp-account-nick` | `.text` |
| 发件人邮箱 | 悬停发件人后页面出现的名片 `.cmp-email-address` | 悬停（ActionChains）→ 等可见 → `.text` |
| 主题 | 行内 `.mail-subject` | `.text` |
| 列表时间 | 行内 `.mail-time` | `.text` |

- 如何识别并跳过聚合入口：用开发者工具逐行核对后确认：广告/推广邮件在本邮箱中没有专用类名或徽标节点，其标记是主题文本开头的 `<广告>` 字样（如 `<广告> 新款 iPad mini 报到`）。因此按 `subject.startswith("<广告>")` 识别并跳过，运行日志明确打印每一封被跳过的广告（12 处）。本邮箱列表中未出现聚合多条邮件的分组入口行；如出现可按行结构差异（无 `data-mailid` 或含徽标）排除。
- 如何确保邮箱属于当前邮件，而不是上一封的卡片：悬停名片是全局浮层，切换邮件时会残留上一张卡片。因此每次读取前先把鼠标移到当前行的时间节点上，`wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, EMAIL_CSS)))` 等旧卡片彻底消失，再悬停当前发件人并等 `.cmp-email-address` 重新可见后才取值。

**截图：** 一封邮件的父容器、关键字段定位代码，以及正确解析的一条脱敏样本。

![选择器定义与首条解析样本](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/selectors.png)

![列表页与悬停名片（账号已脱敏）](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/stage2_hover_card.png)

说明：选择一个字段，解释从页面节点到自己代码中选择器的过程。

答：以「发件人邮箱」为例。F12 选中列表中发件人文字，看到它在 `.cmp-account-nick` 节点内；直接找邮箱地址时列表里没有，悬停发件人后 DOM 里新增了一张名片浮层，其中邮箱地址是 `<a class="xmail-ui-hyperlink cmp-email-address">`。由于名片是全局浮层，选择器不能带行前缀（它不属于行内子树），所以代码用全局 `EMAIL_CSS = ".cmp-email-address"` 定位，并配合「等旧卡片消失 → 悬停 → 等新卡片可见」三步保证取到的是当前邮件发件人的地址。

### 2. CSV保存与回读

- 原始CSV本地路径：`private_data/mail_basic.csv`
- 公开CSV路径：`data/mail_basic_public.csv`
- 实际表头：`发件人,邮箱,主题,时间`
- 成功采集的普通邮件数：10（列表前 13 行中跳过 3 封 `<广告>` 邮件后取前 10 封普通邮件）
- CSV回读数据行数（不含表头）：10
- 是否为10条、每条4字段；若不符，说明原因：是。10 条 × 4 字段（发件人、邮箱、主题、时间），`utf-8-sig` 编码，`index=False` 不写索引列。

**截图：** 框出 `pd.DataFrame()`、`to_csv()`、`read_csv()`，以及 `index=False`、编码和条数统计。

![CSV保存与回读](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/csv_save.png)

### 3. 样本核对

选第一封、中间一封和最后一封，逐字段对照页面与CSV。

| 样本 | 邮件位置或脱敏代号 | 发件人、邮箱、主题、时间是否一致 | 差异与处理 |
|---|---|---|---|
| 1 | ZC0019…（首封，MathWorks Academic CN） | 一致 | 无 |
| 2 | ZC0029…（中间，Apple） | 一致 | 无 |
| 3 | ZC0021…（末封，service/MathWorks） | 一致 | 无 |

**截图：** 脱敏后的3条核对证据。

![样本核对表](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/sample_check.png)

### 第二阶段检查记录

- [x] 扫码登录和登录状态判断完成。
- [x] 10封普通邮件采集、CSV保存和核对完成。
- [x] 源码、原始数据、截图和本报告已在本地保存。

未完成项与下一次需要继续的工作：无。

## 第三阶段：滚动采集与邮件ID去重（第5—6课时）

### 1. 滚动与等待

- 滚动容器选择器：`.mail-list-body .ui-float-scroll-body`（页面唯一可滚动容器，`clientHeight`/`scrollHeight` 均取自它）
- 每批开始位置如何记录：每批采集前 `top = execute_script("return arguments[0].scrollTop", get_box())` 记录当前滚动位置。
- 下一屏位置如何计算：`next_top = min(top + clientHeight, scrollHeight - clientHeight)`，即向下滚动一屏但不越过底部。
- 怎样判断新一批已更新：滚动前先 `old_ids = get_ids()` 记住当前ID列表，滚动后 `wait.until(lambda d: get_ids() != old_ids)` 等列表内容真正变化，再 `time.sleep(1.2)` 等虚拟列表重绘稳定。
- 实际停止原因（完成3批 / 末尾 / 异常，说明）：完成3批。第1批新增17、第2批新增12、第3批新增0——收件箱普通邮件共29封，第3批时已全部采集过（列表已到末尾），去重后无新增，循环按计划结束。

**截图：** 滚动、等待列表ID变化、停止条件的代码与真实日志。

![滚动采集与去重代码及日志](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/scroll_dedup.png)

![滚动后列表（账号已脱敏）](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/stage3_scrolled.png)

### 2. 邮件ID与去重

- 邮件ID来自哪个属性：行节点的 `data-mailid` 属性，如 `ZC0019_ROjNzx6M8tAuLmoAae6cV10`。
- `seen_ids` 在哪里创建，怎样跨批次共用：在 `collect_batches()` 开头 `records, seen_ids = [], set()` 创建，以参数传入每一批的 `parse_batch()`，三批共用同一个集合。
- ID何时加入集合：只有当该邮件被成功解析（`read_list_mail` 返回记录、广告被跳过的不算）且确认不在集合中之后，才 `seen_ids.add(mail_id)`。

**截图：** ID读取、重复跳过和集合更新代码。

（代码见上图 `scroll_dedup.png` 中 `# parse_batch：if mail_id in seen_ids: continue → seen_ids.add(mail_id)` 一行）

| 批次 | 本批新增唯一邮件数 | 累计唯一邮件数 |
|---|---|---|
| 1 | 17 | 17 |
| 2 | 12 | 29 |
| 3 | 0 | 29 |

- 原始CSV：`private_data/mail_pages.csv`
- 公开CSV：`data/mail_pages_public.csv`
- CSV列数及表头（应为5列：邮件ID、发件人、邮箱、主题、时间）：5列，`邮件ID,发件人,邮箱,主题,时间`
- CSV数据行数：29
- 唯一ID数量：29
- 重复ID数量：0
- 在同一运行中重复采集已有批次，新增条数：0
- 重复采集后，CSV是否增加记录：未增加（重放前5封ID后再保存，文件内容逐字节一致）

**截图：** 回读数量、ID唯一性核对，以及同一次运行中重复采集新增0条的证据。

![同一运行内重复采集新增0条](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/replay_zero.png)

说明：为什么这项验证能证明去重，而仅仅关闭程序后重新覆盖CSV不能证明？

答：本验证是在**同一个 `seen_ids` 集合仍然存活**的运行里，把已采集过的 5 个ID再次送进解析流程，结果新增 0 条、CSV 未变——说明「跳过重复」逻辑真的在起作用，而不是数据碰巧没重复。关闭程序后 `seen_ids` 随之销毁，重新运行会从头采集并覆盖写出同样的 CSV：文件内容相同只能说明两次采集结果一致，不能证明程序在运行中有能力识别并跳过已见过的ID。

## 第四阶段：邮件详情与正文采集（第7—8课时）

### 1. 进入详情并返回

- 试采CSV本地路径：`private_data/mail_details_trial.csv`（仅本地核对，不要求提交）
- 先行测试的3封邮件代号：ZC0019…（MathWorks，正文1117字符）、ZC0017…（Apple，337字符）、ZC0015…（iCloud，314字符）
- 点击详情的定位方式：行内主题节点 `row.find_element(By.CSS_SELECTOR, ".mail-subject").click()`（主题本身可点击进入阅读器）
- 正文容器选择器：`.mail-detail-content`，用 `get_attribute("innerText")` 取纯文本
- 返回列表和恢复位置的方法：详情页左上角返回按钮 `.mail-list-page-toolbar .left-wrap .xmail-ui-btn`；进入前先记录 `scrollTop`，返回后 `execute_script("arguments[0].scrollTop = arguments[1]", get_box(), top)` 恢复滚动位置
- 怎样重新定位滚动后的元素：虚拟列表返回后行会重新渲染，等待 `EC.presence_of_element_located((By.CSS_SELECTOR, f'{ROW_CSS}[data-mailid="{mail_id}"]'))` 确认原行重新出现再继续；配合 `WebDriverWait(..., ignored_exceptions=(StaleElementReferenceException,))` 让等待期间的元素失效自动重试

**截图：** 进入详情、读取正文、返回和恢复列表位置的关键代码。

![详情读取与返回代码](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/detail_code.png)

![详情页画面（收件人已脱敏）](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/stage4_detail.png)

### 2. 接入批次循环并核对

- 计划采集批次（通常3批；提前到末尾时说明）：3批（第3批新增0，收件箱29封普通邮件在前两批已全部覆盖）
- 正文CSV列数及表头（应为7列：邮件ID、发件人、邮箱、主题、时间、正文、附件文件）：7列，`邮件ID,发件人,邮箱,主题,时间,正文,附件文件`
- 实际保存正文记录数：29
- 有可见文字的正文数：29（正文长度 min 67 / median 352 / max 1769，全部大于0）
- 空正文或失败数及原因：0。首版代码曾因阅读器正文异步渲染（3秒未加载完）采到空壳，改为「等 `.mail-detail-content` 可见 + innerText 长度不足20字符就再等1.5秒重试」后全部采到正文。
- 与阶段3邮件ID范围不同的原因（相同时写“一致”）：一致（同为29封普通邮件，ID集合相同）
- 原始CSV：`private_data/mail_details.csv`
- 公开CSV：`data/mail_details_public.csv`

| 样本 | 邮件代号 | 正文实际字符数 | 与详情可见文字是否一致 | 返回后能否继续 |
|---|---|---|---|---|
| 1 | ZC0019…（MathWorks 报名邮件） | 1117 | 一致 | 能 |
| 2 | ZC0029…（Apple 订阅续期） | 375 | 一致 | 能 |
| 3 | ZC0021…（MathWorks 验证邮件） | 149 | 一致 | 能 |

**截图：** CSV回读数量、正文长度及脱敏后的正文核对样本。不要展示私人正文原文。

![正文CSV回读汇总](https://gcore.jsdelivr.net/gh/hsy112404260106/bigdata-collection-labs-112404260106@main/lab03/images/detail_csv.png)

说明：怎样确认保存的是正文，而不是主题、摘要或整个页面？正文含换行时怎样统计邮件记录数？

答：① 正文容器用专属类名 `.mail-detail-content` 定位，取的是阅读器正文区节点的 `innerText`——不含主题、列表摘要，也不是整页 HTML；核对时正文首行与详情页可见文字一致、长度（如1117字符）远超摘要长度，可确认是正文。② 统计记录数用 `len(df)`（DataFrame 的行数），每封邮件在 CSV 中是一行记录，正文内部的换行只存在于引号包裹的字段值内，CSV 解析时不会被拆行；pandas 回读后行数仍是 29，即换行未影响记录计数。

### 3. 选做：附件下载

- 是否选做：未选做
- 选做试采CSV：无（`DOWNLOAD_ATTACHMENTS = False`，单元13未启用；正文CSV的「附件文件」列以空串占位）
- 使用的无敏感练习附件类型：—
- 成功下载文件数：—
- 文件大小及完成状态：—
- 没有附件的邮件如何处理：`download_attachments` 对无附件邮件返回空串，不影响其余字段

（未选做不影响正文必做项）

## 问题与解决

- 遇到的问题、定位过程、修改及实测结果：
  1. **滚动后悬停扑空（虚拟列表竞态）**：第一批采集正常，第二批起偶发 `TimeoutException`——列表是虚拟渲染，滚动后旧元素被 React 重绘替换，刚定位的发件人节点悬停不出名片。定位：单独写探针脚本复现，确认是竞态而非个别邮件差异。修改：`WebDriverWait` 加入 `ignored_exceptions=(StaleElementReferenceException,)`，悬停/详情读取失败自动重新定位重试（最多3次），滚动后加 1.2 秒稳定等待。实测：修复前第二批中断，修复后 3 批 29 封全部采集成功。
  2. **广告邮件识别**：指导书提示的聚合/广告徽标类名 `.gg-unread-count` 在本邮箱未命中，首轮采集混入 3 封 `<广告>` 邮件。定位：用探针把广告行 innerHTML 全部落盘比对，确认无专用类名/元素，标记是主题文本的 `<广告>` 前缀。修改：改为 `subject.startswith("<广告>")` 判断。实测：后续运行 12 处广告全部被跳过并有日志，10 封样本全部为普通邮件。
  3. **登录判据失效**：初版等待页面出现「收件箱」文字，但新版 QQ 邮箱界面为英文时该文本不存在，脚本在已登录状态下仍一直等待。定位：通过 chromedriver 调试接口读取当前 URL 与源码比对。修改：改为语言无关的 `[data-sidebar-dir-id="1"]` + URL `#/list/1` 判定。实测：恢复会话后 20 秒内判定登录成功。
  4. **详情正文未加载**：点击主题后 3 秒内阅读器只有壳子（loading 状态），采到空正文。修改：等待正文节点可见 + innerText 长度校验（<20 字符再等 1.5 秒重试）。实测：29 封正文全部非空（min 67 字符）。
- 尚未解决的问题或未完成步骤（没有可写“无”）：无（选做附件下载未做，属可选项）。

## 思考题

1. 人工扫码完成了什么？程序如何判断已经登录？为什么不能只用固定等待？

   答：人工扫码完成的是身份认证——把「这台浏览器会话属于这个账号」这件事建立起来（扫码确认后服务器下发登录态 cookies），这一步无法由程序代替。程序判断已登录的依据是登录后的页面特征：侧栏收件箱节点 `[data-sidebar-dir-id="1"]` 可点击且 URL 进入 `#/list/1`。固定等待不可靠：网络慢时 10 秒可能还没登录完成（程序会在页面未就绪时去找不存在的元素），网络快时又白白浪费时间；而且扫码时长完全取决于人的动作，根本没有「固定」可言。条件等待（WebDriverWait）让程序在条件成立的瞬间立即继续，既稳又快。

2. 为什么按邮件ID去重，而不按发件人或主题？结合自己的实测说明。

   答：发件人和主题都不是唯一标识。实测中「你的 iCloud 储存空间已满」出现两封（不同时间、不同ID），「Cityline一次性登入密码」「重置 MathWorks 帐户密码」也各有两封主题相同但ID不同的邮件——按主题去重会把真正不同的两封邮件误判为重复而漏采。反过来，同一封邮件在滚动重绘中 ID 永远不变（`data-mailid` 是服务器端唯一标识），重放验证也证明按ID去重后新增 0 条。所以ID是唯一正确的去重键。

3. 列表摘要和详情正文有什么区别？返回列表后如何避免失效元素和漏采？

   答：列表摘要只是行的渲染片段（主题截断 + 预览文字），不等于正文——实测正文 1117 字符而摘要只有一行；正文必须点进详情从 `.mail-detail-content` 取。返回列表后页面是虚拟渲染，原来的行元素引用全部失效，做法是：不缓存元素、只用 `data-mailid` 按需重新 `find_element` 定位；`WebDriverWait` 忽略 `StaleElementReferenceException` 自动重试；返回后先恢复 `scrollTop` 并等待原行重新出现，再继续处理下一封，这样既不会用到死元素也不会因为位置丢失而漏采。

4. 结合所选工具，说明一次真实问题的定位与修改。若使用AI，写明哪些建议经过自己的运行核对。

   答：最典型的是「滚动后悬停扑空」问题。现象是第二批采集抛 `TimeoutException`，AI 最初猜测是「某类邮件悬停不出卡片」；我没有直接采信，而是写了一个探针脚本在滚动后对 8 封邮件逐一悬停——结果全部正常，推翻了这个假设，把问题定位到「滚动后列表重渲染的竞态」。AI 给出的修复建议（重试机制 + 稳定等待 + 忽略 Stale 异常）经过完整重跑核对：修复前第二批中断，修复后 3 批 29 封全部成功且重放新增 0 条，才写入最终代码。广告邮件识别同样如此：AI 建议的 `.gg-unread-count` 类名实测未命中，改为基于真实 DOM 取证的文本判断。

## 最终统一提交检查

- [x] 四阶段在同一份报告中，已区分必做和选做；未完成项如实说明。
- [x] 原仓库 `lab03/` 中包含自己补全的 `qqmail_lab03.ipynb`、三份公开CSV、报告和脱敏截图。
- [x] 原始邮件和私人附件保留在本地，未上传Cookie、登录态文件、账号密码、`.env`或认证连接地址。
- [ ] Notebook输出已检查，GitHub上的图片和数据能正常打开。（待上传后核对）
- [ ] 四阶段结束后统一上传实验三，学习通提交原作业仓库链接。（待提交）

数据和截图的脱敏方法；各CSV之间怎样保持ID及字段对应关系：

答：① 截图：右上角账号区、列表摘要区（含验证码/QQ号）、详情页收件人一行做了模糊处理后才放入 `images/`；CSV：邮箱本地部分掩码（`a***@go.mathworks.com`），正文中 4 位以上数字（验证码）替换为 `****`、邮箱地址同样掩码、收件人姓名替换，原始版本只留在本地 `private_data/`（被 `.gitignore` 排除）。② 三份公开 CSV 都以 `邮件ID` 为关联键：`mail_basic_public.csv`（4列）是 `mail_pages_public.csv`（5列）去掉ID列的子集，`mail_details_public.csv`（7列）在前者基础上追加「正文、附件文件」；三份文件的ID集合一致（29封中10封为首批样本），同ID的行在发件人/邮箱/主题/时间四个字段上完全相同。

如使用AI，简述它帮助了什么，以及自己编写、修改、运行和核对了什么：

答：AI 帮助：生成代码框架、安装配置 chromedriver、定位 QQ 邮箱新版页面的 DOM 结构线索、分析虚拟列表竞态原因、撰写本报告初稿。自己核对的部分：扫码登录为本人操作；所有选择器均通过浏览器 DevTools 和取证脚本逐一验证后才写入代码；两次完整运行（含修复广告过滤后的最终版）均为本地真实执行，输出的条数、去重、正文长度等数字全部来自真实运行日志；样本核对、脱敏处理和本报告中的每个结论都经过上述运行结果的交叉检查。
