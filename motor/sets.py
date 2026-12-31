from lib import *
from world import area
H=mat
def mundo(c,s=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=s
def sol(rot,e,c,ang=3):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=R(ang); o=link(bpy.data.objects.new('s',l)); o.rotation_euler=[R(a) for a in rot]; return o
def cielo(cols,y=30,z0=-2,z1=26,w=80,e=1):
    m=bpy.data.materials.new('cielo'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=e
    g=nt.nodes.new('ShaderNodeSeparateXYZ'); tc=nt.nodes.new('ShaderNodeTexCoord'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=z0; mr.inputs[2].default_value=z1; r=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Object'],g.inputs[0]); nt.links.new(g.outputs['Z'],mr.inputs[0]); nt.links.new(mr.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],o.inputs[0])
    el=r.color_ramp.elements
    while len(el)<len(cols): el.new(.5)
    for e_,(p,c) in zip(el,cols): e_.position=p; e_.color=(*c,1)
    me=bpy.data.meshes.new('c'); me.from_pydata([(-w,y,z0),(w,y,z0),(w,y,z1),(-w,y,z1)],[],[(0,1,2,3)]); return link(bpy.data.objects.new('c',me),None,m)
def palma(x,y,h,curva=.45,seed=1,L=1.6,esc=1):
    tube([(x,y,0),(x+curva*.35,y,h*.5),(x+curva,y,h)],[.15*esc,.11*esc,.08*esc],mat('tronco',(.20,.11,.06),.9)); random.seed(seed); pm=mat('palma',(.03,.22,.08),.5)
    for i in range(13):
        a=i*2*math.pi/13+seed; d=Vector((math.cos(a),math.sin(a),0)); c=Vector((x+curva,y,h)); sp=[c+d*L*t+Vector((0,0,.45*math.sin(t*2.2)-1.05*t*t)) for t in(0,.25,.5,.75,1)]; tube(sp,[.025,.02,.016,.01,.004],pm)
        sd=Vector((-d.y,d.x,0)); vs=[];fs=[]
        for q in range(1,24):
            t=q/24; k=t*4; j=min(3,int(k)); p=sp[j].lerp(sp[j+1],k-j); l=.42*math.sin(math.pi*min(1,t*.85+.12))
            for s in(1,-1): n0=len(vs); vs+=[p,p+d*.05,p+sd*s*l+d*.16-Vector((0,0,l*.5))]; fs.append((n0,n0+1,n0+2))
        me=bpy.data.meshes.new('h'); me.from_pydata(vs,[],fs); link(bpy.data.objects.new('h',me),None,pm)
def ruido(m,esc,fuerza,rmin=None,rmax=None):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=esc; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs['Vector']); bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=fuerza; bu.inputs['Distance'].default_value=.05; nt.links.new(n.outputs['Fac'],bu.inputs['Height']); nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
    if rmin is not None:
        r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.42; r.inputs[2].default_value=.6; r.inputs[3].default_value=rmin; r.inputs[4].default_value=rmax; nt.links.new(n.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Roughness'])
    return m
def texto(s,size,m,loc,rot=(90,0,0),ext=.02,font=None,parent=None):
    f=bpy.data.curves.new('n','FONT'); f.body=s; f.size=size; f.extrude=ext; f.align_x='CENTER'; f.align_y='CENTER'
    if font: f.font=bpy.data.fonts.load(font)
    o=link(bpy.data.objects.new('n',f),parent,m); o.location=loc; o.rotation_euler=[R(a) for a in rot]; return o
import os
PAC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'Pacifico.ttf')
def playa():
    mundo((.55,.38,.36),.55); cielo([(0,(1,.50,.20)),(.10,(1,.50,.24)),(.30,(.90,.32,.34)),(.62,(.34,.22,.48)),(1,(.12,.14,.38))],e=1.05)
    ell((-3.2,29,3.4),(2.1,.1,2.1),mat('sol',(1,.80,.42),emit=5))
    mar=ruido(mat('mar',(.02,.17,.24),.12),1.6,.55); box((0,18,-.10),(90,31,.1),mar); arena=ruido(mat('arena',(.62,.40,.22),.95),9,.5); box((0,-4,-.05),(60,13.4,.1),arena)
    esp=mat('espuma',(.95,.90,.84),.8)
    for k,y in enumerate((2.62,3.3,4.6)): tube([(x*.8,y+.10*math.sin(x*1.3+k*2)+.05*math.sin(x*2.9),-.035) for x in range(-14,15)],[.055-.012*k]*29,esp)
    palma(-2.0,2.0,4.2,.8,1); palma(2.6,1.7,4.8,-.7,2); palma(4.6,2.3,4.1,-.5,3)
    for x,y,c in((1.9,.9,(.80,.09,.06)),): 
        tube([(x,y,0),(x+.12,y,1.9)],.022,mat('pal',(.85,.80,.7),.5))
        n=16; vs=[(x+.12,y,2.12)]+[(x+.12+1.05*math.cos(2*math.pi*i/n),y+1.05*math.sin(2*math.pi*i/n),1.72) for i in range(n)]; me=bpy.data.meshes.new('u'); me.from_pydata(vs,[],[(0,i+1,(i+1)%n+1) for i in range(n)]); o=link(bpy.data.objects.new('u',me)); o.data.materials.append(mat('u1',c,.8)); o.data.materials.append(mat('u2',(.92,.88,.78),.8))
        for i,p in enumerate(o.data.polygons): p.material_index=i%2
    sol((62,0,-150),2.2,(1,.55,.26),4); area((-1.5,-3.6,2.8),(0,0,1.2),2.4,190,(1,.74,.55)); area((2.8,-2.4,2.0),(0,0,1.2),2,70,(.62,.55,1))
def cuaderno(nombre='Rosanna'):
    mundo((.03,.03,.05)); wood=ruido(mat('mesa',(.24,.11,.05),.45),5,.15); box((0,0,-.05),(3,2,.1),wood)
    L=empty('cuad'); pg=mat('pag',(.90,.84,.70),.75); box((-.155,0,.010),(.30,.42,.018),pg,L,.004); box((.155,0,.010),(.30,.42,.018),pg,L,.004); box((0,0,.002),(.64,.45,.008),mat('tapac',(.45,.05,.05),.5),L,.004)
    for y in range(13): 
        for s in(1,-1): tube([(s*.155-.004,.19-y*.031,.0195+.006*abs(y-6)/9*0),(s*.02 if s<0 else .02,.19-y*.031,.0195)],.003,mat('esp',(.4,.4,.42),.3,metal=1),L) if False else None
    for y in range(12): box((0,.18-y*.033,.022),(.030,.006,.010),mat('esp',(.45,.45,.48),.3,metal=1),L)
    ink=mat('tinta',(.02,.05,.28),.5); random.seed(11); lin=[]
    texto(nombre,.062,ink,(-.15,.155,.0205),(0,0,0),.0004,PAC,L)
    for s in(-1,1):
        for k in range(8 if s<0 else 10):
            y=(.095 if s<0 else .165)-k*.033; x=(-.285 if s<0 else .030); x1=x+random.uniform(.20,.25); p=[]
            while x<x1:
                w=random.uniform(.020,.045); n=max(3,int(w/.006))
                for i in range(n+1): p.append((x+w*i/n,y+random.uniform(-.0055,.0065),.0205))
                x+=w+.010
            t=tube(p,.0011,ink,L); t.data.bevel_resolution=1; lin.append((t,p))
    # flor seca y taza
    ell((.52,.25,.04),(.065,.065,.045),mat('taza',(.75,.30,.10),.4)); ell((.52,.25,.075),(.055,.055,.012),mat('cafe',(.06,.02,.01),.2))
    fm=mat('petal',(.62,.03,.04),.6)
    for i in range(6): a=i*math.pi/3; ell((-.46+.030*math.cos(a),.20+.030*math.sin(a),.012),(.026,.016,.008),fm,rot=(0,0,math.degrees(a)))
    ell((-.46,.20,.018),.012,mat('polen',(.95,.62,.08),.5)); tube([(-.46,.20,.008),(-.50,.05,.006)],.004,mat('tallo',(.05,.20,.05),.6))
    return L,lin
def bombillitos(a,b,n,caida,y0=0,e=16):
    a,b=Vector(a),Vector(b); p=[a.lerp(b,i/(n-1))-Vector((0,0,caida*math.sin(math.pi*i/(n-1)))) for i in range(n)]; tube(p,.006,mat('cable',(.02,.02,.02),.6))
    for i,q in enumerate(p): ell(q-Vector((0,0,.05)),.040,mat('bl%d'%(i%4),((1,.62,.2),(1,.18,.12),(.2,.85,.5),(1,.75,.1))[i%4],emit=e),seg=12)
def colmado(lluvia=False,letrero='COLMADO'):
    mundo((.05,.06,.14) if not lluvia else (.03,.05,.11),1); wa=mat('cam',(.86,.50,.08),.8); rb=mat('camb',(.55,.05,.04),.7); wood=mat('wood',(.26,.12,.05),.55); dk=mat('dentro',(.12,.07,.04),.9)
    box((-2.05,1.7,1.6),(1.9,.2,3.2),wa); box((2.05,1.7,1.6),(1.9,.2,3.2),wa); box((0,1.7,2.85),(2.3,.2,.7),wa); box((0,1.7,.45),(2.3,.2,.9),rb); 
    for x in(-2.05,2.05): box((x,1.58,.45),(1.9,.05,.9),rb)
    box((0,2.75,1.7),(2.4,.1,1.9),dk); box((0,2.2,2.6),(2.4,1.1,.08),dk); box((0,1.62,.94),(2.5,.45,.07),wood,bev=.01)
    random.seed(6); cs=[mat('bt%d'%i,c,.2,coat=.6) for i,c in enumerate(((.05,.30,.08),(.45,.18,.02),(.6,.04,.03),(.75,.60,.10),(.05,.15,.45),(.80,.78,.70)))]
    for z in(1.12,1.55,1.98):
        box((0,2.5,z),(2.3,.35,.035),wood); x=-1.05
        while x<1.05:
            c=random.choice(cs)
            if random.random()<.6: h=random.uniform(.17,.24); tube([(x,2.42,z+.02),(x,2.42,z+h*.62),(x,2.42,z+h*.78),(x,2.42,z+h*1.15)],[.038,.038,.016,.014],c); x+=.095
            else: tube([(x+.02,2.42,z+.02),(x+.02,2.42,z+.17)],.052,c); x+=.13
    ell((-.55,1.95,2.45),.05,mat('bulb',(1,.62,.25),emit=22)); ell((.55,1.95,2.45),.05,mat('bulb',(1,.62,.25),emit=22)); area((0,2.0,2.4),(0,2.4,1.4),1.2,40 if not lluvia else 26,(1,.72,.38))
    # toldo
    for i in range(12): 
        o=box((-1.27+i*.231,1.28,2.52),(.231,.86,.02),mat('t%d'%(i%2),((.72,.06,.05),(.92,.88,.80))[i%2],.8)); o.rotation_euler.x=R(24)
    box((0,1.55,3.35),(3.2,.10,.62),mat('let',(.03,.13,.42),.6),bev=.03); texto(letrero,.46,mat('letr',(1,.85,.30),emit=2.2),(0,1.48,3.35))
    # bocina
    box((-1.62,1.15,.55),(.55,.45,1.1),mat('blk',(.015,.015,.018),.45),bev=.03)
    for z,r in((.36,.19),(.82,.13)): ell((-1.62,.92,z),(r,.03,r),mat('cono',(.10,.10,.11),.6)); ell((-1.62,.90,z),(r*.35,.035,r*.35),mat('met',(.45,.46,.48),.3,metal=1))
    g=ruido(mat('pisoc',(.16,.12,.11),.5),1.2,.06,.05,.5) if lluvia else mat('pisoc',(.24,.17,.14),.55); box((0,0,-.05),(16,10,.1),g)
    for x in(1.45,1.80): box((x,1.12,.17),(.34,.40,.32),mat('caj%d'%int(x*10),((.65,.05,.04),(.05,.25,.45))[x>1.6],.6),bev=.02)
    box((1.60,1.12,.50),(.34,.40,.32),mat('cajv',(.10,.38,.12),.6),bev=.02)
    if not lluvia: bombillitos((-3.0,.9,3.35),(3.0,.9,3.35),19,.45); bombillitos((-3.0,-.2,3.7),(3.0,.3,3.6),19,.5)
def tatuaje_letras(r,largo,tam,m,eje='X',nombre='Manuel'):
    f=bpy.data.curves.new('n','FONT'); f.body=nombre; f.size=tam; f.align_x='CENTER'; f.align_y='CENTER'; f.font=bpy.data.fonts.load(PAC); f.resolution_u=6
    o=tomesh2(link(bpy.data.objects.new('n',f))); bm=bmesh.new(); bm.from_mesh(o.data); bpy.data.objects.remove(o); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.006],cuts=2); bmesh.ops.triangulate(bm,faces=bm.faces)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.verts.ensure_lookup_table(); vis=set(); isl=[]
    for v in bm.verts:
        if v in vis: continue
        st=[v]; g=[]; vis.add(v)
        while st:
            a=st.pop(); g.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in vis: vis.add(b); st.append(b)
        isl.append(g)
    isl.sort(key=lambda g:min(v.co.x for v in g)); out=[]
    for g in isl:
        ix={v:i for i,v in enumerate(g)}; fs=[[ix[v] for v in fc.verts] for fc in bm.faces if fc.verts[0] in ix]
        if eje=='X': vs=[(v.co.x,r*-math.sin(v.co.y/r)*-1,r*math.cos(v.co.y/r)) for v in g]
        else: vs=[(r*math.sin(-v.co.y/r)*1,r*math.cos(v.co.y/r),-v.co.x) for v in g]
        me=bpy.data.meshes.new('le'); me.from_pydata(vs,[],fs); o=link(bpy.data.objects.new('le',me),None,m); out.append((sum(v.co.x for v in g)/len(g),o))
    bm.free(); return out
