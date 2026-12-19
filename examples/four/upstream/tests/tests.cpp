#include <cstdlib>
#include <iostream>

#include "../src/ai.hpp"
#include "../src/game.hpp"

using namespace c4;

static int failures = 0;

#define CHECK(cond)                                                              \
    do {                                                                         \
        if (!(cond)) {                                                           \
            std::cerr << __FILE__ << ":" << __LINE__ << ": CHECK failed: " #cond "\n"; \
            ++failures;                                                          \
        }                                                                        \
    } while (0)

static void testGravityAndUndo() {
    Board b;
    CHECK(b.play(3, Cell::Human));
    CHECK(b.at(ROWS - 1, 3) == Cell::Human);
    CHECK(b.play(3, Cell::Ai));
    CHECK(b.at(ROWS - 2, 3) == Cell::Ai);
    b.undo();
    CHECK(b.at(ROWS - 2, 3) == Cell::Empty);
    CHECK(b.moveCount() == 1);
}

static void testColumnFullAndBounds() {
    Board b;
    for (int i = 0; i < ROWS; ++i) CHECK(b.play(0, i % 2 ? Cell::Ai : Cell::Human));
    CHECK(!b.play(0, Cell::Human));
    CHECK(!b.play(-1, Cell::Human));
    CHECK(!b.play(COLS, Cell::Human));
}

static void testWins() {
    {  // horizontal
        Board b;
        for (int c = 0; c < 4; ++c) b.play(c, Cell::Human);
        CHECK(b.lastMoveWins());
    }
    {  // vertical
        Board b;
        for (int i = 0; i < 4; ++i) b.play(2, Cell::Ai);
        CHECK(b.lastMoveWins());
    }
    {  // diagonal "/"
        Board b;
        b.play(0, Cell::Human);
        b.play(1, Cell::Ai); b.play(1, Cell::Human);
        b.play(2, Cell::Ai); b.play(2, Cell::Ai); b.play(2, Cell::Human);
        b.play(3, Cell::Ai); b.play(3, Cell::Ai); b.play(3, Cell::Ai);
        CHECK(!b.lastMoveWins());
        b.play(3, Cell::Human);
        CHECK(b.lastMoveWins());
    }
    {  // three in a row is not a win
        Board b;
        for (int c = 0; c < 3; ++c) b.play(c, Cell::Human);
        CHECK(!b.lastMoveWins());
    }
    {  // winning line completed in the middle of the line
        Board b;
        b.play(0, Cell::Human); b.play(1, Cell::Human); b.play(3, Cell::Human);
        b.play(2, Cell::Human);
        CHECK(b.lastMoveWins());
    }
}

static void testMoreWins() {
    {  // diagonal "\\" (top-left to bottom-right)
        Board b;
        b.play(3, Cell::Human);
        b.play(2, Cell::Ai); b.play(2, Cell::Human);
        b.play(1, Cell::Ai); b.play(1, Cell::Ai); b.play(1, Cell::Human);
        b.play(0, Cell::Ai); b.play(0, Cell::Ai); b.play(0, Cell::Ai);
        CHECK(!b.lastMoveWins());
        b.play(0, Cell::Human);
        CHECK(b.lastMoveWins());
    }
    {  // horizontal line against the right edge
        Board b;
        for (int c = COLS - 4; c < COLS; ++c) b.play(c, Cell::Ai);
        CHECK(b.lastMoveWins());
    }
    {  // vertical line reaching the top row
        Board b;
        for (int i = 0; i < ROWS - 4; ++i) b.play(COLS - 1, i % 2 ? Cell::Human : Cell::Ai);
        for (int i = 0; i < 4; ++i) b.play(COLS - 1, Cell::Human);
        CHECK(b.at(0, COLS - 1) == Cell::Human);
        CHECK(b.lastMoveWins());
    }
}

static void testDraw() {
    Board b;
    for (int c = 0; c < COLS; ++c) {
        for (int h = 0; h < ROWS; ++h) {
            const bool human = ((h / 2) + c) % 2 == 0;
            CHECK(b.play(c, human ? Cell::Human : Cell::Ai));
            CHECK(!b.lastMoveWins());
        }
    }
    CHECK(b.isFull());
    CHECK(chooseMove(b, Cell::Ai, 4) == -1);
}

static void testAiTakesWinningMove() {
    Board b;
    for (int c = 0; c < 3; ++c) b.play(c, Cell::Ai);
    b.play(7, Cell::Human);
    CHECK(chooseMove(b, Cell::Ai, 4) == 3);
}

static void testAiBlocks() {
    Board b;
    for (int c = 0; c < 3; ++c) b.play(c, Cell::Human);
    b.play(7, Cell::Ai);
    CHECK(chooseMove(b, Cell::Ai, 4) == 3);
}

static void testAiRestoresBoard() {
    Board b;
    b.play(3, Cell::Human);
    b.play(4, Cell::Ai);
    const int before = b.moveCount();
    chooseMove(b, Cell::Human, 5);
    CHECK(b.moveCount() == before);
    CHECK(b.at(ROWS - 1, 3) == Cell::Human);
    CHECK(b.at(ROWS - 1, 4) == Cell::Ai);
}

static void testAiPrefersCentreOnEmptyBoard() {
    Board b;
    const int col = chooseMove(b, Cell::Ai, 6);
    CHECK(col == COLS / 2 - 1 || col == COLS / 2);
}

int main() {
    testGravityAndUndo();
    testColumnFullAndBounds();
    testWins();
    testMoreWins();
    testDraw();
    testAiTakesWinningMove();
    testAiBlocks();
    testAiRestoresBoard();
    testAiPrefersCentreOnEmptyBoard();
    if (failures) {
        std::cerr << failures << " check(s) failed\n";
        return EXIT_FAILURE;
    }
    std::cout << "All tests passed\n";
    return EXIT_SUCCESS;
}
