import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


def clean(orders, products, customers):
    """Returns (good rows, rejected rows)."""
    products = products.select("product_id", "product_name", "category")
    customers = customers.select("customer_id", F.initcap(F.trim("city")).alias("city"))

    checked = (
        orders.dropDuplicates(["order_id"])                               # 1 remove repeated orders
        .withColumn("quantity", F.col("quantity").cast("int"))
        .join(products, "product_id", "left")                             # 2 add product details
        .join(customers, "customer_id", "left")                           # 3 add customer city
        .withColumn(                                                      # 4 label the bad rows
            "reject_reason",
            F.when(F.col("quantity").isNull(), "quantity missing")
            .when(F.col("quantity") <= 0, "quantity not positive")
            .when(F.col("product_name").isNull(), "unknown product"),
        )
    )
    good = checked.where("reject_reason IS NULL").select(                 # 5 fix types, add total
        "order_id", "customer_id", "city", "product_name", "category", "quantity",
        F.col("unit_price").cast("int").alias("unit_price"),
        (F.col("quantity") * F.col("unit_price").cast("int")).cast("bigint").alias("total"),
        "payment_method",
        F.to_timestamp("order_ts").alias("order_ts"),
    )
    return good, checked.where("reject_reason IS NOT NULL")


if __name__ == "__main__":
    from awsglue.utils import getResolvedOptions

    args = getResolvedOptions(sys.argv, ["bucket", "run_date"])
    lake, day = f"s3://{args['bucket']}", args["run_date"]
    spark = SparkSession.builder.getOrCreate()
    read = lambda path: spark.read.option("header", True).csv(f"{lake}/raw/{path}")

    good, rejected = clean(read(f"data/orders/orders_{day}.csv"), read("data/products/"), read("data/customers/"))

    # overwrite = running the same day twice replaces that day, it never doubles it
    good.coalesce(1).write.mode("overwrite").parquet(f"{lake}/curated/orders/order_date={day}/")
    rejected.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{lake}/rejected/orders/order_date={day}/")
    print(f"{day}: {good.count()} good rows, {rejected.count()} rejected rows")
