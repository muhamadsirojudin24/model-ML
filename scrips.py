import csv
import time
import requests
import re
from bs4 import BeautifulSoup

def scrape_articles(date_range='Desember 2025', max_pages=8, output_csv='articles.csv'):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    all_filtered_links = []
    page_num = 1

    print(f"Starting discovery of article links for date range: {date_range}")
    while page_num <= max_pages:
        # Construct url with parameters matching dateRange
        url = f'https://turnbackhoax.id/articles?dateRange={requests.utils.quote(date_range)}&category=all&page={page_num}'
        print(f"Fetching page {page_num}: {url}")
        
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
            # Make sure it's an article URL
            if href.startswith('https://turnbackhoax.id/articles/') and not href.endswith('/articles'):
                found_links_on_current_page = True
                if href not in all_filtered_links:
                    all_filtered_links.append(href)

        if not found_links_on_current_page:
            print(f"No new articles found on page {page_num}. Terminating page loop.")
            break

        page_num += 1
        time.sleep(1)  # Polite delay between listing page fetches

    print(f"\nDiscovered {len(all_filtered_links)} unique article links.")
    
    # Open CSV file for writing
    with open(output_csv, mode='w', newline='', encoding='utf-8') as csv_file:
        fieldnames = ['Tanggal', 'Judul', 'Isi', 'Label']
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()

        # Iterate over collected links and extract details
        for idx, article_url in enumerate(all_filtered_links, start=1):
            print(f"[{idx}/{len(all_filtered_links)}] Scraping: {article_url}")
            try:
                # Fetch single article page
                res = requests.get(article_url, headers=headers, timeout=15)
                res.raise_for_status()
                
                soup = BeautifulSoup(res.content, 'html.parser')
                
                # Extract Title
                title_tag = soup.find('h1')
                title = title_tag.get_text(strip=True) if title_tag else ''

                # Extract Label from Title (e.g., getting "SALAH" from "[SALAH] Klaim blabla")
                label = ''
                label_match = re.search(r'\[(.*?)\]', title)
                if label_match:
                    label = label_match.group(1)
                
                # Extract Date Posted
                date_tag = soup.find('time')
                date_posted = ''
                if date_tag:
                    # Prefer datetime attribute if present, otherwise fall back to inner text
                    date_posted = date_tag.get('datetime', date_tag.get_text(strip=True))
                
                # Extract Body Content (inside section.article--main)
                body_tag = soup.find('section', class_=lambda x: x and 'article--main' in x)
                body = ''
                if body_tag:
                    body = body_tag.get_text(separator=' ', strip=True)
                else:
                    main_tag = soup.find('main')
                    if main_tag:
                        body = main_tag.get_text(separator=' ', strip=True)
                
                # Remove escape characters, newlines, and extra spaces
                body = re.sub(r'[\r\n\t\xa0\u200b]+', ' ', body)
                body = re.sub(r'\s+', ' ', body).strip()

                
                # Write record to CSV
                writer.writerow({
                    'Tanggal': date_posted,
                    'Judul': title,
                    'Isi': body,
                    'Label': label,
                })
                
            except Exception as e:
                print(f"Failed to scrape {article_url}: {e}")
            
            # Polite delay between individual article fetches
            time.sleep(1)

    print(f"\nScraping complete. Results saved to {output_csv}")

if __name__ == '__main__':
    # Run scraper with a limited set for demonstration (e.g., max_pages=1)
    # You can change the dateRange or increase max_pages as needed.
    scrape_articles(date_range='Desember 2025', max_pages=1)
if __name__ == '__main__':
    # 1. Buat daftar bulan yang mau kamu scrape secara berurutan
    # Gunakan bahasa Inggris (December, January, dst) agar URL website tidak error
    daftar_bulan = [
        'December 2025', 
        'January 2026', 
        'February 2026', 
        'March 2026', 
        'April 2026', 
        'May 2026', 
        'June 2026'
    ]

    # 2. Looping (jalankan otomatis) untuk setiap bulan di atas
    for bulan in daftar_bulan:
        print(f"\n{'='*40}")
        print(f"MEMULAI SCRAPING UNTUK BULAN: {bulan}")
        print(f"{'='*40}\n")
        
        # Bikin nama file output otomatis beda-beda tiap bulan, contoh: articles_December_2025.csv
        nama_file_output = f"articles_{bulan.replace(' ', '_')}.csv"
        
        # Ubah max_pages menjadi angka besar (misal: 50). 
        # Jangan khawatir, kodemu sudah punya sistem otomatis berhenti (break) kalau halamannya sudah habis sebelum page 50.
        scrape_articles(date_range=bulan, max_pages=50, output_csv=nama_file_output)