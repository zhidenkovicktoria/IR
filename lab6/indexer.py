#!/usr/bin/env python3
"""
Лабораторная работа №6: Булев индекс.
Строит обратный и прямой индексы в собственном бинарном формате.
"""

import sys
import os
import re
import time
import struct
from pathlib import Path
from collections import defaultdict

# Токенизатор + стеммер (самодостаточный)
TOKEN_PATTERN = re.compile(
    r"[a-zA-Zа-яА-ЯёЁ0-9]+(?:[-'][a-zA-Zа-яА-ЯёЁ0-9]+)*",
    re.UNICODE,
)

RU_SUFFIXES = [
    "иями", "ями", "ами", "ого", "ему", "ыми", "ими", "ей", "ий", "ый",
    "ой", "ая", "ое", "ов", "ев", "ия", "ам", "ям", "а", "я", "о", "е", "и",
]
EN_SUFFIXES = ["ing", "ed", "es", "ly", "er", "or", "ion", "tion", "ness"]


def tokenize(text: str) -> list[str]:
    text = text.lower()  # понижение капитализации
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


def build_index(files: list[str]):
    """Строит прямой и обратный индексы."""
    forward = []          # list of dict: {id, title, path, length}
    inverted = defaultdict(set)  # term -> set of doc_ids

    start = time.perf_counter()
    total_bytes = 0

    for doc_id, fp in enumerate(files):
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        total_bytes += len(text.encode("utf-8"))
        title = Path(fp).stem
        tokens = tokenize(text)
        stems = [stem_token(t) for t in tokens]

        forward.append({
            "id": doc_id,
            "title": title,
            "path": str(fp),
            "length": len(stems),
        })

        for term in set(stems):  # уникальные в документе для булева
            inverted[term].add(doc_id)

    elapsed = time.perf_counter() - start

    # Сортируем термины и постинг-листы
    sorted_terms = sorted(inverted.keys())
    postings = {term: sorted(inverted[term]) for term in sorted_terms}

    stats = {
        "docs": len(files),
        "terms": len(sorted_terms),
        "avg_term_len": sum(len(t) for t in sorted_terms) / len(sorted_terms) if sorted_terms else 0,
        "time_sec": elapsed,
        "total_kb": total_bytes / 1024.0,
        "speed_docs": len(files) / elapsed if elapsed else 0,
        "speed_kb": (total_bytes / 1024.0) / elapsed if elapsed else 0,
    }
    return forward, postings, stats


def write_binary_index(forward, postings, out_path: str):
    """
    Собственный бинарный формат (расширяемый).

    Структура файла:
    [Header]
      magic: 4 bytes "BIDX"
      version: uint16 (текущая 1)
      num_docs: uint32
      num_terms: uint32
      reserved: 16 bytes (для будущего расширения)

    [Forward Index]
      для каждого документа:
        doc_id: uint32
        title_len: uint16
        title: bytes (utf-8)
        path_len: uint16
        path: bytes (utf-8)

    [Inverted Index]
      для каждого термина (в алфавитном порядке):
        term_len: uint16
        term: bytes (utf-8)
        posting_count: uint32
        postings: uint32 * posting_count (doc_ids)
    """
    with open(out_path, "wb") as f:
        # Header
        f.write(b"BIDX")
        f.write(struct.pack("<H", 1))          # version
        f.write(struct.pack("<I", len(forward)))
        f.write(struct.pack("<I", len(postings)))
        f.write(b"\x00" * 16)                  # reserved

        # Forward
        for doc in forward:
            title_b = doc["title"].encode("utf-8")
            path_b = doc["path"].encode("utf-8")
            f.write(struct.pack("<I", doc["id"]))
            f.write(struct.pack("<H", len(title_b)))
            f.write(title_b)
            f.write(struct.pack("<H", len(path_b)))
            f.write(path_b)

        # Inverted
        for term in sorted(postings.keys()):
            term_b = term.encode("utf-8")
            plist = postings[term]
            f.write(struct.pack("<H", len(term_b)))
            f.write(term_b)
            f.write(struct.pack("<I", len(plist)))
            for did in plist:
                f.write(struct.pack("<I", did))


def main():
    if len(sys.argv) < 3:
        print("Использование: python3 indexer.py <директория_txt> <выходной_индекс.bin>")
        sys.exit(1)

    src = Path(sys.argv[1])
    out = sys.argv[2]
    files = sorted(str(p) for p in src.glob("*.txt")) if src.is_dir() else [str(src)]
    if not files:
        print("Нет файлов")
        sys.exit(1)

    print(f"Индексация {len(files)} документов...")
    forward, postings, stats = build_index(files)
    write_binary_index(forward, postings, out)

    size = os.path.getsize(out)
    print(f"Индекс записан: {out} ({size} байт)")
    print(f"Документов: {stats['docs']}")
    print(f"Термов: {stats['terms']}")
    print(f"Средняя длина терма: {stats['avg_term_len']:.2f}")
    print(f"Время: {stats['time_sec']:.4f} с")
    print(f"Скорость: {stats['speed_docs']:.1f} док/с, {stats['speed_kb']:.1f} КБ/с")


if __name__ == "__main__":
    main()
