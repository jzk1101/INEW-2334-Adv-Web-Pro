#app.py
from flask import Flask, jsonify, request
from sqlalchemy.exc import IntegrityError
from models import db, Category, Item
from decimal import Decimal
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///inventory.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Database tables created successfully.")

@app.route("/api/v1/categories", methods=["GET"])
def get_categories():

    categories = Category.query.order_by(Category.id).all()

    result = []

    for category in categories:
        result.append({
            "id": category.id,
            "name": category.name,
            "description": category.description,
            "item_count": len(category.items)
        })

    return jsonify(result), 200


@app.route("/api/v1/categories/<int:category_id>", methods=["GET"])
def get_category(category_id):

    category = db.session.get(Category, category_id)

    if category is None:
        return jsonify({"Error": "Category not found"}), 404

    items = []

    for item in category.items:
        items.append({
            "id": item.id,
            "name": item.name,
            "price": float(item.price),
            "stock": item.stock,
            "status": item.status
        })

    return jsonify({
        "id": category.id,
        "name": category.name,
        "description": category.description,
        "items": items
    }), 200

@app.route("/api/v1/categories", methods=["POST"])
def create_category():

    # Check that the request contains JSON
    if not request.is_json:
        return jsonify({"Error": "JSON body required"}), 400

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"Error": "Invalid JSON"}), 400

    if not isinstance(data, dict):
        return jsonify({"Error": "Expected a JSON object"}), 422

    # Validate required fields
    if "name" not in data:
        return jsonify({"Error": "Name is required"}), 400

    name = data["name"]
    description = data.get("description", "")

    # Validate data types and values
    if not isinstance(name, str):
        return jsonify({"Error": "Name must be a string"}), 422

    name = name.strip()

    if not name or len(name) > 100:
        return jsonify({"Error": "Name must be 1-100 characters"}), 422

    if not isinstance(description, str) or len(description) > 255:
        return jsonify({"Error": "Invalid description"}), 422

    # Check for duplicate category names
    existing = Category.query.filter(
        db.func.lower(Category.name) == name.lower()
    ).first()

    if existing:
        return jsonify({"Error": "Category already exists"}), 409

    category = Category(
        name=name,
        description=description
    )

    db.session.add(category)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"Error": "Category already exists"}), 409

    response = jsonify({
        "id": category.id,
        "name": category.name,
        "description": category.description,
        "item_count": 0
    })

    response.headers["Location"] = f"/api/v1/categories/{category.id}"

    return response, 201


@app.route("/api/v1/categories/<int:category_id>", methods=["PUT"])
def update_category(category_id):

    # Find the category
    category = db.session.get(Category, category_id)

    if category is None:
        return jsonify({"Error": "Category not found"}), 404

    # Verify the request contains JSON
    if not request.is_json:
        return jsonify({"Error": "JSON body required"}), 400

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"Error": "Invalid JSON"}), 400

    if not isinstance(data, dict):
        return jsonify({"Error": "Expected a JSON object"}), 422

    # Validate required fields
    if "name" not in data:
        return jsonify({"Error": "Name is required"}), 400

    name = data["name"]
    description = data.get("description", "")

    # Validate types and values
    if not isinstance(name, str):
        return jsonify({"Error": "Name must be a string"}), 422

    name = name.strip()

    if not name or len(name) > 100:
        return jsonify({"Error": "Name must be 1-100 characters"}), 422

    if not isinstance(description, str) or len(description) > 255:
        return jsonify({"Error": "Invalid description"}), 422

    # Check for duplicate names belonging to another category
    existing = Category.query.filter(
        db.func.lower(Category.name) == name.lower(),
        Category.id != category_id
    ).first()

    if existing:
        return jsonify({"Error": "Category already exists"}), 409

    # Update the existing object
    category.name = name
    category.description = description

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"Error": "Category already exists"}), 409

    return jsonify({
        "id": category.id,
        "name": category.name,
        "description": category.description,
        "item_count": len(category.items)
    }), 200


