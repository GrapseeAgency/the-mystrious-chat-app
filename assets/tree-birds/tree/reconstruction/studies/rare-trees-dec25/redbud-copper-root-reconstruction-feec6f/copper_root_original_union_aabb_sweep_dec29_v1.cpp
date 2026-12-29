// Conservative original/corrected same-date union AABB candidate sweep.
// Only broad phase; exact original strict SAT remains in source Python.
// No arbitrary pair cap, same 1nm overlap tolerance and source vertex IDs.
#include <algorithm>
#include <cstdint>
#include <cstdlib>
#include <numeric>
#include <vector>
extern "C" std::int64_t* copper_pairs(const double* box,const std::int64_t* tri,const std::uint8_t* changed,std::int64_t n,std::int64_t* count){
 std::vector<std::int64_t> order(n);std::iota(order.begin(),order.end(),0);
 std::sort(order.begin(),order.end(),[&](auto i,auto j){return box[6*i]<box[6*j]||(box[6*i]==box[6*j]&&i<j);});
 std::vector<std::int64_t> out;
 for(std::int64_t k=0;k<n;++k){auto i=order[k];auto A=box+6*i;
  for(std::int64_t l=k+1;l<n;++l){auto j=order[l];auto B=box+6*j;
   if(B[0]>A[3]+1e-9)break;
   if(!(changed[i]||changed[j]))continue;
   if(A[1]>B[4]+1e-9||B[1]>A[4]+1e-9||A[2]>B[5]+1e-9||B[2]>A[5]+1e-9)continue;
   bool incident=false;for(int a=0;a<3;++a)for(int b=0;b<3;++b)if(tri[3*i+a]==tri[3*j+b])incident=true;
   if(incident)continue;
   out.push_back(std::min(i,j));out.push_back(std::max(i,j));
  }
 }
 *count=static_cast<std::int64_t>(out.size()/2);
 auto* p=static_cast<std::int64_t*>(std::malloc(out.size()*sizeof(std::int64_t)));
 if(!out.empty()&&!p){*count=-1;return nullptr;}
 if(!out.empty())std::copy(out.begin(),out.end(),p);return p;
}
extern "C" void copper_free(std::int64_t* p){std::free(p);}
