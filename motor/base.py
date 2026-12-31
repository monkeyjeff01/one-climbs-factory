# Escena de Blender lista para renderizar. PROY = carpeta del proyecto (cwd).
import sys,os,time; MOTOR=os.path.dirname(os.path.abspath(__file__)); PROY=os.getcwd(); sys.path[:0]=[MOTOR,PROY]
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import chars,world
S=bpy.context.scene; cd=bpy.data.cameras.new('c'); camo=link(bpy.data.objects.new('c',cd)); S.camera=camo
def ajusta(muestras,ancho,alto):
    S.render.engine='CYCLES'; c=S.cycles; c.samples=muestras; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=False
    c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=2; c.sample_clamp_indirect=3; c.caustics_reflective=c.caustics_refractive=False
    S.render.resolution_x=ancho; S.render.resolution_y=alto; S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Punchy'; S.view_settings.exposure=.35
def shot(loc,to,lens,fs=None):
    camo.location=loc; camo.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cd.lens=lens; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.dof.use_dof=bool(fs)
    if fs: cd.dof.focus_distance=(Vector(to)-Vector(loc)).length; cd.dof.aperture_fstop=fs
def render(p): S.render.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); print(p,round(time.time()-t,1),flush=True)
