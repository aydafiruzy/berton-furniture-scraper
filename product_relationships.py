import requests
from bs4 import BeautifulSoup
import csv
import time

class ProductRelationshipScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.relationships = []
        self.csv_file = 'product_relationships.csv'
        self.current_count = 0
        
    def extract_navigation_data(self, url):
        """Extract previous and next product data from a product page"""
        try:
            print(f"Extracting relationships for: {url}")
            response = requests.get(url.strip(), headers=self.headers)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Get current product title
            current_title = soup.select_one('h1.product_title').text.strip() if soup.select_one('h1.product_title') else ''
            
            relationship_data = {
                'Current Product': current_title,
                'Current URL': url,
                'Previous Product': '',
                'Previous URL': '',
                'Previous Price': '0.00',
                'Next Product': '',
                'Next URL': '',
                'Next Price': '0.00'
            }
            
            # Find navigation in posts-navigation section
            nav = soup.select('.posts-navigation')
            if nav:
                # Extract previous product data
                prev_post = nav[0].select_one('.prev-post')
                if prev_post:
                    prev_link = prev_post.select_one('a[href]')
                    if prev_link:
                        prev_url = prev_link['href']
                        prev_title = prev_link.select_one('.post-title').text.strip() if prev_link.select_one('.post-title') else ''
                        prev_price = prev_post.select_one('.price bdi')
                        prev_price = prev_price.text.strip().replace('$', '') if prev_price else '0.00'
                        
                        relationship_data.update({
                            'Previous Product': prev_title,
                            'Previous URL': prev_url,
                            'Previous Price': prev_price
                        })
                
                # Extract next product data
                next_post = nav[0].select_one('.next-post')
                if next_post:
                    next_link = next_post.select_one('a[href]')
                    if next_link:
                        next_url = next_link['href']
                        next_title = next_link.select_one('.post-title').text.strip() if next_link.select_one('.post-title') else ''
                        next_price = next_post.select_one('.price bdi')
                        next_price = next_price.text.strip().replace('$', '') if next_price else '0.00'
                        
                        relationship_data.update({
                            'Next Product': next_title,
                            'Next URL': next_url,
                            'Next Price': next_price
                        })
            
            self.relationships.append(relationship_data)
            self.current_count += 1
            
            # Save progress every 10 products
            if self.current_count % 10 == 0:
                self.save_progress()
                print(f"Progress saved. Processed {self.current_count} products.")
            
            return relationship_data
            
        except Exception as e:
            print(f"Error extracting relationships for {url}: {str(e)}")
            return None
    
    def save_progress(self):
        """Save current progress to CSV file"""
        fieldnames = ['Current Product', 'Current URL', 
                     'Previous Product', 'Previous URL', 'Previous Price',
                     'Next Product', 'Next URL', 'Next Price']
        
        with open(self.csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for relation in self.relationships:
                writer.writerow(relation)
    
    def run(self):
        # Read product URLs from the previous scraper's output
        with open('product_links.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            urls = [row[0] for row in reader]
        
        print(f"Found {len(urls)} products to process")
        
        for url in urls:
            self.extract_navigation_data(url)
            time.sleep(1)  # Be nice to the server
        
        # Final save
        self.save_progress()
        print(f"\nCompleted! Total products processed: {self.current_count}")

if __name__ == "__main__":
    scraper = ProductRelationshipScraper()
    scraper.run() 