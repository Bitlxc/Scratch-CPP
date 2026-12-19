#pragma once
#include <stdexcept>
#include <string>
#include <vector>
using Rows = std::vector<std::vector<std::string>>;
inline Rows parseCSV(std::string text) {
  if (text.rfind("\xef\xbb\xbf", 0) == 0)
    text.erase(0, 3);
  Rows rows;
  std::vector<std::string> row;
  std::string field;
  bool quoted = false, closed = false, record = false;
  for (size_t i = 0; i < text.size(); ++i) {
    char c = text[i];
    if (quoted) {
      if (c == '"') {
        if (i + 1 < text.size() && text[i + 1] == '"') {
          field += '"';
          ++i;
        } else {
          quoted = false;
          closed = true;
        }
      } else
        field += c;
      record = true;
      continue;
    }
    if (closed && c != ',' && c != '\r' && c != '\n')
      throw std::runtime_error("Unexpected text after closing quote");
    if (c == '"') {
      if (!field.empty() || closed)
        throw std::runtime_error("Quote inside unquoted field");
      quoted = true;
      record = true;
    } else if (c == ',') {
      row.push_back(field);
      field.clear();
      closed = false;
      record = true;
    } else if (c == '\r' || c == '\n') {
      if (c == '\r' && i + 1 < text.size() && text[i + 1] == '\n')
        ++i;
      row.push_back(field);
      rows.push_back(row);
      row.clear();
      field.clear();
      closed = false;
      record = false;
    } else {
      field += c;
      record = true;
    }
  }
  if (quoted)
    throw std::runtime_error("Unterminated quoted field");
  if (record || !row.empty() || !field.empty()) {
    row.push_back(field);
    rows.push_back(row);
  }
  return rows;
}
