// Continuous real-linear AABB relative separation bound inside single
// conservative temporal sweep. Original 1nm eps, strict positive margin,
// source vertex incidence unchanged. Only non-certified pairs returned.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <limits>
#include <cmath>
#include <numeric>
#include <vector>
extern "C" std::int64_t* copper_continuous_prune(const double* box,const std::int64_t* tri,const std::uint8_t* changed,std::int64_t n,std::int64_t dates,std::int64_t* count,std::int64_t* broad,std::int64_t* pruned,double* minmargin){
 std::vector<double> env(box,box+6*n);
 for(std::int64_t d=1;d<dates;++d)for(std::int64_t i=0;i<n;++i){auto A=&env[6*i];auto B=box+(d*n+i)*6;for(int k=0;k<3;++k){A[k]=std::min(A[k],B[k]);A[k+3]=std::max(A[k+3],B[k+3]);}}
 std::vector<std::int64_t> order(n);std::iota(order.begin(),order.end(),0);
 std::sort(order.begin(),order.end(),[&](auto i,auto j){return env[6*i]<env[6*j]||(env[6*i]==env[6*j]&&i<j);});
 std::vector<std::int64_t> out;*broad=0;*pruned=0;*minmargin=std::numeric_limits<double>::infinity();
 for(std::int64_t k=0;k<n;++k){auto i=order[k];auto A=&env[6*i];
  for(std::int64_t l=k+1;l<n;++l){auto j=order[l];auto B=&env[6*j];
   if(B[0]>A[3]+1e-9)break;
   if(!(changed[i]||changed[j]))continue;
   if(A[1]>B[4]+1e-9||B[1]>A[4]+1e-9||A[2]>B[5]+1e-9||B[2]>A[5]+1e-9)continue;
   bool incident=false;for(int a=0;a<3;++a)for(int b=0;b<3;++b)if(tri[3*i+a]==tri[3*j+b])incident=true;
   if(incident)continue;
   for(std::int64_t d=0;d+1<dates;++d){auto X=box+(d*n+i)*6;auto Y=box+(d*n+j)*6;auto X1=X+6*n;auto Y1=Y+6*n;
    bool envelope=true;for(int c=0;c<3;++c){if(std::min(X[c],X1[c])>std::max(Y[c+3],Y1[c+3])+1e-9||std::min(Y[c],Y1[c])>std::max(X[c+3],X1[c+3])+1e-9){envelope=false;break;}}
    if(!envelope)continue;++*broad;
    bool certified=false;for(int c=0;c<3;++c){
     double m=std::max(std::min(X[c]-Y[c+3],X1[c]-Y1[c+3]),std::min(Y[c]-X[c+3],Y1[c]-X1[c+3]));
     double scale=std::max({1.,std::abs(X[c]),std::abs(Y[c]),std::abs(X1[c]),std::abs(Y1[c]),std::abs(X[c+3]),std::abs(Y[c+3]),std::abs(X1[c+3]),std::abs(Y1[c+3])});
     m-=1e-9+64*std::numeric_limits<double>::epsilon()*scale;
     if(m>0){certified=true;*minmargin=std::min(*minmargin,m);break;}
    }
    if(certified){++*pruned;continue;}
    out.push_back(d);out.push_back(std::min(i,j));out.push_back(std::max(i,j));
   }
  }
 }
 *count=static_cast<std::int64_t>(out.size()/3);auto* p=static_cast<std::int64_t*>(std::malloc(out.size()*sizeof(std::int64_t)));if(!out.empty()&&!p){*count=-1;return nullptr;}
 if(!out.empty())std::copy(out.begin(),out.end(),p);return p;
}
extern "C" void copper_free(std::int64_t* p){std::free(p);}
