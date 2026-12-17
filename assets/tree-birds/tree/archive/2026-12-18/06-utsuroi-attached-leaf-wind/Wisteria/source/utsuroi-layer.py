"""Current leaf seats, inherited support wind, and a restrained moving torsion at each old leaflet edge."""
import bpy
D=bpy.data
PREFIX='Utsuroi · '
GROUP=PREFIX+'small last wind around the native leaflet vein'
MOD=PREFIX+'dry blade edges in the last attached breeze'
FIELD='Mizue · blade'
S_NAMES=(
 'Young warming starts','Young settles before departure',
 'Trained warming starts','Trained settles before departure',
 'Mature warming starts','Mature settles before departure',
 'Edge travel metres','Independent leaf phase')
def node(g,k,label,col,row):
 x=g.nodes.new(k);x.name=label;x.label=label;x.location=(col,row);return x
def bind(g,src,dst):
 if isinstance(src,bpy.types.NodeSocket):g.links.new(src,dst)
 else:dst.default_value=src
def f(g,op,label,src,b=0.,*,at=(0,0)):
 n=node(g,'ShaderNodeMath',label,*at);n.operation=op
 for a,y in zip((src,b),n.inputs):bind(g,a,y)
 return n.outputs['Value']
def range_map(g,label,src,lo,hi,a,b,*,at=(0,0)):
 n=node(g,'ShaderNodeMapRange',label,*at);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
 for k,v in [('Value',src),('From Min',lo),('From Max',hi),('To Min',a),('To Max',b)]:bind(g,v,n.inputs[k])
 return n.outputs['Result']
