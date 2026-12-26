# Commands for testing this repository, described in TESTING.md
.PHONY: help setup-node setup test lint changed lint-fix test-scripts test-script \
	test-js test-install try-setup

IMAGE = local/ubuntu-dotfiles

help: ## List the commands
	@awk -F ':.*## ' '/^[a-z-]+:.*## / {printf "%-14s %s\n", $$1, $$2}' Makefile

# nvm is a fish function, so it has to run in fish
setup-node: ## Install the pinned Node.js with nvm, and pnpm if missing
	fish -c 'nvm install (cat dotfiles/node/.node-version); and begin; \
		command -q pnpm; or npm add -g (node -p "require(\"./test/package.json\").packageManager"); \
		end'

setup: ## Install the test packages
	cd test && pnpm install --frozen-lockfile

test: lint test-scripts test-js test-install ## Run the full test

# A new clone or worktree has no packages, so install them first. Lint carries
# on if that fails, as most of its checks don't need them
test-js: setup
lint lint-fix: try-setup

try-setup:
	@$(MAKE) --no-print-directory setup || echo "Setup failed, linting without it"

lint: ## Lint every file, or with "lint changed" those that differ from main
	bash test/scripts/lint.sh $(if $(filter changed,$(MAKECMDGOALS)),--changed)

# Only an option of lint, so there is nothing to run
changed:
	@:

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
