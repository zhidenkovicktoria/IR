#!/usr/bin/env python3
"""
Стеммер для лабораторной работы №4.
Простая реализация на основе удаления суффиксов (для русского и английского).
"""

import re
import time
import os
import sys
from pathlib import Path
from collections import Counter

# Импортируем токенизатор из lab3 (если рядом) или дублируем минимально
try:
    sys.path.append("../lab3")
    from tokenizer import tokenize
except ImportError:
    TOKEN_PATTERN = re.compile(
        r"[a-zA-Zа-яА-ЯёЁ0-9]+(?:[-'][a-zA-Zа-яА-ЯёЁ0-9]+)*",
        re.UNICODE,
    )
    def tokenize(text: str) -> list[str]:
        text = text.lower()
        return [t for t in TOKEN_PATTERN.findall(text) if len(t) >= 2]


# Простые списки суффиксов (от длинных к коротким)
RU_SUFFIXES = [
    "иями", "ями", "ами", "ией", "иям", "ием", "иях", "ого", "ему", "ому",
    "ыми", "ими", "ей", "ий", "ый", "ой", "ая", "ое", "ые", "ие",
    "ов", "ев", "ин", "ын", "ия", "ие", "ий", "ам", "ям", "ах", "ях",
    "ом", "ем", "ой", "ую", "юю", "а", "я", "о", "е", "и", "ы", "у", "ю",
]

EN_SUFFIXES = [
    "ational", "tional", "enci", "anci", "izer", "alli", "entli",
    "eli", "ousli", "ization", "ation", "ator", "alism", "iveness",
    "fulness", "ousness", "aliti", "iviti", "biliti", "ing", "ed",
    "es", "ly", "er", "or", "ion", "tion", "ness", "ment", "able", "ible",
]


def stem_ru(word: str) -> str:
    if len(word) <= 3:
        return word
    for suf in RU_SUFFIXES:
        if word.endswith(suf) and len(word) - len(suf) >= 3:
            return word[: -len(suf)]
    return word


def stem_en(word: str) -> str:
    if len(word) <= 3:
        return word
    for suf in EN_SUFFIXES:
        if word.endswith(suf) and len(word) - len(suf) >= 3:
            return word[: -len(suf)]
    return word


def stem_token(token: str) -> str:
    # Простая эвристика: если есть кириллица — русский стеммер
    if re.search(r"[а-яё]", token):
        return stem_ru(token)
    return stem_en(token)


def process_texts(files: list[str]) -> dict:
    all_tokens = []
    all_stems = []
    start = time.perf_counter()

    for fp in files:
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        tokens = tokenize(text)
        stems = [stem_token(t) for t in tokens]
        all_tokens.extend(tokens)
        all_stems.extend(stems)

    elapsed = time.perf_counter() - start
    total_size = sum(os.path.getsize(f) for f in files) / 1024.0

    unique_tokens = len(set(all_tokens))
    unique_stems = len(set(all_stems))

    return {
        "files": len(files),
        "size_kb": total_size,
        "tokens": len(all_tokens),
        "unique_tokens": unique_tokens,
        "stems": len(all_stems),
        "unique_stems": unique_stems,
        "reduction": 1 - unique_stems / unique_tokens if unique_tokens else 0,
        "time_sec": elapsed,
        "speed_kb_s": total_size / elapsed if elapsed > 0 else 0,
        "sample_pairs": list(zip(all_tokens[:15], all_stems[:15])),
    }


def main():
    if len(sys.argv) < 2:
        print("Использование: python3 stemmer.py <файл_или_директория>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if path.is_file():
        files = [str(path)]
    elif path.is_dir():
        files = [str(p) for p in sorted(path.glob("*.txt"))]
    else:
        print("Путь не найден")
        sys.exit(1)

    if not files:
        print("Нет .txt файлов")
        sys.exit(1)

    res = process_texts(files)

    print(f"Файлов: {res['files']}")
    print(f"Объём: {res['size_kb']:.1f} КБ")
    print(f"Токенов: {res['tokens']} (уникальных: {res['unique_tokens']})")
    print(f"Стемов: {res['stems']} (уникальных: {res['unique_stems']})")
    print(f"Сокращение словаря: {res['reduction']*100:.1f}%")
    print(f"Время: {res['time_sec']:.4f} с")
    print(f"Скорость: {res['speed_kb_s']:.1f} КБ/с")
    print("\nПримеры (токен → стем):")
    for t, s in res["sample_pairs"]:
        print(f"  {t} → {s}")


if __name__ == "__main__":
    main()
