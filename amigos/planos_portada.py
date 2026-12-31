exec(open(D+'comun.py').read())
sets.colmado(True); rn=sets.lluvia(620); rn.location=(0,.9,-1.3); lag=lagrima(RP); gm=mat('gota',(.55,.72,.95),.03,coat=1); random.seed(2); pr=chars.Proj(RP['skinhead'])
for i in range(22): x=random.choice((-1,1))*random.uniform(.04,.115); z=random.choice((random.uniform(.075,.115),random.uniform(-.12,-.05))); ell(pr(x,z,.001),(.0045,.003,.008),gm,RP['skinhead'].parent,seg=8)
U_.mesa_pl(.05,.15); [U_.silla_pl(x,y,rz,c,'p%d'%i) for i,(x,y,rz,c) in enumerate(((-.75,.25,60,(.85,.83,.78)),(.85,.25,-60,(.75,.05,.04)),(.05,.75,0,(.10,.24,.55))))]; U_.botella().location=(.05,.15,.722); sets.bombillitos((-3.0,.9,3.05),(3.0,.9,3.05),19,.45,e=9)
def port(p,t,k,v):
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.data.energy*=.55
    [setattr(n.inputs[1],'default_value',.30) for n in S.world.node_tree.nodes if n.type=='BACKGROUND']
    para(RP,-.155,-2.66,6); quieto(RP); brazos(RP,{1:((-20,20,0),(-70,0,-10),(0,0,0)),-1:BAJ[-1]}); lag(.72); cara(RP,'dolor',0,look=(-1,0),head=(2,9,2))
    DG.sentado(CW,.20,-2.84,-8); CW['root'].location.z=.80; DG.cara_p(CW,triste=.9,look=(1,2),head=(-2,-9,2))
    l=(.02,-2.75,1.55); area((-.7,-4.3,2.3),l,.6,62,(1,.82,.62)); area((1.35,-2.5,1.8),l,.5,42,(.25,.45,1)); area((-1.35,-2.3,1.8),l,.5,48,(1,.16,.14)); area((.1,-1.5,2.6),l,.5,26,(.5,.65,1)); cam((.055,-4.36,1.53),(.05,-2.7,1.525),59,5)
FN=dict(port=port)