def taller_tatu():
    mundo((.06,.03,.10)); wall=mat('twa',(.10,.05,.14),.85); box((0,2.0,1.6),(8,.1,3.6),wall); box((0,0,-.05),(8,6,.1),mat('tpi',(.06,.05,.07),.35))
    tube([(-1.5,1.9,1.75),(-1.0,1.9,2.3),(-.5,1.9,1.75),(-1.0,1.9,1.25),(-1.5,1.9,1.75)],.022,mat('ne1',(1,.10,.45),emit=9))
    tube([(.65,1.9,1.55),(.9,1.9,2.35),(1.1,1.9,1.9),(1.35,1.9,2.35),(1.55,1.9,1.55)],.022,mat('ne2',(.10,.8,1),emit=7))
    random.seed(4)
    for i in range(9): box((-2.6+i*.62,1.93,2.85),(.42,.03,.42),mat('cu%d'%(i%3),((.75,.68,.55),(.15,.10,.12),(.55,.15,.12))[i%3],.7),bev=.01)
    box((1.3,1.3,.75),(1.3,.45,.05),mat('met',(.45,.46,.48),.3,metal=1))
    for i in range(7): tube([(.8+i*.16,1.3,.78),(.8+i*.16,1.3,.92)],.045,mat('ti%d'%i,((.6,.03,.03),(.03,.1,.5),(.05,.4,.12),(.8,.5,.03),(.4,.05,.4),(.02,.02,.02),(.9,.3,.1))[i],.25,coat=.6))