def make():
 assert GROUP not in D.node_groups
 g=D.node_groups.new(GROUP,'GeometryNodeTree');g.is_modifier=True
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 for i,n in enumerate(S_NAMES):
  q=g.interface.new_socket(name=n,in_out='INPUT',socket_type='NodeSocketFloat')
  if i<6:
   q.default_value=5000.+(i%2)*60.;q.min_value=-1000.;q.max_value=9000.
  elif i==6:
   q.default_value=.0045;q.min_value=0.;q.max_value=.015
  else:
   q.default_value=3.;q.min_value=0.;q.max_value=40.
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 ng=node(g,'NodeGroupInput','Only confirmed attached dates, every route untouched',-1450,250)
 out=node(g,'NodeGroupOutput','Native closed geometry and old attachments preserved',1880,260)
 clock=node(g,'GeometryNodeInputSceneTime','Existing native scene clock',-1450,-200).outputs['Frame']
 weights=[]
 for i,label in enumerate(('Young','Trained','Mature')):
  row=760-200*i
  start,end=ng.outputs[S_NAMES[i*2]],ng.outputs[S_NAMES[i*2+1]]
  inner=f(g,'ADD',label+' • air arrives',start,5.5,at=(-1220,row))
  tail=f(g,'SUBTRACT',label+' • prior to detachment',end,5.5,at=(-1220,row-120))
  up=range_map(g,label+' • gradual wind onset',clock,start,inner,0.,1.,at=(-1000,row))
  down=range_map(g,label+' • zero before the native release clock',clock,tail,end,1.,0.,at=(-795,row))
  weights.append(f(g,'MULTIPLY',label+' • attached-only envelope',up,down,at=(-580,row)))
 w=f(g,'MAXIMUM','Earlier attached windows',weights[0],weights[1],at=(-355,800))
 w=f(g,'MAXIMUM','Attached cohort only',w,weights[2],at=(-120,800))
 attr=node(g,'GeometryNodeInputNamedAttribute','Exact existing Mizue blade coordinates',-1460,-420)
 attr.data_type='FLOAT_VECTOR';attr.inputs['Name'].default_value=FIELD
 sep=node(g,'ShaderNodeSeparateXYZ','Distance along, signed across, native tissue',-1220,-420)
 bind(g,attr.outputs['Attribute'],sep.inputs['Vector']);x,y,z=sep.outputs
 hinge=range_map(g,'Hold the rachis and all leaflet heels',x,.14,.46,0.,1.,at=(-980,-570))
 ay=f(g,'ABSOLUTE','Across from the midvein',y,at=(-980,-340))
 wing=range_map(g,'The midrib itself stays pinned',ay,.12,.87,0.,1.,at=(-780,-340))
 tip=range_map(g,'Let the petiole-side blade flex; protect the thin pointed apex',x,.60,.995,1.,0.,at=(-784,-646))
 form=f(g,'MULTIPLY','Edge and proximal restrictions',hinge,wing,at=(-580,-420))
 form=f(g,'MULTIPLY','Spread motion through the blade rather than creasing the tip',form,tip,at=(-580,-730))
 signed=f(g,'SIGN','Each side bends opposite the other',y,at=(-570,-570))
 form=f(g,'MULTIPLY','Bend away from the fixed vein',form,signed,at=(-355,-400))
 step=f(g,'MULTIPLY','Irregular branch-transmitted pace',clock,.73,at=(-980,-875))
 per=f(g,'MULTIPLY','The inherited tissue gives each blade a separate phase',z,8.5,at=(-980,-1080))
 phase=f(g,'ADD','Independent attached leaf phase',step,ng.outputs[S_NAMES[7]],at=(-750,-905))
 phase=f(g,'ADD','Neighbouring pinnae need not move together',phase,per,at=(-525,-905))
 high=f(g,'SINE','Main eddy',phase,at=(-282,-835))
 slow_phase=f(g,'MULTIPLY','Unmatched second ripple',phase,.57,at=(-297,-1100))
 low=f(g,'SINE','Second slower air pulse',slow_phase,at=(-76,-1090))
 high=f(g,'MULTIPLY','Main air pulse weight',high,.71,at=(-66,-810))
 low=f(g,'MULTIPLY','Slower air pulse weight',low,.29,at=(135,-1040))
 wind=f(g,'ADD','Soft irregular pulse',high,low,at=(340,-840))
 amp=f(g,'MULTIPLY','Never alter the original flight or contact',ng.outputs[S_NAMES[6]],w,at=(110,640))
 p=f(g,'MULTIPLY','Actual blade-edge displacement',wind,amp,at=(538,-440))
 p=f(g,'MULTIPLY','Fixed heel and midrib with a flexing margin',form,p,at=(779,-270))
 # A consistent axis in the inherited leaflet-local cage, rather than a separately
 # deflected face normal at each thin crease. The whole leaf still rides its old rotations.
 n=(0.,0.,1.)
 vec=node(g,'ShaderNodeVectorMath','Small normal displacement, unchanged topology',1043,-270);vec.operation='SCALE'
 bind(g,n,vec.inputs[0]);bind(g,p,vec.inputs['Scale'])
 live=f(g,'GREATER_THAN','No old pose changes outside the attached window',w,1.e-7,at=(541,600))
 blade=f(g,'ABSOLUTE','Only free blade margins',form,at=(540,335))
 blade=f(g,'GREATER_THAN','Fixed hinges and central veins',blade,1.e-7,at=(785,340))
 mask=f(g,'MULTIPLY','Exactly pin leaf seats and non-autumn geometry',live,blade,at=(1030,340))
 edit=node(g,'GeometryNodeSetPosition','Move the living blade edge; keep every existing vertex',1400,280)
 bind(g,ng.outputs['Geometry'],edit.inputs['Geometry']);bind(g,mask,edit.inputs['Selection'])
 bind(g,vec.outputs['Vector'],edit.inputs['Offset']);bind(g,edit.outputs['Geometry'],out.inputs['Geometry'])
 return g,{v.name:v.identifier for v in g.interface.items_tree if v.item_type=='SOCKET' and v.name in S_NAMES}