@app.route("/api/v1/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):

    category = db.session.get(Category, category_id)

    if category is None:
        return jsonify({"Error": "Category not found"}), 404

    category_name = category.name

    db.session.delete(category)
    db.session.commit()

    return jsonify({
        "message": "Category deleted successfully",
        "id": category_id,
        "name": category_name
    }), 200

@app.route("/api/v1/items", methods=["GET"])
def get_items():

    category_id = request.args.get("category_id")
    status = request.args.get("status")

    query = Item.query

    if category_id is not None:
        try:
            category_id = int(category_id)

            if category_id <= 0:
                raise ValueError

        except ValueError:
            return jsonify({
                "Error": "category_id must be a positive integer"
            }), 422

        query = query.filter_by(category_id=category_id)

    if status is not None:

        if status == "in_stock":
            query = query.filter(Item.stock > 0)

        elif status == "out_of_stock":
            query = query.filter(Item.stock == 0)

        else:
            return jsonify({
                "Error": "Invalid status value"
            }), 422

    items = query.order_by(Item.id).all()

    result = []

    for item in items:
        result.append({
            "id": item.id,
            "name": item.name,
            "price": float(item.price),
            "stock": item.stock,
            "status": item.status,
            "category_id": item.category_id
        })

    return jsonify(result), 200

@app.route("/api/v1/items/<int:item_id>", methods=["GET"])
def get_item(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return jsonify({"Error": "Item not found"}), 404

    return jsonify({
        "id": item.id,
        "name": item.name,
        "price": float(item.price),
        "stock": item.stock,
        "status": item.status,
        "category_id": item.category_id,
        "category": {
            "id": item.category.id,
            "name": item.category.name
        }
    }), 200

@app.route("/api/v1/items", methods=["POST"])
def create_item():

    if not request.is_json:
        return jsonify({"Error": "JSON body required"}), 400

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"Error": "Invalid JSON"}), 400

    if not isinstance(data, dict):
        return jsonify({"Error": "Expected a JSON object"}), 422

    required_fields = ["name", "price", "stock", "category_id"]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "Error": f"{field} is required"
            }), 400

    name = data["name"]
    price = data["price"]
    stock = data["stock"]
    category_id = data["category_id"]

    if not isinstance(name, str):
        return jsonify({"Error": "Name must be a string"}), 422

    name = name.strip()

    if not name or len(name) > 100:
        return jsonify({
            "Error": "Name must contain 1-100 characters"
        }), 422

    # Validate price
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        return jsonify({"Error": "Price must be a number"}), 422

    price = Decimal(str(price))

    if (
        not price.is_finite()
        or price < 0
        or price > Decimal("99999999.99")
        or price != price.quantize(Decimal("0.01"))
    ):
        return jsonify({
            "Error": "Price must be nonnegative and have at most 2 decimal places"
        }), 422

    # Validate stock
    if type(stock) is not int or stock < 0:
        return jsonify({
            "Error": "Stock must be a nonnegative integer"
        }), 422

    # Validate category ID
    if type(category_id) is not int or category_id <= 0:
        return jsonify({
            "Error": "category_id must be a positive integer"
        }), 422

    category = db.session.get(Category, category_id)

    if category is None:
        return jsonify({
            "Error": "Category not found"
        }), 404

    item = Item(
        name=name,
        price=price,
        stock=stock,
        category_id=category_id
    )

    db.session.add(item)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "Error": "Unable to save item due to a database constraint"
        }), 409

    response = jsonify({
        "id": item.id,
        "name": item.name,
        "price": float(item.price),
        "stock": item.stock,
        "status": item.status,
        "category_id": item.category_id
    })

    response.headers["Location"] = f"/api/v1/items/{item.id}"

    return response, 201


@app.route("/api/v1/items/<int:item_id>", methods=["PUT"])
def update_item(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return jsonify({"Error": "Item not found"}), 404

    if not request.is_json:
        return jsonify({"Error": "JSON body required"}), 400

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"Error": "Invalid JSON"}), 400

    if not isinstance(data, dict):
        return jsonify({"Error": "Expected a JSON object"}), 422

    required_fields = ["name", "price", "stock", "category_id"]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "Error": f"{field} is required"
            }), 400

    name = data["name"]
    price = data["price"]
    stock = data["stock"]
    category_id = data["category_id"]

    # Validate name
    if not isinstance(name, str):
        return jsonify({"Error": "Name must be a string"}), 422

    name = name.strip()

    if not name or len(name) > 100:
        return jsonify({
            "Error": "Name must contain 1-100 characters"
        }), 422

    # Validate price
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        return jsonify({"Error": "Price must be a number"}), 422

    price = Decimal(str(price))

    if (
        not price.is_finite()
        or price < 0
        or price > Decimal("99999999.99")
        or price != price.quantize(Decimal("0.01"))
    ):
        return jsonify({"Error": "Invalid price"}), 422

    # Validate stock
    if type(stock) is not int or stock < 0:
        return jsonify({
            "Error": "Stock must be a nonnegative integer"
        }), 422

    # Validate category ID
    if type(category_id) is not int or category_id <= 0:
        return jsonify({
            "Error": "category_id must be a positive integer"
        }), 422

    # Verify category exists
    category = db.session.get(Category, category_id)

    if category is None:
        return jsonify({"Error": "Category not found"}), 404

    # Update the existing item
    item.name = name
    item.price = price
    item.stock = stock
    item.category_id = category_id

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "Error": "Item violates a database constraint"
        }), 422

    return jsonify({
        "id": item.id,
        "name": item.name,
        "price": float(item.price),
        "stock": item.stock,
        "status": item.status,
        "category_id": item.category_id
    }), 200

@app.route("/api/v1/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):

    item = db.session.get(Item, item_id)

    if item is None:
        return jsonify({"Error": "Item not found"}), 404

    item_name = item.name

    db.session.delete(item)
    db.session.commit()

    return jsonify({
        "message": "Item deleted successfully",
        "id": item_id,
        "name": item_name
    }), 200

# Handle HTTP errors such as 404 and 405
@app.errorhandler(HTTPException)
def handle_http_error(error):
    return jsonify({
        "Error": error.description
    }), error.code


# Handle unexpected application errors
@app.errorhandler(Exception)
def handle_unexpected_error(error):

    db.session.rollback()

    app.logger.exception("Unhandled application error")

    # Return a generic JSON response
    return jsonify({
        "Error": "Internal server error"
    }), 500

if __name__ == "__main__":
    app.run()
