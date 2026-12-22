.PHONY: install test build publish clean

install:  ## dev install
	pip install -e ".[dev]"

test:  ## unit tests (live tests run too when ITOP_* variables are set)
	pytest

build: clean  ## build sdist + wheel
	python -m build

publish: build  ## upload to PyPI (needs a token)
	python -m twine upload dist/*

clean:
	rm -rf dist build *.egg-info .pytest_cache
