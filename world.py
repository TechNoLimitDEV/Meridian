import json, math, random, re, urllib.request, urllib.parse
from math import sin,cos,pi,hypot
import numpy as np
import mapbox_earcut as ear
from PySide6.QtQuick3D import QQuick3DGeometry as G
from PySide6.QtGui import QVector3D

def coords(s):
    m=re.search(r'(?:@|[?&](?:q|ll)=|#map=\d+/|^)([-+]?\d+(?:\.\d+)?)\s*[,/]\s*([-+]?\d+(?:\.\d+)?)',urllib.parse.unquote(s.strip()))
    if not m: raise ValueError('Введите широту, долготу')
    a,b=map(float,m.groups())
    if abs(a)>85 or abs(b)>180: raise ValueError('Координаты вне диапазона')
    return a,b

def download(url,limit):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Meridian-Game/0.1'}),timeout=23) as f:
        data=f.read(limit+1)
        if len(data)>limit: raise ValueError('Слишком большой файл')
        return data

def fetch(a,b):
    query=f'[out:json][timeout:16];(way[building](around:190,{a},{b});way[highway](around:220,{a},{b}););out geom;'
    data=json.loads(download('https://overpass-api.de/api/interpreter?'+urllib.parse.urlencode(dict(data=query)),6000000))
    return parse(data,a,b)

def parse(data,a,b):
    blocks=[]; roads=[]
    for w in data['elements']:
        t=w['tags']
        p=[((g['lon']-b)*111320*cos(math.radians(a)),(a-g['lat'])*111320) for g in w['geometry'] if g]
        if 'building' in t and len(p)>3 and p[0]==p[-1]:
            try: h=float(t['height'].split()[0]) if 'height' in t else float(t.get('building:levels',4))*3.1
            except ValueError: h=12
            blocks.append((p[:-1],min(160,max(3,h))))
        elif 'highway' in t:
            roads.append((p,2 if t['highway'] in ('footway','path','steps','cycleway') else 7))
    if not blocks and not roads: raise ValueError('Нет данных OSM в радиусе 220 м')
    return blocks,roads

def demo():
    rng=random.Random(44)
    return [([(x,z),(x+18,z),(x+18,z+20),(x,z+20)],rng.randrange(3,10)*3) for x in range(-128,110,34) for z in range(-129,110,34)], [([(-160,i),(160,i)],9) for i in range(-136,137,34)]+[([(i,-160),(i,160)],9) for i in range(-136,137,34)]

def inside(x,z,p):
    hit=False
    for (a,b),(c,d) in zip(p,p[1:]+p[:1]):
        if (b>z)!=(d>z) and x<(c-a)*(z-b)/(d-b)+a: hit=not hit
    return hit

class Mesh(G):
    def __init__(self):
        super().__init__()
        self.points=[]
    def tri(self,a,b,c,color):
        u,v,w=[i-j for i,j in zip(b,a)]
        x,y,z=[i-j for i,j in zip(c,a)]
        n=(v*z-w*y,w*x-u*z,u*y-v*x)
        l=hypot(*n) or 1
        tail=tuple(i/l for i in n)+tuple(int(color[i:i+2],16)/255 for i in (0,2,4))+(1.,)
        self.points.extend([q+tail for q in (a,b,c)])
    def quad(self,a,b,c,d,k):
        self.tri(a,b,c,k);self.tri(a,c,d,k)
    def finish(self):
        if not self.points: return self
        mat=np.array(self.points,dtype='f')
        self.points.clear()
        self.setStride(40)
        self.setPrimitiveType(G.PrimitiveType.Triangles)
        for name,offset in [('Position',0),('Normal',12),('Color',24)]:
            self.addAttribute(getattr(G.Attribute.Semantic,name+'Semantic'),offset,G.Attribute.ComponentType.F32Type)
        self.setVertexData(mat.tobytes())
        self.setBounds(QVector3D(*mat[:,:3].min(0)),QVector3D(*mat[:,:3].max(0)))
        self.update()
        return self
    def shape(self,k,rings):
        def ring(y,a,b,z=0,x=0):
            return [(x+a*sin(i*pi/8),y,z+b*cos(i*pi/8)) for i in range(17)]
        rows=[ring(*r) for r in rings]
        for lo,hi in zip(rows,rows[1:]):
            for i in range(16): self.quad(lo[i],lo[i+1],hi[i+1],hi[i],k)
        for row in (rows[-1],rows[0][::-1]):
            for i in range(1,15): self.tri(row[0],row[i],row[i+1],k)

