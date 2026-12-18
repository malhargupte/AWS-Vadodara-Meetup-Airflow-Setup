"""
Kettle & Co.: the daily pipeline on Amazon MWAA.

1. wait_for_file: wait for today's orders in s3://<bucket>/unclean/
2. clean_orders:  clean them and save them to s3://<bucket>/clean/
3. send_email:    email the owner today's sales per outlet
"""

import csv
import io

import pendulum
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.providers.smtp.operators.smtp import EmailOperator
from airflow.sdk import dag, task

BUCKET = "your-data-bucket"      # the bucket with unclean/ and clean/
OWNER = "owner@example.com"     # who gets the daily email


@dag(
    schedule="30 23 * * *",  # 11:30 PM, every night
    start_date=pendulum.datetime(2026, 12, 1, tz="Asia/Kolkata"),
    catchup=False,
    doc_md=__doc__,
)
def kettle_and_co():

    # 1. Wait for today's file, e.g. unclean/orders_2026-12-19.csv
    wait_for_file = S3KeySensor(
        task_id="wait_for_file",
        bucket_name=BUCKET,
        bucket_key="unclean/orders_{{ ds }}.csv",
        deferrable=True,  # waits on the triggerer, not on a worker
    )

    # 2. Clean it and save it to clean/
    @task
    def clean_orders(ds=None):
        s3 = S3Hook()
        text = s3.read_key(f"unclean/orders_{ds}.csv", BUCKET)

        clean = []
        for row in csv.DictReader(io.StringIO(text)):
            if "" in row.values():      # rows with missing values
                continue
            if int(row["qty"]) <= 0:    # negative quantities
                continue
            if row in clean:            # orders entered twice
                continue
            clean.append(row)

        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=clean[0].keys())
        writer.writeheader()
        writer.writerows(clean)
        s3.load_string(out.getvalue(), f"clean/orders_{ds}.csv", BUCKET, replace=True)

        # Sales per outlet, as a table for the email
        sales = {}
        for row in clean:
            sales[row["outlet"]] = sales.get(row["outlet"], 0) + int(row["amount"])
        rows = "".join(f"<tr><td>{outlet}</td><td>₹{total:,}</td></tr>" for outlet, total in sales.items())
        return f"<table border='1'><tr><th>Outlet</th><th>Sales</th></tr>{rows}</table>"

    # 3. Email the table to the owner, through Gmail (the smtp_default connection)
    send_email = EmailOperator(
        task_id="send_email",
        to=OWNER,
        subject="Kettle & Co. sales for {{ ds }}",
        html_content="{{ ti.xcom_pull(task_ids='clean_orders') }}",
    )

    wait_for_file >> clean_orders() >> send_email


kettle_and_co()
