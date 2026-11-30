.PHONY: help setup test test-python test-web compose-up compose-down compose-validate tf-validate

PYTHON := /opt/homebrew/bin/python3.13
VENV := .venv

help:
	@echo "AvatarForge Commands:"
	@echo "  make setup             Create local Python venv and install API/worker deps"
	@echo "  make test              Run all Python + Frontend automated checks"
	@echo "  make compose-validate  Validate docker-compose configuration"
	@echo "  make compose-up        Boot local control-plane stack"

setup:
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -e ./packages/contracts -e ./apps/api -e ./services/orchestrator -e ./services/compositor pytest httpx pytest-asyncio aiosqlite

test-python:
	$(VENV)/bin/pytest apps/api/tests services/orchestrator/tests services/compositor/tests services/gpu-tts/tests services/gpu-avatar/tests services/gpu-dubbing/tests services/gpu-streaming/tests -v

test-web:
	cd apps/web && pnpm typecheck && pnpm build

test: test-python test-web compose-validate

compose-validate:
	docker compose -f infra/docker/docker-compose.yml config -q

compose-up:
	docker compose -f infra/docker/docker-compose.yml up --build

compose-down:
	docker compose -f infra/docker/docker-compose.yml down
