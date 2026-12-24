// Лабораторная работа №5: Закон Ципфа (C++17)
// Считает частоты, выводит ранги для построения графика.
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <filesystem>
#include <cstring>

namespace fs = std::filesystem;

std::vector<std::string> tokenize(const std::string& text) {
    std::vector<std::string> tokens;
    std::string cur;
    for (size_t i = 0; i < text.size(); ) {
        unsigned char c = (unsigned char)text[i];
        if (c < 0x80) {
            char lower = (char)std::tolower(c);
            if (std::isalnum((unsigned char)lower) || lower == '-' || lower == '\'') cur.push_back(lower);
            else { if (cur.size() >= 2) tokens.push_back(cur); cur.clear(); }
            i++;
        } else if ((c & 0xE0) == 0xC0 && i + 1 < text.size()) {
            unsigned char c1 = (unsigned char)text[i + 1];
            if (c == 0xD0 && c1 >= 0x90 && c1 <= 0x9F) { cur.push_back((char)0xD0); cur.push_back((char)(c1 + 0x20)); }
            else if (c == 0xD0 && c1 >= 0xA0 && c1 <= 0xAF) { cur.push_back((char)0xD1); cur.push_back((char)(c1 - 0x20)); }
            else if (c == 0xD0 && c1 == 0x81) { cur.push_back((char)0xD1); cur.push_back((char)0x91); }
            else { cur.push_back((char)c); cur.push_back((char)c1); }
            i += 2;
        } else {
            if (cur.size() >= 2) tokens.push_back(cur);
            cur.clear();
            i++;
        }
    }
    if (cur.size() >= 2) tokens.push_back(cur);
    return tokens;
}

std::string stem(const std::string& t) {
    if (t.size() <= 3) return t;
    static const char* suf[] = {"иями","ями","ами","ого","ему","ыми","ей","ий","ый","ая","ов","а","я","о","е","и","ing","ed","es","ly", nullptr};
    for (int i = 0; suf[i]; i++) {
        size_t n = strlen(suf[i]);
        if (t.size() > n + 2 && t.compare(t.size() - n, n, suf[i]) == 0)
            return t.substr(0, t.size() - n);
    }
    return t;
}

int main(int argc, char** argv) {
    if (argc < 2) { std::cerr << "Использование: " << argv[0] << " <директория_txt>\n"; return 1; }
    std::unordered_map<std::string, int> freq;
    for (auto& e : fs::directory_iterator(argv[1])) {
        if (e.path().extension() != ".txt") continue;
        std::ifstream in(e.path());
        std::string text((std::istreambuf_iterator<char>(in)), {});
        for (auto& tok : tokenize(text)) freq[stem(tok)]++;
    }
    std::vector<std::pair<int, std::string>> ranked;
    for (auto& [t, c] : freq) ranked.push_back({c, t});
    std::sort(ranked.begin(), ranked.end(), [](auto& a, auto& b){ return a.first > b.first; });

    std::cout << "Уникальных терминов: " << ranked.size() << "\n";
    if (!ranked.empty()) std::cout << "Самый частый: " << ranked[0].second << " (" << ranked[0].first << ")\n";

    // Вывод для графика: ранг частота
    std::ofstream out("zipf_data.txt");
    int C = ranked.empty() ? 1 : ranked[0].first;
    for (size_t i = 0; i < ranked.size() && i < 5000; i++) {
        out << (i+1) << " " << ranked[i].first << " " << (C / (double)(i+1)) << "\n";
    }
    out.close();
    std::cout << "Данные для графика: zipf_data.txt\n";
    std::cout << "Константа Ципфа C = " << C << "\n";
    return 0;
}
