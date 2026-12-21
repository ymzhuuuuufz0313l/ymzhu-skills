from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape
from contextlib import contextmanager
from math import cos, sin, pi
import re
from PIL import ImageFont

assets=Path(__file__).resolve().parents[1]/'assets'
ink='#182E44'
blue='#105787'
ctl='#AC402C'
teal='#006860'
dim='#496176'
line='#ABBFD0'
white='#FFFFFF'
pale='#EBF4FB'
green='#E9F7F3'
unit=96

def fmt(n):
    return f'{n/unit:.8f}'

def cell(k,v,f=None):
    extra = f' F="{f}"' if f else ''
    return f'<Cell N="{k}" V="{v}"{extra}/>'

def new_id():
    global seq
    seq+=1
    return seq

def start(x,y,w,h,name,group=False):
    idx=new_id()
    kind="Group" if group else "Shape"
    a=f'<Shape ID="{idx}" NameU="{name}.{idx}" Name="{name}.{idx}" Type="{kind}" LineStyle="3" FillStyle="3" TextStyle="3">'
    a+=cell("PinX",fmt(x+w/2-origin[0]))+cell("PinY",fmt(origin[1]-y-h/2))
    a+=cell("Width",fmt(w))+cell("Height",fmt(h))
    a+=cell("LocPinX",fmt(w/2),"Width*0.5")+cell("LocPinY",fmt(h/2),"Height*0.5")
    return a+cell("Angle",0)+cell("FlipX",0)+cell("FlipY",0)+cell("ResizeMode",0)

@contextmanager
def group(x,y,w,h,name):
    global origin
    old=origin
    shapes.append(start(x,y,w,h,name,True)+cell('LinePattern',0)+cell('FillPattern',0)+'<Shapes>')
    origin=(x,y+h)
    yield
    shapes.append('</Shapes></Shape>')
    origin=old

def geom(points,x,y,w,h,fill,stroke):
    s='<Section N="Geometry" IX="0">'+cell('NoFill',int(not fill))+cell('NoLine',int(not stroke))+cell('NoShow',0)
    for i,(u,v) in enumerate(points):
        t='LineTo' if i else 'MoveTo'
        s+=f'<Row T="{t}" IX="{i+1}">'+cell('X',fmt(u-x),f'Width*{(u-x)/w:.8f}')+cell('Y',fmt(y+h-v),f'Height*{(y+h-v)/h:.8f}')+'</Row>'
    return s+'</Section>'

def path(points,stroke=ink,weight=1.8,fill=None,name='Wire',arrow=False):
    xs,ys=zip(*points)
    x,y=min(xs),min(ys)
    w,h=max(0.01,max(xs)-x),max(0.01,max(ys)-y)
    s=start(x,y,w,h,name)+cell('LinePattern',int(bool(stroke)))+cell('LineWeight',fmt(weight))+cell('LineColor',stroke or white)
    s+=cell('FillPattern',int(bool(fill)))+cell('FillForegnd',fill or white)
    if arrow:
        s+=cell('EndArrow',4)+cell('EndArrowSize',1)
    shapes.append(s+geom(points,x,y,w,h,fill,stroke)+'</Shape>')

def rect(x,y,w,h,fill=white,color=ink,weight=1.8):
    path([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],color,weight,fill,'Body')

def label(x,y,t,size=18,color=ink,align='c',bold=False):
    font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size)
    tw=font.getlength(t)
    w=tw*1.12+10
    h=size*1.65
    x=x+{'c':0,'l':tw/2,'r':-tw/2}[align]
    if x-tw/2<0 or x+tw/2>W:
        print('out of bounds',t,x,tw)
    s=start(x-w/2,y-h/2,w,h,'Label')+cell("FillPattern",0)+cell("LinePattern",0)
    s+=''.join(cell(n+'Margin',0) for n in ('Left','Right','Top','Bottom'))
    s+='<Section N="Character"><Row IX="0">'+cell('Font','Arial')+cell('Color',color)+cell('Size',fmt(size))+cell('Style',int(bold))+'</Row></Section>'
    s+='<Section N="Paragraph"><Row IX="0">'+cell('HorzAlign',1)+'</Row></Section>'
    shapes.append(s+'<Text><cp IX="0"/><pp IX="0"/>'+escape(t)+'</Text></Shape>')

def wire(*pts,c=ink,arrow=False,weight=1.8):
    for a,b in zip(pts,pts[1:]):
        assert a[0]==b[0] or a[1]==b[1],(a,b)
    path(pts,c,weight,arrow=arrow)

def net(a,b,y,t='',color=ink,size=17,arrow=False,bold=False):
    wire((a,y),(b,y),c=color,arrow=arrow)
    if t:
        label((a+b)/2,y-15,t,size,color,'c',bold)
        if ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size).getlength(t)>abs(b-a)-6:
            print('short run',t,abs(b-a))
