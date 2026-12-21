from verify_orchard_station_ledger import *
if len(sys.argv) != 2: raise SystemExit('usage: verify_cup_anatomy.py R10.blend')
s=Source(Path(sys.argv[1]))
kinds={'bNode','bNodeSocket','bNodeLink','bNodeSocketValueCollection','bNodeSocketValueObject','bNodeSocketValueFloat','bNodeSocketValueInt','bNodeSocketValueString','bNodeSocketValueBoolean','bNodeSocketValueVector'}
for k,p,t,n,b in s.blocks(lambda k,x,p,t,n:s.types.get(t) in kinds): s.raw[p]=s.types[t],b
def node(ptr):return s.resolve(ptr,'bNode')
def name(b):return s.string(b,'bNode','name')
def sock(ptr):return s.resolve(ptr,'bNodeSocket')
def port(b):return s.string(b,'bNodeSocket','identifier')
def graph(g):
 b=s.by_name('bNodeTree',g); N={name(n):n for n in s.entries(b,'bNodeTree','nodes','bNode')}; ins={}
 for l in s.entries(b,'bNodeTree','links','bNodeLink'):
  a,b=(name(node(s.pointer(l,'bNodeLink',k))) for k in ('fromnode','tonode'))
  x,y=(port(sock(s.pointer(l,'bNodeLink',k))) for k in ('fromsock','tosock'))
  ins.setdefault(b,[]).append((y,a,x))
 return N,ins

from math import hypot, isfinite
g,I=graph(CUP_GRAPH)
def expect(t, p, n, o):
    need((p,n,o) in I[t],f"altered authored socket {n} -> {t}.{p}")
    return [n,o,t,p]
def default(n,p,kind):
    x,=[q for q in s.entries(g[n],'bNode','inputs','bNodeSocket') if port(q)==p]
    t='bNodeSocketValue'+kind
    return s.field(s.resolve(s.pointer(x,'bNodeSocket','default_value'),t),t,'value')
def obj(n,p,kind):
    ptr=struct.unpack('<Q',default(n,p,kind))[0]
    return next(label for (t,label),q in s.named.items() if q==ptr)
paths=[
 ('Rooted to the branch','Selection','Living heart','Value'),
 ('Rooted to the branch','Instance','Source hearts','Instances'),
 ('Rooted to the branch','Instance Index','form','Attribute'),
 ('Old or new wood','Selection','Spring only','Value'),
 ('The nine parts','Geometry','Old or new wood','Selection'),
 ('Whorl number','Value','The nine parts','Duplicate Index'),
 ('Flower form','Value','form','Attribute'),
 ('Tepal index','Value','Flower form','Value'),
 ('Tepal index','Value_001','Whorl number.001','Attribute'),
 ('Read Hinge','Index','Tepal index','Value'),
 ('Read Hinge','Geometry','Heel atlas','Geometry'),
 ('Read Natural angle','Index','Tepal index','Value'),
 ('From the flower centre','Vector','Read Hinge','Value'),
 ('From the flower centre','Scale','Eligible base','Value'),
 ('Heel anchored to cup','Rotation','Current flower pose','Rotation'),
 ('Attached heel','Vector','Canopy position','Position'),
 ('Attached heel','Vector_001','Heel anchored to cup','Vector'),
 ('Hinge at insertion','Value','Attached heel','Vector'),
 ('Folding into a cup','Value','Petal lifts','Result'),
 ('Lost contact','Value','Free of the spur','Result'),
 ('Free of the spur','Value','Days since release','Value'),
 ('Continuous flight','A_Vector','Attached heel','Vector'),
 ('Continuous flight','B_Vector','Point on the floor','Vector'),
 ('Continuous flight','Factor_Float','Free of the spur','Result'),
 ('From mount to ground','Value','Plant to floor','Vector'),
 ('Trajectory','Position','From mount to ground.001','Attribute'),
 ('One instance from cup to ground','Points','Trajectory','Geometry'),
 ('Read Stamen seat','Geometry','Heel atlas','Geometry'),
 ('Read Stamen seat','Index','Heart number','Value'),
 ('Insertion','Vector','Read Stamen seat','Value'),
 ('Insertion','Scale','Receptacle size','Value'),
 ('Stamen seat.001','Rotation','Current flower pose','Rotation'),
 ('Seat in the heart','Offset','Stamen seat.001','Vector'),
 ('The same spot on the standing wood','Value_001','Ledger row','Attribute'),
 ('Read Winter site','Index','The same spot on the standing wood','Value'),
 ('Prior height','Vector','Read Winter site','Value'),
 ('Landing XY','Vector','Read Winter site','Value'),
 ('Flower parts','Geometry','Rooted to the branch','Instances'),
 ('Flower parts','Geometry','One instance from cup to ground','Instances'),
 ('Flower parts','Geometry','Slender filaments','Instances'),
]
links=[expect(*spec) for spec in paths]
def fl(n,p):return struct.unpack('<f',default(n,p,'Float'))[0]
need(fl('Flower form','Value_001')==fl('Heart number','Value_001')==9.0,'atlas stride')
need(struct.unpack('<i',default('The nine parts','Amount','Int'))[0]==9,'nine parts')
need(struct.unpack('<?',default('Rooted to the branch','Pick Instance','Boolean'))[0],'heart pick')
collection={x:obj(x,'Collection','Collection') for x in ('Source hearts','Nine × sixteen','Flower filaments')}
need(collection=={'Source hearts':'Receptacles • anthers and carpels','Nine × sixteen':'The nine tepals • single parts','Flower filaments':'Around the eye • separate filaments'},'saved donors')
donors={}
for role,label in collection.items():
    co=s.by_name('Collection',label)
    ptrs=[s.pointer(item,'CollectionObject','ob') for item in s.entries(co,'Collection','gobject','CollectionObject')]
    donors[role]=[next(n for (t,n),p in s.named.items() if t=='Object' and p==v) for v in ptrs]
    need(not list(s.entries(co,'Collection','children','CollectionChild')),'ambiguous donor child')
