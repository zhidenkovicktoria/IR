#!/bin/bash
# Четыре своих файла, не корпус.
# python есть в doc_python и doc_both.
# java есть в doc_java и doc_both.
# windows есть только в doc_windows.
set -e
cd "$(dirname "$0")/../../cpp_core"
g++ -std=c++17 -Iinclude -o /tmp/indexer src/index.cpp src/tokenizer.cpp src/indexer_main.cpp
g++ -std=c++17 -Iinclude -o /tmp/searcher src/index.cpp src/tokenizer.cpp src/search_main.cpp
d=$(mktemp -d)
printf 'Python language tutorial\n' > "$d/doc_python.txt"
printf 'Java language tutorial\n' > "$d/doc_java.txt"
printf 'Python and Java together\n' > "$d/doc_both.txt"
printf 'Windows only\n' > "$d/doc_windows.txt"
/tmp/indexer "$d" /tmp/idx_bool.bin | grep -q "4 док."

hit() {
    echo "$1" | /tmp/searcher /tmp/idx_bool.bin
}

out=$(hit 'python')
echo "$out" | grep -q "Найдено: 2"
echo "$out" | grep -q "doc_python.txt"
echo "$out" | grep -q "doc_both.txt"

out=$(hit 'python && java')
echo "$out" | grep -q "Найдено: 1"
echo "$out" | grep -q "doc_both.txt"

out=$(hit 'python    &&    java')
echo "$out" | grep -q "Найдено: 1"

out=$(hit '(python || java) && !windows')
echo "$out" | grep -q "Найдено: 3"
echo "$out" | grep -q "doc_python.txt"
echo "$out" | grep -q "doc_java.txt"
echo "$out" | grep -q "doc_both.txt"

out=$(hit 'windows')
echo "$out" | grep -q "Найдено: 1"
echo "$out" | grep -q "doc_windows.txt"

echo "[OK] ЛР7-8: и, или, отрицание, лишние пробелы"

# Русский корпус из пяти файлов.
# Слово есть в тексте, а не в имени файла — и наоборот.
d2=$(mktemp -d)
printf 'просто текст про кошку и молоко\n' > "$d2/золото_только_в_имени.txt"
printf 'Золотого льва получил фильм Круг\n' > "$d2/новость.txt"
printf 'На складе нашли пистолета без патронов\n' > "$d2/оружие.txt"
printf 'Золото и пистолет лежали рядом\n' > "$d2/оба.txt"
printf 'Арабелла возвращается на экраны кино\n' > "$d2/арабелла.txt"
/tmp/indexer "$d2" /tmp/idx_ru.bin | grep -q "5 док."

ru() { echo "$1" | /tmp/searcher /tmp/idx_ru.bin; }

out=$(ru 'золото')
echo "$out" | grep -q "Найдено: 2"
echo "$out" | grep -q "новость.txt"
echo "$out" | grep -q "оба.txt"
if echo "$out" | grep -q "золото_только_в_имени"; then echo "сработало имя файла" >&2; exit 1; fi
if echo "$out" | grep -q "арабелла.txt"; then echo "лишний документ" >&2; exit 1; fi

out_up=$(ru 'ЗОЛОТО')
echo "$out_up" | grep -q "Найдено: 2"
out_form=$(ru 'золотого')
echo "$out_form" | grep -q "Найдено: 2"

out=$(ru 'пистолет')
echo "$out" | grep -q "Найдено: 2"
echo "$out" | grep -q "оружие.txt"
echo "$out" | grep -q "оба.txt"
out_form=$(ru 'Пистолета')
echo "$out_form" | grep -q "Найдено: 2"

out=$(ru 'золото && пистолет')
echo "$out" | grep -q "Найдено: 1"
echo "$out" | grep -q "оба.txt"

out=$(ru 'золото || пистолет')
echo "$out" | grep -q "Найдено: 3"
echo "$out" | grep -q "новость.txt"
echo "$out" | grep -q "оружие.txt"
echo "$out" | grep -q "оба.txt"
if echo "$out" | grep -q "арабелла.txt"; then
    echo "лишний документ арабелла" >&2
    exit 1
fi
if echo "$out" | grep -q "золото_только_в_имени"; then
    echo "сработало имя файла, а не текст" >&2
    exit 1
fi

out=$(ru 'золото && !пистолет')
echo "$out" | grep -q "Найдено: 1"
echo "$out" | grep -q "новость.txt"

echo "[OK] ЛР7-8: регистр, окончания, текст а не имя файла"
