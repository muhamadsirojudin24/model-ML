import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

print("1. Memuat Dataset Final...")
df = pd.read_csv('Dataset_Final_UMT.csv')
df = df.dropna(subset=['Teks_Final']) 

print("2. Proses Pembobotan TF-IDF...")
tfidf = TfidfVectorizer(max_features=1000)
X = tfidf.fit_transform(df['Teks_Final']).toarray()
y = df['Label']

print("3. Membagi Data (80% Latih, 20% Uji)...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("4. Melatih Algoritma Naive Bayes...")
model_nb = MultinomialNB()
model_nb.fit(X_train, y_train)

print("5. Melakukan Prediksi pada Data Uji...")
y_pred = model_nb.predict(X_test)

print("\n================ HASIL EVALUASI ================")
akurasi = accuracy_score(y_test, y_pred)
print(f"Akurasi Model: {akurasi * 100:.2f}%\n")

print("Laporan Klasifikasi (Presisi, Recall, F1-Score):")
print(classification_report(y_test, y_pred))

print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))
print("================================================")

import pickle
print("6. Menyimpan Model untuk Deployment Website...")

with open('model_nb_umt.pkl', 'wb') as file_model:
    pickle.dump(model_nb, file_model)

with open('tfidf_umt.pkl', 'wb') as file_tfidf:
    pickle.dump(tfidf, file_tfidf)

print("Berhasil! model_nb_umt.pkl dan tfidf_umt.pkl siap diintegrasikan ke website BPHK UMT.")