def end(a,b,y,t,size=18):
    net(a,b,y,t,blue,size,True,True)

def dot(x,y,color=ink,r=4,hollow=False):
    path([(x+r*cos(i*pi/12),y+r*sin(i*pi/12)) for i in range(25)],color,1.7,white if hollow else color,'Bubble' if hollow else 'Junction')

def inv(x,y,buff=False,caption=''):
    h=16 if x==426 else 22
    with group(x,y-h,52,2*h,'BUF' if buff else 'INV'):
        front=x+52 if buff else x+40
        path([(x,y-h),(front,y),(x,y+h),(x,y-h)],ink,2,white,'Triangle')
        if not buff:
            dot(x+46,y,ink,6,True)
    if caption:
        label(x+26,y+37,caption,15,dim)

def logic(x,y,kind,n=2):
    # Input pins at y +/- 18 for two inputs, +/- 24 and 0 for three.
    h=38 if n==2 else 46
    offsets=[-18,18] if n==2 else [-24,0,24]
    with group(x,y-h,88,2*h,kind+str(n)):
        if kind=='AND':
            pts=[(x,y-h)]+[(x+88-h+h*cos(i*pi/48),y+h*sin(i*pi/48)) for i in range(-24,25)]+[(x,y+h),(x,y-h)]
        else:
            pts=[(x+88*(i/30),y-h*(1-(i/30)**3)) for i in range(31)]
            pts+=[(x+88*(i/30),y+h*(1-(i/30)**3)) for i in range(29,-1,-1)]
            pts+=[(x+16*(1-(i/30)**2),y+h*i/30) for i in range(29,-31,-1)]
            for o in offsets:
                net(x,x+16*(1-(o/h)**2),y+o)
        path(pts,ink,2.2,white,kind)
    return x+88

def ff(x,y,clk='OSC_CLK',rst='RSTN',preset=False):
    # y is the D/Q level
    with group(x,y-23,86,94,'DFFP' if preset else 'DFFR'):
        rect(x,y-23,86,82,pale)
        label(x+15,y,'D',17,blue,bold=True)
        label(x+70,y,'Q',17,blue,bold=True)
        path([(x,y+22),(x+12,y+31),(x,y+40)],ink,1.8)
        label(x+43,y+45,'PRE' if preset else 'CLR',14,ctl,bold=True)
        dot(x+43,y+65,ink,6,True)
    if x in (1320,844):
        wire((x,y+31),(x-20,y+31),(x-20,y+71),c=blue)
        label(x-26,y+71,clk,16,blue,'r')
    else:
        net(x-25,x,y+31,'',blue)
        label(x-31,y+31,clk,16,blue,'r')
    ry=y+112 if x==844 and y==922 else y+88
    wire((x+43,y+71),(x+43,ry),(x+68,ry),c=ctl)
    label(x+74,ry,rst,16,ctl,'l')

def mux(x,y,sel):
    with group(x,y-52,60,104,'MUX'):
        path([(x,y-52),(x+60,y-31),(x+60,y+31),(x,y+52),(x,y-52)],ink,2,green,'MUX2')
        label(x+15,y-24,'0',18,teal,bold=True)
        label(x+15,y+24,'1',18,teal,bold=True)
        label(x+37,y+24,'S',14,ctl,bold=True)
    wire((x+30,y+41.5),(x+30,y+66),c=ctl)
    label(x+30,y+82,sel,17,ctl,bold=True)

def icg(x,y):
    with group(x,y-22,142,92,'CG_CELLX4'):
        rect(x,y-22,142,92,green,teal)
        for i,t in enumerate(['CLKIN','ENA','SCAN_EN']):
            label(x+9,y+24*i,t,14,teal,'l',True)
        label(x+112,y+24,'ICG',18,teal,bold=True)
        label(x+108,y,'CG_CLK',13,teal,bold=True)
    net(x-30,x,y+48,'',ctl)
    label(x-36,y+48,"1'b0",16,ctl,'r')

def header(kind,w,h,desc):
    global seq,origin,shapes,W,H
    seq=0
    origin=(0,h)
    W,H=w,h
    shapes=[]
    rect(2,2,w-4,h-4,white,ink,2)
    label(36,43,'HK1V11   /   '+kind,33,ink,'l',True)
    label(w-36,41,desc,19,dim,'r')
    wire((32,78),(w-32,78),c=ink,weight=2.4)
def heading(x,y,x2,t,detail=''):
    label(x,y,t,21,teal,'l',True)
    if detail:
        label(x2,y,detail,16,dim,'r')
    wire((x,y+22),(x2,y+22),c=line,weight=1.4)

