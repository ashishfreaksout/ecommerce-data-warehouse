FROM apache/airflow:2.9.3-python3.11

COPY airflow/requirements.txt /tmp/airflow-requirements.txt

USER root

RUN python -m venv /opt/airflow/pipeline_venv \
    && chown -R airflow:0 /opt/airflow/pipeline_venv

USER airflow

RUN /opt/airflow/pipeline_venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/airflow/pipeline_venv/bin/pip install --no-cache-dir -r /tmp/airflow-requirements.txt
