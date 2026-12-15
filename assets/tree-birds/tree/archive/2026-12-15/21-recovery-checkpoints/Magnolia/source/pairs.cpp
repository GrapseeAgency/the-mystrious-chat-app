// Fast double precision triangle crossings between pairs of moving leaves.
// Each template keeps its own triangle order; each placement gets fresh boxes.
#include <vector>
#include <array>
#include <algorithm>
#include <cmath>
#include <limits>
#include <cstdint>
using namespace std;
struct P {
 double p[3]; double operator[](int i)const{return p[i];}
 double& operator[](int i){return p[i];}
 P operator+(P b)const{return {{p[0]+b[0],p[1]+b[1],p[2]+b[2]}};}
 P operator-(P b)const{return {{p[0]-b[0],p[1]-b[1],p[2]-b[2]}};}
 P operator*(double x)const{return {{p[0]*x,p[1]*x,p[2]*x}};}
 double dot(P q)const{return p[0]*q[0]+p[1]*q[1]+p[2]*q[2];}
 P cross(P b)const{return {{p[1]*b[2]-p[2]*b[1],p[2]*b[0]-p[0]*b[2],p[0]*b[1]-p[1]*b[0]}};}
};
struct T {int a,b,c;};
struct Box {
 P a,b;
 Box():a{{1e9,1e9,1e9}},b{{-1e9,-1e9,-1e9}}{}
 void add(P q){for(int i=0;i<3;i++){a[i]=min(a[i],q[i]);b[i]=max(b[i],q[i]);}}
 bool meets(const Box& h)const{for(int i=0;i<3;i++)if(h.b[i]<a[i]||h.a[i]>b[i])return false;return true;}
};
static inline bool crosses(P a,P b,P c,P p,P q) {
 P x=b-a, y=c-a, z=q-p;
 P H=z.cross(y),s=p-a;
 double det=x.dot(H); if(abs(det)<1e-19)return false;
 double u=s.dot(H)/det; if(u<0||u>1)return false;
 P r=s.cross(x);
 double v=z.dot(r)/det; if(v<0||u+v>1)return false;
 double t=y.dot(r)/det;return t>=0&&t<=1;
}
static inline bool pairHit(P a,P b,P c,P d,P e,P f) {
 return crosses(a,b,c,d,e)||crosses(a,b,c,e,f)||crosses(a,b,c,f,d)||
        crosses(d,e,f,a,b)||crosses(d,e,f,b,c)||crosses(d,e,f,c,a);
}
struct Cut {int start,end,left,right;};
struct Parent {
 const P* q;
 int n;
 vector<T> tri;
 vector<Cut> cuts;
 int build(int i,int j){
    int node=cuts.size(); cuts.push_back({i,j,-1,-1});
    if(j-i>5){
      auto cent=[&](T x){return q[x.a]+q[x.b]+q[x.c];};
      Box b; for(int k=i;k<j;k++)b.add(cent(tri[k]));
      P r=b.b-b.a; int axis=r[0]>r[1]?0:1;if(r[2]>r[axis])axis=2;
      int mid=(i+j)/2;
      nth_element(tri.begin()+i,tri.begin()+mid,tri.begin()+j,[&](T x,T y){return cent(x)[axis]<cent(y)[axis];});
      int l=build(i,mid),ri=build(mid,j);cuts[node].left=l;cuts[node].right=ri;
    }
    return node;
 }
};
struct Shape {
 const Parent* parent;
 vector<P> q;
 vector<Box> bounds;
 void set(const Parent& p,const P *a,P o) {
    parent=&p; q.resize(p.n);bounds.resize(p.cuts.size());
    for(int i=0;i<p.n;i++){
        P v=p.q[i];
        q[i]=o+P{{a[0].dot(v),a[1].dot(v),a[2].dot(v)}};
    }
    for(int i=(int)bounds.size()-1;i>=0;i--){
        const Cut& c=p.cuts[i];Box b;
        if(c.left==-1){for(int k=c.start;k<c.end;k++){
            T t=p.tri[k];b.add(q[t.a]);b.add(q[t.b]);b.add(q[t.c]);
        }}else {
            const Box &l=bounds[c.left],&r=bounds[c.right];
            b.add(l.a);b.add(l.b);b.add(r.a);b.add(r.b);
        }
        bounds[i]=b;
    }
 }
 bool hit(const Shape& z,int l=0,int r=0)const {
    if(!bounds[l].meets(z.bounds[r]))return false;
    const Cut& ca=parent->cuts[l];const Cut& cb=z.parent->cuts[r];
    if(ca.left!=-1 && (cb.left==-1 || ca.end-ca.start>=cb.end-cb.start))
        return hit(z,ca.left,r)||hit(z,ca.right,r);
    if(cb.left!=-1)return hit(z,l,cb.left)||hit(z,l,cb.right);
    for(int i=ca.start;i<ca.end;i++) for(int j=cb.start;j<cb.end;j++){
        T a=parent->tri[i],b=z.parent->tri[j];
        if(pairHit(q[a.a],q[a.b],q[a.c],z.q[b.a],z.q[b.b],z.q[b.c]))return true;
    }
    return false;
 }
};
static vector<Parent> data_;
extern "C" void prepare(int n,int nv,int nt,const P* proto,const T* tris){
 data_.clear();data_.resize(n);
 for(int i=0;i<n;i++){
    auto& q=data_[i];q.q=proto+i*nv;q.n=nv;q.tri.assign(tris,tris+nt);q.build(0,nt);
 }
}
// First input leaf is the subject. Test all supplied local poses against all
// neighbours, reporting the identities rather than relying on a pair count.
extern "C" void evaluate(int count,int tests,const int* donor,const P* loc,
                         const P* pose,const P* options,int8_t* output){
 vector<Shape> nearby(count);
 for(int j=1;j<count;j++)
    nearby[j].set(data_[donor[j]],pose+3*j,loc[j]);
 Shape mobile;
 for(int i=0;i<tests;i++){
    mobile.set(data_[donor[0]],options+3*i,loc[0]);
    for(int j=1;j<count;j++)
        output[i*(count-1)+j-1]=mobile.hit(nearby[j]);
 }
}

