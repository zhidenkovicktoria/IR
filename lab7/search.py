#!/usr/bin/env python3
"""
Лабораторная работа №7: Булев поиск.
Загрузка бинарного индекса, парсер запросов, CLI и веб-интерфейс.
"""

import sys
import struct
import re
from pathlib import Path

# ---------- Загрузка индекса ----------

def load_index(path: str):
    forward = {}
    inverted = {}
    with open(path, "rb") as f:
        magic = f.read(4)
        if magic != b"BIDX":
            raise ValueError("Неверный формат индекса")
        version = struct.unpack("<H", f.read(2))[0]
        num_docs = struct.unpack("<I", f.read(4))[0]
        num_terms = struct.unpack("<I", f.read(4))[0]
        f.read(16)  # reserved

        # Forward
        for _ in range(num_docs):
            doc_id = struct.unpack("<I", f.read(4))[0]
            tlen = struct.unpack("<H", f.read(2))[0]
            title = f.read(tlen).decode("utf-8")
            plen = struct.unpack("<H", f.read(2))[0]
            path_ = f.read(plen).decode("utf-8")
            forward[doc_id] = {"title": title, "path": path_}

        # Inverted
        for _ in range(num_terms):
            tlen = struct.unpack("<H", f.read(2))[0]
            term = f.read(tlen).decode("utf-8")
            cnt = struct.unpack("<I", f.read(4))[0]
            postings = [struct.unpack("<I", f.read(4))[0] for _ in range(cnt)]
            inverted[term] = postings

    all_docs = set(forward.keys())
    return forward, inverted, all_docs


# ---------- Парсер и выполнение запросов ----------

def tokenize_query(q: str) -> list[str]:
    """Токенизация запроса с учётом операторов и скобок."""
    q = q.lower().strip()
    # Заменяем && на специальный токен, || тоже
    q = q.replace("&&", " && ").replace("||", " || ")
    tokens = re.findall(r"&&|\|\||!|\(|\)|[^\s()!&|]+", q)
    return [t for t in tokens if t.strip()]


class QueryParser:
    def __init__(self, inverted, all_docs):
        self.inverted = inverted
        self.all_docs = all_docs
        self.tokens = []
        self.pos = 0

    def parse(self, query: str) -> set:
        self.tokens = tokenize_query(query)
        self.pos = 0
        if not self.tokens:
            return set()
        return self.parse_or()

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self, expected=None):
        tok = self.peek()
        if expected and tok != expected:
            return None
        self.pos += 1
        return tok

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == "||":
            self.consume("||")
            right = self.parse_and()
            left = left | right
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek() not in (None, "||", ")"):
            if self.peek() == "&&":
                self.consume("&&")
            # пробел тоже AND
            right = self.parse_not()
            left = left & right
        return left

    def parse_not(self):
        if self.peek() == "!":
            self.consume("!")
            operand = self.parse_not()
            return self.all_docs - operand
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok == "(":
            self.consume("(")
            res = self.parse_or()
            self.consume(")")
            return res
        if tok and tok not in ("&&", "||", "!", "(", ")"):
            self.consume()
            # стемминг простой (такой же как в индексаторе)
            term = self._stem(tok)
            return set(self.inverted.get(term, []))
        return set()

    def _stem(self, word: str) -> str:
        # упрощённый стемминг, совпадающий с индексатором
        if re.search(r"[а-яё]", word):
            for suf in ["иями", "ями", "ами", "ого", "ему", "ыми", "ей", "ий", "ый", "ая", "ов", "а", "я", "о", "е", "и"]:
                if word.endswith(suf) and len(word) - len(suf) >= 3:
                    return word[:-len(suf)]
        else:
            for suf in ["ing", "ed", "es", "ly", "er", "or", "ion", "tion"]:
                if word.endswith(suf) and len(word) - len(suf) >= 3:
                    return word[:-len(suf)]
        return word


def search(query: str, inverted, all_docs, forward) -> list[dict]:
    parser = QueryParser(inverted, all_docs)
    doc_ids = parser.parse(query)
    results = []
    for did in sorted(doc_ids):
        if did in forward:
            results.append({"id": did, **forward[did]})
    return results


# ---------- CLI ----------

def run_cli(index_path: str):
    forward, inverted, all_docs = load_index(index_path)
    print(f"Индекс загружен: {len(forward)} документов, {len(inverted)} термов", file=sys.stderr)
    print("Введите запросы (по одному на строку). Ctrl+D для выхода.", file=sys.stderr)
    for line in sys.stdin:
        q = line.strip()
        if not q:
            continue
        import time
        t0 = time.perf_counter()
        res = search(q, inverted, all_docs, forward)
        dt = (time.perf_counter() - t0) * 1000
        print(f"Запрос: {q}")
        print(f"Найдено: {len(res)} ({dt:.2f} мс)")
        for r in res[:20]:
            print(f"  [{r['id']}] {r['title']}")
        if len(res) > 20:
            print(f"  ... и ещё {len(res)-20}")
        print()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 search.py <index.bin>")
        sys.exit(1)
    run_cli(sys.argv[1])
