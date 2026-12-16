#!/bin/zsh
umask 077
cd "$(dirname "$0")" || exit 1
if [[ ! -x .venv/bin/python ]]; then
  print '未找到公开数据环境，请查看本目录 README.md。'
  exit 1
fi
.venv/bin/python -I -B -u capture.py status
ret=$?
print '可关闭本窗口。'
exit "$ret"
