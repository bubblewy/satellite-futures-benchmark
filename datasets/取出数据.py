"""在本地按需提取 2026.12-v2.1 数据，Python 3.9+。不联网，不更新工作树，不覆盖旧数据。"""
import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
VERSION = "2026.12-v2.1"
PACKAGES = {'dev': {'name': 'ZC-SF-dev.zip',
         'folder': '组员开发包',
         'size': 1207736,
         'count': 25,
         'unpacked': 9067364,
         'sha256': 'f63a31c9d1ea75f45a3477ade1d9e371af66cbcb24093f5cf8955a84a85e3f61'},
 'extra': {'name': 'ZC-SF-extra.zip',
           'folder': '扩展资料包',
           'size': 49865328,
           'count': 130,
           'unpacked': 53534549,
           'sha256': '0cb298e1041ec77809badeecb012bc9bbb1ea14a100c10894c50d7e8b272258d',
           'parts': 14,
           'branch': 'codex/zc-sf-extra-2026.12-v2.1',
           'commit': 'd295388141610caaa087b25c98ee3fad1233e56d'},
 'source': {'name': 'ZC-SF-source.zip',
            'folder': '气象与卫星源文件包',
            'size': 603171626,
            'count': 10797,
            'unpacked': 782443445,
            'sha256': '497cfc33e77d309c5b9674dfe464e1fa49f320a23c34073f0d86942297f82a4c',
            'parts': 168,
            'branch': 'codex/zc-sf-source-2026.12-v2.1',
            'commit': '96b1f4443ef8d47a06606a517cc4ca2677c4380f'}}


def digest(f):
    h = hashlib.sha256()
    with f.open("rb") as src:
        for block in iter(lambda: src.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def get_parts(info, archive):
    branch = info["branch"]
    tip = (f"本地缺少{info['folder']}的固定版本。可先只取主包，或在仓库根目录联网补取该分支再重试。\n"
           f"git fetch --depth 1 origin refs/heads/{branch}:refs/remotes/origin/{branch}\n"
           "如果下载的是分支 ZIP，请按中文指南运行分支内的还原脚本。")
    if not shutil.which("git") or not (ROOT / ".git").exists():
        raise ValueError(tip)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="", GIT_NO_REPLACE_OBJECTS="1")
    with archive.open("xb") as out:
        for i in range(1, info["parts"] + 1):
            spec = f"{info['commit']}:parts/{info['name']}.{i:03d}"
            result = subprocess.run(["git", "-C", str(ROOT), "cat-file", "blob", spec],
                                    env=env, stdin=subprocess.DEVNULL, stdout=out,
                                    stderr=subprocess.PIPE, timeout=120)
            if result.returncode:
                raise ValueError(tip)
            if i % 30 == 0 or i == info["parts"]:
                print(f"{info['folder']}　读取分段 {i}/{info['parts']}", flush=True)


def prepare(info, archive, dest, work):
    folder = info["folder"]
    if (not archive.is_file() or archive.is_symlink() or archive.stat().st_size != info["size"]
            or digest(archive) != info["sha256"]):
        raise ValueError(f"{info['name']} 缺失或版本不符。请核对完整 ZIP 和 SHA-256。")
    target = dest / folder
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError("输出目录内存在同名链接或文件。请用 --output 指定新目录。")
    exists = target.exists()
    with zipfile.ZipFile(archive) as z:
        items = z.infolist()
        if len(items) != info["count"] or sum(f.file_size for f in items) != info["unpacked"]:
            raise ValueError(f"{folder} 数量或解压大小不符。")
        seen = set()
        for m in items:
            name = m.filename
            p = PurePosixPath(name)
            if (len(p.parts) < 2 or p.parts[0] != folder or ".." in p.parts or "\\" in name
                    or ":" in name or p.as_posix() != name or m.is_dir() or name.casefold() in seen
                    or stat.S_ISLNK(m.external_attr >> 16)):
                raise ValueError("压缩包路径无效。")
            seen.add(name.casefold())
            if exists:
                f = dest / name
                if (f.is_symlink() or target not in f.resolve().parents or not f.is_file()
                        or f.stat().st_size != m.file_size or f.read_bytes() != z.read(m)):
                    raise ValueError(
                        f"原目录版本不同或已有改动，未覆盖。涉及 {name}\n"
                        f"请在原命令末尾增加 --output data/{VERSION}，或指定另一空目录。"
                    )
            else:
                z.extract(m, work)
    print("已核对同版" if exists else "已验证", folder, info["count"], "个文件。", flush=True)
    return not exists


def main():
    p = argparse.ArgumentParser(description="离线提取开发包。按需增加扩展资料包、气象与卫星源文件包。")
    p.add_argument("--extra", action="store_true", help="同时取扩展资料包")
    p.add_argument("--source", action="store_true", help="同时取气象与卫星源文件包")
    p.add_argument("--all", action="store_true", help="取三个包，需要完整克隆、已补取的两个分支或完整 ZIP")
    p.add_argument("--output", type=Path, default=ROOT / "data", help="输出目录，默认是仓库下的 data")
    p.add_argument("--archives", type=Path, help="优先从此目录读已还原的 ZC-SF-*.zip，不访问 Git 对象")
    args = p.parse_args()
    selected = ["dev"]
    if args.extra or args.all:
        selected.append("extra")
    if args.source or args.all:
        selected.append("source")
    raw = args.output.expanduser()
    if raw.is_symlink():
        raise ValueError("输出目录是链接，请选择实际目录。")
    dest = raw.resolve()
    if dest == ROOT / ".git" or ROOT / ".git" in dest.parents:
        raise ValueError("请在 .git 以外选择输出目录。")
    dest.mkdir(parents=True, exist_ok=True)
    local = args.archives.expanduser().resolve() if args.archives else None
    print(f"历史开发数据 {VERSION}，只读取本机文件。", flush=True)
    with tempfile.TemporaryDirectory(dir=dest, prefix=".取数临时-") as tmp:
        work = Path(tmp)
        pending = []
        for key in selected:
            info = PACKAGES[key]
            if key == "dev":
                path = BASE / info["name"]
                if local and (local / info["name"]).exists():
                    path = local / info["name"]
            elif local:
                path = local / info["name"]
            else:
                path = work / info["name"]
                get_parts(info, path)
            if prepare(info, path, dest, work):
                pending.append(info)
            if path.parent == work:
                path.unlink()
        # 整批校验通过后才放入最终位置。避免损坏分段留下看似完整的目录。
        for info in pending:
            folder = info["folder"]
            if (dest / folder).exists() or (dest / folder).is_symlink():
                raise ValueError(f"检测到并发写入 {folder}。请分开运行。")
        for info in pending:
            folder = info["folder"]
            (work / folder).rename(dest / folder)
            print("已取出", info["count"], "个文件", dest / folder)
    print("完成。输出目录", dest)
    print("请先读组员开发包中的 先读我.md。可在输出目录执行以下命令。")
    print('python3 -B "组员开发包/试读数据.py"')
    if "extra" in selected:
        print('python3 -B "扩展资料包/检查扩展.py"')
    if "source" in selected:
        print('python3 -B "气象与卫星源文件包/试读源文件.py"')
        print('python3 -B "气象与卫星源文件包/与开发包核对.py" --all')


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        sys.exit("取出数据未完成。" + str(exc))
