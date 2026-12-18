#include "math.hpp"
double balance=1.25;
char grade='A';
bool active=true;
double twice(double a){return a*2;}
double mix(int a,double b,int c,double d,double e,int f){
  double subtotal=a+b*c-d/e+f;
  balance+=subtotal;
  return subtotal;
}
