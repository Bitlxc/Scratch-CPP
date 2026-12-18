#include <iostream>
// Partial pivoting. A solution is returned as a separate object, preserving the input.
class System {
public:
    double a[6][7];
    double x[6];
    int status, swaps;
    System() {
        status=0; swaps=0;
        for(int i=0;i<6;++i) {
            x[i]=0.0;
            for(int j=0;j<7;++j) a[i][j]=0.0;
        }
    }
    void set(int r,int c,double value) { a[r][c]=value; }
    double magnitude(double v) const { if(v<0.0) return -v; return v; }
    System solve(int n,double eps) const {
        System out;
        if(n<1 || n>6 || eps<=0.0) out.status=2;
        if(out.status==0) {
            for(int i=0;i<n;++i) {
                for(int j=0;j<=n;++j) out.a[i][j]=a[i][j];
            }
        }
        for(int k=0;k<n && out.status==0;++k) {
            int best=k;
            for(int i=k+1;i<n;++i) {
                if(magnitude(out.a[i][k])>magnitude(out.a[best][k])) best=i;
            }
            if(magnitude(out.a[best][k])<=eps) out.status=1;
            else {
                if(best!=k) {
                    for(int j=k;j<=n;++j) {
                        double tmp=out.a[k][j];
                        out.a[k][j]=out.a[best][j];
                        out.a[best][j]=tmp;
                    }
                    out.swaps+=1;
                }
                for(int i=k+1;i<n;++i) {
                    double factor=out.a[i][k]/out.a[k][k];
                    out.a[i][k]=0.0;
                    for(int j=k+1;j<=n;++j) out.a[i][j]-=factor*out.a[k][j];
                }
            }
        }
        if(out.status==0) {
            for(int i=n-1;i>=0;--i) {
                double rhs=out.a[i][n];
                for(int j=i+1;j<n;++j) rhs-=out.a[i][j]*out.x[j];
                out.x[i]=rhs/out.a[i][i];
            }
        }
        return out;
    }
};
int main() {
    System s;
    s.set(0,0,2.0);s.set(0,1,1.0);s.set(0,2,-1.0);s.set(0,3,8.0);
    s.set(1,0,-3.0);s.set(1,1,-1.0);s.set(1,2,2.0);s.set(1,3,-11.0);
    s.set(2,0,-2.0);s.set(2,1,1.0);s.set(2,2,2.0);s.set(2,3,-3.0);
    System answer=s.solve(3,0.000000000001);
    if(answer.status!=0 || answer.swaps==0) return 1;
    for(int i=0;i<3;++i) {
        std::cout<<answer.x[i]<<std::endl;
        double residual=-s.a[i][3];
        for(int j=0;j<3;++j) residual+=s.a[i][j]*answer.x[j];
        if(s.magnitude(residual)>0.000000001) return 2;
    }
    return 0;
}
