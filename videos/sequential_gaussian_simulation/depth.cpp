// Orthographic depth pass. Render the nearest layer, then composite over annotations.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
using namespace std;
extern "C" void draw(unsigned char* pix,int w,int h,float scale,int n,float* xyz,unsigned char* rgb,int alpha){
 static thread_local vector<float> depth;
 static thread_local vector<int> id;
 static thread_local vector<int> touched;
 if(depth.size()!=size_t(w*h)){depth.assign(w*h,-1.e20f);id.resize(w*h);}
 touched.clear();
 for(int t=0;t<n;t++){
  float *p=xyz+9*t;
  float x=p[0]*scale-.5f,y=p[1]*scale-.5f, u=p[3]*scale-.5f-x,v=p[4]*scale-.5f-y,
        a=p[6]*scale-.5f-x,b=p[7]*scale-.5f-y,det=u*b-a*v;
  if(abs(det)<.0001f)continue;
  int x0=max(0,int(ceil(x+min({0.f,u,a})))),x1=min(w-1,int(floor(x+max({0.f,u,a}))));
  int y0=max(0,int(ceil(y+min({0.f,v,b})))),y1=min(h-1,int(floor(y+max({0.f,v,b}))));
  float B=b/det,A=a/det,U=u/det,V=v/det;
  for(int j=y0;j<=y1;j++){
   for(int i=x0;i<=x1;i++){
    float r=(i-x)*B-(j-y)*A,s=(j-y)*U-(i-x)*V;
    if(r<-.00001f||s<-.00001f||r+s>1.00001f)continue;
    float z=p[2]+r*(p[5]-p[2])+s*(p[8]-p[2]);int k=j*w+i;
    if(z>depth[k]){
     if(depth[k]<-1.e19f)touched.push_back(k);
     id[k]=t;depth[k]=z;
    }
   }
  }
 }
 for(int k:touched){
  auto c=rgb+3*id[k]; auto out=pix+4*k;
  for(int l=0;l<3;l++)out[l]=(out[l]*(255-alpha)+c[2-l]*alpha+127)/255;
  depth[k]=-1.e20f;
 }
}
