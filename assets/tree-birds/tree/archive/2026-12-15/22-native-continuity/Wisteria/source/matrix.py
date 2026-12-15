"""Read the original native key curves. Follow one leaflet by its own first,
middle and distal cross-sections, even while the shoot is moving."""
def field(item,path,f,prop):
    a=item.animation_data.action if item.animation_data else None
    return [c.evaluate(f) if a and(c:=a.fcurves.find(path,index=j))else x for j,x in enumerate(prop)]
def world(item,f):
    loc=V(field(item,'location',f,item.location));sc=V(field(item,'scale',f,item.scale))
    if item.rotation_mode=='QUATERNION':q=Quaternion(field(item,'rotation_quaternion',f,item.rotation_quaternion)).normalized()
    else:q=Euler(field(item,'rotation_euler',f,item.rotation_euler),item.rotation_mode).to_quaternion()
    frame=Matrix.LocRotScale(loc,q,sc)
    return world(item.parent,f)@item.matrix_parent_inverse@frame if item.parent else frame
