import csv
import time
import requests
import re
from bs4 import BeautifulSoup

def scrape_education_hoax(daftar_bulan, target_jumlah=212, output_csv='dataset_hoaks_edukasi_212.csv'):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    all_filtered_links = []
    
    kata_kunci_edukasi = [
        'edukasi', 'pendidikan', 'sekolah', 'kampus', 'universitas', 
        'siswa', 'mahasiswa', 'guru', 'dosen', 'ijazah', 'beasiswa', 
        'kurikulum', 'kuliah', 'pelajar', 'sd', 'smp', 'sma', 'rektor',
        'kemdikbud', 'ppdb', 'snmptn', 'sbmptn', 'skripsi', 'buku', 'belajar'
    ]

    print(f"=== TAHAP 1: MENCARI {target_jumlah} LINK HOAKS TEMA EDUKASI ===")
    print(f"Kapasitas pencarian: Maksimal {len(daftar_bulan)} bulan ke belakang.\n")
    
    for bulan in daftar_bulan:
        page_num = 1
        print(f"[Mencari di periode: {bulan}]")
        
        while True:
            url = f'https://turnbackhoax.id/articles?dateRange={requests.utils.quote(bulan)}&category=all&page={page_num}'
            
            try:
                res = requests.get(url, headers=headers, timeout=15)
                res.raise_for_status()
            except Exception as e:
                print(f"  [!] Error di page {page_num}: {e}")
                break

            scrapper = BeautifulSoup(res.content, 'html.parser')
            links = scrapper.find_all('a', href=True)

            found_links_on_current_page = False
            for link in links:
                href = link['href']
                
                if href.startswith('https://turnbackhoax.id/articles/') and not href.endswith('/articles'):
                    found_links_on_current_page = True
                    
                    if any(kata in href.lower() for kata in kata_kunci_edukasi):
                        if href not in all_filtered_links:
                            all_filtered_links.append(href)
                            print(f"  [+] Ditemukan: {href.split('/')[-1]} (Total: {len(all_filtered_links)}/{target_jumlah})")
                            
                            if len(all_filtered_links) >= target_jumlah:
                                print(f"\n[SUKSES] Target {target_jumlah} link hoaks edukasi telah tercapai!")
                                break 
            
            if len(all_filtered_links) >= target_jumlah:
                break 

            if not found_links_on_current_page:
                print(f"  [-] Halaman habis untuk {bulan}, mundur ke bulan sebelumnya.")
                break 

            page_num += 1
            time.sleep(1) 

        if len(all_filtered_links) >= target_jumlah:
            break

    print(f"\n=== TAHAP 2: MENGAMBIL ISI KONTEN DARI {len(all_filtered_links)} ARTIKEL ===")
    
    with open(output_csv, mode='w', newline='', encoding='utf-8') as csv_file:
        fieldnames = ['Tanggal', 'Judul', 'Isi', 'Label']
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        for idx, article_url in enumerate(all_filtered_links, start=1):
            print(f"[{idx}/{len(all_filtered_links)}] Scraping: {article_url.split('/')[-1]}")
            try:
                res = requests.get(article_url, headers=headers, timeout=15)
                res.raise_for_status()
                soup = BeautifulSoup(res.content, 'html.parser')
                
                title_tag = soup.find('h1')
                title = title_tag.get_text(strip=True) if title_tag else ''

                label = ''
                label_match = re.search(r'\[(.*?)\]', title)
                if label_match:
                    label = label_match.group(1)
                
                date_tag = soup.find('time')
                date_posted = ''
                if date_tag:
                    date_posted = date_tag.get('datetime', date_tag.get_text(strip=True))
                
                body_tag = soup.find('section', class_=lambda x: x and 'article--main' in x)
                body = ''
                if body_tag:
                    body = body_tag.get_text(separator=' ', strip=True)
                else:
                    main_tag = soup.find('main')
                    if main_tag:
                        body = main_tag.get_text(separator=' ', strip=True)
                
                body = re.sub(r'[\r\n\t\xa0\u200b]+', ' ', body)
                body = re.sub(r'\s+', ' ', body).strip()
                
                writer.writerow({
                    'Tanggal': date_posted,
                    'Judul': title,
                    'Isi': body,
                    'Label': label,
                })
                
            except Exception as e:
                print(f"Gagal mengambil {article_url}: {e}")
            
            time.sleep(1)

    print(f"\nSelesai! Dataset berhasil disimpan ke {output_csv}")

if __name__ == '__main__':
    bulan_inggris = ['December', 'November', 'October', 'September', 'August', 'July', 'June', 'May', 'April', 'March', 'February', 'January']
    daftar_bulan_otomatis = []
    
    for tahun in range(2026, 2019, -1):
        for bulan in bulan_inggris:
            daftar_bulan_otomatis.append(f"{bulan} {tahun}")
            
    prioritas = ['February 2026', 'March 2026', 'April 2026', 'May 2026']
    
    for p in prioritas:
        if p in daftar_bulan_otomatis:
            daftar_bulan_otomatis.remove(p)    
    daftar_bulan_final = prioritas + daftar_bulan_otomatis
    scrape_education_hoax(daftar_bulan=daftar_bulan_final, target_jumlah=212)