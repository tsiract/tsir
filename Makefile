.PHONY: install dev kill check

install:
	@bash tools/install.sh

dev:
	@echo "No development server in the skill collection."
	@echo "Run 'make check' to validate."

kill:
	@echo "Nothing to stop."

check:
	@bash tools/check.sh
