from pathlib import Path
import numpy as np,math,json,hashlib
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sm(x,a,b):q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def lin(atlas,uv):
 H0,W=atlas.shape[:2];x=(uv[:,0]%1)*W-.5;y=np.clip(uv[:,1]*H0-.5,0,H0-1);i=np.floor(x).astype(int);j=np.floor(y).astype(int);a=x-i;b=y-j
 return ((1-a)[:,None]*(1-b)[:,None]*atlas[j,i%W]+a[:,None]*(1-b)[:,None]*atlas[j,(i+1)%W]+(1-a)[:,None]*b[:,None]*atlas[np.minimum(j+1,H0-1),i%W]+a[:,None]*b[:,None]*atlas[np.minimum(j+1,H0-1),(i+1)%W])/255.
def chart(a,b,uv):
 I=np.asarray(a['actual_host_four_vertex_indices'],'i4');W=np.asarray(a['actual_host_bilinear_weights'],'f8');assert len(I)==238 and len(W)==238 and np.array_equal(I[:119],I[119:])and np.array_equal(W[:119],W[119:])and np.max(abs(W.sum(1)-1))<1e-10
 U=uv[I];x=U[:,:,0];x=x[:,0,None]+(x-x[:,0,None]+.5)%1-.5;z=np.stack((np.sum(x*W,axis=1),np.sum(U[:,:,1]*W,axis=1)),axis=1)
 II=np.asarray(b['actual_original_source_indices'],'i4');WW=np.asarray(b['actual_convex_source_weights'],'f8');n=len(II)//2;assert np.array_equal(II[:n]+119,II[n:])and np.array_equal(WW[:n],WW[n:]);U=z[II];x=U[:,:,0];x=x[:,0,None]+(x-x[:,0,None]+.5)%1-.5;X=np.stack((np.sum(x*WW,axis=1)%1,np.sum(U[:,:,1]*WW,axis=1)),axis=1);assert np.array_equal(X[:n],X[n:])and np.all((X>=0)&(X<=1));return X
def derive(C,stock):
 C=Path(C);recp=C.parent/'fresh-source-reconstruction-complete.json';assert H(recp.read_bytes())=='e292b0b9c12c1678d3f4d9f6c5b4f3c975b776b9006acf9fbb53c07394ce16c7';rec=json.loads(recp.read_bytes());rows={r['stage']+'/'+r['filename']:r for r in rec['actual_outputs_exact']}
 def get(p):
  b=(C/p).read_bytes();q=rows[p];assert H(b)==q['sha256']and len(b)==q['bytes'];return b
 B=json.loads(get('cache/source-expectations.json'))['blueprint'];uv=np.asarray(B['uv'],'f8');M=np.frombuffer(get('mineral-v66/actual-metric-living-cortex-mineral-grain.raw'),'u1').reshape(3072,768,4);F=np.frombuffer(get('fields/cortex-field.raw'),'u1').reshape(3072,768,4)
 old=json.loads(get('shell-v61/new-host-bound-cortical-shell-source.json'));new=json.loads(get('shell-v631/actual-refined-real-shell-source.json'));charts=json.loads(get('fibres-v641/actual-refined-metric-fibre-fields.json'));assert [x['patch_id']for x in old]==[x['patch_id']for x in new]==[x['patch_id']for x in charts];p=Path(stock);assert H(p.read_bytes())=='9688bf42c2fa60a34fe0b7e0f72126fbd65b23c5a05194b8cddbadff41a2acb7';visible=set(json.loads(p.read_bytes())['actual_reopen_report']['actual_native_reopened_contact_screen']['native_visible_refined_actor_ids'])
 fields=[];stats=[]
 for a,b,c in zip(old,new,charts):
  U=chart(a,b,uv);n=len(U)//2;dry,grain,rim,patch=lin(M,U).T;edge,fibre,ridge,powder=lin(F,U).T
  oxide=sm(.55*patch+.45*powder,.22,.78);mineral=sm(.65*dry+.35*powder,.22,.76)
  distance=np.asarray(c['free_margin_distance_m']);lip=np.asarray(c['real_lip']);assert np.array_equal(distance[:n],distance[n:])and np.array_equal(lip[:n],lip[n:]);free=sm(1-np.clip(distance/.011,0,1),0,1)
  abrasion=free*(.12+.66*sm(.58*rim+.42*powder,.08,.58))*(.35+.65*sm(lip,.20,.95));oldphase=(a['phase']+203/365)%1;stain=.05+.35*oxide*(.45+.55*mineral)*sm(oldphase,.47,.88)
  Q=np.stack((oxide,mineral,abrasion),axis=1).astype('<f4');assert np.array_equal(Q[:n],Q[n:])and np.isfinite(Q).all()and np.all((Q>=0)&(Q<=1));fields.append(Q.tobytes());stats.append({'id':a['patch_id'],'count':len(Q),'host_uv_sha':H(U.astype('<f4').tobytes()),'field_sha':H(Q.tobytes()),'f423_visible':a['patch_id']in visible,'oxide_minmax_mean':[float(oxide.min()),float(oxide.max()),float(oxide.mean())],'oxide_std':float(oxide.std()),'stain_minmax_mean':[float(stain.min()),float(stain.max()),float(stain.mean())],'abrasion_nonedge_zero':bool(np.all(abrasion[distance>=.011]==0)),'abrasion_max':float(abrasion.max())})
 vis=[x for x in stats if x['f423_visible']];assert len(vis)==11 and sum(x['count']for x in stats)==67362 and all(x['abrasion_nonedge_zero']for x in stats)
 raw=b''.join(fields);assert H(raw)=='b786f3dc8e09d1fc6673ebfb3c8cfdb9ee7e8ccb673e5208f51606cc605eb6f3'and len(raw)==808344 and H(J(stats))=='5fe3b021d38bb1c6964741f13003a23f424b06b3141e01e6aa72adfbfc9862da';return raw,stats
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('stock',type=Path);a=p.parse_args();raw,stats=derive(a.cache,a.stock);print(json.dumps({'actual_paired_source_field_sha256':H(raw),'actual_45_rows_sha256':H(J(stats)),'actual_45_rows':stats,'source_only':True,'native_or_art_accepted':False},sort_keys=True))