def casas(tarde=False):
    cols=[(.10,.42,.45),(.85,.42,.10),(.78,.20,.25),(.30,.50,.22),(.88,.68,.22),(.42,.30,.55),(.20,.40,.65)]; tr=mat('blan',(.88,.84,.76),.7)
    x=-9.5
    for i in range(8):
        w=(2.3,2.7,2.1)[i%3]; h=(2.7,3.0,2.6,3.2)[i%4]; m=mat('ca%d'%(i%7),cols[i%7],.8); y=3.6; box((x+w/2,y+.8,h/2),(w-.04,1.8,h),m); box((x+w/2,y+.72,h+.06),(w+.12,2.2,.10),mat('zinc',(.42,.38,.36),.5,metal=.6)).rotation_euler.x=R(5)
        dx=x+w*.30; box((dx,y-.11,1.0),(.82,.06,2.0),tr); box((dx,y-.14,.98),(.68,.05,1.88),mat('pu%d'%(i%3),((.30,.12,.05),(.06,.22,.32),(.45,.07,.06))[i%3],.6),bev=.01); vx=x+w*.72; box((vx,y-.11,1.35),(.78,.06,.95),tr); box((vx,y-.13,1.35),(.64,.05,.80),mat('vid',(.05,.09,.13),.12))
        for q in range(5): tube([(vx-.26+q*.13,y-.19,.96),(vx-.26+q*.13,y-.19,1.74)],.011,mat('reja',(.90,.88,.84),.5))
        x+=w
    box((0,2.75,.07),(24,1.5,.14),mat('acera2',(.52,.46,.40),.85),bev=.02); box((0,-1,-.05),(40,6.2,.1),ruido(mat('asf',(.085,.08,.085),.75),20,.25)); box((0,-7,-.05),(40,6,.1),mat('acera2',(.52,.46,.40),.85))
    for i in range(9): box((-10+i*2.4,-1.4,.003),(1.2,.10,.006),mat('raya',(.85,.66,.12),.8))
    for x in(-5.2,3.9): tube([(x,2.3,0),(x,2.3,5.4)],.07,mat('poste',(.30,.24,.20),.85)); box((x,2.3,5.0),(1.2,.07,.07),mat('poste',(.30,.24,.20),.85))
    for d in(-.45,0,.45): tube([(-14,2.3,5.2),(-5.2+d*0,2.3,5.03),(-.6,2.3,4.72),(3.9,2.3,5.03),(12,2.3,5.1)],.010,mat('cable',(.02,.02,.02),.6))
    palma(-6.8,5.9,5.2,.5,4); palma(1.2,6.2,5.8,-.5,5); palma(6.6,6.0,5.0,.4,6)
