from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class BookBase(BaseModel):
    """Base book model"""
    title: str = Field(..., min_length=1, max_length=500)
    price: float = Field(..., gt=0)
    availability: str
    star_rating: int = Field(..., ge=0, le=5)
    detail_url: str

class BookCreate(BookBase):
    """Model for creating a book"""
    pass

class BookUpdate(BaseModel):
    """Model for updating a book"""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    price: Optional[float] = Field(None, gt=0)
    availability: Optional[str]
    star_rating: Optional[int] = Field(None, ge=0, le=5)
    detail_url: Optional[str]

class BookResponse(BookBase):
    """Model for book response"""
    id: str
    created_at: datetime
    updated_at: datetime

class StatisticsResponse(BaseModel):
    """Model for statistics response"""
    total_books: int
    books_in_stock: int
    books_out_of_stock: int
    five_star_books: int
    average_price: float
    top_10_expensive: list

class MessageResponse(BaseModel):
    """Model for simple message responses"""
    message: str
    success: bool 