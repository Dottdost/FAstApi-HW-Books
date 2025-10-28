from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from deps import get_db
from models import Book, Author
from schemas import BookCreate, BookOut
from helpers import paginate

router = APIRouter(prefix="/api/books", tags=["books"])


@router.post("", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
  author = db.query(Author).filter(Author.id == payload.author_id).first()
  if not author:
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Author not found")
  book = Book(title=payload.title, pages=payload.pages, author=author)
  db.add(book)
  db.commit()
  db.refresh(book)
  return book


@router.put("/{book_id}", response_model=BookOut, status_code=status.HTTP_200_OK)
def update_book(book_id: int, payload: BookCreate, db: Session = Depends(get_db)):
  book = db.query(Book).filter(Book.id == book_id).first()
  if not book:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
  author = db.query(Author).filter(Author.id == payload.author_id).first()
  if not author:
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Author not found")
  book.title = payload.title
  book.pages = payload.pages
  book.author = author
  db.add(book)
  db.commit()
  db.refresh(book)
  return book


@router.get("", status_code=status.HTTP_200_OK)
def list_books(page: int = 1, size: int = 20, db: Session = Depends(get_db)):
  query = db.query(Book).order_by(Book.id)
  return paginate(query, page=page, size=size)