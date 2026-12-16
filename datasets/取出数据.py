"""从组内仓库的固定版本提取开发数据。只读本地 Git 对象，不调用网络、模型或行情接口。"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parent.parent
DEV = ROOT / "datasets" / "ZC-SF-dev.zip"
DEV_HASH = "a25f5227f280ecd47924cbbf46f692007ee8b2412a67172ce3c2f2b55a7674b6"
EXTRA_HASH = "fa53d8f23f2fe18aee5be4f0ab7a210dcf218cca0f13c89fbedfcd0937b84ded"
EXTRA_COMMIT = "43910f430e562a0a0b26fb465f34ddaf38b7df69"
EXTRA_BRANCH = "codex/zc-sf-extra-2026.12-v2"


def digest(file):
    result = hashlib.sha256()
    with file.open("rb") as reader:
        for chunk in iter(lambda: reader.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def get_extra(filename):
    """完整克隆已经包含这些对象。禁止部分克隆在读对象时自动联网。"""
    if shutil.which("git") is None or not (ROOT / ".git").exists():
        raise ValueError("请使用完整 Git 克隆。若从网页下载，请按 datasets/README.md 的扩展包说明操作。")
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="", GIT_NO_REPLACE_OBJECTS="1")
    with filename.open("xb") as out:
        for i in range(1, 15):
            obj = f"{EXTRA_COMMIT}:parts/ZC-SF-extra.zip.{i:03d}"
            p = subprocess.run(
                ["git", "-C", str(ROOT), "cat-file", "blob", obj],
                env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.PIPE,
                timeout=120, check=False,
            )
            if p.returncode:
                raise ValueError(
                    "本地缺少扩展资料。可先去掉 --all 只取主包，或在仓库根目录联网执行下列命令再重试。\n"
                    f"git fetch origin refs/heads/{EXTRA_BRANCH}:refs/remotes/origin/{EXTRA_BRANCH}"
                )


def prepare(archive, expected, folder, count, work, dest):
    if not archive.is_file() or digest(archive) != expected:
        raise ValueError(f"{archive.name} 缺失或校验未通过，请检查版本并重新获取。")
    target = dest / folder
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError("目标路径存在同名文件或链接。请使用 --output 选择空目录。")
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        if len(set(names)) != count or len(names) != count or z.testzip() is not None:
            raise ValueError(f"{archive.name} 内部文件不完整。")
        for name in names:
            rel = Path(name)
            if rel.is_absolute() or ".." in rel.parts or rel.parts[0] != folder:
                raise ValueError("压缩包目录异常。")
        if target.exists():
            for name in names:
                item = dest / name
                if (item.is_symlink() or not item.is_file() or
                        target.resolve() not in item.resolve().parents or
                        item.read_bytes() != z.read(name)):
                    raise ValueError(
                        f"{folder} 已有不同版本或缺失文件，未覆盖。请用 --output 指向新的目录。"
                    )
            return False
        z.extractall(work)
    return True


def main():
    parser = argparse.ArgumentParser(description="离线校验并解压动力煤与硅铁数据，默认只取组员开发包。")
    parser.add_argument("--all", action="store_true", help="同时取出扩展资料包，需要本仓库的完整 Git 克隆")
    parser.add_argument("--output", type=Path, default=ROOT / "data", help="输出目录，默认在仓库根目录下的 data")
    opts = parser.parse_args()
    dest = opts.output.expanduser()
    if dest.is_symlink():
        raise ValueError("输出目录为链接，请用 --output 选择实际目录。")
    dest = dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest, prefix=".取数临时-") as td:
        work = Path(td)
        bundles = [(DEV, DEV_HASH, "组员开发包", 25)]
        if opts.all:
            extra = work / "ZC-SF-extra.zip"
            get_extra(extra)
            bundles.append((extra, EXTRA_HASH, "扩展资料包", 130))
        # 两包均通过才写入最终目录。已有相同文件可重复运行，不覆盖组员自己的改动。
        pending = []
        for archive, expected, folder, count in bundles:
            if prepare(archive, expected, folder, count, work, dest):
                pending.append(folder)
        for folder in pending:
            (work / folder).rename(dest / folder)
        for _, _, folder, count in bundles:
            print("已取出" if folder in pending else "已有相同版本", count, "个文件", dest / folder)
    print("下一步可在组员开发包内运行 python3 -B 试读数据.py 和 python3 -B 检查数据.py。")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        sys.exit("取出数据未完成。" + str(exc))
