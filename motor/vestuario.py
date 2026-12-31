from lib import *
import chars
def mangas(C,m,r=.056,largo=.215,puno=None):
    for s in('+1','-1'):
        el=C['arm'+s][1]; blend([tube([(0,0,.03),(0,0,-.1),(0,0,-largo)],[r,r*.95,r*.88]),ell((0,0,.01),r)],.009,4,m,el)
        if puno: tube([(.046*math.cos(a),.046*math.sin(a),-largo-.006) for a in [i*math.pi/4 for i in range(8)]],.010,puno,el,True)
def traje(C,col,flor=True):
    """Smoking sobre un hombre(): solapas, camisa, corbatin, mangas largas."""
    m=mat('traje'+C['n'],col,.6); w=mat('cam_bl',(.92,.90,.86),.7); T=C['torso']; P=C['P']; lp=mat('solapa'+C['n'],tuple(min(1,c*2.2+.01) for c in col),.3,coat=.3)
    def par(xs,off,mm,g=.010):
        for s in(1,-1):
            pts=[P(s*x,z,off) for x,z in xs]; me=bpy.data.meshes.new('so'); me.from_pydata(pts,[],[tuple(range(len(pts)))]); o=link(bpy.data.objects.new('so',me),T,mm); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=g; so.offset=0
    zs=[.44-.03*i for i in range(12)]; vs=[];fs=[]
    for z in zs: a=max(.004,.066*(z-.10)/.34); vs+=[P(-a,z,.010),P(0,z,.013),P(a,z,.010)]
    for i in range(len(zs)-1): fs+=[(i*3,i*3+1,i*3+4,i*3+3),(i*3+1,i*3+2,i*3+5,i*3+4)]
    me=bpy.data.meshes.new('pe'); me.from_pydata(vs,[],fs); link(bpy.data.objects.new('pe',me),T,w)
    par([(.066,.44),(.115,.40),(.098,.30),(.012,.12)],.018,lp,.012)
    cb=mat('corb',(.012,.012,.015),.35,coat=.3)
    for s in(1,-1): ell((s*.034,-.105,.462),(.034,.014,.024),cb,T,(0,s*8,0))
    ell((0,-.112,.462),(.012,.012,.014),cb,T)
    for z in(.10,.03): ell(P(0,z,.010),(.011,.006,.011),cb,T)
    mangas(C,m,puno=w)
    if flor:
        f=P(.105,.33,.026)
        for i in range(6): a=i*math.pi/3; ell(f+Vector((.014*math.cos(a),0,.014*math.sin(a))),(.013,.009,.013),w,T,seg=10)
    return C
def novia(C):
    w=C['dressmat']; H=C['hip']; n=120;k=20; vs=[];fs=[]
    for j in range(k):
        v=j/(k-1); r=.125+.30*v**.8
        for i in range(n):
            a=2*math.pi*i/n; q=r*(1+.045*v*math.sin(a*16)); back=.32*v**2*max(0,math.sin(a)); vs.append((q*math.cos(a),q*.9*math.sin(a)+back,.05-.87*v))
    for j in range(k-1):
        for i in range(n): fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('fn'); me.from_pydata(vs,[],fs); [setattr(p,'use_smooth',True) for p in me.polygons]; o=link(bpy.data.objects.new('fn',me),H,w); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.008; C['falda_novia']=o
    # velo
    m=bpy.data.materials.new('velo'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.95,.94,.92,1); b.inputs['Alpha'].default_value=.42; b.inputs['Roughness'].default_value=.8
    G=C['skinhead'].parent; vs=[];fs=[];n=60;k=26
    for j in range(k):
        v=j/(k-1)
        for i in range(n+1):
            a=math.pi*(-.02+1.04*i/n); r=.205+.10*v+.012*math.sin(a*14)*min(1,v*3); z=.215-.95*v**1.05 if v>.12 else .245-.25*v*2; rr=r*min(1,(v/.12)**.5) if v<.12 else r; vs.append((rr*math.cos(a),.05+rr*.95*math.sin(a)+.05*v,z))
    for j in range(k-1):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1))
    me=bpy.data.meshes.new('ve'); me.from_pydata(vs,[],fs); [setattr(p,'use_smooth',True) for p in me.polygons]; C['velo']=link(bpy.data.objects.new('ve',me),G,m)
    fl=mat('azahar',(.94,.90,.84),.6)
    for i in range(9): a=math.pi*(.10+.80*i/8); p=Vector((.180*math.cos(a),-.035-.02*math.sin(a),.12+.125*math.sin(a))); [ell(p+Vector((.014*math.cos(b),-.004,.014*math.sin(b))),(.013,.009,.013),fl,G,seg=8) for b in [q*2*math.pi/5 for q in range(5)]]
    return C
def sacerdote(C):
    al=mat('alba',(.88,.85,.78),.85); es=mat('estola',(.36,.05,.36),.6); go=mat('oro',(.85,.55,.12),.25,metal=1); H=C['hip']; n=72;k=12; vs=[];fs=[]
    for j in range(k):
        v=j/(k-1); r=.195+.10*v
        for i in range(n): a=2*math.pi*i/n; q=r*(1+.03*v*math.sin(a*12)); vs.append((q*math.cos(a),q*.78*math.sin(a),.0-.80*v))
    for j in range(k-1):
        for i in range(n): fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('al'); me.from_pydata(vs,[],fs); [setattr(p,'use_smooth',True) for p in me.polygons]; link(bpy.data.objects.new('al',me),H,al)
    P=C['P']
    for s in(1,-1):
        z=[.45,.38,.30,.2,.1,0,-.08]; pts=[P(s*(.060+.02*(.45-q)),q,.014) for q in z]+[Vector((s*.075,-.205,-.25)),Vector((s*.078,-.225,-.45))]; vs=[];fs=[]
        for p in pts: vs+=[p+Vector((-.034,0,0)),p+Vector((.034,0,0))]
        for i in range(len(pts)-1): fs.append((2*i,2*i+1,2*i+3,2*i+2))
        me=bpy.data.meshes.new('es'); me.from_pydata(vs,[],fs); o=link(bpy.data.objects.new('es',me),C['torso'],es); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.010
        c=pts[-1]+Vector((0,-.012,.06)); box(c,(.012,.006,.05),go,C['torso']); box(c+Vector((0,0,.008)),(.036,.006,.012),go,C['torso'])
    mangas(C,al,r=.075,largo=.20); return C
def ramo_novia(parent=None):
    B=empty('ramon',(0,0,0),parent); random.seed(5); cs=[mat('rb%d'%i,c,.55) for i,c in enumerate(((.94,.90,.84),(.88,.45,.48),(.72,.03,.06)))]; ho=mat('hoja',(.03,.20,.08),.45)
    for i in range(26): a=i*2.4; q=.095*math.sqrt(i/26); ell((q*math.cos(a),q*math.sin(a),.05*(1-(q/.095)**2)+.09),(.027,.027,.025),cs[i%3],B,seg=12)
    for i in range(10): a=i*.63; ell((.105*math.cos(a),.105*math.sin(a),.075),(.045,.018,.010),ho,B,rot=(0,18,math.degrees(a)),seg=8)
    tube([(0,0,.08),(0,0,-.10)],[.03,.022],mat('cinta',(.92,.88,.80),.6),B); return B

def nino(C,esc=.62,cab=1.30): C['root'].scale=(esc,)*3; C['head'].scale=(cab,)*3; return C
