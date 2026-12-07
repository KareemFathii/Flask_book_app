from flask import request , render_template ,redirect , url_for
from models import db, Book, Author, Review
from app import app
from tasks import send_notification_book

@app.route("/")
def index():
    books = Book.query.all()
    return render_template("index.html", books = books)
    
@app.route("/add_book", methods=["GET", "POST"])
def add_book():    
    if request.method == "POST":
        title = request.form.get("title")
        author_name = request.form.get("author")
        author = Author.query.filter_by(name=author_name).first()
        if not author :
            author = Author(name=author_name)
            db.session.add(author)
            db.session.commit()
        book = Book.query.filter_by(title=title, author_id=author.id).first()
        if not book :
            book = Book(title=title, author_id=author.id)
            db.session.add(book)
            db.session.commit()
            send_notification_book.delay(book.id, book.title) # Call the Celery task asynchronously
            return redirect(url_for("index"))
        
    return render_template("add_book.html")
@app.route("/edit_book/<int:id>", methods=["GET", "POST"])
def edit_book(id):
    book = Book.query.get(id)
    if book :
        if request.method =="POST":
            title = request.form.get("title")
            author_name= request.form.get("author")
            author = Author.query.filter_by(name=author_name).first()
            if not author : 
                author = Author(name=author_name)
                db.session.add(author)
                db.session.commit() 
            book.title = title
            book.author_id = author.id
            db.session.commit()
            return redirect(url_for("index"))
    
    
    return render_template("edit_book.html", book= book)
  
@app.route("/delete_book/<int:id>" , methods=["GET", "POST"])  
def delete_book(id):
    book = Book.query.get_or_404(id)
    if book:
        db.session.delete(book)
        db.session.commit()
    return redirect(url_for("index")) 
@app.route("/search", methods=["GET", "POST"])
def search_books():
    search_term = request.form.get("search")
    books = Book.query.filter(Book.title.ilike(f"%{search_term}%")).all()
    if not books:
        books = Book.query.join(Author).filter(Author.name.ilike(f"%{search_term}%")).all()
    return render_template("search_book.html", books=books)
