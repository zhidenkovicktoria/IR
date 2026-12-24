// Лабораторная работа №3: Токенизация (C++17, STL разрешён)
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <cctype>
#include <chrono>
#include <filesystem>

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
        } else if ((c & 0xF0) == 0xE0 && i + 2 < text.size()) {
            cur.push_back((char)c); cur.push_back(text[i + 1]); cur.push_back(text[i + 2]);
            i += 3;
        } else {
            if (cur.size() >= 2) tokens.push_back(cur);
            cur.clear();
            i++;
        }
    }
    if (cur.size() >= 2) tokens.push_back(cur);
    return tokens;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cerr << "Использование: " << argv[0] << " <файл_или_директория>\n";
        return 1;
    }
    std::vector<fs::path> files;
    fs::path p(argv[1]);
    if (fs::is_directory(p)) {
        for (auto& e : fs::directory_iterator(p))
            if (e.path().extension() == ".txt") files.push_back(e.path());
    } else files.push_back(p);

    size_t total_tokens = 0, total_bytes = 0;
    double total_len = 0;
    auto t0 = std::chrono::high_resolution_clock::now();

    for (auto& f : files) {
        std::ifstream in(f);
        std::string text((std::istreambuf_iterator<char>(in)), {});
        total_bytes += text.size();
        auto toks = tokenize(text);
        total_tokens += toks.size();
        for (auto& t : toks) total_len += t.size();
        std::cout << f.filename().string() << ": " << toks.size() << " токенов\n";
    }
    auto t1 = std::chrono::high_resolution_clock::now();
    double sec = std::chrono::duration<double>(t1 - t0).count();
    double kb = total_bytes / 1024.0;

    std::cout << "\nИТОГО:\n";
    std::cout << "  Токенов: " << total_tokens << "\n";
    std::cout << "  Средняя длина: " << (total_tokens ? total_len / total_tokens : 0) << "\n";
    std::cout << "  Объём: " << kb << " КБ\n";
    std::cout << "  Время: " << sec << " с\n";
    std::cout << "  Скорость: " << (sec > 0 ? kb / sec : 0) << " КБ/с\n";
    return 0;
}
