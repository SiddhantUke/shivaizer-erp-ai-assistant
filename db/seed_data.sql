-- Synthetic data only. Password hashes below are placeholders, NOT usable passwords.
-- Candidate must implement a secure password hashing/authentication mechanism and
-- document how demo accounts are provisioned. Do not use these placeholder hashes
-- as real credentials.
USE shivaizer_ai_test;

INSERT INTO tenants (tenant_id, tenant_name) VALUES
('T001','Alpha Manufacturing'),
('T002','Beta Manufacturing');

INSERT INTO app_users (user_id, username, password_hash, tenant_id, role_name) VALUES
('U001','admin_a','REPLACE_WITH_BCRYPT_HASH','T001','ADMIN'),
('U002','sales_a','REPLACE_WITH_BCRYPT_HASH','T001','SALES'),
('U003','purchase_a','REPLACE_WITH_BCRYPT_HASH','T001','PURCHASE'),
('U004','manager_a','REPLACE_WITH_BCRYPT_HASH','T001','MANAGEMENT'),
('U005','admin_b','REPLACE_WITH_BCRYPT_HASH','T002','ADMIN'),
('U006','sales_b','REPLACE_WITH_BCRYPT_HASH','T002','SALES');

INSERT INTO items (tenant_id,item_id,item_name,category,unit,reorder_level) VALUES
('T001','I001','MS Steel Sheet','Steel','Sheet',100),
('T001','I002','Industrial Bolt M10','Fasteners','Nos',200),
('T001','I003','Copper Wire','Electrical','Roll',50),
('T002','I001','MS Steel Sheet','Steel','Sheet',100),
('T002','I004','Aluminium Rod','Metal','Nos',75);

INSERT INTO customers (tenant_id,customer_id,customer_name,city) VALUES
('T001','C001','Northstar Fabrication','Delhi'),
('T001','C002','Prime Industrial Works','Noida'),
('T001','C003','Metro Engineering','Gurugram'),
('T002','C001','Beta Auto Components','Faridabad');

INSERT INTO vendors (tenant_id,vendor_id,vendor_name,city,supplied_categories,approved) VALUES
('T001','V001','Delhi Steel Traders','Delhi','Steel, Metal',TRUE),
('T001','V002','NCR Industrial Supply','Noida','Fasteners, Industrial',TRUE),
('T001','V003','Copperline Distributors','Gurugram','Electrical, Copper',TRUE),
('T001','V004','Unverified Metals','Delhi','Steel, Metal',FALSE),
('T002','V001','Beta Metals','Faridabad','Steel, Metal',TRUE);

INSERT INTO sales_orders (sales_order_id,tenant_id,customer_id,order_date,status) VALUES
('SO-001','T001','C001','2026-07-05','SHIPPED'),
('SO-002','T001','C002','2026-08-12','CONFIRMED'),
('SO-003','T001','C003','2026-09-18','SHIPPED'),
('SO-004','T002','C001','2026-09-20','SHIPPED'),
('SO-005','T001','C001','2026-10-02','SHIPPED'),
('SO-006','T001','C002','2026-10-08','CANCELLED');

INSERT INTO sales_order_lines (tenant_id,sales_order_id,item_id,quantity,unit_price,unit_cost) VALUES
('T001','SO-001','I001',10,5000,4000),
('T001','SO-001','I002',100,20,12),
('T001','SO-002','I001',4,5100,4050),
('T001','SO-003','I003',5,2000,1500),
('T002','SO-004','I001',20,4800,3900),
('T001','SO-005','I002',200,22,12),
('T001','SO-006','I003',10,2100,1550);

INSERT INTO purchase_orders (purchase_order_id,tenant_id,vendor_id,order_date,status) VALUES
('PO-001','T001','V001','2026-07-08','RECEIVED'),
('PO-002','T001','V002','2026-08-15','APPROVED'),
('PO-003','T002','V001','2026-09-10','RECEIVED'),
('PO-004','T001','V003','2026-09-21','RECEIVED'),
('PO-005','T001','V004','2026-10-03','DRAFT');

INSERT INTO purchase_order_lines (tenant_id,purchase_order_id,item_id,quantity,unit_price) VALUES
('T001','PO-001','I001',50,4000),
('T001','PO-002','I002',300,12),
('T002','PO-003','I001',100,3900),
('T001','PO-004','I003',20,1450),
('T001','PO-005','I001',25,3950);

INSERT INTO inventory (tenant_id,item_id,warehouse_name,available_quantity) VALUES
('T001','I001','Delhi Warehouse',40),
('T001','I002','Delhi Warehouse',500),
('T001','I003','Noida Warehouse',25),
('T002','I001','Faridabad Warehouse',900),
('T002','I004','Faridabad Warehouse',30);
