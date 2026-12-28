-- Look at the mess before cleaning it. Run one query at a time.

-- 1. How many rows per file? ("$path" is the S3 file each row came from)
SELECT "$path" AS file, count(*) AS row_count
FROM gadgetgali.raw_orders GROUP BY 1 ORDER BY 1;

-- 2. Which orders appear twice?
SELECT order_id, count(*) AS copies
FROM gadgetgali.raw_orders GROUP BY order_id HAVING count(*) > 1;

-- 3. Which rows have a bad quantity or an unknown product?
SELECT o.*
FROM gadgetgali.raw_orders o
LEFT JOIN gadgetgali.raw_products p ON o.product_id = p.product_id
WHERE o.quantity IS NULL OR o.quantity <= 0 OR p.product_id IS NULL;

-- 4. How many ways is each city spelled?
SELECT DISTINCT '[' || city || ']' AS city FROM gadgetgali.raw_customers ORDER BY 1;
