#!/usr/bin/env python3
"""
Walmart Bread Price Scraper

This script scrapes bread prices from Walmart.ca and stores them in a pandas DataFrame.
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse, parse_qs


class WalmartBreadScraper:
    """Scraper for collecting bread prices from Walmart.ca"""
    
    def __init__(self):
        """Initialize the scraper with proper headers"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        self.base_url = "https://www.walmart.ca"
        self.products = []
    
    def extract_price(self, price_text: str) -> Optional[float]:
        """Extract numeric price from text"""
        if not price_text:
            return None
        
        # Remove common currency symbols and extract numbers
        price_text = price_text.replace('$', '').replace(',', '').strip()
        
        # Try to find price pattern (e.g., "4.99", "4.99/ea", "4.99 per")
        price_match = re.search(r'(\d+\.?\d*)', price_text)
        if price_match:
            try:
                return float(price_match.group(1))
            except ValueError:
                return None
        return None
    
    def scrape_product_listing(self, url: str) -> List[Dict]:
        """Scrape products from a Walmart listing page"""
        print(f"Fetching page: {url}")
        
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            # Check if we got blocked by bot protection
            if "verify yourself" in response.text.lower() or "not robots" in response.text.lower():
                print("Warning: Page may have bot protection. Response might be limited.")
                print("You may need to manually verify or use additional techniques.")
            
            soup = BeautifulSoup(response.content, 'html.parser')
            products = []
            
            # Walmart.ca uses data-automation-id for product elements
            # Find all product titles using the specific selector
            product_titles = soup.find_all('span', attrs={'data-automation-id': 'product-title'})
            
            print(f"Found {len(product_titles)} product titles with data-automation-id='product-title'")
            
            # For each product title, find its parent container and extract related info
            for title_elem in product_titles:
                product_data = {}
                
                # Extract product name
                product_data['name'] = title_elem.get_text(strip=True)
                
                # Find the parent container (likely a product card/tile)
                # Walk up the DOM to find a common parent that contains both title and price
                parent = title_elem.parent
                max_levels = 10  # Limit how far up we search
                level = 0
                price_found = False
                
                while parent and level < max_levels:
                    # Look for price in the same container
                    # Try data-automation-id for price (common patterns)
                    price_elem = parent.find(attrs={'data-automation-id': re.compile(r'price|current.*price|product.*price', re.I)})
                    
                    # Try looking for "current price" text specifically (handles obfuscated class names)
                    if not price_elem:
                        # Search for spans/divs containing "current price" text
                        all_elems = parent.find_all(['span', 'div', 'p'])
                        for elem in all_elems:
                            text = elem.get_text(strip=True)
                            # Look for "current price" pattern
                            if 'current price' in text.lower() and re.search(r'\$\s*\d+\.?\d*', text):
                                price_elem = elem
                                break
                    
                    # Try common price class patterns
                    if not price_elem:
                        price_elem = parent.find(['span', 'div'], class_=re.compile(r'price|cost|amount|currency', re.I))
                    
                    # Try looking for elements with price-related text (any dollar sign)
                    if not price_elem:
                        # Look for spans/divs that contain dollar signs
                        all_elems = parent.find_all(['span', 'div', 'p'])
                        for elem in all_elems:
                            text = elem.get_text(strip=True)
                            if '$' in text and re.search(r'\$\s*\d+\.?\d*', text):
                                price_elem = elem
                                break
                    
                    # Extract price from found element
                    if price_elem and not price_found:
                        price_text = price_elem.get_text(strip=True)
                        # Handle "current price $X.XX" format
                        if 'current price' in price_text.lower():
                            current_price_match = re.search(r'current\s+price\s*\$?\s*(\d+\.?\d*)', price_text, re.I)
                            if current_price_match:
                                product_data['price'] = float(current_price_match.group(1))
                                price_found = True
                        # Handle "Now $X.XX, Was $Y.YY" format - take the "Now" price
                        elif 'now' in price_text.lower() and 'was' in price_text.lower():
                            now_match = re.search(r'now\s*\$?\s*(\d+\.?\d*)', price_text, re.I)
                            if now_match:
                                product_data['price'] = float(now_match.group(1))
                                price_found = True
                        else:
                            extracted_price = self.extract_price(price_text)
                            if extracted_price:
                                product_data['price'] = extracted_price
                                price_found = True
                    
                    # If still no price, try regex on parent text
                    if not price_found:
                        price_text = parent.get_text()
                        # Look for "current price" pattern first
                        current_price_match = re.search(r'current\s+price\s*\$?\s*(\d+\.?\d*)', price_text, re.I)
                        if current_price_match:
                            product_data['price'] = float(current_price_match.group(1))
                            price_found = True
                        # Look for price patterns, prefer "Now" price if available
                        elif 'now' in price_text.lower() and 'was' in price_text.lower():
                            now_match = re.search(r'now\s*\$?\s*(\d+\.?\d*)', price_text, re.I)
                            if now_match:
                                product_data['price'] = float(now_match.group(1))
                                price_found = True
                        else:
                            price_match = re.search(r'\$\s*(\d+\.?\d*)', price_text)
                            if price_match:
                                product_data['price'] = float(price_match.group(1))
                                price_found = True
                    
                    # Extract URL - look for product link
                    if not product_data.get('url'):
                        link_elem = parent.find('a', href=re.compile(r'/ip/|/product/', re.I))
                        if link_elem:
                            href = link_elem.get('href', '')
                            product_data['url'] = urljoin(self.base_url, href)
                    
                    # If we found name, price, and URL, we can stop searching
                    if product_data.get('name') and price_found and product_data.get('url'):
                        break
                    
                    parent = parent.parent
                    level += 1
                
                # If we still don't have a URL, try to find it near the title
                if not product_data.get('url'):
                    link_elem = title_elem.find_parent('a', href=True)
                    if link_elem:
                        href = link_elem.get('href', '')
                        product_data['url'] = urljoin(self.base_url, href)
                
                # Only add products that have at least a name
                if product_data.get('name'):
                    if not product_data.get('url'):
                        product_data['url'] = url  # Fallback to listing page
                    products.append(product_data)
            
            # If we still don't have products, try to find any price patterns in the page
            if not products:
                print("Trying alternative extraction method...")
                # Look for any elements containing dollar signs
                all_text = soup.get_text()
                price_pattern = re.findall(r'\$\s*(\d+\.?\d*)', all_text)
                if price_pattern:
                    print(f"Found {len(price_pattern)} price mentions in page text")
                    # This is a fallback - we'll try to extract more context
                    for price_val in set(price_pattern):
                        products.append({
                            'name': 'Product (extracted from page)',
                            'price': float(price_val),
                            'url': url,
                            'description': 'Price extracted from page content'
                        })
            
            print(f"Found {len(products)} products on this page")
            return products
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching page: {e}")
            return []
        except Exception as e:
            print(f"Error parsing page: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def scrape_all_pages(self, start_url: str) -> pd.DataFrame:
        """Scrape all pages of bread listings"""
        print("=" * 60)
        print("Starting Walmart Bread Price Scraping")
        print("=" * 60)
        
        all_products = []
        current_url = start_url
        page_num = 1
        max_pages = 10  # Limit to prevent infinite loops
        
        while current_url and page_num <= max_pages:
            print(f"\nScraping page {page_num}...")
            products = self.scrape_product_listing(current_url)
            
            if not products:
                print(f"No products found on page {page_num}. Stopping.")
                break
            
            all_products.extend(products)
            
            # Try to find next page link
            try:
                response = self.session.get(current_url, timeout=15)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for pagination
                next_link = soup.find('a', href=True, 
                                     string=re.compile(r'next|more|load.*more', re.I))
                if not next_link:
                    next_link = soup.find('a', href=True, 
                                         attrs={'aria-label': re.compile(r'next', re.I)})
                if not next_link:
                    # Look for page number links
                    page_links = soup.find_all('a', href=True, 
                                              string=re.compile(rf'^{page_num + 1}$|next', re.I))
                    if page_links:
                        next_link = page_links[0]
                
                if next_link:
                    current_url = urljoin(self.base_url, next_link.get('href'))
                    page_num += 1
                    time.sleep(1)  # Be respectful with requests
                else:
                    print("No more pages found.")
                    break
            except Exception as e:
                print(f"Error finding next page: {e}")
                break
        
        # Create DataFrame
        if all_products:
            df = pd.DataFrame(all_products)
            # Clean up the DataFrame
            df = df.drop_duplicates(subset=['name', 'price'], keep='first')
            df = df.sort_values('price', na_position='last')
            df = df.reset_index(drop=True)
            
            print("\n" + "=" * 60)
            print(f"Scraping complete! Found {len(df)} unique products")
            print("=" * 60)
            print(f"\nDataFrame shape: {df.shape}")
            print(f"\nDataFrame columns: {list(df.columns)}")
            if 'price' in df.columns:
                print(f"\nPrice statistics:")
                print(f"  Min price: ${df['price'].min():.2f}")
                print(f"  Max price: ${df['price'].max():.2f}")
                print(f"  Average price: ${df['price'].mean():.2f}")
                print(f"  Median price: ${df['price'].median():.2f}")
            print(f"\nFirst few products:")
            print(df.head(10).to_string())
            
            return df
        else:
            print("\nNo products found. Returning empty DataFrame.")
            return pd.DataFrame(columns=['name', 'price', 'url', 'description'])


def main():
    """Main entry point"""
    url = "https://www.walmart.ca/en/browse/grocery/bread-bakery/sliced-bread/10019_6000194327359_6000194327386?icid=cp_l2_page_grocery_sliced_bread_23095_424BQKCBV3"
    
    scraper = WalmartBreadScraper()
    df = scraper.scrape_all_pages(url)
    
    # Save to CSV
    if not df.empty:
        output_file = "walmart_bread_prices.csv"
        df.to_csv(output_file, index=False)
        print(f"\nData saved to {output_file}")
    
    return df


if __name__ == "__main__":
    df = main()
