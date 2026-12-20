#!/usr/bin/env python3
"""
Тонкая веб-обвязка над C++ поисковиком (cpp_core/searcher).
Требования курса допускают интерпретируемый язык для интерфейса.
Запуск: python3 web.py <path_to_index.bin>
"""
import sys
import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)
INDEX = None
SEARCHER = None

TEMPLATE = """
<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><title>Булев поиск</title>
<style>body{font-family:sans-serif;max-width:800px;margin:40px auto;}
input{width:70%;padding:8px;font-size:16px;} button{padding:8px 16px;}
.result{margin:10px 0;}</style></head>
<body>
<h1>Булев поиск</h1>
<form method="get" action="/search">
<input type="text" name="q" value="{{q}}" placeholder="запрос (&& || ! скобки)">
<button>Найти</button>
</form>
{% if results %}
<p>Найдено: {{total}}</p>
{% for r in results %}<div class="result">{{r}}</div>{% endfor %}
{% endif %}
</body></html>
"""

@app.route("/")
def index():
    return render_template_string(TEMPLATE, q="", results=None, total=0)

@app.route("/search")
def do_search():
    q = request.args.get("q", "").strip()
    if not q:
        return index()
    try:
        proc = subprocess.run(
            [SEARCHER, INDEX],
            input=q + "\n",
            capture_output=True, text=True, timeout=10
        )
        lines = [l for l in proc.stdout.splitlines() if l.strip() and not l.startswith("Индекс") and not l.startswith("Запрос")]
        total = 0
        results = []
        for l in lines:
            if l.startswith("Найдено:"):
                total = int(l.split(":")[1].strip())
            elif l.startswith("  ["):
                results.append(l.strip())
        return render_template_string(TEMPLATE, q=q, results=results[:50], total=total)
    except Exception as e:
        return f"Ошибка: {e}", 500

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python3 web.py <searcher_binary> <index.bin>")
        sys.exit(1)
    SEARCHER = sys.argv[1]
    INDEX = sys.argv[2]
    app.run(host="0.0.0.0", port=5000, debug=False)
