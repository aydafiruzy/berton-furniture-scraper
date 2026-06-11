# Berton Furniture Scraper

Python scraper for extracting product data from the Berton Furniture WooCommerce store. Collects product details, images, dimensions, and prev/next navigation relationships into CSV files.

## Scripts

| Script | Purpose |
|--------|---------|
| `scraper.py` | Main product page scraper |
| `scraper Archiv Pages.py` | Archive/category page link collector |
| `merge_product_data.py` | Merge scraped outputs |
| `product_relationships.py` | Build product relationship graph |

## Requirements

```bash
pip install requests beautifulsoup4
```

## Usage

```bash
python "scraper Archiv Pages.py"   # collect product URLs
python scraper.py                  # scrape product details
python merge_product_data.py       # merge CSV outputs
```

## Output

- `berton_products.csv` — product fields and image URLs
- `product_relationships.csv` — prev/next links and prices

Large CSV and saved HTML scrape artifacts are gitignored; regenerate locally.

## Author

**Ayda Firouzi** — [aydafirouzi.com](https://aydafirouzi.com/)
