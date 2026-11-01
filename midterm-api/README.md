
# Inventory Catalog REST API

## Project Overview

This project is a REST API developed using Python, Flask,
Flask-SQLAlchemy, and SQLite for my INEW 2334 midterm project.

The API manages inventory items and categories. Each category
can contain multiple items, creating a one-to-many relationship.

The application supports CRUD operations, data validation,
filtering, and JSON error responses.

## Technologies Used

- Python 3
- Flask
- Flask-SQLAlchemy
- SQLite
- Thunder Client (API testing)

## Installation and Setup

Open a terminal in the `midterm-api` directory.

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install flask flask-sqlalchemy
```

### 3. Seed the database

```bash
python seed.py
```

Note: The seed script drops existing tables and recreates
the database with sample records. Running it again will
delete existing data.

### 4. Start the Flask application

```bash
python -m flask --app app run --debug
```

The API runs at:

http://127.0.0.1:5000

## Database Models

### Category

The Category model includes:

- id: Primary key
- name: Required and unique
- description: Optional description
- items: One-to-many relationship with Item

### Item

The Item model includes:

- id: Primary key
- name: Required item name
- price: Item price (cannot be negative)
- stock: Available quantity (cannot be negative)
- category_id: Foreign key referencing Category
- status: Computed from stock quantity

Items with stock greater than zero have the status `in_stock`.
Otherwise, their status is `out_of_stock`.

Deleting a category also deletes its associated items.

## API Endpoints

All API endpoints use the `/api/v1` prefix.

### Category Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/v1/categories | Retrieve all categories |
| GET | /api/v1/categories/{id} | Retrieve one category |
| POST | /api/v1/categories | Create a category |
| PUT | /api/v1/categories/{id} | Update a category |
| DELETE | /api/v1/categories/{id} | Delete a category |

### Item Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/v1/items | Retrieve all items |
| GET | /api/v1/items/{id} | Retrieve one item |
| POST | /api/v1/items | Create an item |
| PUT | /api/v1/items/{id} | Update an item |
| DELETE | /api/v1/items/{id} | Delete an item |

## Example JSON Requests

### Create a Category

POST `/api/v1/categories`

```json
{
  "name": "Accessories",
  "description": "Computer accessories"
}
```

A successful request returns HTTP 201 Created.

### Create an Item

POST `/api/v1/items`

```json
{
  "name": "HDMI Cable",
  "price": 12.99,
  "stock": 20,
  "category_id": 1
}
```

The category ID must reference an existing category.

A successful request returns HTTP 201 Created.

### Update an Item

PUT `/api/v1/items/{id}`

```json
{
  "name": "HDMI Cable Pro",
  "price": 19.99,
  "stock": 10,
  "category_id": 1
}
```

PUT requests require all four item fields.

## Filtering Items

Items can be filtered by category or stock status.

Examples:

```text
GET /api/v1/items?category_id=1
GET /api/v1/items?status=in_stock
GET /api/v1/items?status=out_of_stock
GET /api/v1/items?category_id=1&status=in_stock
```

## HTTP Status Codes and Error Handling

The API uses JSON responses and standard HTTP status codes.

| Status | Description |
|--------|-------------|
| 200 | Request completed successfully |
| 201 | Resource created successfully |
| 400 | Invalid request or missing required fields |
| 404 | Requested resource does not exist |
| 409 | Conflict, such as duplicate category name |
| 422 | Invalid field value or data type |
| 500 | Internal server error |

For example, requesting an item that does not exist
returns HTTP 404 with a JSON error message.

Input validation prevents negative prices, negative stock,
missing required fields, and invalid category references.

## API Testing with Thunder Client

The project includes an exported Thunder Client collection:

`thunder-collection_midterm.json`

The collection contains 14 requests covering:

- Category CRUD operations
- Item CRUD operations
- Filtering inventory items
- Missing resource errors (404)
- Duplicate category errors (409)
- Invalid item data (422)

### Running the Tests

1. Start the Flask application.
2. Open Thunder Client in VS Code.
3. Import `thunder-collection_midterm.json`.
4. Select the appropriate Thunder Client environment.
5. Run the requests in sequential order.

The POST tests create temporary records and capture their
generated IDs using the `testCategoryId` and `testItemId`
environment variables.

Subsequent PUT and DELETE tests use those IDs.

The test collection should be run against a database where
the temporary test records do not already exist.

## Project Files

- `app.py`: Flask routes and error handling
- `models.py`: SQLAlchemy database models
- `seed.py`: Database initialization and sample records
- `README.md`: Project setup and API documentation
- `thunder-collection_midterm.json`: Thunder Client tests

## Conclusion

This project demonstrates the development of a REST API
using Flask and SQLite. It includes relational database
models, CRUD operations, request validation, filtering,
error handling, and API testing.
