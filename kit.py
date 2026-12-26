# Shared Blender helpers for the product ads
import bpy,sys,os,math,random
from mathutils import Vector
import numpy as np
W,H,FPS=576,1024,24
def reset(samples=24,exposure=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles
    c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.08
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='FAST'
    c.max_bounces=8;c.diffuse_bounces=1;c.glossy_bounces=4;c.transmission_bounces=8;c.transparent_max_bounces=6
    c.caustics_reflective=c.caustics_refractive=False;c.sample_clamp_indirect=4
    s.render.use_persistent_data=True;s.render.fps=FPS
    s.render.resolution_x,s.render.resolution_y=W,H
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=exposure
    s.world=bpy.data.worlds.new('w');world((0,0,0),0);return s
def world(col,st):
    w=bpy.context.scene.world;w.use_nodes=True;b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=st
    o=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld');w.node_tree.links.new(b.outputs[0],o.inputs[0])
def mat(n,col=(.8,.8,.8),rough=.4,metal=0,trans=0,ior=1.45,emit=0,coat=0,bump=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];i=b.inputs
    i['Base Color'].default_value=(*col,1);i['Roughness'].default_value=rough;i['Metallic'].default_value=metal
    i['Transmission Weight'].default_value=trans;i['IOR'].default_value=ior;i['Coat Weight'].default_value=coat
    if emit:i['Emission Color'].default_value=(*col,1);i['Emission Strength'].default_value=emit
    if bump:
        nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=bump[0];nz.inputs['Detail'].default_value=3
        tc=t.nodes.new('ShaderNodeTexCoord');bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump[1];bp.inputs['Distance'].default_value=.05
        t.links.new(tc.outputs['Object'],nz.inputs['Vector']);t.links.new(nz.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],i['Normal'])
    return m
def fin(o,m=None,smooth=True,name=None):
    if m:o.data.materials.clear();o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    if name:o.name=name
    return o
def box(size,loc,m,bev=.02,seg=4,rot=(0,0,0),name=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object
    o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='NONE';b.harden_normals=False
        bpy.ops.object.modifier_apply(modifier='b')
        o.modifiers.new('n','WEIGHTED_NORMAL')
    return fin(o,m,bool(bev),name)
def cyl(r,h,loc,m,bev=.01,v=64,rot=(0,0,0),name=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=v);o=bpy.context.object
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.angle_limit=.9
    o.modifiers.new('n','WEIGHTED_NORMAL');return fin(o,m,True,name)
def look(o,tgt):o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,tgt,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=power;l.color=col
    o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;look(o,tgt);return o
def camera():
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o;c.sensor_fit='VERTICAL';c.sensor_height=24;return o
def aim(o,loc,tgt,lens,f=0,focus=None):
    o.location=loc;look(o,tgt);o.data.lens=lens;d=o.data.dof;d.use_dof=f>0
    if f:d.aperture_fstop=f;d.focus_distance=(Vector(focus or tgt)-Vector(loc)).length
def mesh(name,v,f,m):
    o=bpy.data.objects.get(name)
    if not o:
        o=bpy.data.objects.new(name,bpy.data.meshes.new(name));bpy.context.collection.objects.link(o)
    me=o.data;me.clear_geometry()
    if len(v):
        me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,'f').ravel())
        n=len(f);k=len(f[0]);me.loops.add(n*k);me.loops.foreach_set('vertex_index',np.asarray(f,'i').ravel())
        me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype='i')*k);me.update(calc_edges=True)
        me.polygons.foreach_set('use_smooth',np.ones(n,bool))
    if not me.materials:me.materials.append(m)
    return o
def ease(x):x=min(1,max(0,x));return x*x*(3-2*x)
def mix(a,b,t):return tuple(p+(q-p)*t for p,q in zip(a,b))
def run(frame_fn,total,out,half=()):
    """args: 'still 10 100 ..' for small tests, or 'all [i n]' to render every n-th frame from i; picks up where it stopped"""
    s=bpy.context.scene;os.makedirs(out,exist_ok=True);a=sys.argv[1:]
    if a[0]=='still':
        s.render.resolution_percentage=int(os.environ.get('P','50'));fr=[int(x) for x in a[1:]];p='t'
    else:
        i,n=(int(a[1]),int(a[2])) if len(a)>2 else (0,1);fr=range(i,total,n);p='f'
    import time
    for f in fr:
        fn=f"{out}/{p}{f:04d}.jpg"
        if p=='f' and (os.path.exists(fn) or (f%2 and any(a<=f<b for a,b in half))):continue
        t=time.time();frame_fn(f);s.render.filepath=fn+'.tmp.jpg';bpy.ops.render.render(write_still=True);os.replace(fn+'.tmp.jpg',fn);print(f"FRAME {f} {time.time()-t:.1f}s",flush=True)
