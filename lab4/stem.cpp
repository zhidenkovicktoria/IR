// Лабораторная работа №4: Стемминг (C++17)
// Улучшенный rule-based стеммер в духе Snowball (зоны RV, порядок правил).
// Генерирует stem_tests.html с группами слов.

#include <algorithm>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <cstdint>

static bool is_vowel(char32_t c) {
    return c==U'а'||c==U'е'||c==U'ё'||c==U'и'||c==U'о'||c==U'у'||c==U'ы'||c==U'э'||c==U'ю'||c==U'я'||
           c==U'a'||c==U'e'||c==U'i'||c==U'o'||c==U'u'||c==U'y';
}

static char32_t lower_cp(char32_t c) {
    if (c>=U'A' && c<=U'Z') return c-U'A'+U'a';
    if (c>=U'А' && c<=U'Я') return c-U'А'+U'а';
    if (c==U'Ё') return U'е';
    if (c==U'ё') return U'е';
    return c;
}

static std::u32string to_u32(const std::string& s) {
    std::u32string r;
    for (size_t i=0; i<s.size();) {
        unsigned char c = s[i];
        if (c<0x80) { r.push_back(c); i++; }
        else if ((c&0xE0)==0xC0 && i+1<s.size()) { r.push_back(((c&0x1F)<<6)|(s[i+1]&0x3F)); i+=2; }
        else if ((c&0xF0)==0xE0 && i+2<s.size()) { r.push_back(((c&0x0F)<<12)|((s[i+1]&0x3F)<<6)|(s[i+2]&0x3F)); i+=3; }
        else { r.push_back(c); i++; }
    }
    return r;
}

static void append_utf8(std::string& o, char32_t cp) {
    if (cp<0x80) o.push_back((char)cp);
    else if (cp<0x800) { o.push_back((char)(0xC0|(cp>>6))); o.push_back((char)(0x80|(cp&0x3F))); }
    else { o.push_back((char)(0xE0|(cp>>12))); o.push_back((char)(0x80|((cp>>6)&0x3F))); o.push_back((char)(0x80|(cp&0x3F))); }
}

static std::string to_utf8(const std::u32string& s) {
    std::string o; for (auto c : s) append_utf8(o, c); return o;
}

// Находит позицию после первой гласной (зона RV)
static int region_rv(const std::u32string& w) {
    for (size_t i = 0; i < w.size(); i++)
        if (is_vowel(w[i])) return (int)i + 1;
    return (int)w.size();
}

static bool ends_with(const std::u32string& w, const std::u32string& suf, int from) {
    if ((int)w.size() < from + (int)suf.size()) return false;
    return std::equal(suf.begin(), suf.end(), w.end() - suf.size());
}

static void cut(std::u32string& w, size_t n) { if (w.size() >= n) w.resize(w.size() - n); }

std::string stem_token(const std::string& token) {
    auto w = to_u32(token);
    for (auto& c : w) c = lower_cp(c);
    if (w.size() <= 2) return to_utf8(w);

    int rv = region_rv(w);

    // Порядок как в Snowball: PERF → REFL → ADJ/PART → VERB → NOUN
    static const std::vector<std::u32string> PERF = {U"ившись",U"ывшись",U"ивши",U"ывши",U"вшись",U"вши",U"ив",U"ыв",U"в"};
    static const std::vector<std::u32string> REFL = {U"ся",U"сь"};
    static const std::vector<std::u32string> ADJ  = {U"ее",U"ие",U"ые",U"ое",U"ими",U"ыми",U"ей",U"ий",U"ый",U"ой",U"ем",U"им",U"ым",U"ом",U"его",U"ого",U"ему",U"ому",U"их",U"ых",U"ую",U"юю",U"ая",U"яя",U"ою",U"ею"};
    static const std::vector<std::u32string> VERB = {U"ейте",U"уйте",U"ете",U"йте",U"ешь",U"нно",U"ила",U"ыла",U"ена",U"или",U"ыли",U"ило",U"ыло",U"ено",U"ует",U"уют",U"ит",U"ыт",U"ен",U"ить",U"ыть",U"ишь",U"ей",U"уй",U"ил",U"ыл",U"им",U"ым",U"ла",U"на",U"ли",U"ем",U"ло",U"но",U"ет",U"ют",U"ны",U"ть",U"й",U"л",U"н"};
    static const std::vector<std::u32string> NOUN = {U"иями",U"ями",U"ами",U"ией",U"иям",U"ием",U"иях",U"ев",U"ов",U"ие",U"ье",U"еи",U"ии",U"ей",U"ой",U"ий",U"ам",U"ям",U"ем",U"ом",U"ах",U"ях",U"ию",U"ью",U"ия",U"ья",U"а",U"е",U"и",U"й",U"о",U"у",U"ы",U"ь",U"ю",U"я"};

    auto try_cut = [&](const std::vector<std::u32string>& rules) {
        for (auto& suf : rules)
            if (ends_with(w, suf, rv)) { cut(w, suf.size()); return true; }
        return false;
    };

    try_cut(PERF);
    try_cut(REFL);
    if (!try_cut(ADJ)) try_cut(VERB);
    try_cut(NOUN);

    // DERIV / SUPER / мягкий знак
    if (ends_with(w, U"ость", rv) || ends_with(w, U"ост", rv)) cut(w, ends_with(w, U"ость", 0) ? 4 : 3);
    if (ends_with(w, U"ейше", 0)) cut(w, 4);
    else if (ends_with(w, U"ейш", 0)) cut(w, 3);
    if (!w.empty() && w.back()==U'ь') w.pop_back();

    return to_utf8(w);
}

int main() {
    std::vector<std::vector<std::string>> groups = {
        {"статьи", "статья", "статью", "статьёй", "статьями"},
        {"программирование", "программирования", "программированию", "программированием"},
        {"красивый", "красивая", "красивое", "красивые", "красивого"},
        {"бежать", "бежит", "бегут", "бежал", "бежала"},
        {"running", "runs", "ran"},
        {"python", "pythons"}
    };

    std::ofstream html("stem_tests.html");
    html << "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Тесты стемминга</title>"
         << "<style>body{font-family:sans-serif;margin:40px;} table{border-collapse:collapse;} "
         << "td,th{border:1px solid #ccc;padding:6px 12px;} .ok{color:green;}</style></head><body>"
         << "<h1>Тесты стемминга (Snowball-подобный)</h1>"
         << "<table><tr><th>Слово</th><th>Основа</th></tr>\n";

    for (auto& g : groups) {
        html << "<tr><td colspan='2'><b>Группа</b></td></tr>\n";
        for (auto& w : g) {
            auto s = stem_token(w);
            html << "<tr><td>" << w << "</td><td class='ok'>" << s << "</td></tr>\n";
            std::cout << w << " → " << s << "\n";
        }
    }
    html << "</table><p>Порядок правил: PERF → REFL → ADJ/VERB → NOUN → DERIV/SUPER.</p></body></html>\n";
    html.close();
    std::cout << "\nТесты записаны в stem_tests.html\n";
    return 0;
}
