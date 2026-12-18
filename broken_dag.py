from airflow.sdk import dag, task

kettle = []


@dag(
    schedule=None,
    dag_id="broken_dag"
)
def make_chai_broken():

    @task
    def boil_water():
        kettle.append("hot water")

    @task
    def add_tea():
        print(kettle[0] + " + tea leaves")   # IndexError: the kettle is empty here

    boil_water() >> add_tea()


make_chai_broken()
