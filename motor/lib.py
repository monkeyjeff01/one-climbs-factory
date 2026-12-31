import bpy, math, random
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
R=math.radians
def mat(n,c,rough=.5,sss=0,emit=0,metal=0,coat=0,trans=0):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; c=(*c,1)
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss
        b.inputs['Subsurface Radius'].default_value=(.03,.012,.007); b.inputs['Subsurface Scale'].default_value=1
    if emit:
        b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    return m
def link(o,parent=None,m=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    if m: o.data.materials.clear(); o.data.materials.append(m)
    return o
def empty(n,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(n,None); o.location=loc; return link(o,parent)
import bmesh
def ell(loc,s,m=None,parent=None,rot=(0,0,0),seg=32,keep=None):
    if not hasattr(s,'__len__'): s=(s,s,s)
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1)
    if keep: bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(v.co)],context='VERTS')
    M=Matrix.Translation(loc)@Euler([R(a) for a in rot]).to_matrix().to_4x4()@Matrix.Diagonal((*s,1))
    bm.transform(M)
    me=bpy.data.meshes.new('e'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    return link(bpy.data.objects.new('e',me),parent,m)
def tube(pts,rad,m=None,parent=None,cyc=False,res=6,flat=None):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=4; cu.use_fill_caps=True; cu.resolution_u=res
    s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyc
    for i,(b,p) in enumerate(zip(s.bezier_points,pts)):
        b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
        b.radius=rad[i] if hasattr(rad,'__len__') else rad
    o=link(bpy.data.objects.new('t',cu),parent,m); return o
def tomesh(o):
    if o.type=='MESH': return o
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    n=bpy.data.objects.new('m',me); bpy.data.objects.remove(o); return link(n)
def blend(objs,voxel,smooth,m,parent=None,loc=(0,0,0)):
    bpy.context.view_layer.update()
    bm=bmesh.new()
    for o in objs:
        o=tomesh(o); bm.from_mesh(o.data); bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new('b',me))
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel; r.use_smooth_shade=True
    if smooth: s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    o=tomesh2(o); o.location=loc
    for p in o.data.polygons: p.use_smooth=True
    return link(o,parent,m)
def tomesh2(o):
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o); return link(bpy.data.objects.new('b',me))
def box(loc,s,m,parent=None,bev=.0,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); me=bpy.data.meshes.new('x'); bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new('x',me),parent,m); o.location=loc; o.scale=s; o.rotation_euler=[R(a) for a in rot]
    me.transform(Matrix.Diagonal((*s,1))); o.scale=(1,1,1)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
class Proj:
    def __init__(s,o): 
        me=o.data; s.t=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
    def __call__(s,x,z,off=0):
        h=s.t.ray_cast(Vector((x,-2,z)),Vector((0,1,0)))
        return Vector((x,(h[0].y if h[0] else -.1)-off,z))
