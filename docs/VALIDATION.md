# Validation scope

The package was checked offline with Python AST parsing, static YAML loading (substituting two Helm expressions), JSON parsing, bash -n, Compose and Kubernetes workload matching, selector and port checks and FastAPI tests with a temporary SQLite database. The checks do not evaluate Kubernetes schemas or Terraform providers.

To reproduce in a fresh Python 3.12 virtual environment run the following from the root.

~~~bash
python -m pip install -r api/requirements.txt PyYAML
python -m unittest discover -s tests -v
python scripts/check.py
~~~

Run docker compose config --quiet after generating .env. Do not print expanded configuration to shared logs. Follow README for the separate full integration smoke test.

The React build, Docker images, real PostgreSQL/Redis/RabbitMQ, Terraform validation and plans, Jenkins, cloud resources, Helm rendering, Kustomize, Kubernetes controllers, security integrations, rollback and restore were not exercised in the packaging environment. No external scans or AWS operations were run. Dependencies are obtained online at build time. Version pins and add-on values require checking against your environment. The YAML lab files are examples with prerequisites, not an unattended deployment.
