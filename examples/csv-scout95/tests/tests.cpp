#include "../src/csv.hpp"
#include <iostream>
int main() {
  try {
    auto r = parseCSV("a,b\r\n\"x,y\",\"two\"\"quotes\"\r\n\"line\none\",\r\n");
    if (r.size() != 3 || r[1][0] != "x,y" || r[1][1] != "two\"quotes" ||
        r[2][0] != "line\none" || !r[2][1].empty())
      return 1;
    if (parseCSV("").size() != 0 || parseCSV("a,")[0].size() != 2 ||
        parseCSV("\xef\xbb\xbf"
                 "a,b\n")[0][0] != "a")
      return 2;
    for (auto s : {"\"unfinished", "a\"b", "\"a\"x"}) {
      bool rejected = false;
      try {
        parseCSV(s);
      } catch (...) {
        rejected = true;
      }
      if (!rejected)
        return 3;
    }
    return 0;
  } catch (const std::exception &e) {
    std::cerr << e.what();
    return 4;
  }
}
