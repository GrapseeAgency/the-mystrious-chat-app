"""Exact V4 editorial source-time map. All 288 output frames are distinct native source dates."""
W,H,FPS,N=384,682,16,288
IDENTITY={"ginkgo":("Autumn-Gold-Ginkgo-Sun-Through-the-Fans-v4.blend","Autumn Gold Ginkgo | Sun Through the Fans",418591,"968567e0b7fc955be6bff4a5c8ec81352755e20d779d9c0ac43cc2cd40d8850f")}
FRAMES={}
base=[(42,1,110,"full"),(38,111,220,"full"),(42,221,330,"full"),(36,331,436,"full")]
tail={"ginkgo":[(12,437,450,"full"),(16,451,466,"detail"),(32,467,526,"full"),(36,527,576,"full"),(20,577,617,"full"),(14,618,640,"full")]}
for kind,more in tail.items():
 a=tuple((lo+round((hi-lo)*i/(num-1)),view) for num,lo,hi,view in base+more for i in range(num))
 assert len(a)==N and a[0][0]==1 and a[-1][0]==640 and all(x[0]<y[0] for x,y in zip(a,a[1:]))
 assert sum(1 for f,v in a if v=="detail")==16
 FRAMES[kind]=a
DETAIL_REF={"ginkgo":456}
PROOF={"ginkgo":{"nursery":26,"summer":506,"autumn":572,"winter":615,"return":640,"detail":456}}
VIEWS=tuple(PROOF["ginkgo"])
def fn(kind,index,frame,view):
 if index<0:return f"Rare-V4-{kind}-Proof-{view}-f{frame:04d}.png"
 return f"Rare-V4-{kind}-{index:04d}.png"
def batch(k,mode,start=0,count=0,proof=None):
 if mode=="proof":
  if start or count or proof not in VIEWS:raise ValueError("one exact native scout only")
  return [(-1,PROOF[k][proof],proof)]
 if mode!="film" or not (type(start)==type(count)==int and 0<=start<N and 1<=count<=4 and start+count<=N) or proof is not None:
  raise ValueError("denser V4 film chunk at most four distinct source-native frames")
 return [(i,*FRAMES[k][i]) for i in range(start,start+count)]