def save(kind):
    xml='<?xml version="1.0" encoding="utf-8"?><PageContents xmlns="http://schemas.microsoft.com/office/visio/2012/main" xml:space="preserve"><Shapes>'+''.join(shapes)+'</Shapes></PageContents>'
    with ZipFile(assets/'visio_seed.vsdx') as z, ZipFile(Path('work')/(kind+'_tree_native.vsdx'),'w',ZIP_DEFLATED) as dest:
        for name in z.namelist():
            data=z.read(name)
            if name=='visio/pages/page1.xml':
                data=xml.encode()
            if name=='visio/pages/pages.xml':
                a=data.decode().replace("Current RTL",kind)
                for axis,length in [('Width',W),('Height',H)]:
                    a=re.sub("N='Page"+axis+"' V='[^']*'",f"N='Page{axis}' V='{fmt(length)}'",a)
                for axis,length in [('X',W),('Y',H)]:
                    a=re.sub("ViewCenter"+axis+"='[^']*'",f"ViewCenter{axis}='{fmt(length/2)}'",a)
                data=a.encode()
            if name=='visio/document.xml':
                data=data.replace(b'</FaceNames>',b'<FaceName NameU="Arial" UnicodeRanges="0 0 0 0" CharSets="0 0" Panose="2 11 6 4 2 2 2 2 2 4" Flags="325"/></FaceNames>')
            dest.writestr(name,data)
    print(kind,seq,'shapes')
    

from PIL import Image,ImageDraw
pen=None
vispath,vislabel=path,label
def path(points,stroke=ink,weight=1.8,fill=None,name='Wire',arrow=False):
    vispath(points,stroke,weight,fill,name,arrow)
    if pen is None: return
    pts=[(int(x*2),int(y*2)) for x,y in points]
    if fill:pen.polygon(pts,fill=fill)
    if stroke:pen.line(pts,fill=stroke,width=round(weight*2),joint='curve')
    if arrow:
        x,y=pts[-1]
        u,v=pts[-2]
        dx=1 if x>u else -1 if x<u else 0
        dy=1 if y>v else -1 if y<v else 0
        pen.polygon([(x,y),(x-dx*22-dy*9,y-dy*22+dx*9),(x-dx*22+dy*9,y-dy*22-dx*9)],fill=stroke)
def label(x,y,t,size=18,color=ink,align='c',bold=False):
    vislabel(x,y,t,size,color,align,bold)
    if pen is None: return
    font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size*2)
    pen.text((x*2,y*2),t,font=font,fill=color,anchor={'c':'mm','l':'lm','r':'rm'}[align])
yellow='#FFF1A6'
red='#FFE0D9'
lime='#DCECCD'
cyan='#D2EEFC'
purple='#EBE6F8'
def box(x,y,w,h,txt,fill=white,size=20):
    lines=txt.split('|')
    with group(x,y,w,h,'Block'):
        rect(x,y,w,h,fill,ink,1.7)
        for j,a in enumerate(lines):
            fs=size if not j else size-1
            while ImageFont.truetype('arial.ttf' if j else 'arialbd.ttf',fs).getlength(a)>w-18: fs-=1
            label(x+w/2,y+h/2+(j-(len(lines)-1)/2)*(size+7),a,fs,ink if not j else dim,'c',not j)
def arrow(*p,c=ink):
    wire(*p,c=c,arrow=True,weight=2.3)
def control(x,y,t,sz=18):
    for i,a in enumerate(t.split('|')):label(x,y+i*(sz+7),a,sz,blue,'c',True)
def lane(x,y,w,h,t,col):
    rect(x,y,w,h,col,None)
    label(x+16,y+22,t,18,dim,'l',True)
def bus(a,b,y,t,size=18):
    path([(a,y-16),(b-17,y-16),(b-17,y-25),(b,y),(b-17,y+25),(b-17,y+16),(a,y+16),(a,y-16)],ink,1.6,white,'Bus')
    label((a+b-17)/2,y,t,size,ink,'c',True)
def begin(name,desc,w=1240,h=530):
    global canvas,pen
    canvas=Image.new('RGB',(w*2,h*2),'white')
    pen=ImageDraw.Draw(canvas)
    header(name,w,h,desc)
def finish(k):
    save(k)
    canvas.save('work/preview_'+k+'.png')
def mux2(x,y):
    path([(x,y-72),(x+56,y-43),(x+56,y+43),(x,y+72),(x,y-72)],ink,2,white,'MUX')
    for i,t in enumerate('10'):label(x+14,y-37+i*74,t,18,ink,'c',True)
    label(x+26,y-100,'SP',19,blue,'c',True)
    arrow((x+26,y-85),(x+26,y-59),c=blue)

# ymzhu 2026-12-21 17:40
