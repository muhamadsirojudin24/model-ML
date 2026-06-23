import pandas as pd
df_hoax = pd.read_csv('Dataset_Hoaks_Edukasi_Clean_Full.csv') 
df_valid = pd.read_csv('Dataset_Fakta_Edukasi_Clean1_Full.csv') 
df_gabungan = pd.concat([df_hoax, df_valid], ignore_index=True)
df_gabungan = df_gabungan.sample(frac=1, random_state=42).reset_index(drop=True)
df_gabungan.to_csv('Dataset_Final_UMT.csv', index=False)
print("Dataset berhasil digabung!")