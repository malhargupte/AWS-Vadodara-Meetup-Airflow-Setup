# Airflow on your laptop

Everything from the talk **"Airflow: Connecting the Pieces of a Data Pipeline"** (AWS User Group Vadodara, 19 Dec 2026), so you can run it yourself on Windows.

## What's inside

- A Docker Compose setup that runs every Airflow 3 component locally: API server (the UI), scheduler, DAG processor, Celery workers, triggerer, PostgreSQL as the metadata database, and Redis as the queue
- The Kettle & Co. nightly report DAG: extract → clean → load + check_totals → send
- Step-by-step setup for Windows with Docker Desktop

## Setup (Windows)

### 1. Install the prerequisites

- [WSL 2](https://learn.microsoft.com/windows/wsl/install)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), with the WSL 2 backend turned on

### 2. Download the Docker Compose file

In PowerShell, from the repo folder:

```powershell
curl.exe -LfO https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml
```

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

The first run takes a few minutes while images download and the database is set up.

### 7. Open the UI

Go to **http://localhost:8080** and log in with:

- Username: `airflow`
- Password: `airflow`
