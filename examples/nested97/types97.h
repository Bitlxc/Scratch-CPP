#ifndef TYPES97_H
#define TYPES97_H
struct Left {struct Level {enum Type {LOW=3, HIGH, LAST=20};};};
struct Right {struct Level {enum Type {LOW=3, HIGH};};};
struct Color {struct Palette {enum class Code : int {RED=9, GREEN};};};
int mapLevel(Left::Level::Type x);
int mapLevel(Right::Level::Type x);
int forward(Left::Level::Type x);
int paint(Color::Palette::Code x);
#endif
