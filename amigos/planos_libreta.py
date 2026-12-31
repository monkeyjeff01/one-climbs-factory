exec(open(D+'comun.py').read())
sets.mundo((.03,.03,.05)); wood=sets.ruido(mat('mesa',(.24,.11,.05),.45),5,.15); box((0,0,-.05),(3,2,.1),wood)
NO=['Compadre','Rafelito','Papo','Yohan','Chepe','Wilkin','El Flaco','Moreno','Luisito','Danny','Kiko','Ramoncito','Nelson','Tony','Juancho','El Primo']
L,ry,ps=U_.libreta(NO); M=mano_libre(mat('skinJ',(.36,.155,.07),.42,.12),None,.043); pen=empty('pen'); tube([(0,0,0),(0,0,.022)],[.0008,.0052],mat('punta',(.75,.55,.30),.6),pen); tube([(0,0,.022),(0,0,.20)],.0056,mat('lapiz',(.70,.03,.03),.4),pen)
c=U_.celular('SIN RESPUESTA'); c.location=(.265,.10,.010); c.rotation_euler=(R(-90),0,R(-14))
area((-.55,.35,.75),(0,0,0),.30,9,(1,.66,.34)); area((.6,-.6,.9),(0,0,0),.8,3.6,(.45,.55,1))
def d04(p,t,k,v):
    f=mix(1.2,13.4,ss(t/3.4)*.35+.65*t/3.58); i=min(15,int(f)); g=f-i; x,y=ps[i]
    for j,o in enumerate(ry): o.hide_render=j>i or(j==i and g<.05); o.data.bevel_factor_end=1 if j<i else max(.02,min(1,g*1.5))
    e=min(1,g*1.5); q=Vector((x-.062+.124*e,y,.0205+.018*max(0,g-.7)/.3)); pen.location=q; d=Vector((.22,-.42,.86)).normalized(); pen.rotation_mode='QUATERNION'; pen.rotation_quaternion=d.to_track_quat('Z','Y'); apunta(M,q+Vector((.045,-.150,.058)),Vector((-.22,.86,-.30))); M.rotation_quaternion=M.rotation_quaternion@Euler((0,0,R(-35))).to_quaternion(); cam((.02,-.46+.03*k,.98-.06*k),(.03,.01,.0),50,6)
FN=dict(d04=d04)
