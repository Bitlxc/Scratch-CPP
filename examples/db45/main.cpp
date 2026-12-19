// PocketDB: two alternating snapshots of a sorted table of signed integers.
#include <cstdio>
#include <iostream>
#include <vector>
using namespace std;

// Header: magic, format, generation, count, checksum. Records follow in key order.
int checksum(int a[]){
    int h=317;
    for(int i=0;i<5+a[3]*2;++i){
        if(i!=4){
            for(int k=0;k<4;++k)h=(h*131+((a[i]>>(k*8))&255))%10000019;
        }
    }
    return h;
}
int readSlot(int a[],int slot){
    int bytes=0;
    if(slot==0){
        FILE* f=fopen("pocketA.sav","rb");if(!f)return 0;
        bytes=fread(a,1,32789,f);if(fclose(f)!=0)return -1;
    }else{
        FILE* f=fopen("pocketB.sav","rb");if(!f)return 0;
        bytes=fread(a,1,32789,f);if(fclose(f)!=0)return -1;
    }
    if(bytes<20 || a[0]!=450123 || a[1]!=1 || a[2]<1 || a[2]>999999999)return -1;
    if(a[3]<0 || a[3]>4096 || bytes!=20+a[3]*8)return -1;
    if(a[4]!=checksum(a))return -1;
    for(int i=1;i<a[3];++i)if(a[5+i*2]<=a[3+i*2])return -1;
    return a[2];
}
int saveSlot(int a[],int slot){
    int words=5+a[3]*2;int written=0;
    a[4]=checksum(a);
    if(slot==0){
        FILE* f=fopen("pocketA.sav","wb");if(!f)return 0;
        written=fwrite(a,4,words,f);if(fclose(f)!=0)return 0;
    }else{
        FILE* f=fopen("pocketB.sav","wb");if(!f)return 0;
        written=fwrite(a,4,words,f);if(fclose(f)!=0)return 0;
    }
    return written==words;
}
int lower(int a[],int key){
    int lo=0,hi=a[3];
    while(lo<hi){int mid=(lo+hi)/2;if(a[5+2*mid]<key)lo=mid+1;else hi=mid;}
    return lo;
}
int command(int line[],int args[]){
    int i=0;while(line[i]==32)++i;
    if(line[i]==0)return 0;
    int op=line[i];++i;
    if(op>=97 && op<=122)op-=32;
    if(line[i]!=32 && line[i]!=0)return -1;
    int n=0;
    while(line[i]!=0){
        while(line[i]==32)++i;if(line[i]==0)break;
        if(n>=2)return -1;
        int sign=1;if(line[i]==45){sign=-1;++i;}
        if(line[i]<48 || line[i]>57)return -1;
        int x=0;
        while(line[i]>=48 && line[i]<=57){
            if(x>99999999)return -1;
            x=x*10+line[i]-48;++i;
        }
        if(line[i]!=32 && line[i]!=0)return -1;
        args[n]=sign*x;++n;
    }
    if(n==2 && (op==80 || op==82))return op;
    if(n==1 && (op==71 || op==68))return op;
    if(n==0 && (op==67 || op==78 || op==81 || op==72))return op;
    return -1;
}
int edit(int a[],int op,int key,int value){
    int count=a[3];int i=lower(a,key);int pos=5+2*i;
    int found=i<count && a[pos]==key;
    if(op==82){
        while(i<count && a[5+2*i]<=value){cout<<a[5+2*i]<<" "<<a[6+2*i]<<endl;++i;}
        cout<<"END"<<endl;return 0;
    }
    if(op==71){if(found)cout<<a[pos+1]<<endl;else cout<<"MISS"<<endl;return 0;}
    if(op==68){
        if(!found){cout<<"MISS"<<endl;return 0;}
        for(int j=pos;j<3+count*2;++j)a[j]=a[j+2];
        a[3]-=1;cout<<"DELETED"<<endl;return 1;
    }
    if(!found){
        if(count==4096){cout<<"FULL"<<endl;return 0;}
        for(int j=4+count*2;j>=pos;--j)a[j+2]=a[j];
        a[3]+=1;a[pos]=key;cout<<"INSERT"<<endl;
    }else cout<<"UPDATE"<<endl;
    a[pos+1]=value;return 1;
}
int main(){
    vector<int> db(8198,0);vector<int> alternate(8198,0);
    int first=readSlot(db.data(),0);int second=readSlot(alternate.data(),1);
    if(first<=0 && second<=0 && (first<0 || second<0)){cout<<"CORRUPT"<<endl;return 2;}
    int active=0;
    if(first==0 && second==0){active=1;db[0]=450123;db[1]=1;}
    else if(second>first){active=1;for(int i=0;i<5+alternate[3]*2;++i)db[i]=alternate[i];}
    if(first<0 || second<0)cout<<"RECOVERED"<<endl;
    cout<<"READY "<<db[2]<<" "<<db[3]<<endl;
    int dirty=0;int line[97];int args[2]={};
    while(true){
        int len=0,overflow=0;int ch=cin.get();
        while(ch!=-1 && ch!=10){
            if(ch==9 || ch==13)ch=32;
            if(len>=96 || ch==0)overflow=1;else{line[len]=ch;++len;}
            ch=cin.get();
        }
        line[len]=0;
        int op=command(line,args);if(overflow)op=-1;
        if(op==81)break;
        if(op<0)cout<<"ERROR"<<endl;
        else if(op==72)cout<<"P key value | G key | D key | R low high | N count | C commit | Q discard and exit"<<endl;
        else if(op==78)cout<<db[3]<<endl;
        else if(op==67){
            if(dirty){
                if(db[2]>=999999999){cout<<"LIMIT"<<endl;return 3;}
                db[2]+=1;
                if(!saveSlot(db.data(),1-active)){cout<<"WRITE ERROR"<<endl;return 3;}
                active=1-active;dirty=0;
            }
            cout<<"COMMIT "<<db[2]<<endl;
        }else if(op>0){if(edit(db.data(),op,args[0],args[1]))dirty=1;}
        if(ch==-1)break;
    }
    if(dirty)cout<<"DISCARDED"<<endl;
    return 0;
}
