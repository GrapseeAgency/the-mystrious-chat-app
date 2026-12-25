"""Exact actual unchanged C3.7 stored native node label and graph proof, no Blender."""
from pathlib import Path
import sys,hashlib,struct,json,importlib.util
Q=Path(__file__).resolve().parent;D=Q.parent;P=D/'native-juvenile-stock-v4'
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
q=P/'prepare_local_seasonal.py';need(H(q)=='49ce7f0b4b9dd31dbe620b24df733de30cf3c545e58ef2a0e54894be60e738c1','exact proven earlier SDNA parser')
s=importlib.util.spec_from_file_location('stock_raw_parser',q);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
binding=P/'NATIVE-REOPEN-PINS.json';need(H(binding)=='2f44e39ab76e22f02f6205b1a5e591996b34c5b6ef3f5dc226d695752aef4004','actual exact sealed old binding')
b=json.loads(binding.read_text());raw=next((D/'sanitized-v1').glob('*.blend'));comp=next((D/'compressed-portable-v1').glob('*.blend'));need(H(raw)==b['neutralRawSHA256']=='901ccc72e2334ebb1ab0c13309d395f2838ecc0fe37c27c776e0c0748ad5dcc4' and H(comp)==b['compactSHA256']=='6105988bda3168c616630e01d5d5fe45b3128ebe8172e6543f238e384a64e224','actual exact unchanged neutral raw and compact')
r=raw.read_bytes();forms=m.structures(m.inventory(r)[1]);nodes={};sockets={};links=[]
def st(v):return v.split(b'\0',1)[0].decode('utf8','strict')
pos=12
while pos+24<=len(r):
 code,n,old,sd,nr=struct.unpack_from('<4sIQii',r,pos);x=pos+24;end=x+n;need(end<=len(r),'actual stock block bounds')
 if code==b'DATA' and 0<=sd<len(forms):
  name,size,fields=forms[sd]
  if name==b'bNode':
   need((size,n,nr)==(368,368,1) and (b'char',b'label[64]') in fields and (b'char',b'idname[64]') in fields,'exact official bNode SDNA structure')
   nodes[old]={'type':st(r[x+120:x+184]),'label':st(r[x+272:x+336])}
  elif name==b'bNodeSocket':
   need((size,n,nr)==(528,528,1) and (b'char',b'identifier[64]') in fields,'exact bNodeSocket')
   sockets[old]=st(r[x+24:x+88])
  elif name==b'bNodeLink':
   need((size,n,nr)==(56,56,1) and fields[2:6]==[(b'bNode',b'*fromnode'),(b'bNode',b'*tonode'),(b'bNodeSocket',b'*fromsock'),(b'bNodeSocket',b'*tosock')],'exact bNodeLink')
   links.append(struct.unpack_from('<QQQQ',r,x+16))
 if code==b'ENDB':break
 pos=end
# Actual four exact native adult material graphs, links are linked by
# native SDNA saved pointer identities in local memory; output no addresses.
want={'old':'Independent seasonal pigment curve per leaf-age cohort','mature':'JN2: apricot to yellow-green to lighter mature lime','gate':'Additive cultivar pigment with exact old season outside selecte','weight':'Only earlier mature-leaf pigment adjustment; original before an','spots':'Green modulation within mature yellow-green lamina, not painted','fleck':'Gradual darker green mature lamina speckling','map':'Subtle irregular flecks on each physically existing blade'}
types={'old':'ShaderNodeRGB','mature':'ShaderNodeRGB','gate':'ShaderNodeMixRGB','weight':'ShaderNodeValue','spots':'ShaderNodeMixRGB','fleck':'ShaderNodeValue','map':'ShaderNodeMapRange'}
gates=[k for k,z in nodes.items() if z['label']==want['gate'] and z['type']==types['gate']];need(len(gates)==4,'exact 4 individual native gate nodes')
stats={}
for label in want:
 actual=[n for n in nodes.values() if n['label']==want[label] and n['type']==types[label]]
 # old RGB phase may also belong to the unchanged nursery.
 need(len(actual)==(5 if label=='old' else 4),'actual node type and label occurrence '+label)
 stats[label]={'exactStoredLabel':want[label],'type':types[label],'count':len(actual),'labelUTF8Bytes':len(want[label].encode())}
chains=[]
for g in gates:
 inp=[(nodes.get(a),sockets.get(d),a) for a,b,c,d in links if b==g];need(len(inp)==3,'actual gate input links')
 z={n['label']:(n['type'],s,a) for n,s,a in inp}
 need(set(z)=={want['weight'],want['old'],want['spots']},'actual gate is linked to exact old phase and matured source controls')
 spot=z[want['spots']][2];mature=[nodes.get(a) for a,b,c,d in links if b==spot];need(any(n and n['label']==want['mature'] and n['type']==types['mature'] for n in mature),'actual spot input linked to true mature RGB')
 out=[(nodes.get(b),sockets.get(d),b) for a,b,c,d in links if a==g]
 need(len(out)==1 and out[0][0]['type']=='ShaderNodeMixRGB','actual old body-tint multiply receives gate')
 body=out[0][2];body_in=[nodes.get(a) for a,b,c,d in links if b==body];need(any(n and n['type']=='ShaderNodeVertexColor' for n in body_in),'actual old native vertex Body tint material input linked')
 lobe=[nodes.get(b)['type'] for a,b,c,d in links if a==body and b in nodes];need('ShaderNodeBsdfPrincipled' in lobe and 'ShaderNodeBsdfTranslucent' in lobe,'actual original dual material lobes connected')
 chains.append({'actualGateInputNodesAndSockets':sorted((k,z[k][0],z[k][1]) for k in z),'actualMaturePigmentLinkedToSpot':True,'actualGateFeedsExistingBodyTint':True,'actualDualMaterialLobes':sorted(lobe)})
log=next((D/'proof-native-seasonal').glob('*.inspect.log'));need(H(log)=='af2669f7524274a2be917b54f2f4b4b6e9bd07acafe510ff879a7c7e7d937d0a','actual earlier failed original stock proof')
result={'kind':'Actual unchanged C3.7 native raw SDNA source proof of stock label truncation and exact material graph identity; no new native run','actualCompactSHA256':b['compactSHA256'],'actualNeutralRawSHA256':b['neutralRawSHA256'],'actualBindingSHA256':H(binding),'actualEarlierFailedStockLogSHA256':H(log),'actualEarlierFailedStockExit':19,'actualEarlierFailedStockOutput':False,'actualNodeLabelStorage':'SDNA bNode char label[64], first 63 bytes plus NUL. Exact node type/idname and graph links validated using actual native block identities, no raw pointers in receipt.','actualStoredLabelAndNodeTypes':stats,'actualFourAdultNativeGateGraphIdentities':chains,'distinctSourceNativeCheckCorrection':'Use exact stored 63-byte labels for these three nodes and retain all exact graph, key values, live curve and physical juvenile/wood/season assertions. No old wrapper, scene or binding change.','nativeStarted':False}
print(json.dumps(result,indent=2,sort_keys=True))