def calle(tarde=False):
    casas()
    if not tarde: mundo((.50,.62,.80),.65); cielo([(0,(.72,.86,.95)),(.25,(.45,.72,.95)),(1,(.12,.36,.80))],y=34,e=1); sol((46,0,28),3.6,(1,.90,.74),3)
    else: mundo((.62,.40,.36),.5); cielo([(0,(1,.62,.30)),(.22,(.96,.45,.32)),(.6,(.50,.28,.46)),(1,(.18,.16,.38))],y=34,e=1); sol((64,0,38),3.0,(1,.58,.30),4)
def yipeta():
    Y=empty('yip'); bk=mat('carro',(.010,.010,.014),.12,coat=1,metal=.2); cr=mat('cromo',(.75,.75,.78),.12,metal=1); go=mat('gom',(.015,.015,.015),.85); inn=mat('asiento',(.42,.22,.10),.6); gl=mat('vidc',(.02,.03,.04),.05)
    box((0,0,.68),(3.9,1.62,.62),bk,Y,.10); box((1.35,0,1.02),(1.15,1.5,.16),bk,Y,.07); box((-.42,0,1.95),(2.40,1.42,.09),bk,Y,.04); box((-.42,0,1.895),(2.3,1.30,.02),mat('techo',(.30,.24,.20),.95),Y)
    for x,r in((.92,-24),(-.72,0),(-1.62,12)):
        for s in(1,-1): box((x,s*.70,1.45),(.085,.07,1.0),bk,Y,.015,(0,r,0))
    box((0,-.79,.97),(2.7,.05,.05),cr,Y,.01); box((-1.66,0,1.45),(.04,1.3,.72),gl,Y,0,(0,14,0))
    box((-.05,0,.98),(2.2,1.3,.03),inn,Y); 
    for x in(-1.0,): box((x-.20,-.33,1.16),(.16,.52,.52),inn,Y,.05,(0,-8,0)); box((x-.20,.33,1.16),(.16,.52,.52),inn,Y,.05,(0,-8,0))
    rs=[]
    for x in(1.22,-1.25):
        for s in(1,-1):
            W=empty('rue',(x,s*.76,.40),Y); rs.append(W)
            tube([(.30*math.cos(a),0,.30*math.sin(a)) for a in [i*math.pi/8 for i in range(16)]],.105,go,W,True); ell((0,0,0),(.26,.09,.26),mat('rinb',(.05,.05,.06),.3,metal=.8),W)
            for q in range(6): a=q*math.pi/3; tube([(.03*math.cos(a),s*.10,.03*math.sin(a)),(.24*math.cos(a),s*.09,.24*math.sin(a))],[.026,.018],cr,W)
    for s in(1,-1): box((1.93,s*.55,.80),(.06,.34,.14),mat('far',(1,.93,.78),emit=3),Y,.02); box((-1.95,s*.6,.85),(.05,.22,.22),mat('ftr',(.8,.02,.02),emit=1.5),Y,.02)
    box((1.95,0,.76),(.05,.66,.26),cr,Y,.02); box((1.92,0,.46),(.14,1.55,.14),cr,Y,.04)
    tube([(.75,-.80,1.08),(.80,-.98,1.12)],.018,bk,Y); box((.80,-1.0,1.17),(.07,.17,.15),bk,Y,.03)
    return Y,rs
