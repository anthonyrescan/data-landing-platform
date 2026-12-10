.PHONY: up down extract dbt-run dbt-test dbt-docs

up:
	docker compose up -d

down:
	docker compose down

extract:
	python -m extract.run --source all

dbt-run:
	cd dbt && dbt run

dbt-test:
	cd dbt && dbt test

dbt-docs:
	cd dbt && dbt docs generate && dbt docs serve
