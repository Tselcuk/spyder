from bs4 import BeautifulSoup
import requests

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}


url = "https://www.walmart.ca/en/browse/grocery/bread-bakery/sliced-bread/10019_6000194327359_6000194327386?icid=cp_l2_page_grocery_sliced_bread_23095_424BQKCBV3"

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")


price = soup.findAll("span", attrs={"class":"w_q67L"})

prices = []

#Remember to clean data
product_names = []
products = []  
for p in price:
    products.append(p.text.strip())
    
    