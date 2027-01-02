exec(open(D+'comun.py').read()); exec(open(D+'alma.py').read()); S.cycles.transparent_max_bounces=10
sets.colmado(True); rn=sets.lluvia(620); rn.location=(0,1.2,-1.3); lag=lagrima(NE); laa=lagrima(AL); mojado(NE); ver=espectro(AL,1.25); sets.bombillitos((-3.0,.9,3.05),(3.0,.9,3.05),19,.45,e=9)
for o in AL['skinhead'].parent.children:
    if o.data and o.data.materials and 'lagr' in o.data.materials[0].name: o.data.materials[0]=mat('lagA',(.75,.93,1),.1,emit=3.5)
def port(p,t,k,v):
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.data.energy*=.45
    [setattr(n.inputs[1],'default_value',.28) for n in S.world.node_tree.nodes if n.type=='BACKGROUND']
    pie(NE,-.13,-2.66,8); pie(AL,.30,-2.50,-34); lag(.85); laa(.8); cara(NE,'dolor',0,look=(0,-1),head=(0,7,2)); cara(AL,'dolor',0,look=(-2,2),head=(4,-12,-4),blink=.35); brazos(AL,{-1:((-70,-10,0),(-40,0,30),(0,0,0)),1:BAJ[1]})
    AL['arm-1'][0].scale=(.01,)*3
    l=(-.1,-2.75,1.62); area((-.8,-4.3,2.4),l,.6,58,(1,.82,.64)); area((1.35,-2.9,1.9),l,.5,46,(.25,.50,1)); area((-1.4,-2.4,1.8),l,.5,55,(1,.12,.12)); area((.0,-1.5,2.7),l,.5,26,(.5,.65,1)); cam((.03,-4.38,1.64),(.03,-2.7,1.655),54,5)
FN=dict(port=port)
