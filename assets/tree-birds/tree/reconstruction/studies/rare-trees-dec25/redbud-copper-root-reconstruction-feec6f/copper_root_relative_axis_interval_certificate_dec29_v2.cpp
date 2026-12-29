// Actual source real-linear triangle trajectory physical separation.
// Use only original SAT axis families, fixed at each subinterval midpoint.
// Endpoint projections along fixed normal are linear throughout interval.
// No relaxation of original 1nm margin. Unresolved brackets explicitly held.
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <limits>
struct V{double x,y,z;};
V operator-(V a,V b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
V operator+(V a,V b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
V operator*(V a,double t){return {a.x*t,a.y*t,a.z*t};}
double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
using Tri=std::array<V,3>;
Tri tr(const double* P,std::int64_t i){Tri a;for(int k=0;k<3;++k)a[k]={P[9*i+3*k],P[9*i+3*k+1],P[9*i+3*k+2]};return a;}
Tri lerp(const Tri&a,const Tri&b,double t){Tri q;for(int j=0;j<3;++j)q[j]=a[j]*(1-t)+b[j]*t;return q;}
double sep(const Tri& A0,const Tri& A1,const Tri& B0,const Tri& B1,V n){
 double d=std::sqrt(dot(n,n));if(d<=1e-20)return -1.;
 n=n*(1./d);double am[2],ax[2],bm[2],bx[2],sz=0.;
 auto get=[&](const Tri&a,double&m,double&x){m=x=dot(a[0],n);for(int i=1;i<3;++i){double p=dot(a[i],n);m=std::min(m,p);x=std::max(x,p);}sz=std::max(sz,std::max(std::abs(m),std::abs(x)));};
 get(A0,am[0],ax[0]);get(A1,am[1],ax[1]);get(B0,bm[0],bx[0]);get(B1,bm[1],bx[1]);
 return std::max(std::min(am[0]-bx[0],am[1]-bx[1]),std::min(bm[0]-ax[0],bm[1]-ax[1]))-1e-9-64*std::numeric_limits<double>::epsilon()*std::max(1.,sz);
}
double certificate(const Tri&A0,const Tri&A1,const Tri&B0,const Tri&B1){
 Tri A=lerp(A0,A1,.5),B=lerp(B0,B1,.5);V ea[3],eb[3];for(int i=0;i<3;++i){ea[i]=A[(i+1)%3]-A[i];eb[i]=B[(i+1)%3]-B[i];}V na=cross(ea[0],ea[1]),nb=cross(eb[0],eb[1]);
 double m=sep(A0,A1,B0,B1,na);if(m>0)return m;
 m=sep(A0,A1,B0,B1,nb);if(m>0)return m;
 for(int i=0;i<3;++i)for(int j=0;j<3;++j){m=sep(A0,A1,B0,B1,cross(ea[i],eb[j]));if(m>0)return m;}
 for(int i=0;i<3;++i){m=sep(A0,A1,B0,B1,cross(na,ea[i]));if(m>0)return m;m=sep(A0,A1,B0,B1,cross(nb,eb[i]));if(m>0)return m;}
 return -1.;
}
bool recurse(const Tri&A0,const Tri&A1,const Tri&B0,const Tri&B1,int depth,int&steps,int&maxdepth,double&margin,double a,double b,double&holda,double&holdb){
 ++steps;maxdepth=std::max(maxdepth,depth);double m=certificate(A0,A1,B0,B1);
 if(m>0){margin=std::min(margin,m);return true;}
 if(depth==10){holda=a;holdb=b;return false;}
 auto Am=lerp(A0,A1,.5),Bm=lerp(B0,B1,.5);double c=(a+b)*.5;
 if(!recurse(A0,Am,B0,Bm,depth+1,steps,maxdepth,margin,a,c,holda,holdb))return false;
 return recurse(Am,A1,Bm,B1,depth+1,steps,maxdepth,margin,c,b,holda,holdb);
}
extern "C" void copper_interval_certificate(const double* P,const double* Q,const std::int64_t* pairs,std::int64_t n,std::int64_t count,double* result){
 for(std::int64_t k=0;k<count;++k){auto s=pairs[3*k],i=pairs[3*k+1],j=pairs[3*k+2];double a=s*.05,b=(s+1)*.05;Tri A0=tr(P,i),A1=tr(Q,i),B0=tr(P,j),B1=tr(Q,j);int steps=0,depth=0;double margin=std::numeric_limits<double>::infinity(),ha=0.,hb=0.;
 auto aa=lerp(A0,A1,a),ab=lerp(A0,A1,b),ba=lerp(B0,B1,a),bb=lerp(B0,B1,b);
 // Additional exact continuous relative-coordinate broad exclusion:
 // if both endpoint projection ranges are strictly separated on same
 // fixed coordinate axis, linear vertex trajectories stay separated.
 // Only unresolved broad pairs reach the unchanged SAT-axis certificate.
 double broad=std::max({sep(aa,ab,ba,bb,{1.,0.,0.}),sep(aa,ab,ba,bb,{0.,1.,0.}),sep(aa,ab,ba,bb,{0.,0.,1.})});
 bool broadok=broad>0.;bool ok=broadok;
 if(broadok){margin=broad;steps=1;}else ok=recurse(aa,ab,ba,bb,0,steps,depth,margin,a,b,ha,hb);
 result[6*k]=broadok?2.:(ok?1.:0.);result[6*k+1]=steps;result[6*k+2]=depth;result[6*k+3]=std::isfinite(margin)?margin:0.;result[6*k+4]=ha;result[6*k+5]=hb;
 }
}
