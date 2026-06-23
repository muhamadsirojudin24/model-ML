import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

kategori = ['Valid', 'Hoax']
jumlah = [212, 212]

plt.figure(figsize=(6, 5))

warna = ["#404A7D", "#A74646"]
ax = sns.barplot(x=kategori, y=jumlah, palette=warna)

for container in ax.containers:
    ax.bar_label(container, padding=3, fontsize=12, fontweight='bold', color='black')

plt.title('Perbandingan jumlah berita Hoax vs Valid', fontsize=14, pad=15)
plt.xlabel('Kategori berita', fontsize=12, labelpad=10)
plt.ylabel('Jumlah data', fontsize=12, labelpad=10)
plt.ylim(0, max(jumlah) + 50) 
plt.tight_layout()
plt.show()