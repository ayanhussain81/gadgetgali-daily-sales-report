import csv
from datetime import date

import boto3

s3 = boto3.client("s3")
COLS = {"order_id", "customer_id", "product_id", "quantity", "unit_price", "payment_method", "order_ts"}


def lambda_handler(event, context):
    run_date = date.fromisoformat(event["run_date"])          # stops here if it is not a real date
    key = f"raw/data/orders/orders_{run_date}.csv"
    try:
        text = s3.get_object(Bucket=event["bucket"], Key=key)["Body"].read().decode("utf-8")
    except s3.exceptions.NoSuchKey:
        return {"ok": False, "reason": f"File not found: {key}"}

    rows = list(csv.DictReader(text.splitlines()))
    if not rows:
        return {"ok": False, "reason": f"File is empty: {key}"}
    missing = sorted(COLS - set(rows[0]))
    if missing:
        return {"ok": False, "reason": f"Missing columns {missing} in {key}"}

    print(f"OK {key}: {len(rows)} rows")
    return {"ok": True, "reason": ""}
