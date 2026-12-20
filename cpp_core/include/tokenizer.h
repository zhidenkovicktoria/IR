#pragma once
#include <string>
#include <vector>

// Токенизация (STL разрешён только здесь)
std::vector<std::string> tokenize(const std::string& text);

// Стемминг
std::string stem(const std::string& token);
