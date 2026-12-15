"""Coordinate-only evaluator of the two native valve surfaces for placement.
It neither changes their topology nor implements gameplay physics."""
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
import numpy as np

class ShellSurface:
    def __init__(self,mesh):
        self.faces=[tuple(p.vertices)for p in mesh.polygons]
        self.materials=[p.material_index for p in mesh.polygons]
        self.edge={}
        self.inc=[[]for _ in mesh.vertices];self.nbr=[[]for _ in mesh.vertices]
        self.output=[]
        for i,ids in enumerate(self.faces):
            carried=[]
            for a,b in zip(ids,ids[1:]+ids[:1]):
                t=min(a,b),max(a,b)
                if t not in self.edge:
                    self.edge[t]=[len(self.edge),[]]
                    self.nbr[a].append(b);self.nbr[b].append(a)
                j,d=self.edge[t];d.append(i);carried.append(j)
                self.inc[a].append(i)
            self.output.append(carried)
        assert all(len(row[1])==2 for row in self.edge.values())
        self.shortcut=(np.array(list(self.edge),'i'),np.array([d for j,d in self.edge.values()],'i'))
        self.patch={}
        for mode in ('outer','inner'):
            slot=0 if mode=='outer'else 1
            polys=[]
            n=len(mesh.vertices);r=len(self.edge)
            for i,(ids,ed) in enumerate(zip(self.faces,self.output)):
                if self.materials[i]==slot:
                    polys.extend([(v,n+ed[j],n+r+i,n+ed[j-1])for j,v in enumerate(ids)])
            self.patch[mode]=polys
        self.P=max(map(len,self.faces));self.R=max(map(len,self.inc))
        self.F=np.array([list(x)+[-1]*(self.P-len(x)) for x in self.faces],'i')
        self.I=np.array([x+[-1]*(self.R-len(x))for x in self.inc],'i')
        self.N=np.array([x+[-1]*(self.R-len(x))for x in self.nbr],'i')
        self.dF=(self.F>=0).sum(1)[:,None]
        self.dV=(self.I>=0).sum(1)[:,None]
    def trees(self,p,which=('outer',)):
        def at(x,ix):return np.concatenate((x,np.zeros((1,3))),axis=0)[ix]
        f=at(p,self.F).sum(1)/self.dF
        edge,nb=self.shortcut
        ed=(p[edge].sum(1)+f[nb].sum(1))*.25
        ve=(at(f,self.I).sum(1)/self.dV+at(p,self.N).sum(1)/self.dV+(self.dV-2)*p)/self.dV
        p2=np.concatenate((ve,ed,f))
        return BVHTree.FromPolygons(p2.tolist(),[poly for q in which for poly in self.patch[q]])
