import csv
import time
import requests
import re
from bs4 import BeautifulSoup

def scrape_limited_articles(daftar_bulan, target_jumlah=212, output_csv='dataset_hoax_212.csv'):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    all_filtered_links = []
    
    print(f"=== TAHAP 1: MENCARI TEPAT {target_jumlah} LINK ARTIKEL ===")
    
    # Looping untuk mencari link berdasarkan bulan
    for bulan in daftar_bulan:
        page_num = 1
        
        while True:
            url = f'https://turnbackhoax.id/articles?dateRange={requests.utils.quote(bulan)}&category=all&page={page_num}'
            print(f"Mencari di {bulan} - Page {page_num}...")
            
            try:
                res = requests.get(url, headers=headers, timeout=15)
                res.raise_for_status()
            except Exception as e:
                print(f"Error fetching page {page_num}: {e}")
                break

            scrapper = BeautifulSoup(res.content, 'html.parser')
            links = scrapper.find_all('a', href=True)

            found_links_on_current_page = False
            for link in links:
                href = link['href']
                if href.startswith('https://turnbackhoax.id/articles/') and not href.endswith('/articles'):
                    found_links_on_current_page = True
                    if href not in all_filtered_links:
                        all_filtered_links.append(href)
                        
                        # CEK LIMIT: Jika sudah mencapai 212, langsung hentikan pencarian!
                        if len(all_filtered_links) >= target_jumlah:
                            print(f"\n[SUKSES] Target {target_jumlah} link telah tercapai!")
                            break # Menghentikan loop for link
            
            # Jika limit tercapai, hentikan loop while dan loop for bulan
            if len(all_filtered_links) >= target_jumlah:
                break 

            if not found_links_on_current_page:
                break # Pindah ke bulan selanjutnya jika page sudah habis

            page_num += 1
            time.sleep(1) # Jeda sopan agar tidak dianggap spam

        # Pengecekan limit ganda untuk keluar dari loop bulan
        if len(all_filtered_links) >= target_jumlah:
            break

    print(f"\n=== TAHAP 2: SCRAPING ISI KONTEN DARI {len(all_filtered_links)} LINK ===")
    
    # Buka SATU file CSV untuk menampung semua data
    with open(output_csv, mode='w', newline='', encoding='utf-8') as csv_file:
        fieldnames = ['Tanggal', 'Judul', 'Isi', 'Label']
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        # Ekstrak detail dari 212 link yang sudah dikumpulkan
        for idx, article_url in enumerate(all_filtered_links, start=1):
            print(f"[{idx}/{len(all_filtered_links)}] Mengambil data: {article_url}")
            try:
                res = requests.get(article_url, headers=headers, timeout=15)
                res.raise_for_status()
                
                soup = BeautifulSoup(res.content, 'html.parser')
                
                # Judul
                title_tag = soup.find('h1')
                title = title_tag.get_text(strip=True) if title_tag else ''

                # Label
                label = ''
                label_match = re.search(r'\[(.*?)\]', title)
                if label_match:
                    label = label_match.group(1)
                
                # Tanggal
                date_tag = soup.find('time')
                date_posted = ''
                if date_tag:
                    date_posted = date_tag.get('datetime', date_tag.get_text(strip=True))
                
                # Isi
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
    daftar_bulan = [ 
        'January 2026', 
        'February 2026', 
        'March 2026', 
        'April 2026', 
        'May 2026', 
        'June 2026'
    ]

    # Kita atur targetnya tepat di angka 212
    scrape_limited_articles(daftar_bulan=daftar_bulan, target_jumlah=212)