"""离线还原完整的扩展资料包。只用 Python 3.9 标准库，保留已有文件。"""
import hashlib
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile

DIR=Path(__file__).resolve().parent
CHECK='fa53d8f23f2fe18aee5be4f0ab7a210dcf218cca0f13c89fbedfcd0937b84ded'
PARTS=[
    ["ZC-SF-extra.zip.001",3600000,"747095272d4028948d9d1299e3abeffdc014dd4cb3fb62d0d0de9619cd3b5e7b"],
    ["ZC-SF-extra.zip.002",3600000,"faa09f82b586253256b96ea162eda342c1bd76966b8639ef03383978922d67b8"],
    ["ZC-SF-extra.zip.003",3600000,"483916f42f81177da7224a836fa1080fdf265274e6aa3a1e328e0bc8619d3620"],
    ["ZC-SF-extra.zip.004",3600000,"8794183b6113a506bb6d0013309d51687ae6e165989499c96759a3928755014f"],
    ["ZC-SF-extra.zip.005",3600000,"c0f523807b1019030ee95ab372f8cbb7b21b16f548c761bd9f60736edcf9a06e"],
    ["ZC-SF-extra.zip.006",3600000,"a0b2c7b39f042f37b7419f9004c3907714a5e9d938d07b2f4bcb7abcd498e998"],
    ["ZC-SF-extra.zip.007",3600000,"6e531b4503126e79e33ac624406bfedca3acdcbb2fdca069f27150f75daad850"],
    ["ZC-SF-extra.zip.008",3600000,"4d2f2b1eeede2bd8cb372f4cf39b98b9789634a4c0ee4405e393b5b33fff7c41"],
    ["ZC-SF-extra.zip.009",3600000,"7302456f53ae38022efd81d115cfa0ee84521a3c6defcb9e371bf31400e3b66c"],
    ["ZC-SF-extra.zip.010",3600000,"6f5771b4816583984d8d937b69b70a8583c01a170e9bb7d449dea86a06967c6c"],
    ["ZC-SF-extra.zip.011",3600000,"bc6af3f74193cc8cf99daaf5d23d7afa096a462f619088b0c8f7f6b9e07bd94f"],
    ["ZC-SF-extra.zip.012",3600000,"73e032e2e4c0148f906b8ba8ed582e515de581021424faf089aaefae25a85b56"],
    ["ZC-SF-extra.zip.013",3600000,"1d174107c2980eed806d4f53d4a8c830449a643d1831c65eddb1cf136d5cea02"],
    ["ZC-SF-extra.zip.014",3064517,"3c71b5755767f7c17118bd1831a80bf295402dc2115dc90624f18f1fcb1439d9"],
]


def sha(path):
    dig=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            dig.update(chunk)
    return dig.hexdigest()


def run(output):
    output.mkdir(parents=True,exist_ok=True)
    zip_out=output/'ZC-SF-extra.zip'
    if zip_out.exists() and (not zip_out.is_file() or zip_out.is_symlink() or sha(zip_out)!=CHECK):
        raise ValueError('目标已有不同版本的压缩包，请另选一个空目录。')
    folder=output/'扩展资料包'
    with tempfile.TemporaryDirectory(dir=output,prefix='临时校验-') as scratch:
        stage=Path(scratch)
        partzip=stage/zip_out.name
        with partzip.open('xb') as writer:
            for name,n,verify in PARTS:
                part=DIR/'parts'/name
                if not part.is_file() or part.is_symlink() or part.stat().st_size!=n or sha(part)!=verify:
                    raise ValueError('资料缺失或不完整，请重新下载并全部解压。异常文件 '+name)
                with part.open('rb') as reader:
                    shutil.copyfileobj(reader,writer)
        if sha(partzip)!=CHECK or partzip.stat().st_size!=49864517:
            raise ValueError('完整压缩包校验未通过，请重新下载。')
        with zipfile.ZipFile(partzip) as z:
            if len(z.infolist())!=130 or z.testzip() is not None:
                raise ValueError('压缩内容校验失败。')
            for item in z.infolist():
                rel=Path(item.filename)
                if rel.is_absolute() or rel.parts[0]!=folder.name or '..' in rel.parts:
                    raise ValueError('压缩路径异常。')
            if folder.exists():
                if folder.is_symlink() or not folder.is_dir():
                    raise ValueError('目标有同名文件，请另选目录。')
                for name in z.namelist():
                    f=output/name
                    if not f.is_file() or f.is_symlink() or f.read_bytes()!=z.read(name):
                        raise ValueError('已有不同版本的扩展资料包，未改动。请选择新目录。')
            else:
                z.extractall(stage)
                (stage/folder.name).rename(folder)
            if not zip_out.exists():
                partzip.rename(zip_out)
    print('已核对 130 个文件。完整 ZIP 和解压目录都已就绪。')
    print('文件夹',folder)
    print('SHA-256',sha(zip_out))
    print('请在扩展资料包内运行 python3 -B 检查扩展.py。需要跨包匹配时，请将两个中文目录放在同一层。')


if __name__=='__main__':
    if len(sys.argv)>2:
        sys.exit('用法为 python3 -B 取出扩展资料.py [目标目录]')
    try:
        run(Path(sys.argv[1]).expanduser().resolve() if len(sys.argv)>1 else DIR.parent)
    except (OSError,ValueError,zipfile.BadZipFile) as error:
        sys.exit('未能还原扩展资料包。'+str(error))
