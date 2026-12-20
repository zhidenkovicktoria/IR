// Лабораторная работа №4: Стемминг (C++17)
// Упрощённый русский/английский стеммер на правилах (в духе Snowball).
// Генерирует stem_tests.html с группами слов и сравнением.

#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <cstdint>

static bool is_vowel_ru(char32_t c) {
    return c==U'а'||c==U'е'||c==U'ё'||c==U'и'||c==U'о'||c==U'у'||c==U'ы'||c==U'э'||c==U'ю'||c==U'я';
}

static char32_t lower_cp(char32_t c) {
    if (c>=U'A' && c<=U'Z') return c-U'A'+U'a';
    if (c>=U'А' && c<=U'Я') return c-U'А'+U'а';
    if (c==U'Ё') return U'ё';
    return c;
}

static std::u32string to_u32(const std::string& s) {
    std::u32string r;
    for (size_t i=0; i<s.size();) {
        unsigned char c = s[i];
        if (c<0x80) { r.push_back(c); i++; }
        else if ((c&0xE0)==0xC0 && i+1<s.size()) {
            r.push_back(((c&0x1F)<<6) | (s[i+1]&0x3F)); i+=2;
        } else if ((c&0xF0)==0xE0 && i+2<s.size()) {
            r.push_back(((c&0x0F)<<12) | ((s[i+1]&0x3F)<<6) | (s[i+2]&0x3F)); i+=3;
        } else { r.push_back(c); i++; }
    }
    return r;
}

static void append_utf8(std::string& o, char32_t cp) {
    if (cp<0x80) o.push_back(cp);
    else if (cp<0x800) { o.push_back(0xC0|(cp>>6)); o.push_back(0x80|(cp&0x3F)); }
    else { o.push_back(0xE0|(cp>>12)); o.push_back(0x80|((cp>>6)&0x3F)); o.push_back(0x80|(cp&0x3F)); }
}

static std::string to_utf8(const std::u32string& s) {
    std::string o; for (auto c : s) append_utf8(o, c); return o;
}

static std::string stem_token(const std::string& token) {
    auto w = to_u32(token);
    for (auto& c : w) c = lower_cp(c);
    if (w.size() <= 3) return to_utf8(w);

    // Простые правила (от длинных к коротким) — русские и английские
    static const std::vector<std::u32string> rules = {
        U"иями", U"ями", U"ами", U"ого", U"ему", U"ыми", U"ими",
        U"ией", U"ей", U"ий", U"ый", U"ой", U"ая", U"ое", U"ые",
        U"ов", U"ев", U"ия", U"ам", U"ям", U"ах", U"ом", U"ем",
        U"ing", U"tion", U"ness", U"ed", U"es", U"ly", U"er", U"or",
        U"а", U"я", U"о", U"е", U"и", U"ы", U"у", U"ю"
    };
    for (const auto& suf : rules) {
        if (w.size() > suf.size()+2 && w.size()-suf.size() >= 3) {
            if (std::equal(suf.rbegin(), suf.rend(), w.rbegin())) {
                w.resize(w.size()-suf.size());
                break;
            }
        }
    }
    return to_utf8(w);
}

static std::vector<std::string> tokenize(const std::string& text) {
    std::vector<std::string> res;
    std::string cur;
    for (unsigned char c : text) {
        if (std::isalnum(c) || c=='-' || (c>=0xC0)) cur.push_back(std::tolower(c));
        else { if (cur.size()>=2) res.push_back(cur); cur.clear(); }
    }
    if (cur.size()>=2) res.push_back(cur);
    return res;
}

int main(int argc, char** argv) {
    // Тестовые группы
    std::vector<std::vector<std::string>> groups = {
        {"статьи", "статья", "статью", "статьёй"},
        {"программирование", "программирования", "программированию"},
        {"running", "runs", "ran"},
        {"python", "pythons"}
    };

    std::ofstream html("stem_tests.html");
    html << "<html><meta charset='utf-8'><body><h1>Тесты стемминга</h1><table border='1'><tr><th>Слово</th><th>Основа</th></tr>\n";
    for (auto& g : groups) {
        html << "<tr><td colspan='2'><b>Группа</b></td></tr>\n";
        for (auto& w : g) {
            auto s = stem_token(w);
            html << "<tr><td>" << w << "</td><td>" << s << "</td></tr>\n";
            std::cout << w << " → " << s << "\n";
        }
    }
    html << "</table></body></html>\n";
    html.close();
    std::cout << "\nТесты записаны в stem_tests.html\n";

    // Если передан корпус
    if (argc > 1) {
        auto t0 = std::chrono::high_resolution_clock::now();
        std::ifstream in(argv[1]);
        std::string text((std::istreambuf_iterator<char>(in)), {});
        auto tokens = tokenize(text);
        std::unordered_set<std::string> stems;
        for (auto& t : tokens) stems.insert(stem_token(t));
        auto t1 = std::chrono::high_resolution_clock::now();
        double sec = std::chrono::duration<double>(t1-t0).count();
        std::cout << "Токенов: " << tokens.size() << ", уникальных основ: " << stems.size()
                  << ", время: " << sec << " с\n";
    }
    return 0;
}
