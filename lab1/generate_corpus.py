#!/usr/bin/env python3
"""
Генератор увеличенного корпуса для демонстрации работы с большим объёмом.
Создаёт N копий существующих текстов с небольшими вариациями.
Использование: python3 generate_corpus.py <выходная_директория> <количество>
Пример: python3 generate_corpus.py big_corpus 1000
"""
import sys
import os
from pathlib import Path

def main():
    if len(sys.argv) < 3:
        print("Использование: python3 generate_corpus.py <выход> <количество>")
        sys.exit(1)
    out = Path(sys.argv[1])
    n = int(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)

    src = Path(__file__).parent / "extracted"
    texts = list(src.glob("*.txt"))
    if not texts:
        print("Нет исходных текстов в extracted/")
        sys.exit(1)

    print(f"Генерация {n} документов из {len(texts)} образцов...")
    for i in range(n):
        base = texts[i % len(texts)]
        text = base.read_text(encoding="utf-8", errors="ignore")
        # небольшая вариация
        text = text.replace("Python", f"Python{i%100}") 
        (out / f"doc_{i:05d}.txt").write_text(text, encoding="utf-8")
        if (i+1) % 500 == 0:
            print(f"  {i+1}/{n}")
    print(f"Готово: {n} файлов в {out}/")

if __name__ == "__main__":
    main()
