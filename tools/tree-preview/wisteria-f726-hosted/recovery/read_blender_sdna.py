"""Read-only bounded Blender 4.3 SDNA index; never imports bpy or resolves external references."""
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import math
import mmap
import re
import struct

PIN = "dec8e3fa03ba8aa1b2b6093822dba2b9c6556f2f2532708e8d69c2ab08793b51"
RAW = 506751409

def need(cond, message):
    if not cond:
        raise ValueError(message)

@dataclass(frozen=True, slots=True)
class Block:
    code: bytes
    size: int
    address: int
    struct: int
    count: int
    start: int

@dataclass(frozen=True, slots=True)
class Field:
    type: str
    pointer: bool
    count: int
    offset: int
    unit: int

@dataclass(frozen=True, slots=True)
class Row:
    kind: str
    off: int
    addr: int

class Blend:
    def __init__(self, fp, *, exact=True):
        self.data = m = mmap.mmap(fp.fileno(), 0, access=mmap.ACCESS_READ)
        if exact:
            need(len(m)==RAW and hashlib.sha256(m).hexdigest()==PIN, "Wrong original decoded archive")
        need(m[0:12]==b"BLENDER-v403", "Expected little-endian 64-bit Blender v403")
        self.blocks=[]; self.types=[]; p=12
        while p+24<=len(m):
            c,size,addr,sdna,num=struct.unpack_from("<4sIQII",m,p)
            p+=24
            if c==b"ENDB":
                need(size==0 and p==len(m),"Invalid file end")
                break
            need(size>0 and p+size<=len(m) and len(self.blocks)<1000000,"Invalid or oversized block index")
            self.blocks.append(Block(c,size,addr,sdna,num,p)); p+=size
        else:
            raise ValueError("Missing terminal Blender block")
        dn=[b for b in self.blocks if b.code==b"DNA1"]
        need(len(dn)==1,"Missing unique DNA1")
        self._dna(m[dn[0].start:dn[0].start+dn[0].size])
        self.exact={}
        for b in self.blocks:
            if not b.address:continue
            other=self.exact.get(b.address)
            self.exact[b.address]=b if other is None else (*other,b) if isinstance(other,tuple) else (other,b)
        self.by_kind=defaultdict(list)
        for b in self.blocks:
            if b.code==b"DNA1":continue
            if b.struct<len(self.types) and b.count>0:
                kind=self.types[b.struct]
                if b.count*self.sizes[kind]==b.size:
                    self.by_kind[kind].append(b)
        self.layouts={}
        self.aligns={}
    def _dna(self,d):
        p=0
        def tag(t):
            nonlocal p
            need(d[p:p+4]==t,"Malformed SDNA section"); p+=4
        def n():
            nonlocal p
            v=struct.unpack_from("<I",d,p)[0]; p+=4; return v
        def strs(t):
            nonlocal p
            tag(t); z=n()
            need(0<z<30000,"Invalid SDNA string count")
            a=[]
            for _ in range(z):
                q=d.index(0,p); a.append(d[p:q].decode("ascii"));p=q+1
            p=(p+3)&~3
            return a
        tag(b"SDNA")
        names=strs(b"NAME"); types=strs(b"TYPE")
        tag(b"TLEN")
        sizes=struct.unpack_from("<"+"H"*len(types),d,p);p=(p+2*len(types)+3)&~3
        self.sizes=dict(zip(types,sizes))
        tag(b"STRC"); count=n()
        need(0<count<10000,"Invalid SDNA type count")
        self.members={}
        for _ in range(count):
            typ,k=struct.unpack_from("<HH",d,p);p+=4
            self.types.append(types[typ]);a=[]
            for _ in range(k):
                ft,fn=struct.unpack_from("<HH",d,p);p+=4
                a.append((types[ft],names[fn]))
            self.members[types[typ]]=a
        need(p<=len(d) and "Link" in self.members,"Malformed SDNA index")
    def layout(self,kind):
        if kind in self.layouts:return self.layouts[kind]
        if kind not in self.members:
            need(kind in self.sizes,"Unknown SDNA field type")
            self.aligns[kind]=max(1,min(8,self.sizes[kind]))
            return {}
        at=0; align=1; out={}
        for ft,s in self.members[kind]:
            ptr="*" in s.split("[",1)[0]
            cnt=math.prod(int(v) for v in re.findall(r"\[(\d+)\]",s))
            if ptr:
                unit=a=8
            else:
                self.layout(ft); unit=self.sizes[ft];a=self.aligns[ft]
            at=(at+a-1)//a*a
            name=re.sub(r"\[.*","",s)
            name=name.strip("*()")
            need(name not in out,"Duplicate SDNA field "+kind+"."+name)
            out[name]=Field(ft,ptr,cnt,at,unit)
            at+=unit*cnt; align=max(align,a)
        need((at+align-1)//align*align==self.sizes[kind],f"SDNA ABI disagrees for {kind}: {at}/{align} vs {self.sizes[kind]}")
        self.aligns[kind]=align;self.layouts[kind]=out
        return out
    def field(self,row,name):
        return self.layout(row.kind)[name]
    def ptr(self,row,name):
        f=self.field(row,name);need(f.pointer and f.count==1, "Not a single pointer "+name)
        return struct.unpack_from("<Q",self.data,row.off+f.offset)[0]
    def nums(self,row,name,fmt):
        f=self.field(row,name)
        need(not f.pointer and struct.calcsize("<"+fmt)==f.unit,"Mismatched scalar width "+row.kind+"."+name)
        return struct.unpack_from("<"+fmt*f.count,self.data,row.off+f.offset)
    def num(self,row,name,fmt):
        a=self.nums(row,name,fmt);need(len(a)==1,"Not a scalar "+name)
        return a[0]
    def string(self,row,name):
        f=self.field(row,name)
        need(not f.pointer and f.unit==1,"Not a bounded fixed text field")
        return self.data[row.off+f.offset:row.off+f.offset+f.count].split(b"\0",1)[0].decode("utf8")
    def embed(self,row,name):
        f=self.field(row,name)
        need(not f.pointer and f.count==1 and f.type in self.members,"Not a single embedded struct")
        return Row(f.type,row.off+f.offset,row.addr+f.offset)
    def _direct(self,addr,kind=None):
        b=self.exact.get(addr,())
        if isinstance(b,Block):b=(b,)
        if kind is not None:
            b=[i for i in b if i.struct<len(self.types) and self.types[i.struct]==kind]
        need(len(b)==1, f"Unresolved saved {kind or 'data'} pointer")
        return b[0]
    def row(self,addr,kind=None):
        b=self._direct(addr,kind)
        k=self.types[b.struct]
        need(self.sizes[k]<=b.size and self.sizes[k]>0,"Truncated saved struct")
        return Row(k,b.start,addr)
    def refs(self,kind):
        for b in self.by_kind[kind]:
            for i in range(b.count):
                n=i*self.sizes[kind]
                yield Row(kind,b.start+n,b.address+n)
    def data_string(self,addr):
        b=self._direct(addr)
        need(0<b.size<=4096,"Unbounded Blender data string")
        z=self.data.find(b"\0",b.start,b.start+b.size)
        need(z>=0,"Missing data string terminator")
        return self.data[b.start:z].decode("utf8")
    def list(self,row,name,kind=None,limit=50000):
        base=self.embed(row,name)
        p=self.ptr(base,"first"); end=self.ptr(base,"last")
        prev=0; seen=set()
        while p:
            need(len(seen)<limit and p not in seen,"Cyclic or oversized saved list")
            seen.add(p); v=self.row(p,kind)
            need(self.ptr(v,"prev")==prev, "Broken saved bidirectional list")
            yield v
            prev=p;p=self.ptr(v,"next")
        need(prev==end,"Saved list tail mismatch")
    def id(self,row):
        a=self.embed(row,"id")
        need(not self.ptr(a,"lib") and not self.ptr(a,"override_library"),"Linked or overridden identity")
        return self.string(a,"name")[2:]
    def close(self):
        self.data.close()

