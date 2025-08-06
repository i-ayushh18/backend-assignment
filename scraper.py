import requests
from bs4 import BeautifulSoup
import json
import time

class BookScraper:
    def __init__(self):
        self.base_url = "https://books.toscrape.com"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_page(self, url):
        """Get page content"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except (requests.RequestException, Exception) as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def get_star_rating(self, rating_class):
        """Convert star rating to number"""
        ratings = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
        for word, value in ratings.items():
            if word.lower() in rating_class.lower():
                return value
        return 0
    
    def extract_book(self, book_element):
        """Extract data from one book"""
        try:
            # Get title and URL
            title_link = book_element.find('h3').find('a')
            title = title_link.get('title', '').strip()
            detail_url = self.base_url + '/catalogue' + title_link.get('href', '').replace('../../../', '/')
            
            # Get price
            price_elem = book_element.find('p', class_='price_color')
            price = float(price_elem.text.replace('£', '')) if price_elem else 0.0
            
            # Check availability
            stock_elem = book_element.find('p', class_='instock availability')
            availability = 'In stock' if stock_elem else 'Out of stock'
            
            # Get star rating
            rating_elem = book_element.find('p', class_='star-rating')
            rating_class = rating_elem.get('class', [''])[1] if rating_elem else ''
            stars = self.get_star_rating(rating_class)
            
            return {
                'title': title,
                'price': price,
                'availability': availability,
                'star_rating': stars,
                'detail_url': detail_url
            }
        except (AttributeError, ValueError, Exception) as e:
            print(f"Error extracting book data: {e}")
            return None
    
    def scrape_page(self, page_url):
        """Scrape all books from one page"""
        soup = self.get_page(page_url)
        if not soup:
            return []
        
        books = []
        for book_elem in soup.find_all('article', class_='product_pod'):
            book_data = self.extract_book(book_elem)
            if book_data:
                books.append(book_data)
        
        return books
    
    def get_total_pages(self):
        """Find how many pages there are"""
        soup = self.get_page(self.base_url + '/catalogue/page-1.html')
        if not soup:
            return 1
        
        pagination = soup.find('li', class_='current')
        if pagination:
            text = pagination.text.strip()
            try:
                return int(text.split('of')[-1].strip())
            except (ValueError, IndexError) as e:
                print(f"Error parsing pagination: {e}")
        return 1
    
    def scrape_all_books(self):
        """Scrape all books from all pages"""
        all_books = []
        total_pages = self.get_total_pages()
        
        print(f"Scraping {total_pages} pages...")
        
        for page_num in range(1, total_pages + 1):
            page_url = f"{self.base_url}/catalogue/page-{page_num}.html"
            print(f"Page {page_num}/{total_pages}")
            
            books = self.scrape_page(page_url)
            all_books.extend(books)
            
            # Be nice to the server
            time.sleep(1)
        
        print(f"Total books scraped: {len(all_books)}")
        return all_books
    
    def save_to_json(self, books, filename='books_data.json'):
        """Save books to JSON file"""
        # Convert datetime objects and ObjectId to strings for JSON serialization
        import json
        from datetime import datetime
        
        def json_handler(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            # Handle MongoDB ObjectId
            if hasattr(obj, '__str__'):
                return str(obj)
            raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(books, f, indent=2, ensure_ascii=False, default=json_handler)
        print(f"Saved to {filename}")

def analyze_books(books):
    """Analyze the scraped books"""
    if not books:
        return {}
    
    # Top 10 most expensive
    expensive = sorted(books, key=lambda x: x['price'], reverse=True)[:10]
    
    # Calculate stats
    prices = [book['price'] for book in books]
    avg_price = sum(prices) / len(prices)
    
    in_stock = len([book for book in books if book['availability'] == 'In stock'])
    five_stars = len([book for book in books if book['star_rating'] == 5])
    
    return {
        'total_books': len(books),
        'average_price': round(avg_price, 2),
        'books_in_stock': in_stock,
        'books_out_of_stock': len(books) - in_stock,
        'five_star_books': five_stars,
        'top_10_expensive': expensive
    }

def main():
    """Run the scraper"""
    scraper = BookScraper()
    books = scraper.scrape_all_books()
    
    if books:
        scraper.save_to_json(books)
        analysis = analyze_books(books)
        
        print("\n" + "="*50)
        print("ANALYSIS RESULTS")
        print("="*50)
        print(f"Total books: {analysis['total_books']}")
        print(f"Average price: £{analysis['average_price']}")
        print(f"In stock: {analysis['books_in_stock']}")
        print(f"Out of stock: {analysis['books_out_of_stock']}")
        print(f"5-star books: {analysis['five_star_books']}")
        
        print("\nTop 10 Most Expensive:")
        print("-" * 50)
        for i, book in enumerate(analysis['top_10_expensive'], 1):
            print(f"{i:2d}. {book['title'][:50]:<50} £{book['price']:>6.2f}")
        
        return books
    else:
        print("No books scraped!")
        return []

if __name__ == "__main__":
    main() 