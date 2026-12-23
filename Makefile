SHELL := /bin/bash
PYTHON ?= python3
TEST_PATTERN ?=

.PHONY: lint test test-integration \
	install-skills-lint install-skills-test \
	autoreview-lint autoreview-test \
	kindctl-lint kindctl-test kindctl-test-integration \
	pr-closeout-lint

lint: install-skills-lint autoreview-lint kindctl-lint pr-closeout-lint

test: install-skills-test autoreview-test kindctl-test

test-integration: kindctl-test-integration

install-skills-lint:
	node --check scripts/install-skills.cjs
	$(PYTHON) -m py_compile scripts/install-skills scripts/install-skills.test.py

install-skills-test: install-skills-lint
	$(PYTHON) scripts/install-skills.test.py

autoreview-lint:
	$(PYTHON) -m py_compile \
		skills/autoreview/scripts/autoreview \
		skills/autoreview/tests/test_downstream_overrides.py

autoreview-test: autoreview-lint
	$(PYTHON) skills/autoreview/scripts/autoreview --help >/dev/null
	$(PYTHON) -m unittest skills/autoreview/tests/test_downstream_overrides.py

kindctl-lint:
	bash -n skills/kindctl/scripts/kindctl
	bash -n tests/kindctl/run-tests.sh
	bash -n tests/kindctl/run-integration.sh
	python3 tests/kindctl/lint-actions-pinned.py
	@if command -v shellcheck >/dev/null 2>&1; then shellcheck skills/kindctl/scripts/kindctl tests/kindctl/run-tests.sh tests/kindctl/run-integration.sh; else echo "shellcheck not installed; skipping"; fi

kindctl-test:
	TEST_PATTERN="$(TEST_PATTERN)" tests/kindctl/run-tests.sh

kindctl-test-integration:
	tests/kindctl/run-integration.sh

pr-closeout-lint:
	bash -n skills/pr-closeout/scripts/pr_snapshot.sh
	@if command -v shellcheck >/dev/null 2>&1; then shellcheck skills/pr-closeout/scripts/pr_snapshot.sh; else echo "shellcheck not installed; skipping"; fi
