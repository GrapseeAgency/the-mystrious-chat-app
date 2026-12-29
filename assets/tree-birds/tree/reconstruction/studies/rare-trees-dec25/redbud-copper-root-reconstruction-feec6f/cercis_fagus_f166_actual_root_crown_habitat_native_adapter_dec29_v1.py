"""Prospective additive native groundcover from already proved exact f166
source arrays. Existing original wood/crown/terrain and original grass artist
materials are never replaced. No bpy at import and no animation claim.
"""
import numpy as np
def arrays(d,species,lin):
    V=d['blade_xyz'];n=len(V);assert V.shape==(n,7,3) and d['blade_material'].shape==(n,) and d['blade_material'].max()<4
    base,mid,tip=('3c4c32','657748','909b65') if species=='rising-sun-redbud' else ('3c4a35','64724a','8d986b')
    colors=np.tile(np.asarray([lin(x) for x in (base,base,mid,mid,mid,mid,tip)],dtype='<f4'),(n,1))
    faces=[]
    for i in range(n):
        k=i*7;faces.extend(((k,k+1,k+2,k+3),(k+3,k+2,k+4,k+5),(k+5,k+4,k+6)))
    return V.reshape(-1,3),faces,np.repeat(d['blade_material'],3).astype('<i4'),colors
def append(bpy,collection,d,species,bp):
    V,F,M,C=arrays(d,species,bp.lin);name='Actual f166 source rooted near-field habitat'
    if name in bpy.data.objects:raise RuntimeError('fresh additive habitat only')
    mats=[bp.tint_material('Actual habitat Grass blades / '+str(i),c,.86,.009,.08) for i,c in enumerate(('394d30','55683d','687a49','869057'))]
    m=bpy.data.meshes.new(name+' Mesh');m.from_pydata(V.tolist(),[],F);m.update()
    for mat in mats:m.materials.append(mat)
    m.polygons.foreach_set('material_index',M);m.polygons.foreach_set('use_smooth',np.ones(len(F),bool));attr=m.color_attributes.new('Body tint',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',C.reshape(-1));o=bpy.data.objects.new(name,m);collection.objects.link(o)
    return o
