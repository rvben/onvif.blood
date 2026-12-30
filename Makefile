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

# Exercise the selected compiler even when the workspace pins a different version.
.PHONY: compat
compat: export BLOOD_TOOLCHAIN := local
compat: export BLOOD_NO_VERDICT_CACHE := 1
compat:
	$(BLOOD) --version
	@set -eu; work=$$(mktemp -d); trap 'rm -rf "$$work"' EXIT; \
	mkdir "$$work/example" "$$work/interop"; \
	cp Makefile *.blood package.lock "$$work/"; \
	cp example/*.blood example/expected.txt "$$work/example/"; \
	cp interop/*.blood interop/check.py "$$work/interop/"; \
	cd "$$work"; "$(COMPILER)" pkg update; \
	$(MAKE) -j1 check BLOOD="$(COMPILER)"
