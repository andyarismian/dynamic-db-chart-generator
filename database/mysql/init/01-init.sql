-- Sample initialization script for MySQL
-- This file will be executed when the container starts for the first time

-- Create sample table: products
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10, 2),
    stock INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create sample table: sales
CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    quantity INT,
    total_amount DECIMAL(10, 2),
    sale_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Insert sample data into products
INSERT INTO products (name, category, price, stock) VALUES
('Laptop', 'Electronics', 15000000, 50),
('Mouse', 'Electronics', 150000, 200),
('Keyboard', 'Electronics', 500000, 150),
('Monitor', 'Electronics', 2500000, 80),
('Headphone', 'Electronics', 750000, 120),
('Webcam', 'Electronics', 1200000, 60),
('Desk', 'Furniture', 3000000, 30),
('Chair', 'Furniture', 2000000, 40),
('Lamp', 'Furniture', 500000, 100),
('Notebook', 'Stationery', 25000, 500);

-- Insert sample data into sales
INSERT INTO sales (product_id, quantity, total_amount, sale_date) VALUES
(1, 2, 30000000, '2024-01-15'),
(2, 5, 750000, '2024-01-16'),
(3, 3, 1500000, '2024-01-16'),
(1, 1, 15000000, '2024-01-17'),
(4, 2, 5000000, '2024-01-18'),
(5, 4, 3000000, '2024-01-19'),
(2, 10, 1500000, '2024-01-20'),
(6, 1, 1200000, '2024-01-21'),
(7, 1, 3000000, '2024-01-22'),
(8, 2, 4000000, '2024-01-23');

-- Create view for sales summary
CREATE OR REPLACE VIEW sales_summary AS
SELECT 
    p.category,
    COUNT(s.id) as total_sales,
    SUM(s.quantity) as total_quantity,
    SUM(s.total_amount) as total_revenue
FROM sales s
JOIN products p ON s.product_id = p.id
GROUP BY p.category;
