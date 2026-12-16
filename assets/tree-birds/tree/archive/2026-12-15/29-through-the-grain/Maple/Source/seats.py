"""Keep each first lateral on its own living, wind-deformed parent cross-section."""
from first_green_utils import *
NS='Maple | The Same Fork · '
PIV='same_fork_source_seat';DST='same_fork_fixed_seat';GROW='same_fork_live_fraction'

class Nodes:
    def __init__(self,g):
        self.g=g;self.i=0
    def node(self,kind,label):
        i=self.i;self.i+=1
        return new(self.g,kind,label,190*(i//6)-1600,1250-(i%6)*246)
    def put(self,n,k,v):attach(self.g,n,k,v)
    def m(self,op,a,b,name):
        n=self.node('ShaderNodeMath',name);n.operation=op;self.put(n,0,a);self.put(n,1,b)
        return n.outputs[0]
    def v(self,op,a,b,name):
        n=self.node('ShaderNodeVectorMath',name);n.operation=op;self.put(n,0,a);self.put(n,'Scale'if op=='SCALE'else 1,b)
        return n.outputs['Value'] if op in ('DOT_PRODUCT','DISTANCE','LENGTH') else n.outputs['Vector']
    def add(self,a,b,n):return self.v('ADD',a,b,n)
    def sub(self,a,b,n):return self.v('SUBTRACT',a,b,n)
    def mul(self,a,b,n):return self.v('SCALE',a,b,n)
    def dot(self,a,b,n):return self.v('DOT_PRODUCT',a,b,n)
    def unit(self,a,n):return self.v('NORMALIZE',a,None,n)
    def dist(self,a,b,n):return self.v('DISTANCE',a,b,n)
    def mix(self,a,b,t,n):return self.add(a,self.mul(self.sub(b,a,n+' delta'),t,n+' weight'),n)
    def sample(self,g,index,field,kind,label):
        n=self.node('GeometryNodeSampleIndex',label);n.data_type=kind;n.domain='POINT'
        for k,v in (('Geometry',g),('Index',index),('Value',field)):self.put(n,k,v)
        return n.outputs[0]
    def spot(self,g,i,label):return self.sample(g,i,self.p,'FLOAT_VECTOR',label)
    def ring(self,g,i,label):
        w=[]
        for j in (0,4,8,12):w.append(self.spot(g,i*16+j,label+' quarter '+str(j)))
        return self.mul(self.add(self.add(w[0],w[1],label+' first half'),self.add(w[2],w[3],label+' second half'),label+' total'),.25,label)
    def info(self,ob,mode,label):
        n=self.node('GeometryNodeObjectInfo',label);n.transform_space=mode;self.put(n,'Object',ob);return n.outputs
    def att(self,tag,kind):
        n=self.node('GeometryNodeInputNamedAttribute',tag);n.data_type=kind;n.inputs['Name'].default_value=tag
        return n.outputs['Attribute']
    def st(self,geo,tag,v,kind):
        n=self.node('GeometryNodeStoreNamedAttribute',tag);n.domain='POINT';n.data_type=kind
        for k,o in (('Geometry',geo),('Name',tag),('Value',v)):self.put(n,k,o)
        return n.outputs['Geometry']
    def clock(self):return self.node('GeometryNodeInputSceneTime','Original native calendar').outputs['Frame']
    def ramp(self,a,lo,hi,begin,end,n):
        k=self.node('ShaderNodeMapRange',n);k.clamp=True;k.interpolation_type='SMOOTHSTEP'
        for j,o in enumerate((a,lo,hi,begin,end)):self.put(k,j,o)
        return k.outputs[0]
    def point(self):self.p=self.node('GeometryNodeInputPosition','Current wind-shaped point').outputs['Position'];return self.p
    def set(self,geo,q):
        n=self.node('GeometryNodeSetPosition','Keep the original tissues');self.put(n,'Geometry',geo);self.put(n,'Position',q);return n.outputs['Geometry']
    def rotate(self,p,r,n):
        x=self.node('FunctionNodeRotateVector',n);self.put(x,'Rotation',r);self.put(x,'Vector',p);return x.outputs['Vector']

def mod(o,label):
    g,a,b=group(NS+label,[('Original mesh','Geometry')],[('Living tissue','Geometry')],-1910,1590)
    g.is_modifier=True
    o.modifiers.new(NS+label, 'NODES').node_group=g
    k=Nodes(g);k.point();return k,a.outputs[0],b

def fixed_origin(child,parent,ring,birth,full,leaves):
    n,geo,out=mod(child,'Same living node of '+child.name.split()[-1][:7])
    parent_geometry=n.info(parent,'RELATIVE','The original parent in the same clearing')['Geometry']
    seat=n.ring(parent_geometry,ring,'The same four parent cortex quadrants')
    pivot=n.ring(geo,0,'The inherited first lateral section')
    t=n.clock()
    fraction=n.ramp(t,birth,full,.24,1.,'Stretched from the bud, not dropped into place')
    # After the two independent old growth tracks agree, leave the exact signed pose unchanged.
    confidence=n.ramp(t,full,full+6,1.,0.,'Restore the original track after both agree')
    now=n.mix(pivot,seat,confidence,'Fixed anatomical seat')
    q=n.add(now,n.mul(n.sub(n.p,pivot,'Distance from inherited base'),fraction,'Older points do not float'),'Attached growing lateral')
    nex=n.set(geo,q)
    for tag,v,kind in ((PIV,pivot,'FLOAT_VECTOR'),(DST,now,'FLOAT_VECTOR'),(GROW,fraction,'FLOAT')):
        nex=n.st(nex,tag,v,kind)
    n.put(out,0,nex)
    for leaf in leaves:
        v,mesh,out1=mod(leaf,'Leaf follows the same fork '+leaf.name[-2:])
        ch=v.info(child,'ORIGINAL','World pitch of the same lateral')['Geometry']
        data={name:v.sample(ch,0,v.att(name,t0),t0,'Read the same fork '+name)for name,t0 in (
               (PIV,'FLOAT_VECTOR'),(DST,'FLOAT_VECTOR'),(GROW,'FLOAT'))}
        own=v.node('GeometryNodeSelfObject','This actual inherited leaf').outputs['Self Object']
        me=v.info(own,'ORIGINAL','Entire wind-shaped leaf local transform')
        w=v.add(v.rotate(v.v('MULTIPLY',v.p,me['Scale'],'Native scale'),me['Rotation'],'Natural leaf orientation'),me['Location'],'Leaf point in the clearing')
        corrected=v.add(data[DST],v.mul(v.sub(w,data[PIV],'Leaf point at old lateral'),data[GROW],'Same early motion as the branch'),'Unbroken leaf attachment')
        inv=v.node('FunctionNodeInvertRotation','Back to existing leaf local axes');v.put(inv,'Rotation',me['Rotation'])
        z=v.rotate(v.sub(corrected,me['Location'],'Relative to unchanged instance'),inv.outputs['Rotation'],'Keep leaf local form')
        v.put(out1,0,v.set(mesh,v.v('DIVIDE',z,me['Scale'],'Return to signed scale')))
    return dict(parent=parent.name,child=child.name,ring=ring,birth=birth,full=full,crop_end=full+6,leaves=[x.name for x in leaves])
