-- =====================================================================
-- Advanced SQL Queries - run these in MySQL Workbench against
-- ecommerce_db after loading schema_and_sample_data.sql
-- =====================================================================
USE ecommerce_db;

-- 1) INNER JOIN: list every order item with user, product and category name
SELECT
    o.id            AS order_id,
    u.full_name     AS customer,
    p.name          AS product_name,
    c.name          AS category_name,
    oi.quantity,
    oi.unit_price,
    (oi.quantity * oi.unit_price) AS line_total
FROM order_items oi
INNER JOIN orders o     ON o.id = oi.order_id
INNER JOIN users u      ON u.id = o.user_id
INNER JOIN products p   ON p.id = oi.product_id
INNER JOIN categories c ON c.id = p.category_id
ORDER BY o.id;


-- 2) LEFT JOIN: list all products with their category, including
--    products that might not have any orders yet
SELECT
    p.id, p.name, c.name AS category_name, p.stock, p.price
FROM products p
LEFT JOIN categories c ON c.id = p.category_id
ORDER BY p.id;


-- 3) GROUP BY + Aggregate Functions: total revenue and order count per user
SELECT
    u.id AS user_id,
    u.full_name,
    COUNT(DISTINCT o.id)              AS total_orders,
    COALESCE(SUM(o.total_amount), 0)  AS total_spent,
    COALESCE(AVG(o.total_amount), 0)  AS avg_order_value
FROM users u
LEFT JOIN orders o ON o.user_id = u.id AND o.status <> 'cancelled'
GROUP BY u.id, u.full_name
ORDER BY total_spent DESC;


-- 4) GROUP BY + HAVING: categories whose combined product stock value
--    (price * stock) exceeds 50,000
SELECT
    c.name AS category_name,
    SUM(p.price * p.stock) AS stock_value,
    COUNT(p.id) AS product_count
FROM categories c
JOIN products p ON p.category_id = c.id AND p.is_deleted = FALSE
GROUP BY c.id, c.name
HAVING SUM(p.price * p.stock) > 50000
ORDER BY stock_value DESC;


-- 5) HAVING with COUNT: users who have placed more than 1 order
SELECT
    u.full_name, COUNT(o.id) AS order_count
FROM users u
JOIN orders o ON o.user_id = u.id
GROUP BY u.id, u.full_name
HAVING COUNT(o.id) > 1;


-- 6) Aggregate functions: min / max / avg price per category
SELECT
    c.name AS category_name,
    MIN(p.price) AS min_price,
    MAX(p.price) AS max_price,
    ROUND(AVG(p.price), 2) AS avg_price
FROM categories c
JOIN products p ON p.category_id = c.id
GROUP BY c.id, c.name;


-- 7) CTE: monthly revenue trend (completed orders only)
WITH monthly_revenue AS (
    SELECT
        DATE_FORMAT(created_at, '%Y-%m') AS month,
        SUM(total_amount) AS revenue
    FROM orders
    WHERE status = 'completed'
    GROUP BY DATE_FORMAT(created_at, '%Y-%m')
)
SELECT month, revenue
FROM monthly_revenue
ORDER BY month;


-- 8) CTE + JOIN: top spending customer per category
WITH category_spend AS (
    SELECT
        o.user_id,
        p.category_id,
        SUM(oi.quantity * oi.unit_price) AS spent
    FROM order_items oi
    JOIN orders o   ON o.id = oi.order_id
    JOIN products p ON p.id = oi.product_id
    WHERE o.status <> 'cancelled'
    GROUP BY o.user_id, p.category_id
),
ranked AS (
    SELECT
        cs.*,
        RANK() OVER (PARTITION BY category_id ORDER BY spent DESC) AS rnk
    FROM category_spend cs
)
SELECT
    c.name AS category_name,
    u.full_name AS top_customer,
    r.spent
FROM ranked r
JOIN categories c ON c.id = r.category_id
JOIN users u      ON u.id = r.user_id
WHERE r.rnk = 1;


-- 9) Subquery: products that have never been ordered
SELECT p.id, p.name
FROM products p
WHERE p.id NOT IN (SELECT DISTINCT product_id FROM order_items)
  AND p.is_deleted = FALSE;


-- 10) Many-to-Many query: products and all their tags, comma separated
SELECT
    p.name AS product_name,
    GROUP_CONCAT(t.name ORDER BY t.name SEPARATOR ', ') AS tags
FROM products p
LEFT JOIN product_tags pt ON pt.product_id = p.id
LEFT JOIN tags t          ON t.id = pt.tag_id
GROUP BY p.id, p.name;


-- 11) Window function: running total of revenue ordered by date
SELECT
    id AS order_id,
    created_at,
    total_amount,
    SUM(total_amount) OVER (ORDER BY created_at) AS running_total
FROM orders
WHERE status <> 'cancelled'
ORDER BY created_at;
