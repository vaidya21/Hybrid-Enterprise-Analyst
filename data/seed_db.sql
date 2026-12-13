CREATE DATABASE IF NOT EXISTS shoppulse_ops;
USE shoppulse_ops;

DROP TABLE IF EXISTS refund_requests;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL,
    city VARCHAR(60) NOT NULL,
    tier ENUM('Standard', 'Silver', 'Gold') NOT NULL,
    joined_date DATE NOT NULL
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT NOT NULL,
    product_name VARCHAR(120) NOT NULL,
    category ENUM('Electronics', 'Fashion', 'Home', 'Books') NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    order_date DATE NOT NULL,
    delivery_date DATE NULL,
    status ENUM('Delivered', 'Shipped', 'Cancelled') NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE refund_requests (
    refund_id INT PRIMARY KEY,
    order_id INT NOT NULL,
    request_date DATE NOT NULL,
    reason VARCHAR(255) NOT NULL,
    is_opened BOOLEAN NOT NULL,
    is_defective BOOLEAN NOT NULL,
    status ENUM('Pending', 'Approved', 'Rejected') NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

-- 18 Customers
INSERT INTO customers VALUES
(1, 'Aarav Sharma', 'aarav.sharma@example.in', 'Bengaluru', 'Gold', '2024-02-15'),
(2, 'Priya Verma', 'priya.verma@example.in', 'Delhi', 'Silver', '2024-06-10'),
(3, 'Rohan Gupta', 'rohan.gupta@example.in', 'Mumbai', 'Standard', '2025-01-20'),
(4, 'Ananya Iyer', 'ananya.iyer@example.in', 'Chennai', 'Gold', '2023-11-05'),
(5, 'Vikram Singh', 'vikram.singh@example.in', 'Lucknow', 'Standard', '2025-05-12'),
(6, 'Sneha Reddy', 'sneha.reddy@example.in', 'Hyderabad', 'Silver', '2024-09-18'),
(7, 'Kabir Malhotra', 'kabir.m@example.in', 'Pune', 'Gold', '2024-01-08'),
(8, 'Neha Joshi', 'neha.joshi@example.in', 'Jaipur', 'Standard', '2025-03-22'),
(9, 'Aditya Nair', 'aditya.nair@example.in', 'Kochi', 'Silver', '2024-07-30'),
(10, 'Kavya Menon', 'kavya.menon@example.in', 'Bengaluru', 'Gold', '2023-09-14'),
(11, 'Siddharth Patel', 'sid.patel@example.in', 'Ahmedabad', 'Standard', '2025-02-11'),
(12, 'Meera Kulkarni', 'meera.k@example.in', 'Pune', 'Silver', '2024-04-25'),
(13, 'Arjun Das', 'arjun.das@example.in', 'Kolkata', 'Gold', '2024-03-03'),
(14, 'Pooja Agarwal', 'pooja.a@example.in', 'Gorakhpur', 'Standard', '2025-06-01'),
(15, 'Rahul Tiwari', 'rahul.tiwari@example.in', 'Varanasi', 'Silver', '2024-08-19'),
(16, 'Divya Bansal', 'divya.bansal@example.in', 'Chandigarh', 'Gold', '2024-05-27'),
(17, 'Karan Kapoor', 'karan.kapoor@example.in', 'Delhi', 'Standard', '2025-04-14'),
(18, 'Riya Chatterjee', 'riya.c@example.in', 'Kolkata', 'Silver', '2024-10-09');

-- 25 Orders
INSERT INTO orders VALUES
(101, 1, 'Noise-Cancelling Headphones', 'Electronics', 14999.00, '2026-08-01', '2026-08-03', 'Delivered'),
(102, 2, 'Cotton Kurta Set', 'Fashion', 2499.00, '2026-08-02', '2026-08-08', 'Delivered'),
(103, 3, 'Mechanical Keyboard', 'Electronics', 5499.00, '2026-08-03', '2026-08-11', 'Delivered'),
(104, 4, 'Espresso Coffee Maker', 'Home', 18500.00, '2026-08-04', '2026-08-06', 'Delivered'),
(105, 5, 'System Design Handbook', 'Books', 1299.00, '2026-08-05', '2026-08-10', 'Delivered'),
(106, 6, 'Smart Fitness Band', 'Electronics', 3999.00, '2026-08-06', '2026-08-13', 'Delivered'),
(107, 7, 'Ergonomic Office Chair', 'Home', 12999.00, '2026-08-07', '2026-08-09', 'Delivered'),
(108, 8, 'Running Shoes', 'Fashion', 3499.00, '2026-08-08', '2026-08-15', 'Delivered'),
(109, 9, '4K Webcam Pro', 'Electronics', 7999.00, '2026-08-09', '2026-08-13', 'Delivered'),
(110, 10, 'Air Purifier Max', 'Home', 16499.00, '2026-08-10', '2026-08-14', 'Delivered'),
(111, 11, 'Python Data Science Book', 'Books', 899.00, '2026-08-11', '2026-08-16', 'Delivered'),
(112, 12, 'Ceramic Dinner Set', 'Home', 4299.00, '2026-08-12', '2026-08-17', 'Delivered'),
(113, 13, 'Wireless Earbuds ANC', 'Electronics', 6999.00, '2026-08-13', '2026-08-15', 'Delivered'),
(114, 14, '
