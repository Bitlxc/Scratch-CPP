#pragma once

#include <array>
#include <optional>
#include <vector>

namespace c4 {

constexpr int ROWS = 8;
constexpr int COLS = 8;
constexpr int CONNECT = 4;

enum class Cell : signed char { Empty = 0, Human = 1, Ai = 2 };

constexpr Cell opponent(Cell c) { return c == Cell::Human ? Cell::Ai : Cell::Human; }

struct Move {
    int row;
    int col;
};

// Game state. Row 0 is the top of the board, row ROWS-1 is the bottom.
// Moves can be undone, so the search works on one board without copying it.
class Board {
public:
    Board();

    Cell at(int row, int col) const { return cells_[row][col]; }
    bool canPlay(int col) const { return col >= 0 && col < COLS && heights_[col] < ROWS; }
    bool isFull() const { return moveCount_ == ROWS * COLS; }
    int moveCount() const { return moveCount_; }
    std::optional<Move> lastMove() const;

    // Drops a disc into `col`. Returns false if the move is illegal.
    bool play(int col, Cell player);
    // Takes back the most recent move.
    void undo();

    // True if the most recent move completed a line of CONNECT discs.
    bool lastMoveWins() const;

    // Static evaluation from `player`'s point of view (positive = good for `player`).
    int evaluate(Cell player) const;

private:
    int countDirection(int row, int col, int dr, int dc, Cell player) const;

    std::array<std::array<Cell, COLS>, ROWS> cells_;
    std::array<int, COLS> heights_;
    std::vector<Move> history_;
    int moveCount_ = 0;
};

}  // namespace c4
