from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import json
from typing import List, Optional

from database import BookDatabase
from models import BookCreate, BookUpdate, BookResponse, StatisticsResponse, MessageResponse
from scraper import BookScraper, analyze_books

# Global database
db = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start and stop database connection"""
    global db
    # Start
    db = BookDatabase()
    print("Database connected")
    yield
    # Stop
    if db:
        db.close_connection()
        print("Database disconnected")

app = FastAPI(
    title="Books API",
    description="API for books from books.toscrape.com",
    version="1.0.0",
    lifespan=lifespan
)

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    """Get database instance"""
    if not db:
        raise HTTPException(status_code=500, detail="Database not available")
    return db

@app.get("/")
async def root():
    """Home page"""
    return {"message": "Books API is running! Go to /docs for help."}

@app.post("/scrape")
async def scrape_books(database: BookDatabase = Depends(get_db)):
    """Scrape books from website"""
    # Clear old data
    database.clear_database()
    
    # Scrape new data
    scraper = BookScraper()
    books = scraper.scrape_all_books()
    
    if not books:
        raise HTTPException(status_code=500, detail="No books scraped")
    
    # Save to database
    count = database.insert_books(books)
    
    # Save to JSON file
    scraper.save_to_json(books)
    
    return {"message": f"Scraped {count} books", "success": True}

@app.get("/books")
async def get_books(
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=1000),
    database: BookDatabase = Depends(get_db)
):
    """Get all books with pagination"""
    skip = (page - 1) * limit
    books = database.get_all_books(limit=limit, skip=skip)
    
    # Convert to response format
    result = []
    for book in books:
        result.append(BookResponse(
            id=book['_id'],
            title=book['title'],
            price=book['price'],
            availability=book['availability'],
            star_rating=book['star_rating'],
            detail_url=book['detail_url'],
            created_at=book['created_at'],
            updated_at=book['updated_at']
        ))
    
    return result

@app.get("/books/filter")
async def filter_books(
    star_rating: Optional[int] = Query(None, ge=0, le=5),
    availability: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    database: BookDatabase = Depends(get_db)
):
    """Filter books"""
    books = database.get_books_by_filter(
        star_rating=star_rating,
        availability=availability,
        min_price=min_price,
        max_price=max_price,
        limit=limit
    )
    
    # Convert to response format
    result = []
    for book in books:
        result.append(BookResponse(
            id=book['_id'],
            title=book['title'],
            price=book['price'],
            availability=book['availability'],
            star_rating=book['star_rating'],
            detail_url=book['detail_url'],
            created_at=book['created_at'],
            updated_at=book['updated_at']
        ))
    
    return result

@app.get("/books/{book_id}")
async def get_book(book_id: str, database: BookDatabase = Depends(get_db)):
    """Get one book by ID"""
    book = database.get_book_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    return BookResponse(
        id=book['_id'],
        title=book['title'],
        price=book['price'],
        availability=book['availability'],
        star_rating=book['star_rating'],
        detail_url=book['detail_url'],
        created_at=book['created_at'],
        updated_at=book['updated_at']
    )

@app.post("/books", status_code=201)
async def create_book(book: BookCreate, database: BookDatabase = Depends(get_db)):
    """Create a new book"""
    book_dict = book.dict()
    book_id = database.insert_book(book_dict)
    
    if not book_id:
        raise HTTPException(status_code=400, detail="Failed to create book")
    
    # Get the created book
    created_book = database.get_book_by_id(book_id)
    
    return BookResponse(
        id=created_book['_id'],
        title=created_book['title'],
        price=created_book['price'],
        availability=created_book['availability'],
        star_rating=created_book['star_rating'],
        detail_url=created_book['detail_url'],
        created_at=created_book['created_at'],
        updated_at=created_book['updated_at']
    )

@app.put("/books/{book_id}")
async def update_book(book_id: str, book_update: BookUpdate, database: BookDatabase = Depends(get_db)):
    """Update a book"""
    # Check if book exists
    existing_book = database.get_book_by_id(book_id)
    if not existing_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # Update book
    update_data = {k: v for k, v in book_update.dict().items() if v is not None}
    success = database.update_book(book_id, update_data)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update book")
    
    # Get updated book
    updated_book = database.get_book_by_id(book_id)
    
    return BookResponse(
        id=updated_book['_id'],
        title=updated_book['title'],
        price=updated_book['price'],
        availability=updated_book['availability'],
        star_rating=updated_book['star_rating'],
        detail_url=updated_book['detail_url'],
        created_at=updated_book['created_at'],
        updated_at=updated_book['updated_at']
    )

@app.delete("/books/{book_id}")
async def delete_book(book_id: str, database: BookDatabase = Depends(get_db)):
    """Delete a book"""
    success = database.delete_book(book_id)
    if not success:
        raise HTTPException(status_code=404, detail="Book not found")
    
    return {"message": f"Book {book_id} deleted", "success": True}

@app.get("/statistics")
async def get_statistics(database: BookDatabase = Depends(get_db)):
    """Get database statistics"""
    stats = database.get_statistics()
    if not stats:
        raise HTTPException(status_code=500, detail="Failed to get statistics")
    
    return StatisticsResponse(**stats)

@app.get("/export")
async def export_data(database: BookDatabase = Depends(get_db)):
    """Export all books to JSON"""
    books = database.get_all_books(limit=10000)
    
    # Save to file
    with open('exported_books.json', 'w', encoding='utf-8') as f:
        json.dump(books, f, indent=2, ensure_ascii=False, default=str)
    
    return {"message": f"Exported {len(books)} books", "success": True}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 