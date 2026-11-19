PYTHON ?= python3
VERSION ?= v6

.PHONY: test build notebook

test:
	$(PYTHON) -m unittest discover -s tests -v

build:
	$(PYTHON) src/build_submission.py --version $(VERSION)

notebook:
	$(PYTHON) src/build_paired_notebook.py --v6
