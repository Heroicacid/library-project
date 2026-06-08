from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float


#creating the database
class Base(DeclarativeBase):
  pass


#creating the database with sqlalchemy (creating the extension object)
db = SQLAlchemy(model_class=Base)

#creating the flask app (we here are creating web applications. actually whenever we use flask, we are creating web application)
app = Flask(__name__)

#configure the SQLite database. the SQLALCHEMY_DATABASE_URI is The database connection URI used for the default engine.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///new-books-collection.db"

#initializing the app with extension.
#by extension, I mean the flask_sqlalchemy
db.init_app(app)

#in here we create our model which sqlalchemy turns it into a table (named book. Camel_Case to snake_case)
class Book(db.Model):
    id: Mapped[int] = mapped_column(Integer, nullable=False, primary_key=True)
    title: Mapped[str] = mapped_column(String(250), nullable=False, unique=True)
    author: Mapped[str] = mapped_column(String(250), nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False)

    # this is optional. this helps our books to be identified by their title when they are printed
    def __repr__(self):
        return f'<Book {self.title}>'

#creating the table schema
with app.app_context():
    db.create_all()




@app.route('/')
def home():
    with app.app_context():
        result = db.session.execute(db.select(Book).order_by(Book.title))
        books = result.scalars().all()
    return render_template("index.html", books= books)


@app.route("/add", methods = ["POST", "GET"])
def add():
    if request.method == "POST":
        with app.app_context():
            #the id field will be auto generated
            new_book = Book(title=request.form["name"],
                            author=request.form["author"],
                            rating=request.form["rate"])
            db.session.add(new_book)
            db.session.commit()

        #we can use redirect method to redirect to special page when we submit our book. in here we redirect back to homepage
        return redirect(url_for('home'))
    return render_template("add.html")

@app.route("/edit/id=<int:id>", methods= ["POST", "GET"])
def edit(id):
    with app.app_context():
        result = db.session.execute(db.select(Book).order_by(Book.title))
        books = result.scalars().all()
    if request.method == "POST":
        with app.app_context():
            book_to_update = db.session.execute(db.select(Book).where(Book.id == id)).scalar()
            book_to_update.rating = request.form["rating"]
            db.session.commit()
        return redirect(url_for('home'))
    return render_template("edit.html", id = id, books= books)

@app.route("/delete")
def delete():
    with app.app_context():
        #Here, id is fetched from the URL query string (e.g., "/delete?id=3").
        id = request.args.get('id')
        book_to_delete = db.get_or_404(Book, id)
        db.session.delete(book_to_delete)
        #oh, motherfucker! I hope who ever made the need to write this line of code rot in hell!
        db.session.commit()
        return redirect(url_for("home"))



if __name__ == "__main__":
    app.run(debug=True)
