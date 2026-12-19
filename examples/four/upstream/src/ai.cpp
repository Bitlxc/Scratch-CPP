#include "ai.hpp"

#include <algorithm>
#include <array>
#include <cstdlib>

namespace c4 {

namespace {

// Columns ordered from the centre outwards: good moves first means more pruning.
std::array<int, COLS> columnOrder() {
    std::array<int, COLS> order{};
    for (int i = 0; i < COLS; ++i) order[i] = i;
    std::stable_sort(order.begin(), order.end(), [](int a, int b) {
        return std::abs(2 * a - (COLS - 1)) < std::abs(2 * b - (COLS - 1));
    });
    return order;
}

const std::array<int, COLS> kOrder = columnOrder();

// Score from the point of view of `player`, who is about to move.
// `ply` is the distance from the root, used to prefer quicker wins.
int negamax(Board& board, Cell player, int depth, int alpha, int beta, int ply) {
    if (board.isFull()) return 0;
    if (depth == 0) return board.evaluate(player);

    int best = -WIN_SCORE - 1;
    for (int col : kOrder) {
        if (!board.canPlay(col)) continue;
        board.play(col, player);
        const int score = board.lastMoveWins()
                              ? WIN_SCORE - ply
                              : -negamax(board, opponent(player), depth - 1, -beta, -alpha, ply + 1);
        board.undo();
        best = std::max(best, score);
        alpha = std::max(alpha, score);
        if (alpha >= beta) break;
    }
    return best;
}

}  // namespace

int chooseMove(Board& board, Cell player, int depth) {
    int bestCol = -1;
    int bestScore = -WIN_SCORE - 1;
    int alpha = -WIN_SCORE - 1;
    const int beta = WIN_SCORE + 1;

    for (int col : kOrder) {
        if (!board.canPlay(col)) continue;
        board.play(col, player);
        const int score = board.lastMoveWins()
                              ? WIN_SCORE
                              : -negamax(board, opponent(player), std::max(depth - 1, 0), -beta, -alpha, 1);
        board.undo();
        if (score > bestScore) {
            bestScore = score;
            bestCol = col;
        }
        alpha = std::max(alpha, score);
    }
    return bestCol;
}

}  // namespace c4
