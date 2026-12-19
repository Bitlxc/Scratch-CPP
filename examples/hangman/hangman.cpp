#include <iostream>
#include <vector>
#include <string>
#include <ctime>
#include <cstdlib>
#include <set>
#include <algorithm>
using namespace std;

// Hangman drawings
const string hangmanStages[] = {
R"(
  +---+
  |   |
      |
      |
      |
      |
=========
)",
R"(
  +---+
  |   |
  O   |
      |
      |
      |
=========
)",
R"(
  +---+
  |   |
  O   |
  |   |
      |
      |
=========
)",
R"(
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========
)",
R"(
  +---+
  |   |
  O   |
 /|\  |
      |
      |
=========
)",
R"(
  +---+
  |   |
  O   |
 /|\  |
 /    |
      |
=========
)",
R"(
  +---+
  |   |
  O   |
 /|\  |
 / \  |
      |
=========
)"
};

struct Category {
    string name;
    vector<string> words;
};

int main() {
    srand(time(0));
    vector<Category> categories = {
        {"Animals", {"elephant", "tiger", "giraffe", "kangaroo", "dolphin"}},
        {"Programming", {"compiler", "inheritance", "algorithm", "function", "variable"}},
        {"Countries", {"pakistan", "canada", "germany", "brazil", "japan"}}
    };

    int score = 0;
    char playAgain;

    do {
        int catIndex = rand() % categories.size();
        Category category = categories[catIndex];
        string word = category.words[rand() % category.words.size()];
        string hidden(word.length(), '_');
        set<char> guessedLetters;
        int wrongGuesses = 0;
        const int maxWrong = 6;

        cout << "\n=============================\n";
        cout << "      ADVANCED HANGMAN\n";
        cout << "=============================\n";
        cout << "Category: " << category.name << endl;

        while (wrongGuesses < maxWrong && hidden != word) {
            cout << hangmanStages[wrongGuesses] << endl;
            cout << "Word: ";
            for(char c : hidden)
                cout << c << " ";
            cout << endl;

            cout << "Wrong guesses left: "
                 << maxWrong - wrongGuesses << endl;
            cout << "Guessed letters: ";
            for(char c : guessedLetters)
                cout << c << " ";
            cout << endl;

            char guess;
            cout << "Enter a letter: ";
            cin >> guess;
            guess = tolower(guess);

            if(!isalpha(guess)){
                cout << "Enter a valid alphabet.\n";
                continue;
            }

            if(guessedLetters.count(guess)){
                cout << "You already guessed that letter!\n";
                continue;
            }

            guessedLetters.insert(guess);
            bool found = false;

            for(size_t i=0;i<word.length();i++){
                if(word[i]==guess){
                    hidden[i]=guess;
                    found=true;
                }
            }

            if(found){
                cout << "Correct!\n";
            }else{
                cout << "Wrong!\n";
                wrongGuesses++;
            }
            cout << endl;
        }

        if(hidden==word){
            cout << "\nCongratulations!\n";
            cout << "You guessed the word: " << word << endl;
            score++;
        }else{
            cout << hangmanStages[maxWrong] << endl;
            cout << "Game Over!\n";
            cout << "The word was: " << word << endl;
        }

        cout << "\nCurrent Score: " << score << endl;
        cout << "\nPlay Again? (Y/N): ";
        cin >> playAgain;

    } while(toupper(playAgain)=='Y');

    cout << "\nFinal Score: " << score << endl;
    cout << "Thanks for playing!\n";
    return 0;
}
