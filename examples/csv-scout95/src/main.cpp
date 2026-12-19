#include "csv.hpp"
#include <fstream>
#include <iostream>
#include <sstream>
int main(int argc, char **argv) {
  try {
    if (argc == 1) {
      std::cout << "CsvScout FILE [--strict]\n";
      return 0;
    }
    if (argc > 3 || (argc == 3 && std::string(argv[2]) != "--strict"))
      throw std::runtime_error("Invalid arguments");
    std::ifstream f(argv[1], std::ios::binary);
    if (!f)
      throw std::runtime_error("Cannot open CSV");
    std::ostringstream data;
    data << f.rdbuf();
    auto rows = parseCSV(data.str());
    if (rows.empty())
      throw std::runtime_error("Empty CSV");
    auto columns = rows.front().size();
    std::vector<size_t> missing(columns, 0);
    size_t ragged = 0;
    for (size_t i = 1; i < rows.size(); ++i) {
      if (rows[i].size() != columns)
        ++ragged;
      for (size_t j = 0; j < columns; ++j)
        if (j >= rows[i].size() || rows[i][j].empty())
          ++missing[j];
    }
    std::cout << "columns=" << columns << "\nrows=" << rows.size() - 1
              << "\nragged_rows=" << ragged << "\n";
    for (size_t j = 0; j < columns; ++j)
      std::cout << "column[" << j + 1 << "] empty=" << missing[j] << "\n";
    return argc == 3 && ragged ? 2 : 0;
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
