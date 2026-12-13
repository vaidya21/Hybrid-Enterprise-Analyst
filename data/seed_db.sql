CREATE DATABASE IF NOT EXISTS shoppulse_ops;
USE shoppulse_ops;

DROP TABLE IF EXISTS refund_requests;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    tier ENUM('Standard', 'Silver', 'Gold') DEFAULT 'Standard',
    city VARCHAR(50) NOT NULL,
    joined_date DATE NOT NULL
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT NOT NULL,
    product_category VARCHAR(50) NOT NULL,
    order_amount DECIMAL(10, 2) NOT NULL,
    order_status ENUM('Delivered', 'Cancelled', 'Returned', 'In-Transit') NOT NULL,
    order_date DATE NOT NULL,
    delivery_days INT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE refund_requests (
    ticket_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    reason VARCHAR(150) NOT NULL,
    requested_amount DECIMAL(10, 2) NOT NULL,
    status ENUM('Pending', 'Approved', 'Rejected') DEFAULT 'Pending',
    days_since_delivery INT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

INSERT INTO customers (name, tier, city, joined_date) VALUES
('Aarav Sharma', 'Gold', 'Mumbai', '2025-02-15'),
('Priya Verma', 'Standard', 'Gorakhpur', '2026-01-10'),
('Rohan Gupta', 'Silver', 'Bengaluru', '2025-08-22'),
('Sneha Nair', 'Gold', 'Delhi', '2024-11-05'),
('Vikram Singh', 'Standard', 'Lucknow', '2026-03-12'),
('Ananya Mishra', 'Silver', 'Pune', '2025-06-18'),
('Kabir Khan', 'Standard', 'Varanasi', '2026-04-01'),
('Meera Joshi', 'Gold', 'Hyderabad', '2025-01-29');

INSERT INTO orders (customer_id, product_category, order_amount, order_status, order_date, delivery_days) VALUES
(1, 'Electronics', 45000.00, 'Delivered', '2026-11-20', 2),
(2, 'Fashion', 2400.00, 'Delivered', '2026-11-25', 8),
(3, 'Home Appliances', 12500.00, 'Delivered', '2026-11-28', 4),
(4, 'Electronics', 62000.00, 'Delivered', '2026-11-15', 3),
(5, 'Electronics', 18000.00, 'Delivered', '2026-11-22', 7),
(6, 'Fashion', 3200.00, 'Cancelled', '2026-12-01', 0),
(7, 'Books', 950.00, 'Delivered', '2026-11-29', 9),
(8, 'Electronics', 29000.00, 'Delivered', '2026-12-02', 2),
(2, 'Electronics', 15000.00, 'Delivered', '2026-11-18', 6),
(5, 'Fashion', 4100.00, 'Returned', '2026-11-10', 5);

INSERT INTO refund_requests (order_id, reason, requested_amount, status, days_since_delivery) VALUES
(1, 'Defective display panel', 45000.00, 'Pending', 12),
(2, 'Size mismatch', 2400.00, 'Pending', 11),
(3, 'Damaged packaging on arrival', 12500.00, 'Approved', 5),
(4, 'Changed mind - box opened', 62000.00, 'Pending', 18),
(5, 'Battery draining fast - box opened', 18000.00, 'Pending', 9),
(7, 'Wrong edition delivered', 950.00, 'Pending', 4),
(9, 'No longer needed', 15000.00, 'Pending', 14);
