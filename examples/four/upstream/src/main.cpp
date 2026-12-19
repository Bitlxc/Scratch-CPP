#include <iostream>
#include <string>

#include "ai.hpp"
#include "game.hpp"

using namespace c4;

namespace {

void printBoard(const Board& board) {
    const auto last = board.lastMove();
    std::cout << '\n';
    for (int r = 0; r < ROWS; ++r) {
        for (int c = 0; c < COLS; ++c) {
            const bool isLast = last && last->row == r && last->col == c;
            char ch = '.';
            if (board.at(r, c) == Cell::Human) ch = isLast ? 'x' : 'X';
            else if (board.at(r, c) == Cell::Ai) ch = isLast ? 'o' : 'O';
            std::cout << ch << ' ';
        }
        std::cout << '\n';
    }
    for (int c = 0; c < COLS; ++c) std::cout << c << ' ';
    std::cout << "\n\n";
}

// Reads a line and parses an integer in [lo, hi]. Returns false on EOF.
bool readInt(const std::string& prompt, int lo, int hi, int& out) {
    std::string line;
    while (true) {
        std::cout << prompt;
        if (!std::getline(std::cin, line)) return false;
        try {
            std::size_t used = 0;
            const int value = std::stoi(line, &used);
            if (used == line.find_last_not_of(" \t\r") + 1 && value >= lo && value <= hi) {
                out = value;
                return true;
            }
        } catch (const std::exception&) {
        }
        std::cout << "Please enter a number from " << lo << " to " << hi << ".\n";
    }
}

bool askYesNo(const std::string& prompt, bool& out) {
    std::string line;
    while (true) {
        std::cout << prompt << " [y/n]: ";
        if (!std::getline(std::cin, line)) return false;
        if (!line.empty() && (line[0] == 'y' || line[0] == 'Y')) { out = true; return true; }
        if (!line.empty() && (line[0] == 'n' || line[0] == 'N')) { out = false; return true; }
    }
}

// Returns false if input ended (EOF) before the game finished.
bool playGame(int depth, bool humanFirst) {
    Board board;
    Cell turn = humanFirst ? Cell::Human : Cell::Ai;
    printBoard(board);

    while (!board.isFull()) {
        if (turn == Cell::Human) {
            int col;
            while (true) {
                if (!readInt("Your move. Enter column (0-" + std::to_string(COLS - 1) + "): ", 0, COLS - 1, col))
                    return false;
                if (board.play(col, Cell::Human)) break;
                std::cout << "That column is full. Try another.\n";
            }
        } else {
            std::cout << "AI is thinking...\n";
            const int col = chooseMove(board, Cell::Ai, depth);
            board.play(col, Cell::Ai);
            std::cout << "AI plays column " << col << ".\n";
        }

        printBoard(board);
        if (board.lastMoveWins()) {
            std::cout << (turn == Cell::Human ? "You win!" : "AI wins!") << '\n';
            return true;
        }
        turn = opponent(turn);
    }
    std::cout << "The game is a draw.\n";
    return true;
}

}  // namespace

int main() {
    std::cout << "Connect Four (" << COLS << "x" << ROWS << ")\n"
              << "You are X, the AI is O. The most recent move is shown in lower case.\n\n"
              << "Difficulty: 1 = easy, 2 = medium, 3 = hard\n";

    int level;
    if (!readInt("Choose difficulty (1-3): ", 1, 3, level)) return 0;
    const int depth = level == 1 ? 3 : level == 2 ? 5 : 9;

    bool again = true;
    while (again) {
        bool humanFirst;
        if (!askYesNo("Do you want to go first?", humanFirst)) return 0;
        if (!playGame(depth, humanFirst)) return 0;
        if (!askYesNo("Play again?", again)) return 0;
    }
    return 0;
}
