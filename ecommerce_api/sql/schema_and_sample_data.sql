-- =====================================================================
-- E-Commerce Management API - Database Schema & Sample Data
-- Run this file in MySQL Workbench to create the schema manually and
-- load sample data (useful for testing the advanced SQL queries file).
-- NOTE: If you just run the FastAPI app, SQLAlchemy will auto-create
-- these same tables for you. This script is provided so you can also
-- build/inspect the schema directly inside MySQL Workbench.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS ecommerce_db CHARACTER SET utf8mb4;
USE ecommerce_db;

-- ---------------------------------------------------------------------
-- USERS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'user') NOT NULL DEFAULT 'user',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS refresh_tokens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    token VARCHAR(500) NOT NULL UNIQUE,
    user_id INT NOT NULL,
    revoked BOOLEAN NOT NULL DEFAULT FALSE,
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ---------------------------------------------------------------------
-- CATEGORIES (One-to-Many: category -> products)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE,
    description TEXT,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------------------
-- PRODUCTS
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    price FLOAT NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    image_url VARCHAR(255),
    category_id INT NOT NULL,
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- ---------------------------------------------------------------------
-- TAGS + PRODUCT_TAGS (Many-to-Many: product <-> tag)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS product_tags (
    product_id INT NOT NULL,
    tag_id INT NOT NULL,
    PRIMARY KEY (product_id, tag_id),
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (tag_id) REFERENCES tags(id)
);

-- ---------------------------------------------------------------------
-- ORDERS + ORDER_ITEMS (One-to-Many: order -> items; effectively a
-- Many-to-Many between orders and products with extra quantity/price data)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    status ENUM('pending','confirmed','shipped','completed','cancelled') NOT NULL DEFAULT 'pending',
    total_amount FLOAT NOT NULL DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    unit_price FLOAT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- =====================================================================
-- SAMPLE DATA
-- =====================================================================

INSERT INTO users (full_name, email, hashed_password, role) VALUES
('Super Admin', 'admin@example.com', '$2b$12$KIXGY0e2iVQxHqjqzUO7Pu3fZ4W1oPzWnzXWlN0G6y0ZC0GZ0G6yO', 'admin'),
('Ravi Kumar', 'ravi@example.com', '$2b$12$KIXGY0e2iVQxHqjqzUO7Pu3fZ4W1oPzWnzXWlN0G6y0ZC0GZ0G6yO', 'user'),
('Anita Sharma', 'anita@example.com', '$2b$12$KIXGY0e2iVQxHqjqzUO7Pu3fZ4W1oPzWnzXWlN0G6y0ZC0GZ0G6yO', 'user'),
('John Mathew', 'john@example.com', '$2b$12$KIXGY0e2iVQxHqjqzUO7Pu3fZ4W1oPzWnzXWlN0G6y0ZC0GZ0G6yO', 'user');
-- NOTE: passwords above are placeholders. Always register/login through the
-- API so bcrypt hashes are generated correctly for the password you choose.

INSERT INTO categories (name, description) VALUES
('Electronics', 'Phones, laptops, gadgets and accessories'),
('Fashion', 'Clothing, footwear and accessories'),
('Home & Kitchen', 'Appliances and kitchenware'),
('Books', 'Fiction, non-fiction and academic books');

INSERT INTO products (name, description, price, stock, category_id) VALUES
('Wireless Mouse', 'Ergonomic 2.4GHz wireless mouse', 799.00, 50, 1),
('Mechanical Keyboard', 'RGB backlit mechanical keyboard', 3499.00, 30, 1),
('Bluetooth Headphones', 'Over-ear noise cancelling headphones', 2999.00, 20, 1),
('Men Cotton T-Shirt', 'Round neck cotton t-shirt', 499.00, 100, 2),
('Women Running Shoes', 'Lightweight running shoes', 2199.00, 40, 2),
('Non-Stick Frying Pan', '28cm non-stick frying pan', 899.00, 25, 3),
('Electric Kettle', '1.8L electric kettle', 1299.00, 35, 3),
('Clean Code', 'A handbook of agile software craftsmanship', 899.00, 15, 4),
('Atomic Habits', 'An easy way to build good habits', 599.00, 60, 4);

INSERT INTO tags (name) VALUES ('bestseller'), ('new-arrival'), ('discounted'), ('trending');

INSERT INTO product_tags (product_id, tag_id) VALUES
(1, 1), (1, 4),
(2, 2),
(3, 1), (3, 3),
(8, 1), (8, 4),
(9, 1), (9, 2);

INSERT INTO orders (user_id, status, total_amount) VALUES
(2, 'completed', 4298.00),
(2, 'pending', 899.00),
(3, 'completed', 2999.00),
(4, 'cancelled', 499.00);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 799.00),
(1, 2, 1, 3499.00),
(2, 6, 1, 899.00),
(3, 3, 1, 2999.00),
(4, 4, 1, 499.00);
