#include "types97.h"
int mapLevel(Left::Level::Type x){return x+100;}
int mapLevel(Right::Level::Type x){return x+200;}
int forward(Left::Level::Type x){return mapLevel(x);}
int paint(Color::Palette::Code x){switch(x){case Color::Palette::Code::GREEN:return 30;default:return 0;}}
