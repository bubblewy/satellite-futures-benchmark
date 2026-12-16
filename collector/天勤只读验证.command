#!/bin/zsh
umask 077
ulimit -c 0
cd "$(dirname "$0")" || exit 1
if [[ ! -x .venv-sf/bin/python ]]; then
  print '未找到天勤独立环境，请查看本目录使用说明。'
  exit 1
fi
.venv-sf/bin/python -I -B tq_readonly.py
ret=$?
print '本次验证已结束。可关闭终端窗口。'
exit "$ret"
