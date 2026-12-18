"""
Why does add_tea fail?

kettle is a Python list. add_tea never sees the list that boil_water filled.

1. boil_water starts: Airflow starts a fresh Python process and loads this
   file from the top, so kettle = [] creates an empty list.
2. boil_water appends "hot water". That list is now ["hot water"].
3. boil_water finishes: its process ends, and the list goes with it.
4. add_tea starts: another fresh process loads this file again, so
   kettle = [] creates a new, empty list.
5. kettle[0] asks for the first item of an empty list: IndexError.

The two tasks can even run on different workers or machines.
A Python variable never travels from one task to the next.

The fix is XCom: boil_water saves the value in the metadata database,
and add_tea reads it back from there.
"""

from airflow.sdk import dag, task

kettle = []

@dag(
    schedule=None,
    dag_id="broken_dag",
    doc_md=__doc__,   # shows the note above on this DAG's page in the Airflow UI
)
def make_chai_broken():

    @task
    def boil_water():
        """Put hot water in the kettle."""
        kettle.append("hot water")

    @task
    def add_tea():
        """Add tea leaves to the water. Fails: the kettle is empty here."""
        print(kettle[0] + " + tea leaves")   # IndexError: the kettle is empty here

    boil_water() >> add_tea()

make_chai_broken()
