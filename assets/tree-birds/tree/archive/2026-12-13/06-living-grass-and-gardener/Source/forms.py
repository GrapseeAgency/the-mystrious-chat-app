# Shared native mesh vocabulary. +X faces the tree. Every piece has vertex paint and physical material.
work=group('ACT I    Gardener',1);tools=group('ACT II    Garden tools',2);effects=group('ACT III    Litter · compost · droplets',3);tree=group('STUDY    Magnolia collar · removable',8)
def lin(rgb):
    if not isinstance(rgb,str):return rgb
    return np.array([((int(rgb[i:i+2],16)/255+.055)/1.055)**2.4 for i in range(0,6,2)])
def mat(name,rough,metal=0.,glow=0.,grain=0):
    m=D.materials.new('Care · '+name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    co=nt.nodes.new('ShaderNodeVertexColor');co.layer_name='Pigment';co.location=(-600,270);nt.links.new(co.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if glow:
        nt.links.new(co.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=glow
    if grain:
        t=nt.nodes.new('ShaderNodeTexNoise');t.location=(-650,-180);t.inputs[2].default_value=grain;t.inputs['Detail'].default_value=2.2
        b=nt.nodes.new('ShaderNodeBump');b.location=(-280,-135);b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.002
        nt.links.new(t.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],bs.inputs['Normal'])
    return m
fabric=mat('Cotton · canvas',.81,grain=72);hideMat=mat('Leather',.59,grain=41);skin=mat('Skin',.64,grain=95)
metal=mat('Galvanised steel',.26,.71);paint=mat('Enamel',.3,.3);straw=mat('Woven palm',.71,grain=51);rubber=mat('Rubber',.62)
aqueous=mat('Sunlit drops',.12,.17,.37);leafmat=mat('Fallen leaves',.71,grain=39);ceramic=mat('Earthenware',.74)
class Form:
    def __init__(self):self.verts=[];self.col=[];self.fs=[];self.mats=[];self.slots=[]
    def v(self,p,c):
        self.verts.append(tuple(p));self.col.append(lin(c));return len(self.verts)-1
    def mat(self,m):
        if m not in self.mats:self.mats.append(m)
        self.mi=self.mats.index(m)
    def face(self,*f):self.fs.append(tuple(f));self.slots.append(self.mi)
    def ring(self,old,row):
        for j in range(len(old)):self.face(old[j-1],old[j],row[j],row[j-1])
    def loft(self,sections,c,m=fabric,n=16,wave=.0,capped=True):
        self.mat(m);prev=None;c=lin(c)
        for j,(x,y,z,rx,ry,*a) in enumerate(sections):
            row=[]
            for k in range(n):
                phi=k*tau/n;d=1+wave*(.56*sin(5*phi+j*.77)+.43*cos(7*phi-j*1.67))
                row.append(self.v((x+rx*cos(phi)*d,y+ry*sin(phi)*d,z+(a[0]*cos(phi) if a else 0)),c*(1+.048*cos(phi*3-j*.22))))
            if prev is not None:self.ring(prev,row)
            elif capped:self.face(*row[::-1])
            prev=row
        if capped:self.face(*prev)
    def orb(self,p,size,c,m=fabric,n=12,rows=8):
        x,y,z=p
        if isinstance(size,(int,float)):size=(size,)*3
        rx,ry,rz=size
        self.loft([(x,y,z+rz*sin(phi),rx*cos(phi),ry*cos(phi)) for phi in np.linspace(-1.544,1.544,rows+1)],c,m,n)
    def path(self,pts,r,c,m=fabric,n=9):
        pts=list(map(V,pts));self.mat(m);prev=None;u=None
        for j,p in enumerate(pts):
            d=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
            if u is None:u=d.orthogonal().normalized()
            v=d.cross(u).normalized();u=v.cross(d).normalized()
            q=r[j] if isinstance(r,(list,tuple)) else r
            row=[self.v(p+(u*cos(i*tau/n)+v*sin(i*tau/n))*q,c) for i in range(n)]
            if prev is not None:self.ring(prev,row)
            else:self.face(*row[::-1])
            prev=row
        self.face(*prev)
    def rim(self,p,r,w,c,m=metal,axis='Z',ry=None,ex=0):
        x,y,z=p;pts=[]
        for i in range(41):
            a=i*tau/40;u,v=cos(a)*r,sin(a)*(ry or r)
            pts.append((x+u,y+v,z+ex*sin(a*2))if axis=='Z' else (x+u,y,z+v))
        self.path(pts,w,c,m,6)
    def box(self,p,size,c,m=paint,rad=.009):
        x,y,z=p;rx,ry,rz=np.array(size)*.5;k=min(rx*.6,ry*.6,rz*.6,rad)
        self.mat(m);prev=None
        for h,b in [(-rz,k),(-rz+k*.27,.28*k),(-rz+k,0),(rz-k,0),(rz-.27*k,.28*k),(rz,k)]:
            row=[]
            for sx,sy,start in [(1,1,0),(-1,1,.5),(-1,-1,1),(1,-1,1.5)]:
                for j in range(4):
                    a=pi*(start+j/6)
                    row.append(self.v((x+sx*(rx-k)+(k-.985*b)*cos(a),y+sy*(ry-k)+(k-.985*b)*sin(a),z+h),c))
            if prev:self.ring(prev,row)
            else:self.face(*row[::-1])
            prev=row
        self.face(*prev)
    def bake(self,name,col,parent=None):
        m=D.meshes.new(name);m.from_pydata(self.verts,[],self.fs)
        for ma in self.mats:m.materials.append(ma)
        colors=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        a=np.ones((len(self.col),4),'f');a[:,:3]=self.col;colors.data.foreach_set('color',a.ravel())
        m.polygons.foreach_set('material_index',np.asarray(self.slots,'i'));m.polygons.foreach_set('use_smooth',np.ones(len(self.fs),'?'))
        m.update();o=D.objects.new(name,m);col.objects.link(o);o.parent=parent
        return o
def pose(o,f,loc=None,rot=None,scale=None):
    if loc is not None:key(o,'location',f,loc)
    if rot is not None:
        if isinstance(rot,Q):
            o.rotation_mode='QUATERNION';key(o,'rotation_quaternion',f,rot)
        else:key(o,'rotation_euler',f,rot)
    if scale is not None:key(o,'scale',f,(scale,)*3 if isinstance(scale,(float,int))else scale)
def shape(o,name,data):
    if not o.data.shape_keys:o.shape_key_add(name='Rest')
    b=o.shape_key_add(name=name);b.data.foreach_set('co',np.asarray(data,'f').ravel());return b
