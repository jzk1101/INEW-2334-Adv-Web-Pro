#seed.py
from app import app, db
from models import Category, Item

with app.app_context():
    db.drop_all()
    db.create_all()

    c1 = Category(name="Electronics", description="Gadgets and hardware")
    c2 = Category(name="Office Supplies", description="Stationery and desk equipment")
    c3= Category(name="Appliances", description="Large home and office electronics")

    db.session.add_all([c1, c2,c3])
    db.session.commit()

    i1 = Item(name="Mechanical Keyboard", price=89.99, stock=15, category_id=c1.id)
    i2 = Item(name="USB-C Hub", price=29.99, stock=40, category_id=c1.id)
    i3 = Item(name="Ergonomic Mousepad", price=14.50, stock=50, category_id=c2.id)
    i4 = Item(name="Mini Oven", price=249.99, stock=10, category_id=c3.id)
    i5 = Item(name="Air Fryer", price=209.99, stock=11, category_id=c3.id)
    i6 = Item(name="Coffemaker", price=44.50, stock=12, category_id=c3.id)
    db.session.add_all([i1, i2, i3, i4, i5, i6])
    db.session.commit()

    print("Database seeded successfully with initial records.")