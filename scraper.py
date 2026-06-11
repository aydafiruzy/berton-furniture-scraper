import requests
from bs4 import BeautifulSoup
import csv
import time
from urllib.parse import urljoin
import os
import re

class BertonProductScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.products_data = []
        self.relationships_data = []
        self.products_csv = 'berton_products.csv'
        self.relationships_csv = 'product_relationships.csv'
        self.current_count = 0
        
    def extract_dimensions(self, description):
        """Extract dimensions from product description"""
        dimensions = re.search(r'(\d+(?:\.\d+)?(?:\s*x\s*\d+(?:\.\d+)?)*\s*[HWDLhwdl\s]*)', description)
        return dimensions.group(1) if dimensions else ''

    def get_product_images(self, soup):
        """Extract all product images"""
        images = []
        gallery = soup.select('.woocommerce-product-gallery__image a')
        for img in gallery:
            if 'href' in img.attrs:
                images.append(img['href'])
        return ','.join(images) if images else ''

    def get_navigation_data(self, soup, current_url):
        """Extract navigation relationships and prices"""
        nav_data = {
            'product_url': current_url,
            'prev_url': '',
            'prev_price': '0.00',
            'next_url': '',
            'next_price': '0.00'
        }
        
        # Find navigation in posts-navigation section
        nav = soup.select('.posts-navigation')
        if nav:
            # Previous product
            prev_post = nav[0].select_one('.prev-post')
            if prev_post:
                prev_link = prev_post.select_one('a[href]')
                if prev_link:
                    nav_data['prev_url'] = prev_link['href']
                price_elem = prev_post.select_one('.price bdi')
                if price_elem:
                    nav_data['prev_price'] = price_elem.text.strip().replace('$', '')
            
            # Next product
            next_post = nav[0].select_one('.next-post')
            if next_post:
                next_link = next_post.select_one('a[href]')
                if next_link:
                    nav_data['next_url'] = next_link['href']
                price_elem = next_post.select_one('.price bdi')
                if price_elem:
                    nav_data['next_price'] = price_elem.text.strip().replace('$', '')
        
        return nav_data

    def scrape_product(self, url):
        """Scrape details from a single product page"""
        try:
            print(f"Scraping product: {url}")
            response = requests.get(url.strip(), headers=self.headers)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Basic product info
            title = soup.select_one('h1.product_title').text.strip() if soup.select_one('h1.product_title') else ''
            description = soup.select_one('.woocommerce-product-details__short-description').text.strip() if soup.select_one('.woocommerce-product-details__short-description') else ''
            sku = soup.select_one('.sku').text.strip() if soup.select_one('.sku') else ''
            dimensions = self.extract_dimensions(description)
            images = self.get_product_images(soup)
            categories = [cat.text.strip() for cat in soup.select('.posted_in a')]
            category = categories[0] if categories else ''
            
            # Product data
            product_data = {
                'Title': title,
                'Description': description,
                'SKU': sku,
                'Regular price': '0.00',  # Default price
                'Categories': category,
                'Images': images,
                'Dimensions': dimensions,
                'URL': url
            }
            
            # Navigation relationships
            nav_data = self.get_navigation_data(soup, url)
            
            self.products_data.append(product_data)
            self.relationships_data.append(nav_data)
            self.current_count += 1
            
            # Save progress every 10 products
            if self.current_count % 10 == 0:
                self.save_progress()
                print(f"Progress saved. Processed {self.current_count} products.")
            
            return product_data, nav_data

        except Exception as e:
            print(f"Error scraping product {url}: {str(e)}")
            return None, None

    def save_progress(self):
        """Save current progress to both CSV files"""
        # Save products data
        product_fields = ['Title', 'Description', 'SKU', 'Regular price', 
                         'Categories', 'Images', 'Dimensions', 'URL']
        with open(self.products_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=product_fields)
            writer.writeheader()
            for product in self.products_data:
                writer.writerow(product)

        # Save relationships data
        relationship_fields = ['product_url', 'prev_url', 'prev_price', 'next_url', 'next_price']
        with open(self.relationships_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=relationship_fields)
            writer.writeheader()
            for relation in self.relationships_data:
                writer.writerow(relation)

    def run(self):
        # Read product URLs from the previous scraper's output
        with open('product_links.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            urls = [row[0] for row in reader]

        print(f"Found {len(urls)} products to scrape")
        
        for url in urls:
            self.scrape_product(url)
            time.sleep(1)  # Be nice to the server
        
        # Final save
        self.save_progress()
        print(f"\nCompleted! Total products scraped: {self.current_count}")
        print(f"Data saved to {self.products_csv} and {self.relationships_csv}")

if __name__ == "__main__":
    scraper = BertonProductScraper()
    scraper.run()
