#include <iostream>
class Matrix {
    int rows;
    double* cells;
    int cols;
public:
    int status;
    int swaps;
    Matrix(int r,int c) {
        rows=r; cols=c; status=0; swaps=0;
        cells=new double[r*c];
        for(int i=0;i<r*c;++i) cells[i]=0.0;
    }
    ~Matrix() { delete[] cells; }
    double& operator()(int r,int c) { return cells[r*cols+c]; }
    const double& operator()(int r,int c) const { return cells[r*cols+c]; }
    int height() const { return rows; }
    int width() const { return cols; }
    double magnitude(double x) const { if(x<0.0) return -x; return x; }
    Matrix solve(const Matrix& rhs) const {
        Matrix result(rows,1);
        int n=rows;
        if(n<1 || cols!=n || rhs.height()!=n || rhs.width()!=1) result.status=2;
        Matrix work(n,n+1);
        if(result.status==0) {
            for(int i=0;i<n;++i) {
                for(int j=0;j<n;++j) work(i,j)=cells[i*cols+j];
                work(i,n)=rhs(i,0);
            }
        }
        for(int k=0;k<n && result.status==0;++k) {
            int best=k;
            for(int i=k+1;i<n;++i) {
                if(magnitude(work(i,k))>magnitude(work(best,k))) best=i;
            }
            if(magnitude(work(best,k))<=0.000000000001) result.status=1;
            else {
                if(best!=k) {
                    for(int j=k;j<=n;++j) {
                        double tmp=work(k,j);
                        work(k,j)=work(best,j);
                        work(best,j)=tmp;
                    }
                    result.swaps+=1;
                }
                for(int i=k+1;i<n;++i) {
                    if(work(i,k)!=0.0) {
                        double factor=work(i,k)/work(k,k);
                        work(i,k)=0.0;
                        for(int j=k+1;j<=n;++j) work(i,j)-=factor*work(k,j);
                    }
                }
            }
        }
        if(result.status==0) {
            for(int i=n-1;i>=0;--i) {
                double value=work(i,n);
                for(int j=i+1;j<n;++j) value-=work(i,j)*result(j,0);
                result(i,0)=value/work(i,i);
            }
        }
        return result;
    }
};
int main() {
    int n=20;
    Matrix a(n,n);
    Matrix b(n,1);
    // Tridiagonal system with the first two equations exchanged.
    for(int i=0;i<n;++i) {
        int r=i;
        if(i==0) r=1;
        if(i==1) r=0;
        a(r,i)=4.0;
        b(r,0)=4.0*(i+1);
        if(i>0) { a(r,i-1)=-1.0; b(r,0)-=i; }
        if(i+1<n) { a(r,i+1)=-1.0; b(r,0)-=i+2; }
    }
    Matrix x=a.solve(b);
    if(x.status!=0 || x.swaps==0) return 1;
    for(int i=0;i<n;++i) {
        if(a.magnitude(x(i,0)-(i+1))>0.000000001) return 2;
        double residual=-b(i,0);
        for(int j=0;j<n;++j) residual+=a(i,j)*x(j,0);
        if(a.magnitude(residual)>0.000000001) return 3;
    }
    std::cout<<x(0,0)<<std::endl;
    std::cout<<x(9,0)<<std::endl;
    std::cout<<x(19,0)<<std::endl;
    return 0;
}