def lluvia(n=520):
    import world; return world.rain(n)

def ventana():
    """Fachada de dos pisos con ventana iluminada. Devuelve luz(noche) y lluvia no incluida. Alfeizar en z=2.35, y=.35"""
    wa=ruido(mat('fach',(.80,.36,.30),.85),7,.12); tr=mat('blan',(.88,.84,.76),.7); wd=mat('mad',(.10,.30,.32),.6)
    for x,w in((-2.6,3.6),(2.6,3.6)): box((x,.6,2.6),(w,.25,5.2),wa)
    box((0,.6,1.17),(1.7,.25,2.34),wa); box((0,.6,4.5),(1.7,.25,1.4),wa); box((0,.42,2.33),(1.85,.40,.09),tr,bev=.015); box((0,.46,3.84),(1.85,.10,.12),tr)
    for s in(1,-1): box((s*.88,.46,3.08),(.10,.10,1.45),tr); h=box((s*1.26,.40,3.08),(.66,.05,1.42),wd,bev=.01); [box((s*1.26,.365,2.52+i*.125),(.54,.03,.07),wd,rot=(24,0,0)) for i in range(10)]
    box((0,3.2,3.1),(4,.1,3.4),mat('cuarto',(.62,.42,.26),.9)); box((-.7,3.1,3.45),(.5,.04,.62),mat('cuadro',(.20,.32,.45),.6))
    # enredadera
    ho=mat('hoja',(.03,.20,.08),.45); random.seed(4)
    for k in range(3): tube([(-.55+k*.5+.12*math.sin(z*2+k),.44,z) for z in(0,.6,1.2,1.8,2.3)],[.03,.028,.024,.02,.012],mat('tronco',(.20,.11,.06),.9))
    for i in range(150): z=random.uniform(.05,2.2); x=random.uniform(-.85,.85); ell((x,.42+random.uniform(-.05,.02),z),(.062,.018,.045),ho,rot=(random.uniform(-30,30),random.uniform(-60,60),0),seg=8)
    box((0,-3,-.05),(14,8,.1),mat('gr',(.05,.16,.05),.95)); c1=cielo([(0,(.10,.12,.30)),(.4,(.04,.06,.20)),(1,(.01,.02,.09))],y=20,e=1); c1.location.z=0
    mundo((.10,.13,.32),.8); wbg=[n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND'][0]
    a=area((0,1.7,4.3),(0,1.2,2.9),1.0,55,(1,.72,.40)); l=area((-2.4,-3.6,4.4),(0,.3,2.4),1.4,120,(.45,.58,1)); f=area((2.0,-3.0,2.6),(0,.3,2.5),1.6,55,(1,.74,.52))
    def luz(noche=True):
        a.data.energy=55 if noche else 25; l.data.energy=120 if noche else 330; l.data.color=(.45,.58,1) if noche else (1,.90,.74); f.data.energy=55 if noche else 90; wbg.inputs[0].default_value=(.10,.13,.32,1) if noche else (.62,.72,.88,1); wbg.inputs[1].default_value=.8 if noche else 1.0
    return luz
def buzon(x=0,y=0):
    B=empty('buz',(x,y,0)); am=mat('buzm',(.86,.52,.03),.4,coat=.4); tube([(0,0,0),(0,0,.80)],.045,mat('poste',(.30,.24,.20),.85),B); box((0,0,1.05),(.46,.36,.50),am,B,.05); ell((0,0,1.30),(.23,.18,.10),am,B); box((0,-.185,1.17),(.30,.02,.035),mat('ran',(.01,.01,.01),.8),B); box((0,-.187,.98),(.26,.01,.12),mat('blan',(.88,.84,.76),.7),B); return B
def sobre(nombre='Lucía',w=.22,h=.145):
    S=empty('sobre'); p=mat('papsob',(.90,.83,.68),.75); box((0,0,0),(w,h,.006),p,S,.002); li=mat('linsob',(.62,.53,.38),.8)
    for s in(1,-1): tube([(s*w*.48,h*.47,-.0036),(0,-h*.06,-.0044)],.0012,li,S)
    texto(nombre,.058,mat('tinta',(.02,.05,.28),.5),(0,-.005,.0036),(0,0,0),.0004,PAC,S); box((w*.37,h*.27,.0036),(.032,.038,.001),mat('sello2',(.62,.06,.06),.7),S)
    ell((0,-h*.08,-.0055),(.016,.016,.004),mat('lacre',(.55,.02,.03),.35),S,seg=14); return S
