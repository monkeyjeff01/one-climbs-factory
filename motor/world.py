from lib import *
def area(loc,to,size,power,col):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col
    o=link(bpy.data.objects.new('a',l)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def rain(n=420):
    m=mat('rain',(.65,.75,1),emit=.55); random.seed(1); vs=[];fs=[]
    for i in range(n):
        x,y,z=random.uniform(-3.5,3.5),random.uniform(-2.2,2),random.uniform(0,6); w=.0022; l=random.uniform(.12,.26)
        for dz in(0,6): k=len(vs); vs+=[(x-w,y,z+dz),(x+w,y,z+dz),(x+w+.02,y,z+l+dz),(x-w+.02,y,z+l+dz)]; fs.append((k,k+1,k+2,k+3))
    me=bpy.data.meshes.new('r'); me.from_pydata(vs,[],fs); return link(bpy.data.objects.new('rain',me),None,m)
