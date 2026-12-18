import os,sys,threading,traceback,tempfile,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
HOME=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'Meridian'
HOME.mkdir(parents=True,exist_ok=True)
tempfile.tempdir=str(HOME)
if sys.executable.lower().endswith('pythonw.exe'):
    sys.stdout=sys.stderr=open(HOME/'log.txt','a',encoding='utf8',buffering=1)
from PySide6.QtCore import QObject,Slot,Signal,QUrl,QTimer
from PySide6.QtGui import QGuiApplication,QImageReader
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from world import *
import subprocess,hashlib,zipfile,io

class Controller(QObject):
    done=Signal(object)
    error=Signal(str)
    notice=Signal(str)
    @Slot(str,str,str)
    def play(self,loc,pano,backend):
        def work():
            try:
                scene=fetch(*coords(loc)) if loc.strip() else demo()
                img=''
                if pano.strip():
                    path=Path(pano)
                    if pano.startswith('https://'):
                        path=HOME/'sky.img'
                        path.write_bytes(download(pano,32*1024**2))
                    reader=QImageReader(str(path))
                    reader.setDecideFormatFromContent(True)
                    s=reader.size()
                    if s.width()<2 or s.width()>8192 or abs(s.width()-2*s.height())>4 or bytes(reader.format()) not in [b'jpeg',b'png']:
                        raise ValueError('Нужна панорама JPEG/PNG 2:1, до 8192 px')
                    image=reader.read()
                    if image.isNull() or not image.save(str(HOME/'sky.jpg'),'JPG',94):raise ValueError('Ошибка изображения')
                    img=QUrl.fromLocalFile(str(HOME/'sky.jpg')).toString()
                self.done.emit((scene,img,backend,loc))
            except Exception as e:self.error.emit(str(e))
        threading.Thread(target=work,daemon=True).start()
    @Slot(str)
    def path(self,url):return None
    @Slot(str,result=str)
    def local(self,url):return QUrl(url).toLocalFile()
    @Slot(float,float,result=bool)
    def free(self,x,z):
        return max(abs(x),abs(z))<self.radius and not any(l<x<r and b<z<t and inside(x,z,p) for l,r,b,t,p in self.boxes)
    @Slot(object)
    def ready(self,data):
        (blocks,roads),img,backend,loc=data
        self.radius=185 if loc else 122
        self.boxes=[]
        for p,h in blocks:
            x,z=zip(*p); self.boxes.append((min(x),max(x),min(z),max(z),p))
        start=next(((r*sin(i),r*cos(i)) for r in range(0,self.radius,2) for i in range(32) if self.free(r*sin(i),r*cos(i))),None)
        if start is None:self.error.emit('Нет точки старта');return
        self.meshes=[city(blocks,roads),*character()]
        for n,m in zip(['town','torso','leg','arm'],self.meshes):ctx.setContextProperty(n,m)
        win.setProperty('sky',img)
        win.setProperty('px',start[0]);win.setProperty('pz',start[1])
        win.setProperty('playing',True)
    @Slot(str)
    def change(self,backend):
        (HOME/'api').write_text(backend)
        if '--test' not in sys.argv:
            subprocess.Popen([sys.executable,str(ROOT/'main.py')])
            app.quit()

def update():
    try:
        if not (ROOT/'repo.txt').exists():return
        repo=(ROOT/'repo.txt').read_text().strip()
        meta=json.loads(download(f'https://api.github.com/repos/{repo}/releases/latest',1000000))
        v=meta['tag_name']
        def ver(s):return tuple(map(int,s.lstrip('v').split('.')))
        if not re.fullmatch(r'v\d+\.\d+\.\d+',v) or ver(v)<=ver((ROOT/'version.txt').read_text().strip()):return
        asset=next(a for a in meta['assets'] if a['name']=='game.zip')
        raw=download(f'https://github.com/{repo}/releases/download/{v}/game.zip',8000000)
        if 'sha256:'+hashlib.sha256(raw).hexdigest()!=asset['digest']:raise ValueError('SHA-256')
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=['main.py','world.py','Main.qml','Walker.qml','version.txt']
            if z.read('version.txt').decode().strip()!=v:raise ValueError('Version')
            for n in names:
                if z.getinfo(n).file_size>2000000:raise ValueError('Size')
                (ROOT/(n+'.new')).write_bytes(z.read(n))
            for n in names:os.replace(ROOT/(n+'.new'),ROOT/n)
        ctl.notice.emit('Установлена '+v+' · перезапустите игру')
    except Exception:traceback.print_exc()

if __name__=='__main__':
    api=(HOME/'api').read_text().strip() if (HOME/'api').exists() else 'd3d11'
    if api not in ['d3d11','d3d12','vulkan']:api='d3d11'
    if sys.platform=='win32':os.environ['QSG_RHI_BACKEND']=api
    app=QGuiApplication(sys.argv)
    ctl=Controller();ctl.done.connect(ctl.ready)
    engine=QQmlApplicationEngine();ctx=engine.rootContext()
    ctx.setContextProperty('game',ctl);ctx.setContextProperty('api',api)
    ctx.setContextProperty('version',(ROOT/'version.txt').read_text().strip())
    engine.load(str(ROOT/'Main.qml'))
    if not engine.rootObjects():sys.exit(1)
    win=engine.rootObjects()[0]
    if '--test' in sys.argv:
        QTimer.singleShot(300,lambda:win.grabWindow().save('../launcher.png'))
        QTimer.singleShot(400,lambda:ctl.play('','',''))
        QTimer.singleShot(2100,lambda:win.grabWindow().save('../game.png'))
        QTimer.singleShot(2500,lambda:app.exit(0 if win.property('playing') else 1))
    else:threading.Thread(target=update,daemon=True).start()
    sys.exit(app.exec())
