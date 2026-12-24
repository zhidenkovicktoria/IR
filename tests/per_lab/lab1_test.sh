#!/bin/bash
# Берёт учебные HTML из lab1/samples, снимает разметку и проверяет,
# что текст короче исходника и в нём не осталось тега script.
set -e
cd "$(dirname "$0")/../../lab1"
python3 extract_text.py
python3 - <<'PY'
import json
stats = json.load(open("stats.json", encoding="utf-8"))
docs = stats["documents"]
assert docs, "ни одного документа"
for d in docs:
    assert d["extracted_bytes"] > 0, d["filename"]
    assert d["extracted_bytes"] < d["raw_bytes"], d["filename"]
    text = open("extracted/" + d["filename"].replace(".html", ".txt"), encoding="utf-8").read()
    assert "<script" not in text.lower(), d["filename"]
    assert "<html" not in text.lower(), d["filename"]
print("[OK] ЛР1: документов %d, разметка снята, текст короче HTML" % len(docs))
PY
