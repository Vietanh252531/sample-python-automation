PYTHON ?= python3
export PYTHONPATH := src

.PHONY: help test run run-api run-html docker-build docker-run clean

help:
	@echo "make test         Run the automated test suite"
	@echo "make run          Run the built-in sample pipeline"
	@echo "make run-api      Run against SOURCE_URL as a JSON API"
	@echo "make run-html     Run against SOURCE_URL as an HTML page"
	@echo "make docker-build Build the container image"
	@echo "make docker-run   Run the sample in Docker and write ./data"
	@echo "make clean        Remove generated sample outputs and caches"

test:
	$(PYTHON) -m unittest discover -s tests -v

run:
	$(PYTHON) -m sample_python_automation.cli --source sample

run-api:
	@test -n "$(SOURCE_URL)" || (echo "SOURCE_URL is required" && exit 2)
	$(PYTHON) -m sample_python_automation.cli --source api --url "$(SOURCE_URL)"

run-html:
	@test -n "$(SOURCE_URL)" || (echo "SOURCE_URL is required" && exit 2)
	$(PYTHON) -m sample_python_automation.cli --source html --url "$(SOURCE_URL)"

docker-build:
	docker build -t sample-python-automation .

docker-run: docker-build
	mkdir -p data
	docker run --rm -v "$(CURDIR)/data:/app/data" sample-python-automation

clean:
	rm -rf data
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
