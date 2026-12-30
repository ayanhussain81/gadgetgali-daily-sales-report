# GadgetGali Daily Sales Report

An AWS batch pipeline that checks, cleans and reports on a shop's daily orders, without managing a server. GadgetGali is a fictional online shop.

## Pipeline

```
EventBridge Scheduler (11 pm Asia/Karachi)
  -> Step Functions
       -> Lambda     check the file
       -> Glue job   clean: raw/ -> curated/ and rejected/
       -> Athena     add partition, run report
       -> DynamoDB   log the run
       -> SNS        email the report
```

If the check, cleaning or report fails, the run is logged as `FAILED` and an alert is emailed.

## Repository

| Path | Contents |
|---|---|
| `data/` | Sample orders, customers, products, a broken file and expected results |
| `lambda/` | File check and its offline test |
| `glue/` | PySpark cleaning job |
| `step_functions/` | State machine definition |
| `sql/` | Curated table DDL and raw data exploration |
| `iam/` | Role policies |
| `GadgetGali-Case-Study.pptx` | Case study slides |

## Setup

Use one AWS region throughout. Replace `<you>`, `<region>` and `<account-id>` in the files.

1. Create an AWS budget.
2. Create the bucket `gadgetgali-lake-<you>` and upload `data/orders`, `data/customers` and `data/products` under `raw/data/`.
3. Create the IAM roles for Lambda, Glue and Step Functions from `iam/`.
4. Run a Glue crawler on `raw/data/` with table prefix `raw_` (database `gadgetgali`), explore with `sql/02_explore_raw.sql`, then run `sql/01_create_table.sql`.
5. Create the Lambda function `gadgetgali-check-file` and the Glue job `gadgetgali-clean-orders` (2 workers).
6. Create the DynamoDB table `gadgetgali-pipeline-runs` (partition key `run_date`, sort key `started_at`, both String).
7. Create the SNS topic `gadgetgali-daily-report` and confirm your email subscription.
8. Create the state machine from `step_functions/pipeline.json`.
9. Schedule it in EventBridge Scheduler with cron `0 23 * * ? *` and input `{"run_date": "<aws.scheduler.scheduled-time>"}`.

## Run

Start the state machine with:

```json
{ "run_date": "2026-12-01" }
```

Sample data covers 2026-12-01 to 2026-12-07. Compare results with `data/expected_results.csv`.

To test the failure path, upload `data/bad_file/orders_2026-12-08.csv` to `raw/data/orders/`, run that date, then delete it.

## Test

```
python lambda/test_check_file.py
```
