from lib import *
from world import area
def motel():
    wall=mat('wall',(.62,.30,.24),.85); base=mat('base',(.12,.20,.24),.8); trim=mat('trimw',(.80,.70,.56),.6); door=mat('door',(.02,.34,.36),.45,coat=.3)
    warm=mat('warm',(1,.55,.18),emit=5); roof=mat('roof',(.25,.07,.04),.8); rail=mat('rail',(.03,.06,.08),.4)
    box((0,3.6,2.9),(13,.3,5.8),wall); box((0,3.42,.45),(13,.06,.9),base)
    box((0,2.9,2.75),(13,1.5,.16),trim); box((0,2.9,5.6),(13.4,1.8,.16),roof)
    for x in(-5.2,-2.6,0,2.6,5.2):
        box((x-1.3,2.25,2.75),(.16,.16,5.5),trim,bev=.02)
        for z in(0,2.83):
            box((x-.45,3.42,z+1.05),(1.0,.08,2.1),trim); box((x-.45,3.37,z+1.03),(.84,.07,1.96),door,bev=.02)
            for q in(.55,1.4): box((x-.45,3.32,z+q),(.6,.04,.62),door,bev=.03)
            ell((x-.14,3.29,z+1.0),.035,mat('brass',(.75,.45,.12),.25,metal=1))
            box((x+.62,3.42,z+1.35),(.92,.08,1.12),trim)
            on=(x,z) in((-2.6,0),(2.6,2.83),(0,0),(-5.2,2.83)); box((x+.62,3.37,z+1.35),(.78,.05,.98),warm if on else mat('off',(.02,.035,.06),.15))
            box((x+.62,3.33,z+1.35),(.04,.04,1),trim); box((x+.62,3.33,z+1.35),(.8,.04,.04),trim)
            ell((x-.45,3.2,z+2.3),.07,mat('bulb',(1,.62,.25),emit=22))
    for i in range(88): box((-6.4+i*.147,2.18,3.3),(.022,.022,.95),rail)
    box((0,2.18,3.78),(13,.06,.06),rail)
    # suelo mojado
    g=mat('ground',(.055,.05,.065),.4); nt=g.node_tree; b=nt.nodes['Principled BSDF']
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1.1; n.inputs['Detail'].default_value=3
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.44; r.color_ramp.elements[0].color=(.03,)*3+(1,); r.color_ramp.elements[1].position=.60; r.color_ramp.elements[1].color=(.42,)*3+(1,)
    nt.links.new(n.outputs['Fac'],r.inputs['Fac']); nt.links.new(r.outputs['Color'],b.inputs['Roughness'])
    box((0,0,-.05),(60,60,.1),g); box((0,2.85,.05),(13,1.6,.12),mat('acera',(.30,.24,.22),.55),bev=.02)
    # neon
    f=bpy.data.curves.new('n','FONT'); f.body='MOTEL'; f.size=.95; f.extrude=.02; f.bevel_depth=.012; f.align_x='CENTER'; f.space_character=1.12
    o=link(bpy.data.objects.new('n',f),None,mat('neon',(1,.06,.35),emit=9)); o.location=(0,1.98,4.42); o.rotation_euler=(R(90),0,0)
    box((0,2.1,4.75),(4.1,.12,1.25),mat('signb',(.03,.05,.12),.5),bev=.05)
    for a in(4.13,5.37): tube([(-1.95,2.0,a),(1.95,2.0,a)],.022,mat('neon2',(.05,.8,.9),emit=7))
    area((0,1.2,4.6),(0,-3,.8),2.5,170,(1,.12,.45))
    # palmas
    for x,y,h in((-3.6,.9,4.3),(3.9,1.2,5.0)):
        tube([(x,y,0),(x+.15,y,h*.5),(x+.45,y,h)],[.15,.11,.08],mat('tronco',(.17,.09,.05),.9)); random.seed(int(h*10))
        for i in range(13):
            a=i*2*math.pi/13; d=Vector((math.cos(a),math.sin(a),0)); c=Vector((x+.45,y,h)); L=1.5
            sp=[c+d*L*t+Vector((0,0,.45*math.sin(t*2.2)-1.05*t*t)) for t in(0,.25,.5,.75,1)]; pm=mat('palma',(.02,.16,.07),.45); tube(sp,[.025,.02,.016,.01,.004],pm)
            sd=Vector((-d.y,d.x,0)); vs=[];fs=[]
            for q in range(1,24):
                t=q/24; k=t*4; j=min(3,int(k)); p=sp[j].lerp(sp[j+1],k-j); l=.42*math.sin(math.pi*min(1,t*.85+.12))
                for s in(1,-1): n0=len(vs); vs+=[p,p+d*.05,p+sd*s*l+d*.16-Vector((0,0,l*.5))]; fs.append((n0,n0+1,n0+2))
            me=bpy.data.meshes.new('h'); me.from_pydata(vs,[],fs); link(bpy.data.objects.new('h',me),None,pm)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.035,.05,.14,1); bg.inputs[1].default_value=1.0
