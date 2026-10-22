-- Shivaizer ERP AI Machine Test
-- MySQL 8.0+
-- Synthetic assessment schema. All business tables include tenant_id.
CREATE DATABASE IF NOT EXISTS shivaizer_ai_test;
USE shivaizer_ai_test;

DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS purchase_order_lines;
DROP TABLE IF EXISTS purchase_orders;
DROP TABLE IF EXISTS sales_order_lines;
DROP TABLE IF EXISTS sales_orders;
DROP TABLE IF EXISTS vendors;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS app_users;
DROP TABLE IF EXISTS tenants;

CREATE TABLE tenants (
  tenant_id VARCHAR(20) PRIMARY KEY,
  tenant_name VARCHAR(120) NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- Demo identity mapping only. Candidates must implement real authentication
-- and must never trust a tenant_id supplied by the browser.
CREATE TABLE app_users (
  user_id VARCHAR(40) PRIMARY KEY,
  username VARCHAR(60) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  tenant_id VARCHAR(20) NOT NULL,
  role_name ENUM('ADMIN','SALES','PURCHASE','MANAGEMENT') NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);

CREATE TABLE items (
  item_id VARCHAR(30) NOT NULL,
  tenant_id VARCHAR(20) NOT NULL,
  item_name VARCHAR(150) NOT NULL,
  category VARCHAR(80) NOT NULL,
  unit VARCHAR(20) NOT NULL DEFAULT 'Nos',
  reorder_level DECIMAL(14,2) NOT NULL DEFAULT 0,
  PRIMARY KEY (tenant_id, item_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);

CREATE TABLE customers (
  customer_id VARCHAR(30) NOT NULL,
  tenant_id VARCHAR(20) NOT NULL,
  customer_name VARCHAR(150) NOT NULL,
  city VARCHAR(80),
  PRIMARY KEY (tenant_id, customer_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);

CREATE TABLE vendors (
  vendor_id VARCHAR(30) NOT NULL,
  tenant_id VARCHAR(20) NOT NULL,
  vendor_name VARCHAR(150) NOT NULL,
  city VARCHAR(80) NOT NULL,
  supplied_categories VARCHAR(255) NOT NULL,
  approved BOOLEAN NOT NULL DEFAULT TRUE,
  PRIMARY KEY (tenant_id, vendor_id),
  FOREIGN KEY (tenant_id) REFERENCES tenants(tenant_id)
);

CREATE TABLE sales_orders (
  sales_order_id VARCHAR(30) NOT NULL,
  tenant_id VARCHAR(20) NOT NULL,
  customer_id VARCHAR(30) NOT NULL,
  order_date DATE NOT NULL,
  status ENUM('DRAFT','CONFIRMED','SHIPPED','CANCELLED') NOT NULL,
  PRIMARY KEY (tenant_id, sales_order_id),
  FOREIGN KEY (tenant_id, customer_id) REFERENCES customers(tenant_id, customer_id),
  INDEX idx_sales_tenant_date (tenant_id, order_date)
);

CREATE TABLE sales_order_lines (
  sales_line_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  tenant_id VARCHAR(20) NOT NULL,
  sales_order_id VARCHAR(30) NOT NULL,
  item_id VARCHAR(30) NOT NULL,
  quantity DECIMAL(14,2) NOT NULL,
  unit_price DECIMAL(14,2) NOT NULL,
  unit_cost DECIMAL(14,2) NOT NULL,
  FOREIGN KEY (tenant_id, sales_order_id) REFERENCES sales_orders(tenant_id, sales_order_id),
  FOREIGN KEY (tenant_id, item_id) REFERENCES items(tenant_id, item_id),
  INDEX idx_sales_lines_tenant_item (tenant_id, item_id)
);

CREATE TABLE purchase_orders (
  purchase_order_id VARCHAR(30) NOT NULL,
  tenant_id VARCHAR(20) NOT NULL,
  vendor_id VARCHAR(30) NOT NULL,
  order_date DATE NOT NULL,
  status ENUM('DRAFT','APPROVED','RECEIVED','CANCELLED') NOT NULL,
  PRIMARY KEY (tenant_id, purchase_order_id),
  FOREIGN KEY (tenant_id, vendor_id) REFERENCES vendors(tenant_id, vendor_id),
  INDEX idx_purchase_tenant_date (tenant_id, order_date)
);

CREATE TABLE purchase_order_lines (
  purchase_line_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  tenant_id VARCHAR(20) NOT NULL,
  purchase_order_id VARCHAR(30) NOT NULL,
  item_id VARCHAR(30) NOT NULL,
  quantity DECIMAL(14,2) NOT NULL,
  unit_price DECIMAL(14,2) NOT NULL,
  FOREIGN KEY (tenant_id, purchase_order_id) REFERENCES purchase_orders(tenant_id, purchase_order_id),
  FOREIGN KEY (tenant_id, item_id) REFERENCES items(tenant_id, item_id),
  INDEX idx_purchase_lines_tenant_item (tenant_id, item_id)
);

CREATE TABLE inventory (
  tenant_id VARCHAR(20) NOT NULL,
  item_id VARCHAR(30) NOT NULL,
  warehouse_name VARCHAR(100) NOT NULL,
  available_quantity DECIMAL(14,2) NOT NULL,
  PRIMARY KEY (tenant_id, item_id, warehouse_name),
  FOREIGN KEY (tenant_id, item_id) REFERENCES items(tenant_id, item_id)
);
