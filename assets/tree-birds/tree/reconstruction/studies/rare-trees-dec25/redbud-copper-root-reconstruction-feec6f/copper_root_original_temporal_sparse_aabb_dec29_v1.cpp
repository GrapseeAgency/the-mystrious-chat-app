// Exact sampled AABB candidates over a single all-date conservative
// envelope. Per-date same original/corrected box predicate and original
// source incident IDs. Each pair visited once, no arbitrary pair cap.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <numeric>
#include <vector>
extern "C" std::int64_t* copper_temporal(const double* box,const std::int64_t* tri,const std::uint8_t* changed,std::int64_t n,std::int64_t dates,std::int64_t* count){
 std::vector<double> env(box,box+6*n);
 for(std::int64_t d=1;d<dates;++d)for(std::int64_t i=0;i<n;++i){auto A=&env[6*i];auto B=box+(d*n+i)*6;for(int k=0;k<3;++k){A[k]=std::min(A[k],B[k]);A[k+3]=std::max(A[k+3],B[k+3]);}}
 std::vector<std::int64_t> order(n);std::iota(order.begin(),order.end(),0);
 std::sort(order.begin(),order.end(),[&](auto i,auto j){return env[6*i]<env[6*j]||(env[6*i]==env[6*j]&&i<j);});
 std::vector<std::int64_t> out;
 for(std::int64_t k=0;k<n;++k){auto i=order[k];auto A=&env[6*i];
  for(std::int64_t l=k+1;l<n;++l){auto j=order[l];auto B=&env[6*j];
   if(B[0]>A[3]+1e-9)break;
   if(!(changed[i]||changed[j]))continue;
   if(A[1]>B[4]+1e-9||B[1]>A[4]+1e-9||A[2]>B[5]+1e-9||B[2]>A[5]+1e-9)continue;
   bool incident=false;for(int a=0;a<3;++a)for(int b=0;b<3;++b)if(tri[3*i+a]==tri[3*j+b])incident=true;
   if(incident)continue;
   for(std::int64_t d=0;d<dates;++d){auto X=box+(d*n+i)*6;auto Y=box+(d*n+j)*6;
    if(X[0]>Y[3]+1e-9||Y[0]>X[3]+1e-9||X[1]>Y[4]+1e-9||Y[1]>X[4]+1e-9||X[2]>Y[5]+1e-9||Y[2]>X[5]+1e-9)continue;
    out.push_back(d);out.push_back(std::min(i,j));out.push_back(std::max(i,j));
   }
  }
 }
 *count=static_cast<std::int64_t>(out.size()/3);auto* p=static_cast<std::int64_t*>(std::malloc(out.size()*sizeof(std::int64_t)));if(!out.empty()&&!p){*count=-1;return nullptr;}
 if(!out.empty())std::copy(out.begin(),out.end(),p);return p;
}
extern "C" void copper_free(std::int64_t* p){std::free(p);}
