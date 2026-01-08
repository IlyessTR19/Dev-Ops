.PHONY: all help install venv run tests lint build push cluster tekton clustertasks db dbrm

# Cross-platform defaults (Windows_NT vs *nix)
OS := $(shell uname 2>/dev/null || echo Windows_NT)
VENV ?= .venv
ifeq ($(OS),Windows_NT)
	PYTHON := py -3
	VENV_BIN := $(VENV)/Scripts
	SET_DB := set DATABASE_URI=$(DB_URI) &&
else
	PYTHON := python3
	VENV_BIN := $(VENV)/bin
	SET_DB := DATABASE_URI=$(DB_URI)
endif
PIP := $(PYTHON) -m pip
NOSE := "$(VENV_BIN)/nosetests"
FLAKE := "$(VENV_BIN)/flake8"
HONCHO := "$(VENV_BIN)/honcho"
DB_URI ?= sqlite:///test.db

help: ## Display this help
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} /^[a-zA-Z_0-9-\.]+:.*?##/ { printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

all: help

venv: ## Create a Python virtual environment
	$(info Creating Python virtual environment in $(VENV)...)
	$(PYTHON) -m venv $(VENV)

install: venv ## Install Python dependencies
	$(info Installing dependencies...)
	$(PIP) install --upgrade pip wheel
	$(PIP) install -r requirements.txt

lint: install ## Run the linter
	$(info Running linting...)
	$(FLAKE) . --count --select=E9,F63,F7,F82 --show-source --statistics
	$(FLAKE) . --count --max-complexity=10 --max-line-length=127 --statistics

tests: install ## Run the unit tests (uses SQLite by default)
	$(info Running tests with $(DB_URI))
	$(SET_DB) $(NOSE) -vv --with-spec --spec-color --with-coverage --cover-package=service

run: install ## Run the service with honcho
	$(info Starting service...)
	$(HONCHO) start

cluster: ## Create a Kubernetes cluster
	$(info Creating Kubernetes cluster with a registry...)
	k3d cluster create --registry-create cluster-registry:0.0.0.0:32000 --port '8080:80@loadbalancer'

tekton: ## Install Tekton into cluster
	$(info Installing Tekton in the Cluster...)
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/pipeline/latest/release.yaml
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/triggers/latest/release.yaml
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/triggers/latest/interceptors.yaml
	kubectl apply --filename https://storage.googleapis.com/tekton-releases/dashboard/latest/tekton-dashboard-release.yaml

clustertasks: ## Create Tekton Cluster Tasks
	$(info Creating Tekton Cluster Tasks...)
	wget -qO - https://raw.githubusercontent.com/tektoncd/catalog/main/task/openshift-client/0.2/openshift-client.yaml | sed 's/kind: Task/kind: ClusterTask/g' | kubectl create -f -
	wget -qO - https://raw.githubusercontent.com/tektoncd/catalog/main/task/buildah/0.4/buildah.yaml | sed 's/kind: Task/kind: ClusterTask/g' | kubectl create -f -

build: ## Build a Docker image
	$(info Building Docker image...)
	docker build --rm -t accounts:1.0 .

push: ## Push image to K3d registry
	$(info Pushing Docker image to K3D registry...)
	docker tag accounts:1.0 localhost:32000/accounts:1.0
	docker push localhost:32000/accounts:1.0

dbrm: ## Stop and remove PostgreSQL in Docker
	$(info Stopping and removing PostgreSQL...)
	docker stop postgres || true
	docker rm postgres || true

db: ## Run PostgreSQL in Docker
	$(info Running PostgreSQL...)
	docker run -d --name postgresql \
		-p 5432:5432 \
		-e POSTGRES_PASSWORD=postgres \
		-v postgresql:/var/lib/postgresql/data \
		postgres:alpine

