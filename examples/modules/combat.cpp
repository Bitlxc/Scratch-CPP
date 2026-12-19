#include "route.hpp"
int health(int stage){if(stage==1)return 10;if(stage==2)return 16;return 24;}
int power(int stage){return stage*2+2;}
