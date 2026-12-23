# Commands for testing this repository, described in TESTING.md
.PHONY: help setup-tools setup-pnpm setup docker test lint lint-changed \
	lint-fix test-scripts test-script test-js test-install component

IMAGE = local/ubuntu-dotfiles

help: ## List the commands
	@awk -F ':.*## ' '/^[a-z-]+:.*## / {printf "%-14s %s\n", $$1, $$2}' Makefile

setup-tools: ## Install the Brewfile tools (changes your machine)
	bin/dotme-brew -f

setup-pnpm: ## Install the pinned pnpm (changes your machine)
	npm add -g "$$(node -p 'require("./test/package.json").packageManager')"

setup: ## Install the test packages
	cd test && pnpm install --frozen-lockfile

docker: ## Start Docker with Colima
	colima start

test: lint test-scripts test-js test-install ## Run the full test

lint: ## Lint every file
	bash test/scripts/lint.sh

lint-changed: ## Lint the files that differ from main
	bash test/scripts/lint.sh --changed

lint-fix: ## Lint changed files and fix what can be fixed
	bash test/scripts/lint.sh --changed --fix

test-scripts: ## Test the scripts in bin/
	python3 -m unittest discover -s test/fixtures $(ARGS)

test-script: ## Run one test file, with FILE=test_name.py
	@test -n "$(FILE)" || { echo "Set FILE, for example FILE=test_shim.py"; exit 1; }
	python3 -m unittest discover -s test/fixtures -p "$(FILE)"

test-js: ## Run Jest
	cd test && pnpm exec jest

test-install: ## Install from scratch in a container and verify
	docker build -t $(IMAGE) -f test/os/ubuntu/Dockerfile .
	docker run --rm $(IMAGE) bash -c \
		'. ~/.bash_profile; . ~/.bashrc; ~/dotfiles/bin/dotme verify'

component: ## Run one component, with NAME=node (changes your machine)
	@test -n "$(NAME)" || { echo "Set NAME, for example NAME=node"; exit 1; }
	dotme-$(NAME) -f
