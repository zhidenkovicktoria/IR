#!/usr/bin/env python3
"""
Токенизатор для лабораторной работы №3.
Правила токенизации описаны в report.md.
"""

import re
import time
import os
import sys
from pathlib import Path

# Регулярное выражение для выделения токенов
# Слова (буквы, цифры, дефисы внутри слова), отдельно числа, email-подобные и т.п.
TOKEN_PATTERN = re.compile(
    r"""
    [a-zA-Zа-яА-ЯёЁ0-9]+(?:[-'][a-zA-Zа-яА-ЯёЁ0-9]+)*   # слова с возможными дефисами/апострофами
    | \d+[.,]\d+                                       # десятичные числа
    | [a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}  # email
    | https?://\S+                                     # URL
    """,
    re.VERBOSE | re.UNICODE,
)


def tokenize(text: str) -> list[str]:
    """Разбивает текст на токены согласно правилам."""
    if not text:
        return []
    # Приводим к нижнему регистру для нормализации
    text = text.lower()
    tokens = TOKEN_PATTERN.findall(text)
    # Фильтруем слишком короткие и пустые
    return [t for t in tokens if len(t) >= 1]


def process_file(filepath: str) -> dict:
    """Токенизирует один файл и возвращает статистику."""
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    size_kb = len(text.encode("utf-8")) / 1024.0
    start = time.perf_counter()
    tokens = tokenize(text)
    elapsed = time.perf_counter() - start
    return {
        "file": os.path.basename(filepath),
        "size_kb": size_kb,
        "tokens": len(tokens),
        "avg_len": sum(len(t) for t in tokens) / len(tokens) if tokens else 0,
        "time_sec": elapsed,
        "speed_kb_s": size_kb / elapsed if elapsed > 0 else 0,
        "sample_tokens": tokens[:30],
    }


def main():
    if len(sys.argv) < 2:
        print("Использование: python3 tokenizer.py <файл_или_директория>")
        sys.exit(1)

    path = Path(sys.argv[1])
    files = []
    if path.is_file():
        files = [str(path)]
    elif path.is_dir():
        files = [str(p) for p in path.glob("*.txt")]
    else:
        print(f"Путь не найден: {path}")
        sys.exit(1)

    if not files:
        print("Нет .txt файлов для обработки")
        sys.exit(1)

    print(f"Обработка {len(files)} файл(ов)...\n")
    total_tokens = 0
    total_size = 0.0
    total_time = 0.0
    all_results = []

    for f in sorted(files):
        res = process_file(f)
        all_results.append(res)
        total_tokens += res["tokens"]
        total_size += res["size_kb"]
        total_time += res["time_sec"]
        print(f"{res['file']}: {res['tokens']} токенов, "
              f"средняя длина {res['avg_len']:.2f}, "
              f"время {res['time_sec']:.4f} с, "
              f"скорость {res['speed_kb_s']:.1f} КБ/с")

    print("\n" + "=" * 60)
    print(f"ИТОГО:")
    print(f"  Файлов: {len(files)}")
    print(f"  Общий объём текста: {total_size:.1f} КБ")
    print(f"  Всего токенов: {total_tokens}")
    avg_len_global = sum(r["avg_len"] * r["tokens"] for r in all_results) / total_tokens if total_tokens else 0
    print(f"  Средняя длина токена: {avg_len_global:.2f}")
    print(f"  Общее время: {total_time:.4f} с")
    print(f"  Средняя скорость: {total_size / total_time:.1f} КБ/с" if total_time > 0 else "  Скорость: N/A")

    # Примеры неудачных токенов (для отчёта)
    print("\nПримеры токенов из первого файла:")
    if all_results:
        print(", ".join(all_results[0]["sample_tokens"][:20]))


if __name__ == "__main__":
    main()
