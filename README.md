# Books API - Web Scraping & CRUD

A simple Python application that scrapes book data from [books.toscrape.com](https://books.toscrape.com) and provides a REST API for managing the data using MongoDB.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup MongoDB
**Option A: MongoDB Atlas (Cloud) - Recommended**
- Create free account at [MongoDB Atlas](https://www.mongodb.com/atlas)
- Create cluster and get connection string
- Create `.env` file in project root with your connection string:
  ```
  MONGODB_CONNECTION_STRING=your_mongodb_atlas_connection_string_here
  ```

**Option B: Local MongoDB**
- Download from [mongodb.com](https://www.mongodb.com/try/download/community)
- Start: `net start MongoDB` (Windows) or `sudo systemctl start mongod` (Linux/Mac)
- Create `.env` file with local connection:
  ```
  MONGODB_CONNECTION_STRING=mongodb://localhost:27017
  ```

### 3. Run the Application
```bash
python main.py
```

The API will be available at: `http://localhost:8000`

## API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Home page with API info |
| `POST` | `/scrape` | Scrape all books from website |
| `GET` | `/books` | Get all books (with pagination) |
| `GET` | `/books/{id}` | Get specific book by ID |
| `POST` | `/books` | Create new book |
| `PUT` | `/books/{id}` | Update existing book |
| `DELETE` | `/books/{id}` | Delete book |
| `GET` | `/books/filter` | Filter books by criteria |
| `GET` | `/statistics` | Get database statistics |
| `GET` | `/export` | Export all data to JSON |

### Query Parameters

#### `/books` - Pagination
- `page` (int, default=1): Page number
- `limit` (int, default=100, max=1000): Books per page

#### `/books/filter` - Filtering
- `star_rating` (int, 0-5): Filter by rating
- `availability` (string): "In stock" or "Out of stock"
- `min_price` (float): Minimum price
- `max_price` (float): Maximum price
- `limit` (int, default=100): Maximum results

## Testing the API

### 1. Interactive Documentation
Visit: `http://localhost:8000/docs`
- Test all endpoints directly in the browser
- See request/response examples
- Try out different parameters

### 2. Command Line Examples

```bash
# Start the server
python main.py

# In another terminal, test endpoints:

# Get home page
curl "http://localhost:8000/"

# Scrape books (run once to populate database)
curl -X POST "http://localhost:8000/scrape"

# Get first 10 books
curl "http://localhost:8000/books?page=1&limit=10"

# Get statistics
curl "http://localhost:8000/statistics"

# Filter 5-star books
curl "http://localhost:8000/books/filter?star_rating=5&limit=5"

# Filter expensive books
curl "http://localhost:8000/books/filter?min_price=50&limit=5"

# Create a new book
curl -X POST "http://localhost:8000/books" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Book",
    "price": 29.99,
    "availability": "In stock",
    "star_rating": 4,
    "detail_url": "https://example.com/book"
  }'

# Export all data
curl "http://localhost:8000/export"
```

##  Data Structure

Each book contains:
```json
{
  "id": "507f1f77bcf86cd799439011",
  "title": "Book Title",
  "price": 25.99,
  "availability": "In stock",
  "star_rating": 4,
  "detail_url": "https://books.toscrape.com/catalogue/book_1/index.html",
  "created_at": "2023-12-01T10:00:00Z",
  "updated_at": "2023-12-01T10:00:00Z"
}
```

## Project Files

- `main.py` - FastAPI application with all endpoints
- `scraper.py` - Web scraping logic for books.toscrape.com
- `database.py` - MongoDB operations and connection
- `models.py` - Pydantic data models for validation
- `requirements.txt` - Python dependencies
- `.env` - Environment variables (create this file)
- `README.md` - This file

## Alternative Usage

### Standalone Scraper
If you only want to scrape data without the API:
```bash
python scraper.py
```
This will:
- Scrape all books from the website
- Save to `books_data.json`
- Show analysis in console
- Exit when complete

## Expected Results

After scraping, you'll have:
- **~1000 books** in the database
- **Average price** around £25-30
- **Mix of in-stock and out-of-stock** books
- **Various star ratings** (1-5 stars)


## Edge Cases & Error Handling

The application handles various edge cases for robust operation:

### Web Scraping
- **Network failures**: Graceful fallback with try-catch blocks
- **Invalid HTML**: BeautifulSoup error handling for malformed pages
- **Missing data**: Default values and null checks for incomplete book info
- **Rate limiting**: 1-second delay between requests to be respectful

### API Validation
- **Input validation**: Query parameters with bounds checking (page ≥ 1, limit 1-1000)
- **Data types**: Pydantic models ensure correct data types
- **Invalid IDs**: Proper ObjectId validation for MongoDB operations

### Database Operations
- **Connection errors**: Database availability checks
- **Invalid ObjectId**: Try-catch for malformed MongoDB IDs
- **Empty results**: Return empty arrays instead of errors
- **Insert failures**: Graceful handling of database write errors

### Data Serialization
- **JSON serialization**: Custom handler for datetime and ObjectId objects
- **Encoding issues**: UTF-8 encoding for international characters

## 🛠️ Troubleshooting

1. **MongoDB Connection Error**
   - Check if MongoDB Atlas cluster is running
   - Verify connection string in `.env` file
   - Ensure IP is whitelisted in Atlas
   - Run `pip install python-dotenv` if not installed

2. **Port Already in Use**
   - Change port in `main.py` (line 236)
   - Or kill existing process on port 8000

3. **Import Errors**
   - Run `pip install -r requirements.txt`
   - Check Python version (3.8+ required)

4. **Environment Variables**
   - Ensure `.env` file exists in project root
   - Check `MONGODB_CONNECTION_STRING` is set correctly

## Success!

Your Books API is now ready with:
- Web scraping from books.toscrape.com
- MongoDB database storage
- Full CRUD operations
- Filtering and search
- Statistics and analysis
- Data export functionality
- Robust error handling
- Secure credential management

Visit `http://localhost:8000/docs` to explore the API! 