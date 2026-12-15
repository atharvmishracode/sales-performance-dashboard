-- ============================================================================
-- Project No. 1: Sales Performance Dashboard — Oracle SQL Star Schema & Views
-- ABES Engineering College | B.Tech 2nd Year Data Analyst Project
-- ============================================================================

-- 1. DIMENSION TABLES
CREATE TABLE DIM_REGION (
    region_id   NUMBER PRIMARY KEY,
    region_name VARCHAR2(50) UNIQUE NOT NULL
);

CREATE TABLE DIM_CUSTOMER (
    customer_id VARCHAR2(20) PRIMARY KEY,
    segment     VARCHAR2(30) NOT NULL
);

CREATE TABLE DIM_PRODUCT (
    product_id   VARCHAR2(20) PRIMARY KEY,
    product_name VARCHAR2(120) NOT NULL,
    category     VARCHAR2(50) NOT NULL,
    sub_category VARCHAR2(50) NOT NULL
);

CREATE TABLE DIM_DATE (
    date_key        DATE PRIMARY KEY,
    order_year      NUMBER(4) NOT NULL,
    order_quarter   VARCHAR2(2) NOT NULL,
    order_month_num NUMBER(2) NOT NULL,
    order_month     VARCHAR2(3) NOT NULL
);

-- 2. FACT TABLE
CREATE TABLE FACT_SALES (
    order_id      VARCHAR2(30) PRIMARY KEY,
    date_key      DATE NOT NULL REFERENCES DIM_DATE(date_key),
    customer_id   VARCHAR2(20) NOT NULL REFERENCES DIM_CUSTOMER(customer_id),
    product_id    VARCHAR2(20) NOT NULL REFERENCES DIM_PRODUCT(product_id),
    region_id     NUMBER NOT NULL REFERENCES DIM_REGION(region_id),
    quantity      NUMBER(10) CHECK (quantity > 0),
    discount      NUMBER(5,4) DEFAULT 0,
    sales_amount  NUMBER(14,2) CHECK (sales_amount > 0),
    profit_amount NUMBER(14,2)
);

-- 3. RECONCILIATION VIEW
CREATE OR REPLACE VIEW VW_RECONCILIATION_SUMMARY AS
SELECT
    COUNT(*) AS row_count,
    ROUND(SUM(sales_amount), 2) AS total_sales_inr,
    ROUND(SUM(profit_amount), 2) AS total_profit_inr,
    SUM(quantity) AS total_units,
    ROUND(SUM(profit_amount) * 100 / SUM(sales_amount), 2) AS profit_margin_pct
FROM FACT_SALES;

-- 4. TOP 10 PRODUCTS USING RANK() WINDOW FUNCTION
CREATE OR REPLACE VIEW VW_TOP_10_PRODUCTS AS
SELECT * FROM (
    SELECT
        RANK() OVER (ORDER BY SUM(f.sales_amount) DESC) AS sales_rank,
        p.product_name,
        p.category,
        SUM(f.quantity) AS units_sold,
        ROUND(SUM(f.sales_amount), 2) AS total_sales,
        ROUND(SUM(f.profit_amount), 2) AS total_profit,
        ROUND(SUM(f.profit_amount) * 100 / SUM(f.sales_amount), 2) AS margin_pct
    FROM FACT_SALES f
    JOIN DIM_PRODUCT p ON f.product_id = p.product_id
    GROUP BY p.product_id, p.product_name, p.category
)
WHERE sales_rank <= 10;

-- 5. MONTHLY TREND WITH RUNNING TOTAL & MOM GROWTH (WINDOW FUNCTIONS)
CREATE OR REPLACE VIEW VW_MONTHLY_TREND AS
WITH monthly_agg AS (
    SELECT
        d.order_month_num,
        d.order_month,
        COUNT(f.order_id) AS orders,
        ROUND(SUM(f.sales_amount), 2) AS monthly_sales,
        ROUND(SUM(f.profit_amount), 2) AS monthly_profit
    FROM FACT_SALES f
    JOIN DIM_DATE d ON f.date_key = d.date_key
    GROUP BY d.order_month_num, d.order_month
)
SELECT
    order_month,
    orders,
    monthly_sales,
    monthly_profit,
    SUM(monthly_sales) OVER (ORDER BY order_month_num) AS cumulative_sales,
    ROUND((monthly_sales - LAG(monthly_sales) OVER (ORDER BY order_month_num)) * 100
          / LAG(monthly_sales) OVER (ORDER BY order_month_num), 2) AS mom_growth_pct
FROM monthly_agg
ORDER BY order_month_num;

-- 6. REGION SLICER VERIFICATION QUERY (TEST CASE 4)
SELECT
    p.category,
    COUNT(f.order_id) AS orders,
    ROUND(SUM(f.sales_amount), 2) AS west_sales,
    ROUND(SUM(f.profit_amount), 2) AS west_profit
FROM FACT_SALES f
JOIN DIM_REGION r ON f.region_id = r.region_id
JOIN DIM_PRODUCT p ON f.product_id = p.product_id
WHERE r.region_name = 'West'
GROUP BY p.category
ORDER BY west_sales DESC;
