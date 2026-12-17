# 数据采集

下载历史数据直接看[数据目录](../datasets/README.md)，不用装采集环境。

## 第一次使用

在 `collector/` 下建环境。下面的版本在 Apple 芯片的 Mac 上试过。只收公开资料就装第一组。

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python --require-hashes -r locked.txt
```

天勤单独装。

```sh
uv venv --python 3.12 .venv-sf
uv pip install --python .venv-sf/bin/python --require-hashes -r locked-tq.txt
```

## 公开资料

Mac 上双击 `开始公开采集.command`，保留终端窗口。双击 `查看采集状态.command` 看进度，按 Ctrl+C 停止。程序约每 10 分钟检查一次，关机或休眠时不会采集。

| 来源 | 采集内容 |
|---|---|
| 郑商所 | 日报、仓单。工作日 15:25 起检查，19:15 后复查 |
| [GFS](https://registry.opendata.aws/noaa-gfs-bdp-pds/) | 五个地区的两版气温预报，都对应次日 14 时 |
| [葵花 9 号](https://registry.opendata.aws/noaa-himawari/) | 中卫附近的云掩膜和质量标记 |
| [Sentinel-2](https://registry.opendata.aws/sentinel-2-l2a-cogs/) | 厂区分类图和短波红外波段 |

本地记录在 `.private/archive/`。按收到时间保留不同版本，默认在北京时间 20:00 截止。补收的文件按实际到达时间算。

```sh
.venv/bin/python -I -B capture.py status
.venv/bin/python -I -B capture.py verify --deep
.venv/bin/python -I -B capture.py replay 2026-12-16 --as-of 2026-12-16T16:05:45
```

回放时把日期和时间换成本机有记录的时段。其他参数见 `.venv/bin/python -I -B capture.py --help`。

## 天勤只读验证

交易时段双击 `天勤只读验证.command`，在本机登录[快期账户](https://doc.shinnytech.com/tqsdk/latest/usage/shinny_account.html)。首条快照后还要收到至少两条时间递增的有效更新，才算通过。目前只验证了收盘快照。

脚本只订阅硅铁行情，不下单，不保存密码和原始报价。状态见 `.private/tq/check.json`。长期留存和共享前先核实账户权限。不要提交 `.private/`。

Contains modified Copernicus Sentinel data [2026].
