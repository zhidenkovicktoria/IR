#!/usr/bin/env python3
"""
Лабораторная работа №5: Закон Ципфа.
Строит распределение частот терминов в логарифмической шкале
и накладывает закон Ципфа (и опционально Мандельброта).
"""

import sys
import os
import re
import math
from pathlib import Path
from collections import Counter

import matplotlib.pyplot as plt

# Минимальный токенизатор + стеммер (чтобы скрипт был самодостаточным)
TOKEN_PATTERN = re.compile(
    r"[a-zA-Zа-яА-ЯёЁ0-9]+(?:[-'][a-zA-Zа-яА-ЯёЁ0-9]+)*",
    re.UNICODE,
)

RU_SUFFIXES = [
    "иями", "ями", "ами", "ией", "ого", "ему", "ыми", "ими",
    "ей", "ий", "ый", "ой", "ая", "ое", "ые", "ов", "ев",
    "ия", "ам", "ям", "ах", "ом", "ем", "а", "я", "о", "е", "и", "ы",
]

EN_SUFFIXES = ["ing", "ed", "es", "ly", "er", "or", "ion", "tion", "ness", "ment"]


def tokenize(text: str) -> list[str]:
    text = text.lower()
    return [t for t in TOKEN_PATTERN.findall(text) if len(t) >= 2]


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
    if re.search(r"[а-яё]", token):
        return stem_ru(token)
    return stem_en(token)


def collect_terms(files: list[str]) -> Counter:
    counter = Counter()
    for fp in files:
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        tokens = tokenize(text)
        stems = [stem_token(t) for t in tokens]
        counter.update(stems)
    return counter


def main():
    if len(sys.argv) < 2:
        print("Использование: python3 zipf.py <директория_с_txt>")
        sys.exit(1)

    path = Path(sys.argv[1])
    files = sorted(str(p) for p in path.glob("*.txt")) if path.is_dir() else [str(path)]
    if not files:
        print("Нет .txt файлов")
        sys.exit(1)

    print(f"Обработка {len(files)} файлов...")
    freq = collect_terms(files)
    # Сортируем по убыванию частоты
    ranked = freq.most_common()
    ranks = list(range(1, len(ranked) + 1))
    frequencies = [f for _, f in ranked]

    print(f"Уникальных терминов: {len(ranked)}")
    print(f"Самый частый: '{ranked[0][0]}' — {ranked[0][1]} раз")

    # Закон Ципфа: f = C / r
    # Оцениваем C по первому рангу
    C = frequencies[0] * 1  # для r=1
    zipf = [C / r for r in ranks]

    # Мандельброт: f = C / (r + b)^a   (подбираем простые константы)
    # Примерные значения, подобранные визуально
    b = 1.5
    a = 1.05
    C_m = frequencies[0] * (1 + b) ** a
    mandelbrot = [C_m / (r + b) ** a for r in ranks]

    # График
    plt.figure(figsize=(10, 6))
    plt.loglog(ranks, frequencies, "b.", markersize=3, label="Эмпирическое распределение")
    plt.loglog(ranks, zipf, "r-", linewidth=1.5, label=f"Закон Ципфа (C={C:.0f})")
    plt.loglog(ranks, mandelbrot, "g--", linewidth=1.5,
               label=f"Мандельброт (a={a}, b={b})")

    plt.xlabel("Ранг (логарифмическая шкала)")
    plt.ylabel("Частота (логарифмическая шкала)")
    plt.title("Распределение терминов по частотам (закон Ципфа)")
    plt.legend()
    plt.grid(True, which="both", ls="--", alpha=0.5)
    plt.tight_layout()

    out_path = "zipf_plot.png"
    plt.savefig(out_path, dpi=150)
    print(f"График сохранён: {out_path}")

    # Несколько точек для отчёта
    print("\nПримеры (ранг, термин, частота, Ципф):")
    for i in [0, 1, 2, 9, 99, 999]:
        if i < len(ranked):
            print(f"  {i+1:5d}  {ranked[i][0]:20s}  {ranked[i][1]:6d}  {zipf[i]:8.1f}")


if __name__ == "__main__":
    main()
