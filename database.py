import os
from pymongo import MongoClient
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class BookDatabase:
    def __init__(self, connection_string=None):
        """Connect to MongoDB"""
        if connection_string is None:
            connection_string = os.getenv('MONGODB_CONNECTION_STRING')
            if not connection_string:
                raise ValueError("MONGODB_CONNECTION_STRING not found in environment variables")
        
        self.client = MongoClient(connection_string)
        self.db = self.client['books_db']
        self.collection = self.db['books']
        
        # Create indexes for better performance
        self.collection.create_index("title")
        self.collection.create_index("star_rating")
        self.collection.create_index("availability")
        self.collection.create_index("price")
        
        print("Connected to MongoDB")
    
    def insert_books(self, books):
        """Add multiple books to database"""
        if not books:
            return 0
        
        # Add timestamps
        for book in books:
            book['created_at'] = datetime.utcnow()
            book['updated_at'] = datetime.utcnow()
        
        try:
            result = self.collection.insert_many(books)
            print(f"Added {len(result.inserted_ids)} books")
            return len(result.inserted_ids)
        except Exception as e:
            print(f"Error inserting books: {e}")
            return 0
    
    def insert_book(self, book):
        """Add one book to database"""
        book['created_at'] = datetime.utcnow()
        book['updated_at'] = datetime.utcnow()
        
        try:
            result = self.collection.insert_one(book)
            return str(result.inserted_id)
        except Exception as e:
            print(f"Error inserting book: {e}")
            return None
    
    def get_all_books(self, limit=100, skip=0):
        """Get all books with pagination"""
        try:
            search = self.collection.find({}).skip(skip).limit(limit)
            books = list(search)
            # Convert ObjectId to string
            for book in books:
                book['_id'] = str(book['_id'])
            return books
        except Exception as e:
            print(f"Error getting books: {e}")
            return []
    
    def get_book_by_id(self, book_id):
        """Get one book by ID"""
        try:
            from bson import ObjectId
            book = self.collection.find_one({"_id": ObjectId(book_id)})
            if book:
                book['_id'] = str(book['_id'])
            return book
        except Exception as e:
            print(f"Error getting book by ID: {e}")
            return None
    
    def get_books_by_filter(self, star_rating=None, availability=None, 
                           min_price=None, max_price=None, limit=100):
        """Get books with filters"""
        filter_query = {}
        
        if star_rating is not None:
            filter_query['star_rating'] = star_rating
        
        if availability:
            filter_query['availability'] = availability
        
        if min_price is not None or max_price is not None:
            price_filter = {}
            if min_price is not None:
                price_filter['$gte'] = min_price
            if max_price is not None:
                price_filter['$lte'] = max_price
            filter_query['price'] = price_filter
        
        try:
            search = self.collection.find(filter_query).limit(limit)
            books = list(search)
            for book in books:
                book['_id'] = str(book['_id'])
            return books
        except Exception as e:
            print(f"Error filtering books: {e}")
            return []
    
    def update_book(self, book_id, update_data):
        """Update a book"""
        try:
            from bson import ObjectId
            update_data['updated_at'] = datetime.utcnow()
            
            result = self.collection.update_one(
                {"_id": ObjectId(book_id)},
                {"$set": update_data}
            )
            
            return result.modified_count > 0
        except Exception as e:
            print(f"Error updating book: {e}")
            return False
    
    def delete_book(self, book_id):
        """Delete a book"""
        try:
            from bson import ObjectId
            result = self.collection.delete_one({"_id": ObjectId(book_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting book: {e}")
            return False
    
    def get_statistics(self):
        """Get database stats"""
        try:
            total_books = self.collection.count_documents({})
            books_in_stock = self.collection.count_documents({"availability": "In stock"})
            books_out_of_stock = self.collection.count_documents({"availability": "Out of stock"})
            five_star_books = self.collection.count_documents({"star_rating": 5})
            
            # Average price
            pipeline = [{"$group": {"_id": None, "avg_price": {"$avg": "$price"}}}]
            avg_result = list(self.collection.aggregate(pipeline))
            average_price = avg_result[0]['avg_price'] if avg_result else 0
            
            # Top 10 expensive
            top_expensive = list(self.collection.find({}).sort("price", -1).limit(10))
            for book in top_expensive:
                book['_id'] = str(book['_id'])
            
            return {
                'total_books': total_books,
                'books_in_stock': books_in_stock,
                'books_out_of_stock': books_out_of_stock,
                'five_star_books': five_star_books,
                'average_price': round(average_price, 2),
                'top_10_expensive': top_expensive
            }
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}
    
    def clear_database(self):
        """Clear all books"""
        try:
            result = self.collection.delete_many({})
            print(f"Cleared {result.deleted_count} books")
            return True
        except Exception as e:
            print(f"Error clearing database: {e}")
            return False
    
    def close_connection(self):
        """Close database connection"""
        if self.client:
            self.client.close()
            print("Database disconnected") 