"""Exact V3 editorial source-time map. All 288 output frames are distinct native source dates."""
W,H,FPS,N=384,682,16,288
IDENTITY={
 "sweetgum":("American-Sweetgum-Crown-of-Embers-v3.blend","American Sweetgum | Crown of Embers",174179,"aadb96b13b43b2a48e194db3951fa2b77177e5069884aa9baa15191da700cc5a"),
 "ginkgo":("Autumn-Gold-Ginkgo-A-Canopy-of-Gold-v3.blend","Autumn Gold Ginkgo | A Canopy of Gold",286217,"11ae721aea6f60b776340352f0126bd4071457360a7b4f468abbb793f8fb743a")}
FRAMES={}
base=[(42,1,110,"full"),(38,111,220,"full"),(42,221,330,"full"),(36,331,436,"full")]
tail={
 "sweetgum":[(38,437,526,"full"),(13,527,545,"full"),(16,546,561,"detail"),
             (30,562,591,"full"),(19,592,617,"full"),(14,618,640,"full")],
 "ginkgo":[(12,437,450,"full"),(16,451,466,"detail"),(32,467,526,"full"),
           (36,527,576,"full"),(20,577,617,"full"),(14,618,640,"full")]}
for kind,more in tail.items():
 a=tuple((lo+round((hi-lo)*i/(num-1)),view) for num,lo,hi,view in base+more for i in range(num))
 assert len(a)==N and a[0][0]==1 and a[-1][0]==640 and all(x[0]<y[0] for x,y in zip(a,a[1:]))
 assert sum(1 for f,v in a if v=="detail")==16
 FRAMES[kind]=a
DETAIL_REF={"sweetgum":553,"ginkgo":456}
PROOF={"sweetgum":{"nursery":26,"summer":506,"autumn":566,"winter":615,"return":640,"detail":553},
       "ginkgo":{"nursery":26,"summer":506,"autumn":572,"winter":615,"return":640,"detail":456}}
VIEWS=tuple(PROOF["sweetgum"])
def fn(kind,index,frame,view):
 if index<0:return f"Rare-V3-{kind}-Proof-{view}-f{frame:04d}.png"
 return f"Rare-V3-{kind}-{index:04d}.png"
def batch(k,mode,start=0,count=0,proof=None):
 if mode=="proof":
  if start or count or proof not in VIEWS:raise ValueError("one exact native scout only")
  return [(-1,PROOF[k][proof],proof)]
 if mode!="film" or not (type(start)==type(count)==int and 0<=start<N and 1<=count<=4 and start+count<=N) or proof is not None:
  raise ValueError("denser V3 film chunk at most four distinct source-native frames")
 return [(i,*FRAMES[k][i]) for i in range(start,start+count)]
