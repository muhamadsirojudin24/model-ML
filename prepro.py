import pandas as pd
import re
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

print("1. Memuat dataset...")
# Pastikan file CSV ini berada di folder yang sama dengan file Python kamu di VS Code
df = pd.read_csv('Dataset_Kompas_Edukasi_Feb-Mei_2026.csv')

print("2. Inisialisasi Sastrawi (Stopword & Stemmer)...")
stopword_factory = StopWordRemoverFactory()
stopwords_indo = stopword_factory.get_stop_words()

stemmer_factory = StemmerFactory()
stemmer = stemmer_factory.create_stemmer()

# ==========================================
# KUMPULAN FUNGSI PREPROCESSING UNTUK BAB 3
# ==========================================

def case_folding(text):
    return str(text).lower()

def data_cleaning(text):
    text = re.sub(r'http\S+|www\S+|https\S+', ' ', text, flags=re.MULTILINE)
    text = re.sub(r'<.*?>', ' ', text)
    text = re.sub(r'\S+@\S+', ' ', text)
    text = re.sub(r'[@#]\w+', ' ', text)
    text = re.sub(r'\d+', ' ', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def tokenizing(text):
    return text.split()

def stopword_removal(tokens):
    return [word for word in tokens if word not in stopwords_indo]

def stemming(tokens):
    joined_text = ' '.join(tokens)
    stemmed_text = stemmer.stem(joined_text)
    return stemmed_text.split()

def rejoin_tokens(tokens):
    return ' '.join(tokens)

# ==========================================
# PROSES EKSEKUSI KE DATASET
# ==========================================

print("3. Memulai proses preprocessing (Mohon tunggu, stemming memakan waktu)...")

# Menerapkan fungsi satu per satu sesuai urutan alur
df['Case_Folding'] = df['Isi'].apply(case_folding)
df['Cleaning'] = df['Case_Folding'].apply(data_cleaning)
df['Tokenizing'] = df['Cleaning'].apply(tokenizing)
df['Stopword_Removal'] = df['Tokenizing'].apply(stopword_removal)
df['Stemming'] = df['Stopword_Removal'].apply(stemming)
df['Teks_Final'] = df['Stemming'].apply(rejoin_tokens)

print("4. Proses selesai! Menyimpan hasil ke file baru...")

# Menyimpan dataset yang sudah melewati semua tahap ke CSV baru
output_file = 'Dataset_Edukasi_Clean1_Full.csv'
# Kita simpan kolom Label dan Teks_Final saja agar rapi saat masuk ke tahap pemodelan
df_final = df[['Label', 'Teks_Final']]
df_final.to_csv(output_file, index=False)

print(f"Dataset bersih berhasil disimpan sebagai '{output_file}'")