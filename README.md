<p align="center">
  <img src="banner.png" alt="Airflow on your laptop, from the AWS User Group Vadodara talk" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Apache%20Airflow-3.4.1-017CEE?logo=apacheairflow&logoColor=white" alt="Apache Airflow 3.4.1">
  <img src="https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Windows-WSL%202-0078D4" alt="Windows with WSL 2">
</p>

<p align="center">
  Set up Apache Airflow locally on Windows, the way we did it in the talk<br>
  <b><i>“Airflow: Connecting the Pieces of a Data Pipeline”</i></b> · AWS User Group Vadodara · 19 Dec 2026
</p>

## What's inside

| File | What it does |
|---|---|
| [`make_chai.py`](make_chai.py) | Your first DAG: four tasks that make a cup of chai |
| [`broken_dag.py`](broken_dag.py) | Fails on purpose, to show why tasks need XCom to share data |
| [`mwaa/`](mwaa/) | Kettle & Co.'s nightly sales pipeline on Amazon MWAA, with setup steps |

---

## Setup on Windows

### 1. Install the prerequisites

- [WSL 2](https://learn.microsoft.com/windows/wsl/install)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), with the WSL 2 backend turned on

### 2. Download the Docker Compose file

In PowerShell, from the repo folder:

```powershell
curl.exe -LfO https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml
```

> [!TIP]
> Use `curl.exe`, not `curl`. In PowerShell, `curl` is a shortcut to a different command.

### 3. Edit `docker-compose.yaml`

**Expose PostgreSQL to your machine.** Under the `postgres` service, add:

```yaml
    ports:
      - "5432:5432"
```

**Turn off the example DAGs.** In the shared environment section, change:

```yaml
    AIRFLOW__CORE__LOAD_EXAMPLES: 'true'
```

to

```yaml
    AIRFLOW__CORE__LOAD_EXAMPLES: 'false'
```

### 4. Set up a Python environment with uv

This is only for writing DAGs in your editor (autocomplete, imports). Airflow itself runs in Docker.

```powershell
pip install uv
uv init
uv sync
.venv\Scripts\activate
uv add apache-airflow
```

### 5. Create a `.env` file

In the top-level folder, next to `docker-compose.yaml`:

```
AIRFLOW_UID=50000
```

### 6. Start Airflow

```powershell
docker compose up -d
```

> [!NOTE]
> The first run takes a few minutes while the images download and the database is set up.

### 7. Open the UI

Go to **http://localhost:8080** and log in with:

| Username | Password |
|---|---|
| `airflow` | `airflow` |

---

<sub>Apache Airflow, Airflow and the Airflow logo are trademarks of the Apache Software Foundation. This is a community project and is not affiliated with or endorsed by the ASF.</sub>
