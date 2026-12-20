#!/usr/bin/env python3
"""
Веб-интерфейс для булева поиска.
Запуск: python3 web.py <index.bin>
"""

import sys
from flask import Flask, request, render_template_string
from search import load_index, search

app = Flask(__name__)
FORWARD = {}
INVERTED = {}
ALL_DOCS = set()

PAGE_SIZE = 50

TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Булев поиск</title>
  <style>
    body { font-family: sans-serif; max-width: 800px; margin: 40px auto; }
    input[type=text] { width: 70%; padding: 8px; font-size: 16px; }
    button { padding: 8px 16px; font-size: 16px; }
    .result { margin: 12px 0; }
    .title { font-weight: bold; }
    a { color: #1a0dab; text-decoration: none; }
    a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <h1>Булев поиск</h1>
  <form method="get" action="/search">
    <input type="text" name="q" value="{{ query }}" placeholder="Введите запрос (поддержка && || ! скобок)">
    <button type="submit">Найти</button>
  </form>
  {% if results is not none %}
    <p>Найдено: {{ total }} документов</p>
    {% for r in results %}
      <div class="result">
        <div class="title"><a href="file://{{ r.path }}">{{ r.title }}</a></div>
        <div style="color:#555;font-size:13px;">{{ r.path }}</div>
      </div>
    {% endfor %}
    {% if next_offset %}
      <p><a href="/search?q={{ query }}&offset={{ next_offset }}">Следующие {{ page_size }} →</a></p>
    {% endif %}
  {% endif %}
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(TEMPLATE, query="", results=None, total=0, next_offset=None, page_size=PAGE_SIZE)


@app.route("/search")
def do_search():
    q = request.args.get("q", "").strip()
    offset = int(request.args.get("offset", 0))
    if not q:
        return index()
    all_res = search(q, INVERTED, ALL_DOCS, FORWARD)
    total = len(all_res)
    page = all_res[offset:offset + PAGE_SIZE]
    next_off = offset + PAGE_SIZE if offset + PAGE_SIZE < total else None
    return render_template_string(
        TEMPLATE,
        query=q,
        results=page,
        total=total,
        next_offset=next_off,
        page_size=PAGE_SIZE,
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 web.py <index.bin>")
        sys.exit(1)
    FORWARD, INVERTED, ALL_DOCS = load_index(sys.argv[1])
    print(f"Индекс загружен: {len(FORWARD)} док., {len(INVERTED)} термов")
    app.run(host="0.0.0.0", port=5000, debug=False)
