import csv

def clean_price(price_str):
    """Clean price string by removing commas and converting to float"""
    if not price_str:
        return 0.0
    return float(price_str.replace(',', ''))

def merge_product_data():
    # Read product relationships data
    relationships = {}
    with open('product_relationships.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Store both previous and next relationships
            if row['prev_url']:
                relationships[row['prev_url']] = row['prev_price']
            if row['next_url']:
                relationships[row['next_url']] = row['next_price']
            # Also store current URL with the higher price between prev/next of the next product
            current_url = row['product_url']
            if current_url not in relationships:
                prev_price = clean_price(row['prev_price'])
                next_price = clean_price(row['next_price'])
                relationships[current_url] = f"{max(prev_price, next_price):.2f}"

    # Read and update product data
    products = []
    with open('berton_products.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            # Update price if found in relationships
            if row['URL'] in relationships:
                row['Regular price'] = relationships[row['URL']]
            products.append(row)

    # Write merged data to new CSV
    output_file = 'berton_products_with_prices.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for product in products:
            writer.writerow(product)

    print(f"Merged data saved to {output_file}")
    print(f"Total products processed: {len(products)}")
    print(f"Products with prices found: {sum(1 for p in products if float(clean_price(p['Regular price'])) > 0)}")

if __name__ == "__main__":
    merge_product_data() 