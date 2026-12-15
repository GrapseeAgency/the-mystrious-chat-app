"""Compare independent geometry readbacks. No Blender, no edits to a scene."""
import json,hashlib,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def read(n):return json.loads((D/(n+'.json')).read_text())
a,b=[read('veins-'+k) for k in ('Unfurl','Silk')]
lineage=read('continuity')
assert a['sha256']==lineage['input_SHA256'] and b['sha256']==lineage['output_SHA256']
assert len(a['samples'])==len(b['samples'])==16*7
groups={}
for x,y in zip(a['samples'],b['samples']):
    for key in ('frame','donor','skin_SHA256','midrib_SHA256','petiole_SHA256'):
        assert x[key]==y[key],(key,x['frame'],x['donor'])
    n=str(x['frame'])
    g=groups.setdefault(n,dict(contacts_before=0,contacts_after=0,entered=0,lost=0,
              stalk_contact=0,midrib_sheet=0,samples=0))
    g['stalk_contact']+=int(y['petiole_midrib']);g['midrib_sheet']+=int(y['midrib_skin'])
    for side in ('upper','lower'):
        X,Y=set(x['missing_'+side]),set(y['missing_'+side])
        g['entered']+=len(X-Y);g['lost']+=len(Y-X)
        g['contacts_before']+=x[side+'_count'];g['contacts_after']+=y[side+'_count'];g['samples']+=18
summary={name:sum(q[name]for q in groups.values())for name in next(iter(groups.values()))}
assert summary['contacts_after']>summary['contacts_before']
assert summary['entered']-summary['lost']==summary['contacts_after']-summary['contacts_before']
assert summary['samples']==b['summary']['observations']
def tally(i,o):
    assert i['stations']==o['stations']
    A,B=i['poses'],o['poses'];result={}
    for role in ('01','04'):
        C,E=A[role],B[role];assert len(C)==len(E)==27
        drift=reach=touched=obs=hits=0
        for week,season in zip(C,E):
            assert week['frame']==season['frame']
            before=week['leaves'];after=season['leaves'];assert len(before)==len(after)
            for p,q in zip(before,after):
                for label in ('station','source','instance_id'):assert p[label]==q[label]
                obs+=1
                reach=max(reach,abs(q['tip_reach_mm']-p['tip_reach_mm']))
                drift=max(drift,float(np.max(abs(np.array(q['transform'])-np.array(p['transform'])))))
                touched+=int(p['trunk']+p['shoot']>0);hits+=int(q['trunk']+q['shoot']>0)
        assert drift<1e-6 and reach<.002 and hits==touched==0,(role,drift,reach,hits,touched)
        result[role]=dict(shared_blades=obs,dates=[q['frame']for q in C],before=touched,after=hits,
          max_matrix_element_change=drift,max_tip_reach_change_mm=reach)
    return result
A,B=read('input-blades'),read('output-blades')
assert A['sha256']==a['sha256'] and B['sha256']==b['sha256']
out=dict(input=a['sha256'],output=b['sha256'],vein_contacts=summary,groups=groups,nursery=tally(A,B),
  scope='Same leaf station ID, same input carrier, same donor and same dates per form. Blade skin vs live trunk and temporary shoots. Other leaves, veins, support materials, ground and flowers are not part of this crossing check. Vein contact numbers count donor/side/date pairs with a nonempty triangle overlap with the central tube, not visible vascular conduits or a manifold union.')
(D/'contact.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=1)[:1800])