def character():
    body,leg,arm=Mesh(),Mesh(),Mesh()
    body.shape('162139',[(.78,.177,.14),(.95,.158,.119),(1.2,.205,.135),(1.38,.225,.129),(1.44,.15,.1)])
    body.shape('ba7954',[(1.39,.075,.08),(1.52,.07,.07),(1.54,.076,.1,-.04),(1.63,.105,.118,-.02),(1.71,.10,.105)])
    body.shape('150f12',[(1.57,.087,.063,.043),(1.66,.111,.114),(1.73,.113,.126,-.012),(1.79,.084,.093),(1.805,.04,.05)])
    body.shape('263550',[(1.22,.09,.07,.11),(1.38,.168,.123,.07),(1.48,.142,.118,.043)])
    body.shape('c45422',[(.88,.113,.046,.144),(.94,.147,.079,.157),(1.21,.14,.07,.164),(1.29,.095,.049,.153)])
    body.shape('351712',[(.94,.118,.025,.225),(1.06,.118,.028,.225)])
    for s in [-1,1]:
        body.shape('090f19',[(.98,.024,.021,.162,s*.149),(1.28,.028,.036,.114,s*.155),(1.435,.026,.072,.036,s*.132)])
        body.shape('b97853',[(1.58,.016,.018,0,s*.102),(1.65,.018,.02,0,s*.102)])
    leg.shape('0e1624',[(-.74,.058,.06),(-.58,.07,.08,.019),(-.43,.068,.071,-.014),(-.26,.084,.088),(.02,.092,.102)])
    leg.shape('06080d',[(-.826,.072,.139,-.043),(-.773,.073,.134,-.047),(-.71,.056,.069)])
    leg.shape('b3ac92',[(-.839,.072,.142,-.043),(-.818,.073,.142,-.043)])
    arm.shape('1b2944',[(-.53,.047,.048,-.047),(-.29,.062,.066,.015),(-.08,.078,.082),(.024,.068,.073),(.065,.037,.04)])
    arm.shape('b97853',[(-.67,.031,.042,-.08),(-.59,.046,.059,-.065),(-.526,.038,.045,-.046)])
    return [i.finish() for i in (body,leg,arm)]

def city(blocks,roads):
    m=Mesh()
    m.quad((-420,0,-420),(-420,0,420),(420,0,420),(420,0,-420),'777368')
    for line,width in roads:
        for (x,z),(u,v) in zip(line,line[1:]):
            l=hypot(u-x,v-z)
            if l<.01:continue
            a,b=(u-x)/l,(v-z)/l
            def strip(y,w,start,end,k):
                def pt(t,s):return (x+t*a+s*b,y,z+t*b-s*a)
                m.quad(pt(start,-w),pt(end,-w),pt(end,w),pt(start,w),k)
            strip(.015,width/2,-.25,l+.25,'303540' if width>3 else 'a79884')
            if width>3:
                for t in range(0,int(min(l,500)),6):strip(.03,.065,t,min(t+2,l),'dbb978')
    rng=random.Random(42)
    for poly,h in blocks:
        if sum(x*v-u*z for (x,z),(u,v) in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
        k=rng.choice(['ab795e','c5b9a2','7f8e98','a49282','8b6356'])
        idx=ear.triangulate_float64(np.array(poly,dtype='d'),np.array([len(poly)],dtype='uint32'))
        for i,j,l in idx.reshape(-1,3):m.tri(*[(poly[n][0],h,poly[n][1]) for n in (l,j,i)],'484656')
        for (x,z),(u,v) in zip(poly,poly[1:]+poly[:1]):
            length=hypot(u-x,v-z)
            if length<.01:continue
            a,b=(u-x)/length,(v-z)/length
            def face(s,t,y,Y,d,color):
                def p(r,q):return (x+a*r+b*d,q,z+b*r-a*d)
                m.quad(p(t,y),p(s,y),p(s,Y),p(t,Y),color)
            face(0,length,0,h,0,k)
            face(0,length,0,2.9,.012,'49424a')
            face(0,length,h-.32,h,.05,'565363')
            if len(m.points)>450000:continue
            for r in range(1,int(min(length,220))-1,3):
                for y in range(1,int(h)-1,3):
                    face(r,r+1.48,y,y+1.42,.045,rng.choice(['172b3b','253d50','385469','f7bd66']))
    return m.finish()
