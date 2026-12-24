"""Exact V2 editorial source-time map; only actual distinct native frames, silent 18 s at 16 fps."""
W,H,FPS,N=384,682,16,288
PREFIX={"sweetgum":(7708502,"aadb96b13b43b2a48e194db3951fa2b77177e5069884aa9baa15191da700cc5a","American-Sweetgum-The-First-Star-Opens-v2.blend","American Sweetgum | The First Star Opens"),
        "ginkgo":(9799448,"11ae721aea6f60b776340352f0126bd4071457360a7b4f468abbb793f8fb743a","Autumn-Gold-Ginkgo-Short-Shoots-Clear-Light-v2.blend","Autumn Gold Ginkgo | Short Shoots, Clear Light")}
FRAMES={}
start=[(58,1,180,"full"),(62,181,330,"full"),(42,331,436,"full")]
tail={
 "sweetgum":[(22,437,476,"full"),(27,477,526,"full"),(12,527,545,"full"),(16,546,561,"detail"),
             (23,562,591,"full"),(15,592,617,"full"),(11,618,640,"full")],
 "ginkgo":[(10,437,450,"full"),(16,451,466,"detail"),(32,467,526,"full"),(40,527,585,"full"),
           (17,586,617,"full"),(11,618,640,"full")]}
for kind,more in tail.items():
 a=tuple((lo+round((hi-lo)*i/(num-1)),view) for num,lo,hi,view in start+more for i in range(num))
 assert len(a)==N and a[0][0]==1 and a[-1][0]==640 and all(x[0]<y[0] for x,y in zip(a,a[1:]))
 assert sum(1 for f,v in a if v=="detail")==16
 FRAMES[kind]=a
DETAIL_REF={"sweetgum":553,"ginkgo":456}
PROOF={"sweetgum":{"nursery":26,"summer":506,"autumn":566,"winter":615,"return":640,"detail":553},
       "ginkgo":{"nursery":26,"summer":506,"autumn":572,"winter":615,"return":640,"detail":456}}
VIEWS=tuple(PROOF["sweetgum"])
def fn(k,index,frame,view):
 if index<0:return f"Rare-V2-{k}-Proof-{view}-f{frame:04d}.png"
 return f"Rare-V2-{k}-{index:04d}.png"
def batch(k,mode,start=0,count=0,proof=None):
 if mode=="proof":
  if start or count or proof not in VIEWS:raise ValueError("one exact proof only")
  return [(-1,PROOF[k][proof],proof)]
 if mode!="film" or not (type(start)==type(count)==int and 0<=start<N and 1<=count<=6 and start+count<=N) or proof is not None:
  raise ValueError("film chunk at most six distinct frames")
 return [(i,*FRAMES[k][i]) for i in range(start,start+count)]
