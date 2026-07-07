# ecommerce-management-api-fastapi
A production-ready E-Commerce REST API built using FastAPI, MySQL, SQLAlchemy, and JWT Authentication. It includes Role-Based Authorization, User &amp; Product Management, Category CRUD, Order Management, Image Upload, Pagination, Search, Sorting, Filtering, Soft Delete, Database Transactions, Swagger Documentation, and Postman Collection.
fastapi
python
mysql
sqlalchemy
jwt
rest-api
ecommerce
backend
crud
swagger
postman
authentication
authorization
api

Repository Folder Structure
ecommerce-management-api/
│
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── auth.py
│   │       ├── users.py
│   │       ├── categories.py
│   │       ├── products.py
│   │       └── orders.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── exceptions.py
│   │
│   ├── crud/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── main.py
│
├── sql/
│   ├── schema_and_sample_data.sql
│   └── advanced_queries.sql
│
├── static/
│   └── uploads/
│       └── products/
│
├── postman_collection.json
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
└── LICENSE
Features

✅ JWT Authentication

✅ Refresh Token

✅ Role-Based Authorization

✅ User CRUD

✅ Category CRUD

✅ Product CRUD

✅ Product Image Upload

✅ Search

✅ Pagination

✅ Sorting

✅ Filtering

✅ Soft Delete & Restore

✅ SQLAlchemy Relationships

✅ Database Transactions

✅ Order Management

✅ Swagger UI

✅ ReDoc Documentation

✅ Postman Collection

Tech Stack
Python 3.12
FastAPI
SQLAlchemy
MySQL
JWT
Pydantic
Uvicorn
Passlib
bcrypt
PyMySQL
Swagger UI
Postman
Database Schema
User
│
├── Orders
│
Category
│
├── Products
│      │
│      ├── Product Images
│      └── Tags (Many-to-Many)
│
Order
│
└── Order Items
API Modules
Authentication
Users
Categories
Products
Orders
Main Functionalities
Authentication
Register
Login
Refresh Token
Logout
Change Password
Profile
Users
List Users
Create User
Update User
Soft Delete
Restore User
Role Update
Categories
Create
Update
Delete
Restore
List
Products
Create
Update
Delete
Restore
Upload Image
Search
Filter
Pagination
Sorting
Orders
Place Order
Order History
Cancel Order
Update Status
