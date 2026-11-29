ROOT_DIR := $(dir $(realpath $(lastword $(MAKEFILE_LIST))))
SHELL := /bin/bash

include .devcontainer/.env
export

APP_NAME := webapi
DOCKER_IMAGE_TAG := $(APP_NAME):dev
CLIENTS_DIR := webapi/services/clients
CLIENTS := yagsvc

.PHONY: help
help: ## This help
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

.PHONY: build
build: ## Build app package
	rm -rf dist
	uv build --wheel

.PHONY: bootstrap
bootstrap: ## Perform a bootstrap
	# deleting as there may be a conflict when running inside a devcontainer vs local host
	rm -rf .venv
	command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
	$(MAKE) generate-clients
	# uv creates .venv and installs the app with all dependency groups
	uv sync
	# install pre-commit hooks
	uv run pre-commit install
	uv run pre-commit install --hook-type commit-msg

.PHONY: lint
lint: ## Run linters
	uv run pre-commit run --all-files

.PHONY: test
test: ## Run unit tests
	uv run pytest tests/

.PHONY: clean
clean: ## Remove all generated artifacts (except .venv and .env)
	find . -name '__pycache__' -exec rm -rf {} +
	find . -name '*.pyc' -exec rm -rf {} +
	rm -rf .ruff_cache
	rm -rf .pytest_cache
	rm -rf dist
	rm -rf $(addprefix $(CLIENTS_DIR)/,$(CLIENTS))

.PHONY: docker-run
docker-run: ## Run dev docker image
	docker run --rm -it \
		--name yag-$(APP_NAME) \
		-p $(LISTEN_PORT):$(LISTEN_PORT)/tcp \
		--env-file $(ROOT_DIR)/.devcontainer/.env \
		--env-file $(ROOT_DIR)/.devcontainer/secret.env \
		$(DOCKER_IMAGE_TAG)

.PHONY: docker-build
docker-build: ## Build docker image
	docker build \
		-t $(DOCKER_IMAGE_TAG) \
		--progress plain \
		.

.PHONY: gha-build
gha-build: ## GitHub action: install all deps, lint, test and build app
	$(MAKE) generate-clients
	uv sync --locked
	$(MAKE) lint
	$(MAKE) test
	$(MAKE) build

.PHONY: update-clients
update-clients: ## Fetch OpenAPI specs from running services and regenerate clients
	curl -sSf $(APP_YAGSVC_URL)/openapi.json | python3 -m json.tool > $(CLIENTS_DIR)/yagsvc.json
	$(MAKE) generate-clients

.PHONY: generate-clients
generate-clients: ## Generate API clients from OpenAPI specs
	for c in $(CLIENTS); do \
		uv run --only-group codegen openapi-python-client generate --overwrite \
			--config $(CLIENTS_DIR)/codegen/$$c.yaml \
			--path $(CLIENTS_DIR)/$$c.json \
			--output-path $(CLIENTS_DIR)/$$c || exit 1; \
		rm -f $(CLIENTS_DIR)/$$c/pyproject.toml; \
	done
