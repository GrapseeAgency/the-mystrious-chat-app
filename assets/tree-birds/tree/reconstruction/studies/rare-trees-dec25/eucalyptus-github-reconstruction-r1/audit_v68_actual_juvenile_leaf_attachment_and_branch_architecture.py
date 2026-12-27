"""Actual saved Eucalyptus V61 early juvenile point fields and species axis
architecture audit. No Blender launch. V67 donor shape alone does not fix
phyllotaxis/attachment. Diagnostics are not surface or optic acceptance.
"""
import argparse,hashlib,json,math,struct,sys,collections
from pathlib import Path
import numpy as np,zstandard
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def H(x):return hashlib.sha256(x).hexdigest()
def J(x):return(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def blocks(master):
    with master.open('rb')as f:
        r=zstandard.ZstdDecompressor().stream_reader(f,read_across_frames=True);assert r.read(12)==b'BLENDER-v403'
        while (h:=r.read(24)):
            c,n,a,s,num=struct.unpack('<4siQii',h)
            if c==b'ENDB':return
            if c==b'DNA1' or s in (328,160) or n<=72:
                x=r.read(n);assert len(x)==n;yield c,a,s,num,x
            else:
                while n:k=min(n,2**20);assert len(r.read(k))==k;n-=k
def check_dna(d):
    i=8
    def U():
        nonlocal i;t=struct.unpack_from('<I',d,i)[0];i+=4;return t
    def strings(n):
        nonlocal i;z=[]
        for _ in range(n):j=d.index(b'\0',i);z.append(d[i:j].decode());i=j+1
        i=(i+3)//4*4;return z
    N=strings(U());assert d[i:i+4]==b'TYPE';i+=4;T=strings(U());assert d[i:i+4]==b'TLEN';i+=4;L=struct.unpack_from('<'+'H'*len(T),d,i);i+=len(T)*2;i=(i+3)//4*4;assert d[i:i+4]==b'STRC';i+=4;S=[]
    for _ in range(U()):
        t,n=struct.unpack_from('<HH',d,i);i+=4;F=[]
        for _ in range(n):a,b=struct.unpack_from('<HH',d,i);i+=4;F.append((T[a],N[b],L[a]))
        S.append((T[t],L[t],F))
    assert S[328][:2]==('Mesh',1712) and S[328][2][:11]==[('ID','id',208),('AnimData','*adt',248),('Ipo','*ipo',248),('Key','*key',312),('Material','**mat',392),('int','totvert',4),('int','totedge',4),('int','totpoly',4),('int','totloop',4),('int','*poly_offset_indices',4),('CustomData','vdata',248)]
    assert S[160][:2]==('CustomDataLayer',120)and S[160][2][8:]==[('char','name[68]',1),('char','_pad1[4]',1),('void','*data',0),('ImplicitSharingInfoHandle','*sharing_info',0)]
    assert S[162][:2]==('CustomData',248)and S[162][2][0]==('CustomDataLayer','*layers',120)and S[331][:2]==('MFloatProperty',4)and S[887][:2]==('vec3f',12)
def actual_points(master,scope):
    assert sha(master)=='bb91aa852331a356f2d78c11b53b8c0590ee4e08639518a6b31f18bcce11d8af'
    ids={r['actual_original_owner_axis'] for r in scope['actual_early_owner_rows']};names={f'MENative organs on {i:04d}':i for i in ids};layers={};data={};dna=None
    for c,a,s,num,x in blocks(master):
        if c==b'DNA1':dna=x
        elif s==328:
            name=x[40:106].split(b'\0')[0].decode()
            if name in names:
                assert struct.unpack_from('<iiii',x,240)==(6,0,0,0);l=struct.unpack_from('<Q',x,264)[0];layers[l]=(names[name],None)
        elif s==160 and a in layers:
            ident,_=layers[a];ref={}
            for k in range(num):
                y=x[k*120:(k+1)*120];name=y[32:100].split(b'\0')[0].decode()
                if name in ('organ_birth','organ_retire','organ_length','tone_seed','position','organ_rotation'):
                    b=struct.unpack_from('<Q',y,104)[0];assert b not in data;ref[name]=b;data[b]=None
            assert len(ref)==6;layers[a]=(ident,ref)
        elif a in data:
            assert data[a]is None;data[a]=x
    assert dna is not None and len(layers)==43 and len(data)==258 and all(x is not None for x in data.values());check_dna(dna)
    p={}
    for ident,ref in layers.values():
        assert ident not in p and ref is not None
        p[ident]={k:np.frombuffer(data[v],'<f4').reshape(6,-1).astype('f8')for k,v in ref.items()}
        assert all(x.shape==(6,3 if k in ('position','organ_rotation')else 1)for k,x in p[ident].items())
        p[ident]['hashes']={k:H(data[v])for k,v in ref.items()}
    return p
def unit(x):return x/np.linalg.norm(x)
def zdir(e):
    x,y,z=e;cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
    return np.array([cz*sy*cx+sz*sx,sz*sy*cx-cz*sx,cy*cx])
def deg(x):return math.degrees(math.acos(np.clip(x,-1,1)))
def main(master,factory,scope,out):
    assert not out.exists();p=json.load(open(scope));assert p['actual_candidate_ready']and sha(factory)==p['actual_original_factory_sha256']and sha(factory.parent/'architecture.py')==p['actual_original_architecture_source_sha256'];sys.path.insert(0,str(factory.parent));from architecture import build
    E=build('eucalyptus')
    import importlib.util
    spruce_source=factory.parents[3]/'colorado-blue-spruce/revision-d6/Source/architecture.py'
    assert sha(spruce_source)=='3b4855f6d01d9d4001295b04839135de13271dab828ec68f4c2a1dc88fbf8e5d'
    spec=importlib.util.spec_from_file_location('actual_spruce_architecture',spruce_source);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);S=m.spruce()
    raw=actual_points(master,p);rows=[];pairs=[];new=[]
    for i in sorted(raw):
        a=E.axes[i];q=raw[i];rr=[]
        for n in range(6):
            t=.10+.86*(n//2+.46)/3;c=np.array(a.at(t));u=unit(np.array(a.at(min(1,t+.017)))-np.array(a.at(max(0,t-.017))));v=q['position'][n]-c;side=unit(v-u*np.dot(v,u));d=zdir(q['organ_rotation'][n]);rad=a.r0*(1-t)+a.r1*t;expected=rad*(.008 if a.role=='leader'else .11);assert abs(np.linalg.norm(v)-expected)<2e-7 and abs(np.dot(v,u))<2e-7
            transverse=d-u*np.dot(d,u);pitch=np.dot(d,u);nd=side*math.sqrt(1-pitch*pitch)+u*pitch
            olddot=float(np.dot(unit(transverse),side));newdot=float(np.dot(unit(nd-u*np.dot(nd,u)),side));assert abs(np.dot(nd,u)-pitch)<1e-12 and newdot>.9999999
            row={'owner':i,'role':a.role,'station':n,'source_t':t,'old_azimuth_radial_dot':olddot,'old_axis_pitch_dot':float(pitch),'old_radial_seat_distance_m':float(np.linalg.norm(v)),'old_source_nominal_host_radius_m':rad,'old_radial_seat_fraction':float(np.linalg.norm(v)/rad),'proposed_host_radial_azimuth_change_deg':deg(np.dot(d,nd)),'proposed_same_axis_pitch':True,'actual_birth':float(q['organ_birth'][n,0]),'actual_retire':float(q['organ_retire'][n,0]),'actual_leaf_length_m':float(q['organ_length'][n,0])};rows.append(row);rr.append((side,unit(transverse)))
            new.append({'owner':i,'station':n,'source_original_center':c.tolist(),'source_actual_original_position':q['position'][n].tolist(),'source_original_rotation':q['organ_rotation'][n].tolist(),'source_actual_old_direction':d.tolist(),'source_actual_radial_side':side.tolist(),'source_proposed_true_radial_direction_same_pitch':nd.tolist(),'source_original_field_hashes':q['hashes']})
        for n in range(2):
            pairs.append({'owner':i,'from_node':n,'actual_radial_node_turn_deg':deg(np.dot(rr[2*n][0],rr[2*n+2][0])),'actual_blade_node_turn_deg':deg(np.dot(rr[2*n][1],rr[2*n+2][1]))})
    # Source architecture centre lines and persistence, not a native art claim.
    def arch(P):
        a=[]
        for t in P.ages:
            b=[x for x in P.axes if x.birth<t<x.retirement and x.role not in ('leader','root')];parents=[x for x in b if P.axes[x.parent].role=='leader'];z=[x for x in b if x.parent in {j.id for j in parents}];state=P.state(t)
            a.append({'age':t,'source_live_lateral_axis_count':len(b),'source_primary_lateral_count':len(parents),'source_direct_secondary_count':len(z),'source_primary_branch_pitch_deg':[math.degrees(math.atan2(x.points[-1][2],math.hypot(*x.points[-1][:2])))for x in parents],'source_leader_height_m':state['leader_height_m'],'source_radial_spread_m':state['symmetry_radius_m'],'source_live_wood_axes':state['persistent_wood_axes']})
        return a
    fact={'scope':'Exact V61 saved 258 original early direct actor position/rotation/clock/size fields and exact original source branch centreline architecture. Proposed direction only preserves original axis pitch and real radial station. Physical host seat motion and true surface collision are NOT evaluated; no candidate native change or art claim.','actual_master_sha256':sha(master),'actual_factory_sha256':sha(factory),'actual_architecture_sha256':sha(factory.parent/'architecture.py'),'actual_spruce_architecture_sha256':sha(spruce_source),'actual_v67_scope_sha256':sha(scope),'actual_original_actor_count':len(rows),'actual_inward_transverse_direction_count':sum(x['old_azimuth_radial_dot']<0 for x in rows),'actual_radial_dot_below_point5_count':sum(x['old_azimuth_radial_dot']<.5 for x in rows),'actual_old_radial_seat_fraction_range':[min(x['old_radial_seat_fraction']for x in rows),max(x['old_radial_seat_fraction']for x in rows)],'actual_radial_node_turn_deg_range':[min(x['actual_radial_node_turn_deg']for x in pairs),max(x['actual_radial_node_turn_deg']for x in pairs)],'actual_blade_node_turn_deg_range':[min(x['actual_blade_node_turn_deg']for x in pairs),max(x['actual_blade_node_turn_deg']for x in pairs)],'actual_proposed_direction_correction_preserves_axis_pitch':True,'actual_eucalyptus_architecture':arch(E),'actual_spruce_architecture':arch(S),'actual_actor_rows':rows,'actual_pair_turn_rows':pairs,'actual_correction_direction_source_rows':new}
    out.write_bytes(J(fact));print({k:v for k,v in fact.items()if not isinstance(v,list)or len(v)==2},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(k,type=Path)for k in ('master','factory','scope','out')];q=p.parse_args();main(q.master,q.factory,q.scope,q.out)
