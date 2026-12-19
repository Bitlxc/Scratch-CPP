#include "score.hpp"
int score = 10;
int reward(int points){score += bonus(points);return score;}
int reward(char grade){if(grade=='A')score+=7;return score;}
