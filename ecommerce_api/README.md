# E-Commerce Management API (FastAPI + MySQL)

An advanced, cleanly-structured FastAPI backend implementing JWT auth,
role-based authorization, soft delete, pagination/search/sort/filter,
SQLAlchemy relationships (1-to-many & many-to-many), order management
with transactional stock handling, and centralized error handling.

See `Project_Setup_and_Testing_Guide.docx` for full step-by-step
instructions to run this on Windows/Mac with VS Code, MySQL Workbench,
and Postman.

## Folder structure
```
ecommerce_api/
├── app/
│   ├── core/        -> config, security (JWT/hashing), exception handlers
│   ├── db/           -> SQLAlchemy engine/session
│   ├── models/       -> ORM models (User, Category, Product, Tag, Order, OrderItem)
│   ├── schemas/      -> Pydantic request/response schemas
│   ├── crud/         -> DB access logic (business logic layer)
│   ├── api/routes/   -> API endpoints (auth, users, categories, products, orders)
│   └── main.py       -> FastAPI app entry point
├── sql/
│   ├── schema_and_sample_data.sql
│   └── advanced_queries.sql
├── static/uploads/products/   -> uploaded product images served here
├── requirements.txt
├── .env.example
└── README.md
```

## Quick start
1. `python -m venv venv` then activate it.
2. `pip install -r requirements.txt`
3. Create a MySQL database (`ecommerce_db`) in MySQL Workbench.
4. Copy `.env.example` to `.env` and set your MySQL password.
5. Run: `uvicorn app.main:app --reload`
6. Open Swagger docs at `http://127.0.0.1:8000/docs`

A default admin user is auto-created on first run using the
`FIRST_ADMIN_EMAIL` / `FIRST_ADMIN_PASSWORD` values from `.env`.
