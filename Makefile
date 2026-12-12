PYTHON ?= python
INSTANCE ?= data/inst_n15.json
ALGO ?= geo

.PHONY: run solve instances clean

# experimentos completos (5 réplicas, 4 instancias) + figuras en results/
run:
	$(PYTHON) main.py experiments

# resolver una instancia concreta: make solve ALGO=bb INSTANCE=data/inst_n10.json
solve:
	$(PYTHON) main.py solve --algo $(ALGO) --instance $(INSTANCE)

# regenerar las cuatro instancias de la memoria
instances:
	$(PYTHON) -m instances.generate

clean:
	rm -rf results/*.csv results/*.json results/figures/*.png __pycache__ */__pycache__
