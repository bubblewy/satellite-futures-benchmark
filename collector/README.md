# 公开文件采集与 SF 只读检查

本模块可选。组内的[提交示例](../examples/settlement/README.md)不要求安装采集环境。这里提供本地采集代码和离线测试，团队各自使用有权限的来源。首次在新电脑使用前请按文末说明建立独立环境。

## 在 Finder 里双击

| 文件 | 什么时候用 | 看到什么算成功 |
|---|---|---|
| [天勤只读验证.command](./天勤只读验证.command) | 下个交易日建议 09:05 左右。只在本机终端输入快期账户、密码，各按一次回车，输入时没有字符显示。 | 出现「盘中只读验证通过」。若只显示快照，仍缺多次新推送证据。结束后连接关闭。 |
| [开始公开采集.command](./开始公开采集.command) | 想持续留存公开数据时打开，保留这个终端窗口。无需登录天勤。 | 显示本轮来源和下次检查时间。按 Control+C 停止。已收到的文件保留。 |
| [查看采集状态.command](./查看采集状态.command) | 随时查看，支持与公开采集窗口同时打开。 | 第一行说明采集是否在运行，然后列出已收到的来源和缺项。 |

### 天勤的验证范围

- 从最新一份已核对的郑商所日报选取有成交的 SF 月份，按成交量、持仓量降序，再按代码升序。缺少日报时用首次验证过的 CZCE.SF703 作为候选。登录后重新查未到期合约，匹配失败就退出。此选择仅用于接入测试。
- 仅调用官方 [TqSdk 快期账户认证](https://doc.shinnytech.com/tqsdk/latest/usage/shinny_account.html)、合约查询与[行情订阅](https://doc.shinnytech.com/tqsdk/latest/usage/mddatas.html)。不填期货资金账户或验证码。没有下单、付费、自动登录和保存密码的功能。临时 SDK 目录正常退出后清理。
- [郑商所硅铁期货业务细则第八条](https://www.czce.com.cn/cn/content_file/flfg/zcjywgz/pzxz/2026/1/2c614450dc974dfcbd4e3c08473cffd9.pdf)的常规日盘为 09:00–10:15、10:30–11:30、13:30–15:00。以当日开市安排为准。验证器按周一至周五常规时段决定等待时间，没有内置节假日日历。
- 订阅后日盘最多观察 60 秒，其余时段 12 秒。先要有时间、正的最新价、非负整数成交量及持仓量。首条后至少再收到两条时间严格递增的有效更新才通过。行情和本机时间须在同日常规日盘，允许本机比源时间早至多 5 秒或晚至多 120 秒。此容差用于剔除明显陈旧数据，不能由此认定真实延迟或逐笔覆盖率。
- 在 `.private/tq/check.json` 查看最新状态。成功历史在 `.private/tq/verified/`，只记合约、时间、计数、字段校验等摘要。验证不保存原始盘中报价。进入自动接收和长期留存前，先核实账户的科研自动接收、保存期限、成员访问与转发权限。

## 公开来源与时间

公开采集程序在前台运行，每轮约隔 10 分钟检查。到点有工作才下载，网络慢时可能顺延。没有安装开机启动项或系统定时任务。合盖休眠、关机或网络中断会影响采集。再次打开会核对上次归档，迟到数据按真实接收时间记录。没有运行过的时段不能恢复成实时接收。

| 来源 | 持续运行时的规则 | 本地校验 |
|---|---|---|
| [郑商所日报](https://www.czce.com.cn/cn/DFSStaticFiles/Future/2026/20261216/FutureDataDaily.txt)和[仓单](https://www.czce.com.cn/cn/DFSStaticFiles/Future/2026/20261216/FutureDataWhsheet.txt) | 工作日 15:25 起尝试，缺项重试。19:15 后再核一次已有文件。 | SF、SM、ZC 具体月份。日报 TXT/XLSX 交叉比对，仓单明细与总计核对。无日报时需另查休市或采集失败。 |
| [NOAA GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) | 12:10 起查两次 00 UTC 起报，19:05 后复查气温。 | 当天 +30 小时与前一天 +54 小时对齐到次自然日 14:00。检查五地区 45 个格点。温度为核心，10 米风两分量、6 小时累计降水及总云量为补充。 |
| [JMA 葵花 9 号经 NOAA 分发](https://registry.opendata.aws/noaa-himawari/) | 每轮按近 3 小时目录补最多两档，优先最新。 | 核对约 37.5°N、105.5°E 的 11×11 云掩膜、质量标记和经纬度。按 10 分钟统计首末已收档之间的缺口。 |
| [Copernicus Sentinel-2 L2A](https://registry.opendata.aws/sentinel-2-l2a-cogs/) | 白天约每 3 小时查看近 16 天目录和处理版本。 | SF-06 中卫固定研究区，检查投影、切片、SCL、B11 和 B12。有效覆盖门槛 60%。旧景与当天影像分开，缺测不补零。Contains modified Copernicus Sentinel data [2026]. |

**四项核心输入**为当天核对通过的日报、仓单和两版次日气温预报。这四项用于试收检查。天勤盘中验证和卫星覆盖另列。

## 数据存放

- 本地私有目录 `.private/archive/` 保存 SQLite 账本、按 SHA-256 存放的原始文件或字节段、解析结果和每日清单。不要将该目录、虚拟环境或天勤状态上传至组内仓库。公开访问与分发权限分开核实。
- `requests` 保留每次传输的开始、结束、地址、范围、状态和内容指纹。失败响应只保留状态、长度和指纹。只有 HTTP 完整且内容解析通过的记录才能进入 `checks`。产品按最后一个必要分段的接收时刻计时。交易日、预报起报与有效时间、卫星观测、产品生成、本机收齐与校验时刻分开。
- 相同内容复查不加版本，变化后另存。若 A 变成 B 又恢复成 A，历史保留三个版本。只取截止时已收到且校验通过的最近版本。当天 20:00 前只能预览。截止后首次检查生成 `frozen/YYYY-MM-DD.json`，封存后拒绝回写。恢复时重新按原截止时间选取记录并核对哈希。
- `reports/` 下有每日接收记录和状态 JSON，近期汇总只统计已封存自然日。本机时钟准确性影响时间判断。文件指纹和写入限制用于本地一致性核查，不构成独立第三方授时证明。

## 本机命令

两个环境分别用于公开数据和只读验证。进入本目录后可直接操作。持续采集只允许一个写进程，查看与核验可同时进行。

```zsh
.venv/bin/python -I -B capture.py status
.venv/bin/python -I -B capture.py verify --deep
.venv/bin/python -I -B capture.py replay 2026-12-16 --as-of 2026-12-16T16:05:45
.venv/bin/python -I -B capture.py replay 2026-12-16
.venv/bin/python -I -B capture.py report 2026-12-16 --as-of 2026-12-16T16:30:00
```

想按指定时间提前结束时，可在停止采集后用上面的 `report --as-of` 写出当时的清单。文件名带时分秒，回放按 `asof` 选取数据，`cutoff_bjt` 记录项目原定日终时间。16:30 的独立记录不会占用 20:00 的封存位置。

只想取一次当天的盘后文件时，使用 `.venv/bin/python -I -B capture.py once --sources market`。指定旧日期时会按补收处理。可选来源包括 `market weather h9 s2`，天气全量字段加 `--extra`。前台持续运行用 `capture.py watch`，加入 `--until YYYY-MM-DDTHH:MM:SS` 可指定结束时间，默认北京时间。正在下载时会先处理当前轮次。

### 重新建立独立环境

首次使用时执行。下面的依赖锁在当前 Apple 芯片 Mac、Python 3.12 上验证，其他平台需重新检查可用的软件包。

```zsh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python --require-hashes -r locked.txt
uv venv --python 3.12 .venv-sf
uv pip install --python .venv-sf/bin/python --require-hashes -r locked-tq.txt
.venv/bin/python -B -m unittest discover -s tests
```

测试使用合成数据、临时目录与模拟行情连接，不访问账户。训练和评分都不在本程序中。
