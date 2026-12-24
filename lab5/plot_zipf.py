#!/usr/bin/env python3
"""Простой график закона Ципфа из zipf_data.txt"""
import sys
try:
    import matplotlib.pyplot as plt
except ImportError:
    print("Установите matplotlib: pip install matplotlib")
    sys.exit(1)

ranks, freqs, ideal = [], [], []
with open("zipf_data.txt") as f:
    for line in f:
        r, fr, idl = line.split()
        ranks.append(int(r))
        freqs.append(int(fr))
        ideal.append(float(idl))

plt.figure(figsize=(10, 6))
plt.loglog(ranks, freqs, 'b.', label='Наблюдаемая частота')
plt.loglog(ranks, ideal, 'r-', label='Идеальный Ципф (C/rank)')
plt.xlabel('Ранг')
plt.ylabel('Частота')
plt.title('Закон Ципфа')
plt.legend()
plt.grid(True, which='both', ls='--', alpha=0.5)
plt.savefig('zipf_plot.png', dpi=150)
print("График сохранён: zipf_plot.png")
