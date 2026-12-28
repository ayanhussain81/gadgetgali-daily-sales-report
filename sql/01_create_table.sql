CREATE EXTERNAL TABLE gadgetgali.curated_orders (
  order_id        string,
  customer_id     string,
  city            string,
  product_name    string,
  category        string,
  quantity        int,
  unit_price      int,
  total           bigint,
  payment_method  string,
  order_ts        timestamp
)
PARTITIONED BY (order_date string)
STORED AS PARQUET
LOCATION 's3://gadgetgali-lake-<you>/curated/orders/';
