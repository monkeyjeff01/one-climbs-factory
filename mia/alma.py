def espectro(C,f=1.0):
    """vuelve al personaje de luz translucida; devuelve ver(0-1)"""
    V=[]; hecho={}
    def g(m):
        if m.name in hecho: return hecho[m.name]
        b=m.node_tree.nodes.get('Principled BSDF'); c=b.inputs['Base Color'].default_value[:3] if b else (.5,)*3
        ojo=any(q in m.name.lower() for q in('iris','ojo','eye','pup','blanco','brow','lag')) ; l=min(1,(c[0]*.35+c[1]*.5+c[2]*.15)*1.5); tin=(.10+.62*l,.26+.68*l,.55+.45*l)
        n=bpy.data.materials.new('alma_'+m.name); n.use_nodes=True; nt=n.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
        o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); em.inputs[0].default_value=(*tin,1); em.inputs[1].default_value=.85*f
        lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42; a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L(lw.outputs['Facing'],a.inputs[0]); a.inputs[1].default_value=.62; a.inputs[2].default_value=.34 if not ojo else .8
        v=N('ShaderNodeMath'); v.operation='MULTIPLY'; v.use_clamp=True; L(a.outputs[0],v.inputs[0]); v.inputs[1].default_value=1; L(v.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); V.append(v); hecho[m.name]=n; return n
    def rec(o):
        for q in o.children:
            if q.type in('MESH','CURVE'):
                for i in range(len(q.data.materials)):
                    if q.data.materials[i] and not q.data.materials[i].name.startswith('alma_'): q.data.materials[i]=g(q.data.materials[i])
            rec(q)
    rec(C['root'])
    def ver(k):
        for v in V: v.inputs[1].default_value=k
    return ver
