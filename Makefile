PY ?= python3

.PHONY: help setup selftest test labels synthetic clean

help:
	@echo "make setup      kiểm tra máy (Python 3.10+, ffmpeg tùy chọn)"
	@echo "make selftest   chạy toàn bộ script trên clip tổng hợp có đáp án biết trước"
	@echo "make test       chạy unit test"
	@echo "make labels     sinh lại cvat/labels.json từ svmlab/taxonomy.py"
	@echo "make synthetic  ghi clip tổng hợp vào data/synthetic/"

setup:
	$(PY) check_setup.py

selftest:
	$(PY) scripts/selftest.py

test:
	$(PY) -m unittest discover -s tests -t .

labels:
	$(PY) -m svmlab.taxonomy > cvat/labels.json

synthetic:
	$(PY) -m svmlab.synthetic --out data/synthetic

clean:
	rm -rf data/synthetic out/ __pycache__ */__pycache__