need({k:len(v) for k,v in donors.items()}=={'Source hearts':16,'Nine × sixteen':144,'Flower filaments':16},'source donor counts')
atlas=obj('Heel atlas','Object','Object')
need(atlas=='Heel index • from 16 source flowers','authored atlas ID')
ref=s.by_name('Object',atlas);mp=s.pointer(ref,'Object','data')
need(mp==s.named['Mesh',atlas],'atlas mesh')
historical=obj('From last summer','Object','Object')
need(historical=='Last winter • individual flower sites','winter target')
mesh=s.resolve(mp,'Mesh')
need(s.integer(mesh,'Mesh','totvert')==144,'atlas point count')
cd=s.field(mesh,'Mesh','vdata'); raw=s.resolve(s.pointer(cd,'CustomData','layers'),'CustomDataLayer')
stride=s.layout['CustomDataLayer'][1]
cols={}
schema={'Hinge':48,'Stamen seat':48,'Identity':48,'Natural angle':10,'Length':10,'Wheel':10}
for j in range(0,len(raw),stride):
    b=raw[j:j+stride]; field=s.string(b,'CustomDataLayer','name')
    if field in schema:
        need(s.integer(b,'CustomDataLayer','type')==schema[field],'atlas POINT type')
        cols[field]=s.pointer(b,'CustomDataLayer','data')
need(cols.keys()==schema.keys(),'atlas POINT fields')
data={p:b for _,p,_,_,b in s.blocks(lambda k,x,p,t,n:p in set(cols.values()))}
def at(field,i):
    fmt='<3f' if schema[field]==48 else '<f'
    b=data[cols[field]]; w=struct.calcsize(fmt); need(len(b)==144*w,'atlas byte count')
    v=struct.unpack_from(fmt,b,w*i);need(all(isfinite(t) for t in v),'nonfinite anatomy')
    return v if w==12 else v[0]
for f in range(16):
    for part in range(9):
        need(at('Identity',9*f+part)==(f,part,part//3),'saved form/part/whorl label drift')
ledger_output=ledger(s)
cases=[]
for bank in ledger_output['banks']:
    for c in bank['candidates']:
        f=c['authored_cup_form_index']; base=9*f
        teps=[]
        for part in range(9):
            i=base+part
            teps.append({'atlas_row':i,'authored_whorl_zero_based':part//3,'part':part,
                         'hinge_local':at('Hinge',i),'natural_angle_rad':at('Natural angle',i),
                         'source_length':at('Length',i),'source_wheel':at('Wheel',i)})
            need(f'Tepal {f:02}.{part:02} • attached to ground' in donors['Nine × sixteen'],'tepal source donor')
        need(len({row['hinge_local'] for row in teps})==9,'indistinct hinges')
        heart=f'Cup {f:02} • exposed heart'
        need(heart in donors['Source hearts'],'heart source donor')
        cases.append({'candidate':c['id'],'form':f,'authored_heart_donor_reference':heart,
                      'stamen_sample_atlas_row':base,'stamen_seat_local':at('Stamen seat',base),
                      'tepals':teps})
need([(c['form'],c['stamen_sample_atlas_row']) for c in cases]==[(3,27),(2,18),(14,126)],'candidate form changes')
print(json.dumps({
 'schema':'anuxeve.magnolia.orchard-cup-anatomy.source.v1',
 'scope':'Saved graph and source mesh only. No activation, deposited heel, opening, attachment or visibility proof.',
 'master_sha256':SOURCE_SHA,'scene':SCENE,'graph':CUP_GRAPH,'atlas':atlas,'atlas_rows':144,
 'donor_collection_counts':{k:[v,len(donors[k])] for k,v in collection.items()},
 'atlas_point_bytes_sha256':{k:hashlib.sha256(data[p]).hexdigest() for k,p in cols.items()},
 'saved_link_endpoints':links,
 'saved_open_lift_map_input_bounds':[fl('Petal lifts','From Min'),fl('Petal lifts','From Max')],
 'saved_clock_difference_is_not_output_aperture':True,
 'winter_site_input_object':historical,
 'winter_site_scope':'Read Winter site drives Prior height and Landing XY, not live anatomical attachment.',
 'candidates':cases,
},indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False))
