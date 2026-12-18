"""
Kettle & Co.: the daily pipeline on Amazon MWAA.

1. wait_for_file: wait for today's orders in s3://<bucket>/unclean/
2. clean_orders:  clean them and save them to s3://<bucket>/clean/
3. send_email:    email the owner today's sales per outlet
"""

import io

import pandas as pd
import pendulum
from airflow.providers.amazon.aws.hooks.s3 import S3Hook
from airflow.providers.amazon.aws.sensors.s3 import S3KeySensor
from airflow.providers.smtp.operators.smtp import EmailOperator
from airflow.sdk import dag, task

BUCKET = "test-bucket-132251880833-us-east-1-an"
OWNER = "ms.chaiwal.baroda@gmail.com"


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
        df = pd.read_csv(io.StringIO(s3.read_key(f"unclean/orders_{ds}.csv", BUCKET)))

        df = df.dropna()            # rows with missing values
        df = df.drop_duplicates()   # orders entered twice
        df = df[df["qty"] > 0]      # negative quantities

        s3.load_string(df.to_csv(index=False), f"clean/orders_{ds}.csv", BUCKET, replace=True)

        # Sales per outlet, as a table for the email
        return df.groupby("outlet")["amount"].sum().to_frame("sales").to_html()

    # 3. Email the table to the owner, through Gmail (the smtp_default connection)
    send_email = EmailOperator(
        task_id="send_email",
        to=OWNER,
        subject="Kettle & Co. sales for {{ ds }}",
        html_content="{{ ti.xcom_pull(task_ids='clean_orders') }}",
    )

    wait_for_file >> clean_orders() >> send_email


kettle_and_co()
