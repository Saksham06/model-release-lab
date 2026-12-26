# Model release lab · would a broken scan feed reach a new model?

A document team wants to change its digit classifier without mistaking scanner failure for model degradation. This exercise uses [scikit-learn's public handwritten digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) as a proxy for single-character inputs. It cannot establish accuracy on invoices.

## Release policy

Train two logistic classifiers on identical data and log them in a temporary MLflow experiment. Register the candidate. Assign the shadow alias only if validation accuracy is within 0.5 percentage points of baseline or better and the largest per-pixel KS statistic stays below 0.20. Reload the alias and score the untouched holdout. A second test replaces inputs with zeros and must block.

The thresholds illustrate a policy decision. Estimate appropriate limits from historical runs before using them in a real system. A SQLite registry is deliberately ephemeral. No production alias is changed.

## Deployment examples

The optional [Airflow DAG](pipeline.py) invokes the experiment image using an existing Kubernetes cluster. [Terraform](main.tf) defines an alternative scheduled job in a pre-existing namespace. Use one scheduler only. Both require a published image and externally configured infrastructure. No AWS resources are provisioned. CI exercises MLflow locally without cluster credentials.

## Reproduce

From this repository, run the same container check as [GitHub Actions](https://github.com/Saksham06/model-release-lab/actions). Docker Compose downloads dependencies on first use.

~~~sh
docker compose up --build --abort-on-container-exit --exit-code-from lab
docker compose down -v
~~~

The lab runs [tests](test_lab.py) before the [experiment](run.py). The final JSON in the log records the result. Removing volumes clears only the disposable Compose project state.
