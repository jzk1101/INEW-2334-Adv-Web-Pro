#Models.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(
        db.String(100, collation="NOCASE"),
        unique=True,
        nullable=False
    )
    description = db.Column(db.String(255), nullable=False, default="")

    items = db.relationship(
        "Item",
        back_populates="category",
        cascade="all, delete-orphan"
    )

class Item(db.Model):
    __tablename__ = "items"

    __table_args__ = (
        db.CheckConstraint("price >= 0", name="check_price"),
        db.CheckConstraint("stock >= 0", name="check_stock"),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False
    )

    category = db.relationship(
        "Category",
        back_populates="items"
    )

    @property
    def status(self):
        return "in_stock" if self.stock > 0 else "out_of_stock"
