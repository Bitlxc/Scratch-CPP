#pragma once

#include "game.hpp"

namespace c4 {

constexpr int WIN_SCORE = 100000;

// Returns the best column for `player` using negamax with alpha-beta pruning,
// centre-first move ordering and a heuristic evaluation at the search horizon.
// Faster wins and slower losses are preferred. Returns -1 if no move is possible.
// The board is modified during the search but restored before returning.
int chooseMove(Board& board, Cell player, int depth);

}  // namespace c4
