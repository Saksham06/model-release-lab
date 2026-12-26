"""Optional Airflow 3 DAG with the CNCF Kubernetes provider installed."""
from datetime import datetime, timezone
from airflow.sdk import DAG
from airflow.providers.cncf.kubernetes.operators.pod import KubernetesPodOperator

with DAG("document_shadow", start_date=datetime(2025, 1, 1, tzinfo=timezone.utc),
         schedule=None, catchup=False, max_active_runs=1) as dag:
    KubernetesPodOperator(task_id="evaluate", name="shadow-check",
                          namespace="{{ var.value.lab_namespace }}",
                          image="{{ var.value.lab_image_digest }}",
                          get_logs=True, on_finish_action="delete_pod")
