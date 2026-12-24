#include "tokenizer.h"
#include <cctype>
#include <cstring>

// Приводит одну букву к нижнему регистру, в том числе русскую (UTF-8).
static void push_lower(std::string& cur, const std::string& text, size_t& i) {
    unsigned char c = (unsigned char)text[i];
    if (c < 0x80) {
        char lower = (char)std::tolower(c);
        if (std::isalnum((unsigned char)lower) || lower == '-' || lower == '\'')
            cur.push_back(lower);
        else if (!cur.empty()) {
            // разделитель — вызывающий сам решает, закрывать ли токен
        }
        i++;
        return;
    }
    // двухбайтовая кириллица
    if ((c & 0xE0) == 0xC0 && i + 1 < text.size()) {
        unsigned char c1 = (unsigned char)text[i + 1];
        if (c == 0xD0 && c1 >= 0x90 && c1 <= 0x9F) {          // А–П
            cur.push_back((char)0xD0);
            cur.push_back((char)(c1 + 0x20));
        } else if (c == 0xD0 && c1 >= 0xA0 && c1 <= 0xAF) {   // Р–Я
            cur.push_back((char)0xD1);
            cur.push_back((char)(c1 - 0x20));
        } else if (c == 0xD0 && c1 == 0x81) {                 // Ё
            cur.push_back((char)0xD1);
            cur.push_back((char)0x91);
        } else {
            cur.push_back((char)c);
            cur.push_back((char)c1);
        }
        i += 2;
        return;
    }
    if ((c & 0xF0) == 0xE0 && i + 2 < text.size()) {
        cur.push_back((char)c);
        cur.push_back(text[i + 1]);
        cur.push_back(text[i + 2]);
        i += 3;
        return;
    }
    i++;
}

static bool is_sep(unsigned char c) {
    if (c < 0x80) return !(std::isalnum(c) || c == '-' || c == '\'');
    return c < 0xC0;
}

std::vector<std::string> tokenize(const std::string& text) {
    std::vector<std::string> tokens;
    std::string cur;
    for (size_t i = 0; i < text.size(); ) {
        unsigned char c = (unsigned char)text[i];
        if (is_sep(c)) {
            if (cur.size() >= 2) tokens.push_back(cur);
            cur.clear();
            i++;
            continue;
        }
        size_t before = cur.size();
        push_lower(cur, text, i);
        if (cur.size() == before) {
            if (cur.size() >= 2) tokens.push_back(cur);
            cur.clear();
        }
    }
    if (cur.size() >= 2) tokens.push_back(cur);
    return tokens;
}

static std::string lower_token(const std::string& token) {
    auto t = tokenize(token);
    if (t.empty()) return token;
    return t[0];
}

static const char* RU_SUFFIXES[] = {
    "иями", "ями", "ами", "ого", "ему", "ыми", "ими", "ей", "ий", "ый",
    "ой", "ая", "ое", "ов", "ев", "ия", "ам", "ям", "ах", "ях",
    "а", "я", "о", "е", "и", "ы", "у", "ю", nullptr
};
static const char* EN_SUFFIXES[] = {
    "ing", "ed", "es", "ly", "er", "or", "ion", "tion", "ness", nullptr
};

static bool ends_with(const std::string& s, const char* suf) {
    size_t n = strlen(suf);
    return s.size() >= n && s.compare(s.size() - n, n, suf) == 0;
}

static bool has_cyrillic(const std::string& s) {
    for (unsigned char c : s) {
        if (c == 0xD0 || c == 0xD1) return true;
    }
    return false;
}

std::string stem(const std::string& token) {
    std::string t = lower_token(token);
    if (t.size() <= 3) return t;
    const char** suffixes = has_cyrillic(t) ? RU_SUFFIXES : EN_SUFFIXES;
    for (int i = 0; suffixes[i]; i++) {
        if (ends_with(t, suffixes[i]) && t.size() - strlen(suffixes[i]) >= 3) {
            return t.substr(0, t.size() - strlen(suffixes[i]));
        }
    }
    return t;
}
