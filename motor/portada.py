# python3 portada.py  -> renderiza FN['port'] del lugar indicado en PORTADA y le pone el titulo
import sys,os,subprocess; M=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.getcwd()); import proyecto as PR
C=PR.PORTADA
if not os.path.exists('portada_base.png') or '--otra' in sys.argv:
    src=open(M+'/reel.py').read().split("if what=='test'")[0]
    cod=f"import sys; sys.path.insert(0,{M!r}); sys.argv=['reel.py',{C['lugar']!r},'x','26','1080']\n"+src+"\nFN['port'](dict(id='port',dur=3,audio=[]),1,.33,lambda q:0); render(D+'portada_base.png')\n"
    subprocess.run([sys.executable,'-c',cod],check=True)
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import random
W,H=1080,1920; im=Image.open('portada_base.png').convert('RGB').resize((W,H),Image.LANCZOS)
if C.get('drama'):
    from PIL import ImageEnhance
    im=ImageEnhance.Color(im).enhance(1.22); im=im.point([int(255*(max(0,min(1,(x/255*1.10-.035)))**1.12)) for x in range(256)]*3)
    v=Image.new('L',(W,H),150); ImageDraw.Draw(v).ellipse((-260,260,W+260,H-330),fill=0); im=Image.composite(Image.new('RGB',(W,H),(10,4,18)),im,v.filter(ImageFilter.GaussianBlur(190)))
g=im.resize((270,480)).point(lambda v:max(0,v-200)*3).filter(ImageFilter.GaussianBlur(9)).resize((W,H)); im=ImageChops.screen(im,g.point(lambda v:int(v*.3)))
o=Image.new('L',(1,H)); [o.putpixel((0,y),int(C.get('sombra',1)*max(215*max(0,1-y/760)**.8,235*max(0,(y-1180)/740)**.75))) for y in range(H)]
im=Image.composite(Image.new('RGB',(W,H),(16,7,26)),im,o.resize((W,H))); d=ImageDraw.Draw(im); G='/usr/share/fonts/truetype/google-fonts/'
def mf(s): f=ImageFont.truetype(M+'/Montserrat.ttf',s); f.set_variation_by_axes([900]); return f
LS=C['titulo'].split('\n'); f=mf(min([260]+[int(206*960/d.textlength(l,font=mf(206))) for l in LS])); T=Image.new('L',(W,H),0); [ImageDraw.Draw(T).text((W/2,420 if len(LS)==1 else 270+i*int(f.size*1.08)),l,font=f,fill=255,anchor='mm') for i,l in enumerate(LS)]; am=(255,205,70); random.seed(7)
if C.get('se_borra'):
    X=ImageDraw.Draw(T)
    for i in range(620): x=random.triangular(640,1040,1040); y=random.uniform(320,520); r=random.uniform(1,6.5)*((x-600)/440); X.ellipse((x-r,y-r,x+r,y+r),fill=0)
im.paste((0,0,0),(0,8),T.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*.9))); im.paste(am,(0,0),T)
if C.get('se_borra'):
    for i in range(95): x=random.uniform(820,1070); y=random.uniform(250,500)-(x-820)*.25; r=random.uniform(1.5,6); d.rectangle((x-r,y-r,x+r,y+r),fill=am)
d.text((W/2,1450),'HISTORIA INSPIRADA EN LA CANCIÓN DE',font=ImageFont.truetype(M+'/Poppins-Bold.ttf',42),fill=(255,255,255),anchor='mm')
s=104
while d.textlength(C['artista'],font=ImageFont.truetype(M+'/Pacifico.ttf',s))>940: s-=4
d.text((W/2,1555),C['artista'],font=ImageFont.truetype(M+'/Pacifico.ttf',s),fill=am,anchor='mm',stroke_width=5,stroke_fill=(20,8,30)); im.save(PR.SALIDA.replace('-reel.mp4','')+'-portada.jpg',quality=95)
