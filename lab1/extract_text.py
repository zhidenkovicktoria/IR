#!/usr/bin/env python3
"""
Скрипт для извлечения текста из сырых HTML-документов корпуса.
Использует BeautifulSoup для парсинга.
"""
import os
from bs4 import BeautifulSoup
import json

SAMPLES_DIR = "samples"
EXTRACTED_DIR = "extracted"

os.makedirs(EXTRACTED_DIR, exist_ok=True)

stats = {
    "raw_sizes": {},
    "extracted_sizes": {},
    "documents": []
}

for filename in os.listdir(SAMPLES_DIR):
    if not filename.endswith(".html"):
        continue
    filepath = os.path.join(SAMPLES_DIR, filename)
    raw_size = os.path.getsize(filepath)
    
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()
    
    soup = BeautifulSoup(html, "lxml")
    
    # Удаляем скрипты, стили и навигацию
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    
    # Основной текст (для Wikipedia - content, для других - body)
    content = soup.find("div", {"id": "mw-content-text"}) or soup.find("article") or soup.body
    if content:
        text = content.get_text(separator="\n", strip=True)
    else:
        text = soup.get_text(separator="\n", strip=True)
    
    # Очистка лишних пустых строк
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    clean_text = "\n".join(lines)
    
    extracted_size = len(clean_text.encode("utf-8"))
    
    out_path = os.path.join(EXTRACTED_DIR, filename.replace(".html", ".txt"))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(clean_text)
    
    stats["raw_sizes"][filename] = raw_size
    stats["extracted_sizes"][filename] = extracted_size
    stats["documents"].append({
        "filename": filename,
        "raw_bytes": raw_size,
        "extracted_bytes": extracted_size,
        "title": soup.title.string.strip() if soup.title else "Unknown"
    })
    
    print(f"Processed: {filename} | Raw: {raw_size} B | Extracted: {extracted_size} B | Title: {stats['documents'][-1]['title']}")

# Сохраняем статистику
with open("stats.json", "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

print("\nExtraction complete. Stats saved to stats.json")
print(f"Total documents processed: {len(stats['documents'])}")
