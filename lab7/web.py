#!/usr/bin/env python3
"""
Веб-интерфейс к C++ поисковику.
Поддерживает пагинацию (по 50 результатов).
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
<style>
body{font-family:sans-serif;max-width:900px;margin:40px auto;padding:0 20px;}
input[type=text]{width:70%;padding:10px;font-size:16px;}
button{padding:10px 20px;font-size:16px;}
.result{margin:12px 0;padding:8px;border-bottom:1px solid #eee;}
.nav{margin:20px 0;}
a{color:#06c;}
</style></head>
<body>
<h1>Булев поиск (ЛР7)</h1>
<form method="get" action="/search">
<input type="text" name="q" value="{{q}}" placeholder="запрос: слово1 слово2 || слово3 !слово4 (скобки)">
<input type="hidden" name="offset" value="0">
<button>Найти</button>
</form>
{% if results is not none %}
<p><b>Найдено:</b> {{total}}</p>
{% for r in results %}
<div class="result">{{r}}</div>
{% endfor %}
<div class="nav">
{% if offset > 0 %}
<a href="/search?q={{q|urlencode}}&offset={{offset-50}}">&laquo; Предыдущие 50</a>
{% endif %}
{% if offset + 50 < total %}
 &nbsp;|&nbsp; <a href="/search?q={{q|urlencode}}&offset={{offset+50}}">Следующие 50 &raquo;</a>
{% endif %}
</div>
{% endif %}
</body></html>
"""

@app.route("/")
def index():
    return render_template_string(TEMPLATE, q="", results=None, total=0, offset=0)

@app.route("/search")
def do_search():
    q = request.args.get("q", "").strip()
    try:
        offset = max(0, int(request.args.get("offset", 0)))
    except:
        offset = 0
    if not q:
        return index()
    try:
        proc = subprocess.run(
            [SEARCHER, INDEX],
            input=q + "\n",
            capture_output=True, text=True, timeout=30, encoding="utf-8"
        )
        lines = proc.stdout.splitlines()
        total = 0
        results = []
        for l in lines:
            if l.startswith("Найдено:"):
                total = int(l.split(":")[1].strip())
            elif l.startswith("  [") and "..." not in l:
                results.append(l.strip())
        page = results[offset:offset+50]
        return render_template_string(TEMPLATE, q=q, results=page, total=total, offset=offset)
    except Exception as e:
        return f"Ошибка поиска: {e}", 500

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python3 web.py <searcher_binary> <index.bin>")
        sys.exit(1)
    SEARCHER = sys.argv[1]
    INDEX = sys.argv[2]
    print(f"Запуск веб-интерфейса. Индекс: {INDEX}")
    print("Откройте http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
