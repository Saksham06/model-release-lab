"""Is the challenger safe to advance to shadow evaluation?"""
import json
import tempfile
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from scipy.stats import ks_2samp

def drift(a, b):
    return float(max(ks_2samp(x, y).statistic for x, y in zip(a.T, b.T)))


def gate(baseline, challenger, shift):
    if not all(np.isfinite([baseline, challenger, shift])):
        return "block"
    return "shadow" if challenger >= baseline-.005 and shift < .20 else "block"


def main():
    import mlflow
    import mlflow.sklearn
    from mlflow import MlflowClient
    x, y = load_digits(return_X_y=True)
    train_x, hold_x, train_y, hold_y = train_test_split(x, y, stratify=y, test_size=.3, random_state=7)
    training, valid, labels, validation = train_test_split(train_x, train_y, stratify=train_y,
                                                           test_size=.25, random_state=7)
    with tempfile.TemporaryDirectory() as root:
        mlflow.set_tracking_uri("sqlite:///"+root+"/tracking.db")
        eid = mlflow.create_experiment("document-digits", artifact_location="file://"+root+"/artifacts")
        scores = {}
        for name, c in [("baseline", .001), ("challenger", .1)]:
            with mlflow.start_run(experiment_id=eid, run_name=name):
                model = LogisticRegression(C=c, max_iter=1500).fit(training, labels)
                scores[name] = float(accuracy_score(validation, model.predict(valid)))
                mlflow.log_param("C", c)
                mlflow.log_metric("validation_accuracy", scores[name])
                info = mlflow.sklearn.log_model(model, name="digits", input_example=training[:3])
        client = MlflowClient()
        version = mlflow.register_model(info.model_uri, "document-digits")
        clean = drift(training, valid)
        damaged = drift(training, np.zeros_like(valid))
        result = gate(scores["baseline"], scores["challenger"], clean)
        stress = gate(scores["baseline"], scores["challenger"], damaged)
        if stress != "block":
            raise RuntimeError("Broken scanner data passed")
        if result == "shadow":
            client.set_registered_model_alias("document-digits", "shadow", version.version)
            candidate = mlflow.sklearn.load_model("models:/document-digits@shadow")
            scores["shadow_holdout"] = float(accuracy_score(hold_y, candidate.predict(hold_x)))
        return {"accuracy": scores, "max_ks": clean, "broken_scanner_ks": damaged,
                "decision": result, "stress": stress, "registered_version": version.version}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False, default=str))
