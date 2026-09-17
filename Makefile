PYTHON		= python3
PIP		= $(PYTHON) -m pip
MAIN		= main.py

run:
	@$(PYTHON) $(MAIN) ${FILE}

install:
	$(PIP) install --upgrade pip
	$(PIP) install flake8 mypy

debug:
	$(PYTHON) -m pdb $(MAIN) ${FILE}

lint:
	$(PYTHON) -m flake8 *.py
	$(PYTHON) -m mypy *.py \
		--warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs

clean:
	rm -rf .mypy_cache __pycache__

fclean: clean

re: fclean install

.PHONY: install run debug lint lint-strict clean fclean re
