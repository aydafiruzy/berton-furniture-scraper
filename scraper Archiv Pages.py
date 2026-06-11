import requests
from bs4 import BeautifulSoup
import csv
import time
from urllib.parse import urljoin
import os

class BertonScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.product_links = set()  # Using set to avoid duplicates
        self.csv_file = 'product_links.csv'
        
        # Load existing links if CSV exists
        if os.path.exists(self.csv_file):
            with open(self.csv_file, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader)  # Skip header
                self.product_links.update(row[0] for row in reader)

    def save_links(self, page_number=None):
        """Save all collected product links to CSV"""
        with open(self.csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['product_url'])  # Header
            for link in sorted(self.product_links):  # Sort links for consistency
                writer.writerow([link])
        
        if page_number:
            print(f"Progress saved after page {page_number}. Total unique links: {len(self.product_links)}")
        else:
            print(f"\nTotal unique product links saved: {len(self.product_links)}")

    def scrape_archive_page(self, url, page_number):
        """Scrape all product URLs from an archive page"""
        try:
            print(f"Scraping archive page {page_number}: {url}")
            response = requests.get(url.strip(), headers=self.headers)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find all product links in the archive page
            # Updated selector to target product links
            products = soup.select('.content-product a.product-content-image')
            links = [urljoin(url, p['href']) for p in products if 'href' in p.attrs]
            
            print(f"Found {len(links)} products on page {url}")
            return links

        except Exception as e:
            print(f"Error scraping archive page {url}: {str(e)}")
            return []

    def run(self):
        # Read archive URLs
        with open('productsArchiveLinks.txt', 'r') as f:
            archive_urls = f.readlines()

        print(f"Found {len(archive_urls)} archive pages to scrape")
        print(f"Starting with {len(self.product_links)} existing links")

        for i, archive_url in enumerate(archive_urls, 1):
            links = self.scrape_archive_page(archive_url, i)
            new_links = set(links) - self.product_links
            self.product_links.update(links)  # Add new links to set
            
            # Save progress after each page
            self.save_links(i)
            
            print(f"Added {len(new_links)} new links from page {i}")
            
            # Be nice to the server
            time.sleep(0)

        # Final save and report
        self.save_links()

if __name__ == "__main__":
    scraper = BertonScraper()
    scraper.run()