"""Optional V15 true physically attached early short opposite twigs and own
palmate leaf source fields. All original V141 native objects untouched.
Source candidate only after actual V141 native/optic review."""
import hashlib,json
from pathlib import Path
import numpy as np
from native_maple_v14_leaf_fields import *
def H(b):return hashlib.sha256(b).hexdigest()
def install(bpy,S,clock,raw,source,donors,woodmat,leafmat):
    p=Path(source);q=(p/'source-proof.json').read_bytes();b=(p/'new-juvenile-axillary-shoots.json').read_bytes();P=json.loads(q);assert H(b)==P['actual_new_shoot_source_sha256']=='c2598851fc6449d6c18a518468437e75dd59b5ea68e9df88a7f49bf49b67aea5' and P['actual_candidate_ready']
    rows=json.loads(b);assert len(rows)==6;out=[];wr=(donors/'source-proof.json').read_bytes();dp=json.loads(wr);db=(donors/'actual-axillary-palmate-donor-source.json').read_bytes();assert dp['actual_candidate_ready'] and dp['actual_original_axillary_source_sha256']==H(b) and dp['actual_donor_geometry_sha256']==H(db);donorrows={x['actual_original_twig_id']:x['actual_physical_leaf_donors']for x in json.loads(db)}
    from native_maple_v173_physical_palmate_leaf_fields import material_pair
    for mode in ('wood','leaves'):
        V=[];F=[];roles=[];vein=[];props={k:[]for k in ('id','host','birth','ext','retire','leaf_birth','leaf_retire','local','pivot')}
        for r in rows:
            stem=np.asarray(r['actual_mature_local_vertices']);element=[]
            if mode=='wood':element=[(stem,r['actual_faces'],np.zeros(3),0.,100.,[0]*len(r['actual_faces']),[0.]*len(stem))]
            else:
                for leaf,d in zip(r['actual_local_own_leaf_rows'],donorrows[r['id']]):
                    assert leaf==d['original_leaf'];st=stem[leaf['actual_twig_host_vertex_index']];element.append((np.asarray(d['actual_local_vertices'],'f4'),d['actual_local_faces'],st,leaf['actual_birth_year'],leaf['actual_retire_year'],d['actual_material_roles'],d['actual_vein_mask']))
            j0=0
            for v,f,pivot,lb,lr,rr,vv in element:
                off=len(V);V.extend(v.tolist());F.extend(tuple(off+i for i in z)for z in f);count=len(v);roles.extend(rr);vein.extend(vv)
                for key,x in dict(id=r['id'],host=r['actual_host_vertex'],birth=r['actual_birth'],ext=r['actual_extension_duration'],retire=r['actual_woody_retirement'],leaf_birth=lb,leaf_retire=lr,pivot=tuple(pivot)).items():props[key].extend([x]*count)
                props['local'].extend(range(j0,j0+count));j0+=count
        ob=geometry(bpy,S,'V174 actual juvenile opposite short axillary wood'if mode=='wood'else'V174 actual opposite own twig palmate leaves',V,F,woodmat if mode=='wood'else leafmat);me=ob.data
        if mode=='leaves':
            mats=material_pair(bpy);me.materials.clear()
            for mm in mats:me.materials.append(mm)
            for p0,i0 in zip(me.polygons,roles):p0.material_index=int(i0);p0.use_smooth=True
            attr(me,'actual_palmate_radial_vein_mask','FLOAT','POINT',vein)
        for k,x in props.items():attr(me,'v15_'+k,'INT'if k in ('id','host','local')else'FLOAT_VECTOR'if k=='pivot'else'FLOAT','POINT',x)
        g,geo,output,age,day=graph(bpy,ob,clock);get=lambda k,t='FLOAT':field(g,'v15_'+k,t);host=get_pos(g,raw,get('host','INT'));growth=window(g,age,get('birth'),get('ext'));p=g.nodes.new('GeometryNodeInputPosition').outputs[0]
        alive=multiply(g,mathnode(g,'GREATER_THAN',age,get('birth')),mathnode(g,'LESS_THAN',age,get('retire')))
        if mode=='leaves':
            leafgain=multiply(g,window(g,age,get('leaf_birth'),.13),window(g,day,78,36));pivot=get('pivot','FLOAT_VECTOR');p=vector(g,'ADD',pivot,vector(g,'SCALE',vector(g,'SUBTRACT',p,pivot),leafgain));life=multiply(g,subtract(g,1,window(g,day,343,17)),subtract(g,1,window(g,age,subtract(g,get('leaf_retire'),.25),.25)));alive=multiply(g,alive,multiply(g,mathnode(g,'GREATER_THAN',leafgain,.035),mathnode(g,'GREATER_THAN',life,.015)))
        pos=vector(g,'ADD',host,vector(g,'SCALE',p,growth))
        if mode=='leaves':
            seat=vector(g,'ADD',host,vector(g,'SCALE',pivot,growth));shifted=vector(g,'ADD',seat,(.08,-.045,0.));sep=g.nodes.new('ShaderNodeSeparateXYZ');link(g,shifted,sep.inputs[0]);x,y=sep.outputs['X'],sep.outputs['Y'];radius=mathnode(g,'SQRT',mathnode(g,'ADD',multiply(g,x,x),multiply(g,y,y)));sm=window(g,radius,0.,.42)
            z=mathnode(g,'ADD',-.014,multiply(g,sm,mathnode(g,'ADD',multiply(g,.025,multiply(g,mathnode(g,'SINE',mathnode(g,'ADD',multiply(g,1.47,x),multiply(g,.78,y))),mathnode(g,'COSINE',multiply(g,.9,y)))),multiply(g,.009,mathnode(g,'SINE',subtract(g,multiply(g,4.4,x),multiply(g,2.3,y)))))))
            landing=g.nodes.new('ShaderNodeCombineXYZ');link(g,x,landing.inputs[0]);link(g,y,landing.inputs[1]);link(g,z,landing.inputs[2]);fall=window(g,day,298,6);pos=vector(g,'ADD',pos,vector(g,'SCALE',vector(g,'SUBTRACT',landing.outputs[0],seat),fall))
        n=g.nodes.new('GeometryNodeSetPosition');link(g,geo,n.inputs['Geometry']);link(g,pos,n.inputs['Position']);geo=n.outputs[0]
        if mode=='leaves':
            c=g.nodes.new('GeometryNodeStoreNamedAttribute');c.data_type='FLOAT';c.domain='POINT';c.inputs['Name'].default_value='maple_autumn_clock';link(g,geo,c.inputs['Geometry']);link(g,window(g,day,242,44),c.inputs['Value']);geo=c.outputs[0]
        link(g,delete(g,geo,mathnode(g,'LESS_THAN',alive,.5),'POINT'),output);out.append(ob)
    S['actual_v174_axillary_source_sha256']=H(b);S['actual_v174_axillary_donor_receipt_sha256']=H(wr);return out
