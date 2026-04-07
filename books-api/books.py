from typing import Optional
from fastapi import FastAPI, Path, Query
from fastapi.exceptions import HTTPException
from pydantic import BaseModel, Field
from starlette import status


app = FastAPI()


class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int

    def __init__(self, id, title, author, description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date


class BookRequest(BaseModel):
    id: Optional[int] = Field(description="ID is not needed on create", default=None)
    title: str = Field(min_length=3, max_length=64)
    author: str = Field(min_length=3, max_length=64)
    description: str = Field(min_length=0, max_length=2655)
    rating: int = Field(gt=-1, lt=6)
    published_date: int = Field(gt=1999, lt=2031)

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "A new book",
                "author": "codingwithroby",
                "description": "A new description of a book",
                "rating": 5,
                "published_date": 2000
            }
        }
    }


BOOKS = [
    Book(1, "Computer Science Pro", "codingwithroby", "A very nice book!", 5, 2000),
    Book(2, "Be fast with FastAPI", "codingwithroby", "A great book!", 5, 2005),
    Book(3, "Master Endpoints", "codingwithroby", "A awesome book", 5, 2030),
    Book(4, "HP1", "Author 1", "Ok", 2, 2012),
    Book(5, "HP2", "Author 2", "Decent", 3, 2026),
    Book(6, "HP3", "Author 3", "Bad", 1, 2028),
]


async def _get_new_id():
    return len(BOOKS) + 1


async def _get_book_by_id(book_id: int):
    for b in BOOKS:
        if b.id == book_id:
            return b
    return None


@app.get("/books", status_code=status.HTTP_200_OK)
async def read_all_books(
    rating: int = Query(default=None, gt=0, lt=6),
    published_date: int = Query(default=None, gt=1999, lt=2031)
):
    if not rating and not published_date:
        return BOOKS

    filtered_books = []
    
    if rating and published_date:
        for b in BOOKS:
            if b.rating == rating and b.published_date == published_date:
                filtered_books.append(b)
        return filtered_books
    
    if rating:
        for b in BOOKS:
            if b.rating == rating:
                filtered_books.append(b)
        return filtered_books
        
    if published_date:
        for b in BOOKS:
            if b.published_date == published_date:
                filtered_books.append(b)
        return filtered_books

    return filtered_books


@app.get("/books/{book_id}", status_code=status.HTTP_200_OK)
async def get_book(book_id: int = Path(gt=0)):
    book = await _get_book_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Item not found")
    return book


@app.post("/books", status_code=status.HTTP_201_CREATED)
async def create_book(book_request: BookRequest):
    id = await _get_new_id()
    book_request.id = id
    
    new_book = Book(**book_request.model_dump())
    BOOKS.append(new_book)


@app.put("/books/{book_id}", status_code=status.HTTP_200_OK)
async def update_book(book_payload: BookRequest, book_id: int = Path(gt=0)):
    book = await _get_book_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Item not found")

    book.title = book_payload.title
    book.author = book_payload.author
    book.description = book_payload.description
    book.rating = book_payload.rating

    return book


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int = Path(gt=0)):
    book = await _get_book_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Item not found")
    BOOKS.remove(book)
    return book