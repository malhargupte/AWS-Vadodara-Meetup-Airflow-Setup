from datetime import datetime

from airflow.sdk import dag, task


@dag(
    dag_id="make_chai",
    schedule="@daily",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["kettle", "hello"],
)
def make_chai():

    @task
    def boil_water():
        print("Boiling water...")

    @task
    def add_tea():
        print("Adding tea leaves")

    @task
    def add_ginger():
        print("Adding adrak")

    @task
    def pour():
        print("Hello from Kettle & Co.! Chai is ready.")

    boil_water() >> [add_tea(), add_ginger()] >> pour()


make_chai()