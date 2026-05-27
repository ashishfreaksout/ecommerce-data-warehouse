from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator


PROJECT_DIR = "/opt/airflow/project"
DBT_DIR = f"{PROJECT_DIR}/dbt_ecommerce"
PYTHON_BIN = "/opt/airflow/pipeline_venv/bin/python"
DBT_BIN = "/opt/airflow/pipeline_venv/bin/dbt"

PIPELINE_ENV = {
    "POSTGRES_HOST": "postgres",
    "POSTGRES_PORT": "5432",
    "POSTGRES_DB": "ecommerce_dw",
    "POSTGRES_USER": "postgres",
    "POSTGRES_PASSWORD": "postgres",
    "DBT_PROFILES_DIR": f"{PROJECT_DIR}/airflow/dbt_profiles",
}


default_args = {
    "owner": "data-engineering",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="ecommerce_data_warehouse_pipeline",
    description="Load Olist raw data, build dbt staging and mart models, then run dbt tests.",
    default_args=default_args,
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["ecommerce", "postgres", "dbt"],
) as dag:
    start_pipeline = EmptyOperator(task_id="start_pipeline")

    load_raw_data = BashOperator(
        task_id="load_raw_data",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON_BIN} ingestion/load_raw_data.py",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_staging = BashOperator(
        task_id="run_dbt_staging",
        bash_command=f"cd {DBT_DIR} && {DBT_BIN} run --select staging",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_marts = BashOperator(
        task_id="run_dbt_marts",
        bash_command=f"cd {DBT_DIR} && {DBT_BIN} run --select marts",
        env=PIPELINE_ENV,
        append_env=True,
    )

    run_dbt_tests = BashOperator(
        task_id="run_dbt_tests",
        bash_command=f"cd {DBT_DIR} && {DBT_BIN} test",
        env=PIPELINE_ENV,
        append_env=True,
    )

    end_pipeline = EmptyOperator(task_id="end_pipeline")

    (
        start_pipeline
        >> load_raw_data
        >> run_dbt_staging
        >> run_dbt_marts
        >> run_dbt_tests
        >> end_pipeline
    )
