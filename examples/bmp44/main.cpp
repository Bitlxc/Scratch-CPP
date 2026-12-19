// PixelMill: 24-bit BI_RGB with BITMAPINFOHEADER, fixed file names.
#include <cstdio>
#include <iostream>
#include <vector>
using namespace std;
int main(){
    vector<char> h(54,0);
    FILE* f=fopen("input.bmp","rb");if(!f)return 1;
    int got=fread(h.data(),1,54,f);
    if(got!=54){fclose(f);return 2;}
    int v[10]={};
    for(int i=0;i<10;++i){
        int p=2+i*4;
        v[i]=(h[p]&255)+((h[p+1]&255)<<8)+((h[p+2]&255)<<16)+((h[p+3]&255)<<24);
    }
    if(h[0]!=66 || h[1]!=77 || v[2]!=54 || v[3]!=40 || v[6]!=1572865 || v[7]!=0){fclose(f);return 2;}
    int w=v[4],rows=v[5];
    if(w<1 || w>256 || rows==0 || rows<0-256 || rows>256){fclose(f);return 3;}
    int height=rows;if(rows<0)height=0-rows;
    int pitch=(w*3+3)/4*4;int bytes=pitch*height;
    if(v[0]!=54+bytes || (v[8]!=0 && v[8]!=bytes)){fclose(f);return 2;}
    vector<char> pixels(bytes,0);
    got=fread(pixels.data(),1,bytes,f);fclose(f);if(got!=bytes)return 4;
    for(int mode=0;mode<3;++mode){
        int width=w,high=height;
        if(mode==1){width=height;high=w;}
        if(mode==2){width=w*2;high=height*2;}
        int stride=(width*3+3)/4*4;int total=stride*high;
        vector<char> out(total,0);
        v[0]=total+54;v[4]=width;v[5]=high;v[8]=total;
        for(int i=0;i<10;++i){
            int p=2+i*4;
            for(int k=0;k<4;++k)h[p+k]=char((v[i]>>(8*k))&255);
        }
        for(int y=0;y<high;++y){
            for(int x=0;x<width;++x){
                int sx=x,sy=y;
                if(mode==1){sx=y;sy=height-1-x;}
                if(mode==2){sx=x/2;sy=y/2;}
                if(rows>0)sy=height-1-sy;
                int p=sy*pitch+sx*3,q=(high-1-y)*stride+x*3;
                if(mode==0){
                    int gray=((pixels[p]&255)*7471+(pixels[p+1]&255)*38470+(pixels[p+2]&255)*19595+32768)/65536;
                    out[q]=char(gray);out[q+1]=char(gray);out[q+2]=char(gray);
                }else{out[q]=pixels[p];out[q+1]=pixels[p+1];out[q+2]=pixels[p+2];}
            }
        }
        int ok=0;
        if(mode==0){
            FILE* dst0=fopen("gray.bmp","wb");if(!dst0)return 5;
            ok=fwrite(h.data(),1,54,dst0)==54 && fwrite(out.data(),1,total,dst0)==total;
            if(fclose(dst0)!=0 || !ok)return 6;
        }
        if(mode==1){
            FILE* dst1=fopen("rotate.bmp","wb");if(!dst1)return 5;
            ok=fwrite(h.data(),1,54,dst1)==54 && fwrite(out.data(),1,total,dst1)==total;
            if(fclose(dst1)!=0 || !ok)return 6;
        }
        if(mode==2){
            FILE* dst2=fopen("zoom.bmp","wb");if(!dst2)return 5;
            ok=fwrite(h.data(),1,54,dst2)==54 && fwrite(out.data(),1,total,dst2)==total;
            if(fclose(dst2)!=0 || !ok)return 6;
        }
    }
    cout<<"OK "<<w<<" "<<height<<endl;return 0;
}
