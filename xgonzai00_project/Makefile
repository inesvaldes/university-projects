# Expression Transformation Project

# Usage:
#   make run < input.txt     reads stdin writes the expression to stdout
#   make test                runs all tests in tests/

PYTHON = python3

# run y test are actions not files
.PHONY: run test   


run:
	@$(PYTHON) main.py

run:
	@$(PYTHON) main.py

# t*.in: stdout must be equal to t*.out
# e*.in: invalid input,the exit code must be equal to the number in e*.code
#        (1 =lexical error, 2 =syntax error)
test:
	@pass=0; fail=0; \
	for f in tests/t*.in; do \
	  b=$${f%.in}; \
	  out=$$($(PYTHON) main.py < $$f 2>/dev/null); \
	  if [ "$$out" = "$$(cat $$b.out)" ]; then pass=$$((pass+1)); \
	  else fail=$$((fail+1)); echo "FAIL: $$b (got: $$out)"; fi; \
	done; \
	for f in tests/e*.in; do \
	  b=$${f%.in}; \
	  $(PYTHON) main.py < $$f >/dev/null 2>&1; code=$$?; \
	  if [ "$$code" = "$$(cat $$b.code)" ]; then pass=$$((pass+1)); \
	  else fail=$$((fail+1)); echo "FAIL: $$b (exit code $$code)"; fi; \
	done; \
	echo "passed=$$pass failed=$$fail"; [ $$fail -eq 0 ]

