#include "game.hpp"

#include <cstdlib>

namespace c4 {

Board::Board() : heights_{} {
    for (auto& row : cells_) row.fill(Cell::Empty);
    history_.reserve(ROWS * COLS);
}

std::optional<Move> Board::lastMove() const {
    if (history_.empty()) return std::nullopt;
    return history_.back();
}

bool Board::play(int col, Cell player) {
    if (!canPlay(col)) return false;
    const int row = ROWS - 1 - heights_[col];
    cells_[row][col] = player;
    ++heights_[col];
    ++moveCount_;
    history_.push_back({row, col});
    return true;
}

void Board::undo() {
    if (history_.empty()) return;
    const Move m = history_.back();
    history_.pop_back();
    cells_[m.row][m.col] = Cell::Empty;
    --heights_[m.col];
    --moveCount_;
}

int Board::countDirection(int row, int col, int dr, int dc, Cell player) const {
    int n = 0;
    for (int r = row + dr, c = col + dc;
         r >= 0 && r < ROWS && c >= 0 && c < COLS && cells_[r][c] == player;
         r += dr, c += dc) {
        ++n;
    }
    return n;
}

bool Board::lastMoveWins() const {
    if (history_.empty()) return false;
    const Move m = history_.back();
    const Cell player = cells_[m.row][m.col];
    static constexpr int dirs[4][2] = {{0, 1}, {1, 0}, {1, 1}, {1, -1}};
    for (const auto& d : dirs) {
        const int total = 1 + countDirection(m.row, m.col, d[0], d[1], player) +
                          countDirection(m.row, m.col, -d[0], -d[1], player);
        if (total >= CONNECT) return true;
    }
    return false;
}

namespace {

int scoreWindow(int mine, int theirs) {
    if (mine > 0 && theirs > 0) return 0;  // blocked window, nobody can use it
    if (mine == 3) return 50;
    if (mine == 2) return 10;
    if (mine == 1) return 1;
    if (theirs == 3) return -60;  // slightly above 50: opponent threats matter more
    if (theirs == 2) return -10;
    if (theirs == 1) return -1;
    return 0;
}

}  // namespace

int Board::evaluate(Cell player) const {
    const Cell other = opponent(player);
    int score = 0;

    // Central columns take part in more potential lines.
    for (int r = 0; r < ROWS; ++r) {
        for (int c = 0; c < COLS; ++c) {
            const int centrality = (COLS / 2) - std::abs(2 * c - (COLS - 1)) / 2;
            if (cells_[r][c] == player) score += centrality;
            else if (cells_[r][c] == other) score -= centrality;
        }
    }

    // Every window of CONNECT cells in all four directions.
    static constexpr int dirs[4][2] = {{0, 1}, {1, 0}, {1, 1}, {1, -1}};
    for (int r = 0; r < ROWS; ++r) {
        for (int c = 0; c < COLS; ++c) {
            for (const auto& d : dirs) {
                const int endR = r + d[0] * (CONNECT - 1);
                const int endC = c + d[1] * (CONNECT - 1);
                if (endR < 0 || endR >= ROWS || endC < 0 || endC >= COLS) continue;
                int mine = 0, theirs = 0;
                for (int k = 0; k < CONNECT; ++k) {
                    const Cell cell = cells_[r + d[0] * k][c + d[1] * k];
                    if (cell == player) ++mine;
                    else if (cell == other) ++theirs;
                }
                score += scoreWindow(mine, theirs);
            }
        }
    }
    return score;
}

}  // namespace c4
