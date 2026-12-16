# 扩展资料包　·　2026.12-v2.1

这里是组内数据专用分支。日常开发请使用 [main](https://github.com/bubblewy/satellite-futures-benchmark/tree/main)。只需获取这个包时，可点击[下载本分支 ZIP](https://github.com/bubblewy/satellite-futures-benchmark/archive/refs/heads/codex/zc-sf-extra-2026.12-v2.1.zip)，也可在本页选择 **Code → Download ZIP**。请使用已有仓库权限的 GitHub 账号。

## 取出文件

1. 解压下载的外层 ZIP，进入同时含有 `取出扩展资料.py`、`SHA256SUMS.txt` 和 `parts` 的文件夹。建议预留 250 MB 空间。三者请放在一起，无需逐段下载或安装第三方库。
2. 在这个文件夹打开终端，使用 Python 3.9 或更高版本执行下面的命令。Windows 可将 `python3` 换成 `py -3`。

```sh
python3 -B 取出扩展资料.py
```

脚本核对 14 段，在上一级目录生成完整的 `ZC-SF-extra.zip` 和已解压的 `扩展资料包` 文件夹。想换目录时可在命令末尾加 `--output "../研究数据"`。遇到同名且内容不同的旧文件时会停止，不会覆盖。保留你自己的代码和数据。

3. 进入生成的 `扩展资料包` 目录，先看 `先读我.md`，再运行 `python3 -B 检查扩展.py`。文件数应为 130。所有命令都在本地执行，不会发起行情请求或启动训练。

保留 121 个数据文件和配套索引、说明与脚本。跨包对照时把组员开发包放在同一父目录，运行 `python3 -B 与主包对齐.py`。数组试读需 NumPy。

## 完整包校验

- 还原后的 `ZC-SF-extra.zip` 为 49,865,328 字节，解压内容为 53,534,549 字节。
- SHA-256 为 `0cb298e1041ec77809badeecb012bc9bbb1ea14a100c10894c50d7e8b272258d`。这是还原后的 ZIP 指纹。网页下载的外层 ZIP 含分段与脚本，大小和指纹会不同。

[三包下载与使用说明](https://github.com/bubblewy/satellite-futures-benchmark/tree/main/datasets) · [数据使用范围](https://github.com/bubblewy/satellite-futures-benchmark/blob/main/docs/data-use.md)

只供获授权的组员按来源许可范围研究使用。请勿公开转发、在本分支开发或将此分支合并到主分支。
