"""从本目录的 parts 离线取出完整 ZIP 和中文文件夹。适用于 Python 3.9 及以上。"""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import stat
import sys
import tempfile
import zipfile

BASE = Path(__file__).resolve().parent
ARCHIVE = "ZC-SF-source.zip"
NAME = "气象与卫星源文件包"
TOTAL = 603171626
FILES = 10797
EXPECTED = "497cfc33e77d309c5b9674dfe464e1fa49f320a23c34073f0d86942297f82a4c"
PARTS = 168
CHECKLIST = "d32909d7d8b2faef43c933f59dc90394f02f7c287b489ef63dd8562f0cfca317"


def checksum(f):
    h = hashlib.sha256()
    with f.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def restore(out):
    ref = BASE / "SHA256SUMS.txt"
    if ref.is_symlink() or not ref.is_file() or checksum(ref) != CHECKLIST:
        raise ValueError("分段校验表不符。请下载同一版本的完整目录。")
    lines = ref.read_text(encoding="utf-8").splitlines()
    if len(lines) != PARTS:
        raise ValueError("校验表中的分段数有误。")
    target = BASE / "parts"
    if target.is_symlink() or not target.is_dir():
        raise ValueError("请将 parts 目录及其全部内容放在本脚本旁边。")
    total = hashlib.sha256()
    with out.open("xb") as dst:
        for i, line in enumerate(lines, 1):
            h, key = line.split("  ", 1)
            if key != f"parts/{ARCHIVE}.{i:03d}":
                raise ValueError("分段与版本不匹配。")
            part = BASE / key
            if part.is_symlink() or not part.is_file() or part.stat().st_size > 3600000:
                raise ValueError(f"缺少或损坏 {key}。请完整下载后重试。")
            b = part.read_bytes()
            if hashlib.sha256(b).hexdigest() != h:
                raise ValueError(f"{key} 校验失败，已停止。")
            dst.write(b)
            total.update(b)
            if i % 25 == 0 or i == PARTS:
                print(f"分段校验 {i}/{PARTS}", flush=True)
    if out.stat().st_size != TOTAL or total.hexdigest() != EXPECTED:
        raise ValueError("合成的完整 ZIP 大小或 SHA-256 不符。")


def extract(archive, dest, stage):
    folder = dest / NAME
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise ValueError("目标下已有同名文件或链接。请选择新目录。")
    reuse = folder.exists()
    with zipfile.ZipFile(archive) as z:
        keys = set()
        if len(z.infolist()) != FILES:
            raise ValueError("完整 ZIP 文件数量不符。")
        for m in z.infolist():
            name = m.filename
            p = PurePosixPath(name)
            if (len(p.parts) < 2 or p.parts[0] != NAME or ".." in p.parts or p.as_posix() != name
                    or "\\" in name or ":" in name or m.is_dir() or stat.S_ISLNK(m.external_attr >> 16)
                    or name.casefold() in keys):
                raise ValueError("内部路径异常。")
            keys.add(name.casefold())
            if reuse:
                file = dest / name
                if (not file.is_file() or file.is_symlink() or folder not in file.resolve().parents
                        or file.stat().st_size != m.file_size or file.read_bytes() != z.read(m)):
                    raise ValueError(f"已有文件夹内容不同或缺失，未覆盖。请用 --output 指定新目录。涉及 {name}")
            else:
                z.extract(m, stage)
    return not reuse


def main(out):
    out = out.expanduser()
    if out.is_symlink():
        raise ValueError("输出目录不能使用链接。")
    dest = out.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    bundle = dest / ARCHIVE
    if bundle.is_symlink() or (bundle.exists() and (not bundle.is_file() or checksum(bundle) != EXPECTED)):
        raise ValueError("目标位置有另一版 ZIP，未覆盖。请用 --output 指定新目录。")
    with tempfile.TemporaryDirectory(prefix=".解压核对-", dir=dest) as tmp:
        stage = Path(tmp)
        tempzip = stage / ARCHIVE
        restore(tempzip)
        new = extract(tempzip, dest, stage)
        if not bundle.exists():
            tempzip.rename(bundle)
        if new:
            (stage / NAME).rename(dest / NAME)
    print("完整 ZIP", bundle)
    print("SHA-256", EXPECTED)
    print("已核对", FILES, "个文件，目录", dest / NAME)
    print("接下来可在该目录中运行 python3 -B 试读源文件.py。")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="校验分段并离线恢复完整 ZIP 及中文文件夹，不联网、不训练、不覆盖旧数据。")
    p.add_argument("--output", type=Path, default=BASE.parent, help="输出到指定目录，默认在本目录的上一级")
    try:
        main(p.parse_args().output)
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        sys.exit("未能取出资料。" + str(e))
