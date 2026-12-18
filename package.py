"""Build from the project root after downloading wheels and compiling start.c."""
from pathlib import Path
import hashlib,sys,zipfile
from urllib.request import urlretrieve
from zipfile import ZipFile,ZIP_DEFLATED
cache=Path(sys.argv[1])
py=cache/'py.zip'
if not py.exists():urlretrieve('https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip',py)
assert hashlib.sha256(py.read_bytes()).hexdigest()=='4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
files=['main.py','world.py','Main.qml','Walker.qml','version.txt']
with ZipFile(cache/'game.zip','w',ZIP_DEFLATED) as patch, ZipFile(cache/'Meridian-Windows-x64.zip','w',ZIP_DEFLATED,compresslevel=3) as out:
    for name in files:
        patch.write(name)
        out.write(name)
    out.write(cache/'Meridian.exe','Meridian.exe')
    out.write('README.md')
    out.write('launcher.png')
    if len(sys.argv)>2:out.writestr('repo.txt',sys.argv[2])
    seen=set()
    for archive in [py,*sorted((cache/'wheels').glob('*.whl'))]:
        with ZipFile(archive) as source:
            for n in source.namelist():
                if n.endswith('/') or n in seen or 'WebEngine' in n or 'webengine' in n or '/translations/' in n:continue
                seen.add(n)
                data=source.read(n)
                if n=='python312._pth':data=b'python312.zip\n.\n..\nimport site\n'
                out.writestr('runtime/'+n,data)
    assert {'pythonw.exe','python312._pth','PySide6/QtQuick3D.pyd','PySide6/plugins/platforms/qwindows.dll','PySide6/qml/QtQuick3D/qmldir','numpy/__init__.py'}<=seen
