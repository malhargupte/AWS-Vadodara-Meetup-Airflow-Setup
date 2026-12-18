# Kettle & Co. on Amazon MWAA

Every night, Kettle & Co.'s orders land in S3. Airflow cleans them and emails
the owner the day's sales.

```
wait_for_file  >>  clean_orders  >>  send_email
 (S3KeySensor)       (@task)         (EmailOperator)
```

1. **wait_for_file** waits for `unclean/orders_<date>.csv`. It's deferrable, so it
   waits on the triggerer, not on a worker.
2. **clean_orders** drops rows with missing values, negative quantities and
   duplicates, and saves the rest to `clean/orders_<date>.csv`.
3. **send_email** emails the owner the sales per outlet, through Gmail.

## Files

```
dags/kettle_and_co.py              the DAG
make_orders.py                     makes a day's orders file, with 3 bad rows
requirements.txt                   extra Python packages for MWAA
setup/execution-role-policy.json   lets the DAG read unclean/ and write clean/
```

## Buckets

You need two S3 buckets in the same region as the environment:

- **The MWAA bucket**, with Block all public access and Bucket Versioning on.
  It holds `dags/kettle_and_co.py` and `requirements.txt`.
- **The data bucket**, with two folders: `unclean/` and `clean/`.

## Setup

1. In `dags/kettle_and_co.py`, set `BUCKET` (the data bucket) and `OWNER` (who
   gets the email). Put the same bucket name in `setup/execution-role-policy.json`.
2. Upload `dags/kettle_and_co.py` to `dags/` in the MWAA bucket, and
   `requirements.txt` to the top of it.
3. Create the environment in the MWAA console:
   - DAGs folder `dags/`, requirements file `requirements.txt` (latest version)
   - Networking: **Create MWAA VPC**, then its two private subnets, and
     **Public network** access for the web server
   - Class `mw1.small`, min 1 and max 2 workers
   - Execution role: create a new one
   - It takes 20 to 30 minutes.
4. Add `setup/execution-role-policy.json` as an inline policy on the execution
   role (IAM > Roles > `AmazonMWAA-<env name>-...`).
5. Make a Gmail app password: Google account > Security > 2-Step Verification >
   App passwords.
6. In the Airflow UI, Admin > Connections > `smtp_default`:
   - Host `smtp.gmail.com`, port `465`
   - Login: your Gmail address, password: the app password
   - From email: your Gmail address
   - Tick **Disable TLS** (port 465 is already encrypted with SSL)

## Run it

1. Unpause `kettle_and_co` and trigger it. `wait_for_file` goes to **deferred**.
2. `python make_orders.py`, then upload the file it makes to `unclean/` in the
   data bucket.
3. `wait_for_file` wakes up, `clean/orders_<date>.csv` appears, and the email
   arrives.

The date in the file name is in UTC, the same as the DAG's `{{ ds }}`.

## Things that tripped me up

- **"Must be between 1 and 0" for max workers.** The account's *Workers per
  environment* quota was 0. Check it in Service Quotas > Amazon MWAA, and request
  an increase if needed.
- **requirements.txt didn't install.** Uploading it isn't enough: Edit the
  environment, pick the file's latest version, save, and wait for the update to
  finish.
- **Wrong constraints.** Don't pin a `--constraint` line for a different Airflow
  version. Leave it out and MWAA adds the right one.
- **`STARTTLS extension not supported`.** Tick Disable TLS on the SMTP
  connection when you use port 465.
- **`You should provide from_email`.** Fill in From email on the connection.

## After you're done

Delete the MWAA environment, then the VPC CloudFormation stack it created. Both
bill by the hour, even when idle.
