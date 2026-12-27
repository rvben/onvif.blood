BLOOD ?= blood
COMPILER := $(abspath $(shell command -v $(BLOOD)))
export BLOOD_JOBS ?= 2

.PHONY: deps check lint test example outside installed

check: lint test example interop

deps:
	$(BLOOD) pkg fetch

lint: deps
	$(BLOOD) check .
	$(BLOOD) lint .
	cd example && $(COMPILER) check .

test: deps
	$(BLOOD) test . --timeout 120

example: deps
	mkdir -p .build
	cd example && $(COMPILER) build example.main --dev -o ../.build/example
	.build/example > .build/actual.txt
	diff -u example/expected.txt .build/actual.txt
	cat .build/actual.txt

outside installed:
	./scripts/consumer.sh "$@" "$(BLOOD)"

.PHONY: interop
interop: deps
	mkdir -p .build
	cd interop && $(COMPILER) build interop.main --dev -o ../.build/interop
	python3 -B interop/check.py .build/interop
