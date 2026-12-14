# AgentOps: multi-agent MLOps pipeline

Five specialised agents prepare data, train, validate and deploy a model on Kubernetes,
with declarative promotion rules and a human approval before production.

```
raw dataset in MinIO
  -> Data agent      quality profile, cleaning plan, SHA-256 versioning
  -> Training agent  reproducible scikit-learn pipeline, MLflow, registry in MinIO
  -> QA agent        metrics, non-regression vs production, fairness, drift, behavioural tests
  -> Quality gate    rules in config/gate_rules.yaml (no LLM): reject, or rate low/high risk
  -> Human approval  web interface or GitHub "production" environment
  -> Release agent   image, canary on Kubernetes, smoke test, promote or roll back, report
```

Each agent has its own MinIO user and policy (`deploy/minio/policies/`); only the Release agent
has Kubernetes access, and it refuses to run without a recorded approval. The agents consult a
local LLM (Ollama, `qwen2.5:3b`) for their decisions; every answer is validated and replaced by a
fixed rule when invalid. The same steps also run as a classic script without LLM, for comparison.

Report: [`report/AgentOps-report.pdf`](report/AgentOps-report.pdf).

## Run it

Requirements: Python 3.13 and [uv](https://docs.astral.sh/uv/); Docker and minikube for deployment;
Ollama for the agentic mode (`ollama pull qwen2.5:3b`), optional.

```bash
uv sync
uv run pytest                       # unit and integration tests
uv run python scripts/make_batches.py

# 1. local mode: storage in ./var, no external service
uv run agentops seed                # drop the batches in the raw bucket
uv run agentops run adult/batch_1.csv --mode agentic
uv run agentops ui                  # http://127.0.0.1:8501: follow the run, approve or reject

# 2. full platform: MinIO with one user per agent, MLflow, minikube
cp .env.example .env                # then change the secrets
docker compose up -d                # MinIO :9000 (console :9001), MLflow :5001
minikube start && minikube addons enable registry
uv run agentops seed && uv run agentops ui
```

From the command line, a paused run is approved with
`uv run agentops decide <run id> --approve --by "Your name"`.

## Layout

| Path | Content |
|---|---|
| `src/agentops/agents/{data,training,qa,release}` | the agents |
| `src/agentops/gate` | quality gate engine |
| `src/agentops/orchestrator/pipeline.py` | LangGraph (agentic) and sequential (classic) orchestration |
| `src/agentops/shared` | contracts, settings, storage, registry, LLM client, run store |
| `src/agentops/ui` | web interface |
| `src/agentops/serving` | model API and Dockerfile used by the release agent |
| `config/` | `gate_rules.yaml`, `qa_config.yaml` |
| `deploy/` | Kubernetes manifests, MinIO policies |
| `experiments/compare.py` | agentic vs classic comparison |
| `report/` | LaTeX report (`tectonic report/main.tex`) |

## CI/CD

`.github/workflows/pipeline.yml`: tests on every push; on `main`, the pipeline runs up to the gate;
the release job waits for a reviewer of the `production` environment, then deploys on a kind cluster.

## Data

Adult Income (UCI, Kohavi 1996), fetched with `fairlearn.datasets.fetch_adult` into
`data/raw/adult.csv`. `scripts/make_batches.py` builds the batches used by the pipeline and the
experiments (normal, corrupted, label-biased, drifted).

## Authors

Saad Aaqil. Initial project structure, documentation and the first Data agent / backend skeleton:
hamdane1548 (see the Git history).
