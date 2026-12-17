from datetime import datetime

# dag and task are all we need to write a DAG
from airflow.sdk import dag, task


# @dag turns this function into a DAG
@dag(
    dag_id="make_chai",                # the name you see in the Airflow UI
    schedule="@daily",                 # run once a day
    start_date=datetime(2026, 12, 1),  # the first day it can run
    catchup=False,                     # don't run the days missed since start_date
    tags=["kettle", "hello"],          # labels to find it in the UI
)
def make_chai():

    # Each @task is one step of the DAG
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

    # The order: boil first, then tea and ginger together, then pour
    boil_water() >> [add_tea(), add_ginger()] >> pour()


# Call the function so Airflow can find the DAG
make_chai()
