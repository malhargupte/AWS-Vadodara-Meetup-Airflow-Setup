<p align="center">
  <img src="assets/banner.png" alt="Airflow on your laptop: Apache Airflow 3, Docker Desktop, Windows" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Apache%20Airflow-3.4.1-017CEE?logo=apacheairflow&logoColor=white" alt="Apache Airflow 3.4.1">
  <img src="https://img.shields.io/badge/Docker-Desktop-2496ED?logo=docker&logoColor=white" alt="Docker Desktop">
  <img src="https://img.shields.io/badge/Windows-WSL%202-0078D4" alt="Windows with WSL 2">
  <img src="https://img.shields.io/badge/PostgreSQL-metadata%20DB-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Redis-queue-FF4438?logo=redis&logoColor=white" alt="Redis">
  <img src="https://img.shields.io/badge/Python-uv-3776AB?logo=python&logoColor=white" alt="Python with uv">
</p>

<p align="center">
  <b>Everything from the talk <i>“Airflow: Connecting the Pieces of a Data Pipeline”</i></b><br>
  AWS User Group Vadodara · 19 Dec 2026 · Pardy Panda Studios
</p>

---

## 📖 Contents

- [What's inside](#-whats-inside)
- [How the pieces fit](#-how-the-pieces-fit)
- [The demo DAG](#-the-demo-dag)
- [Setup on Windows](#-setup-on-windows)
- [Everyday commands](#-everyday-commands)
- [Troubleshooting](#-troubleshooting)
- [Credits](#-credits)

---

## 🧩 What's inside

A full Airflow 3 setup that runs on your own Windows laptop, plus all the code from the live demo.

| Component | What it does | Runs as |
|---|---|---|
| 🚪 **API server** | The UI and REST API: the front door to Airflow | `airflow-apiserver` |
| 🧠 **Scheduler** | Decides what runs, and when | `airflow-scheduler` |
| 📄 **DAG processor** | Reads your DAG files | `airflow-dag-processor` |
| 🛠️ **Workers** | Actually run your tasks (Celery) | `airflow-worker` |
| ⏰ **Triggerer** | Waits on slow things, so workers don't have to | `airflow-triggerer` |
| 🐘 **PostgreSQL** | Airflow's memory: the metadata database | `postgres` |
| 📬 **Redis** | The queue between the scheduler and the workers | `redis` |

Every component runs in its own Docker container.

---

## 🏗️ How the pieces fit

```mermaid
flowchart LR
    you([👤 You]) -->|UI · REST API| api[🚪 API server]
    dags[/📁 dags folder/] --> proc[📄 DAG processor]
    proc --> db[(🐘 PostgreSQL<br/>metadata DB)]
    api <--> db
    sched[🧠 Scheduler<br/>+ Executor] <--> db
    sched -->|ready tasks| q[[📬 Redis queue]]
    q --> w[🛠️ Celery workers]
    w -->|task status| api
    trig[⏰ Triggerer] <--> db
```

> [!NOTE]
> In Airflow 3, workers never talk to the database directly. They report back through the API server.

---

## ☕ The demo DAG

The talk follows **Kettle & Co.**, a fictional chai brand with six outlets across Vadodara, and its nightly sales report:

```mermaid
flowchart LR
    extract --> clean
    clean --> load
    clean --> check_totals
    load --> send
    check_totals --> send
```

It runs every night at 11:30 PM (`schedule="30 23 * * *"`), and Ms Chaiwali gets her report by 7 AM.

---

## 🚀 Setup on Windows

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

🎉 You're in. Drop a DAG file into the `dags` folder and it shows up in the UI on its own.

---

## ⌨️ Everyday commands

| What you want | Command |
|---|---|
| Start everything | `docker compose up -d` |
| See what's running | `docker compose ps` |
| Follow the logs | `docker compose logs -f` |
| Stop everything | `docker compose down` |
| Stop and wipe all data | `docker compose down -v` |

> [!WARNING]
> `docker compose down -v` deletes the metadata database, so all your DAG run history is gone.

---

## 🩹 Troubleshooting

<details>
<summary><b>Port 8080 is already in use</b></summary>

Something else on your machine is using port 8080. In `docker-compose.yaml`, find the API server's `ports` and change the left-hand number, for example `"8081:8080"`. Then open http://localhost:8081.

</details>

<details>
<summary><b>Port 5432 is already in use</b></summary>

You probably have PostgreSQL installed locally. Change the mapping you added in step 3 to `"5433:5432"` and connect on port 5433.

</details>

<details>
<summary><b>Containers keep restarting or the UI never loads</b></summary>

Airflow needs memory. In Docker Desktop, make sure it has at least **4 GB** available, then run `docker compose down` and `docker compose up -d` again.

</details>

---

## 🙌 Credits

Built for the **AWS User Group Vadodara** meetup, 19 Dec 2026, at Pardy Panda Studios.

Based on the official [Running Airflow in Docker](https://airflow.apache.org/docs/apache-airflow/stable/howto/docker-compose/index.html) guide.

<sub>Apache Airflow, Airflow and the Airflow logo are trademarks of the Apache Software Foundation. This is a community project and is not affiliated with or endorsed by the ASF.</sub>
