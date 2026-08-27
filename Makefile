# DENEYAP Operasyon Zekasi
.DEFAULT_GOAL := yardim
.PHONY: yardim kurulum env-kontrol port-kontrol up down loglar seed migrate revision tarama olcum test test-hizli demo-hazir format lint temiz

yardim:  ## Bu listeyi goster
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

kurulum:  ## Ilk kurulum: .env olustur, python ve node bagimliliklarini kur
	@test -f .env || (cp .env.example .env && echo "  .env olusturuldu — JWT_GIZLI_ANAHTAR degerini degistir")
	cd api && uv sync
	cd web && npm install

env-kontrol:
	@test -f .env || { \
		echo "HATA: .env dosyasi yok. Docker servisleri .env olmadan baslamaz."; \
		echo "Cozum:  make kurulum      (veya: cp .env.example .env)"; \
		exit 1; \
	}

port-kontrol:
	@./scripts/port-kontrol.sh

up: env-kontrol port-kontrol  ## db + api + scheduler + web ayaga kalkar
	docker compose up -d --build
	@echo "  api  -> http://localhost:$$(grep -E '^API_PORT=' .env | cut -d= -f2)/docs"
	@echo "  web  -> http://localhost:$$(grep -E '^WEB_PORT=' .env | cut -d= -f2)"

down:  ## Servisleri durdur
	docker compose down

loglar:  ## Servis loglarini izle
	docker compose logs -f --tail=100

migrate: env-kontrol  ## Alembic migration'lari uygula
	docker compose exec api alembic upgrade head

revision:  ## Yeni migration uret — make revision m="aciklama"
	@test -n "$(m)" || (echo "HATA: aciklama gerekli. Ornek: make revision m=\"gorev tablosu\""; exit 1)
	docker compose exec api alembic revision --autogenerate -m "$(m)"
	@echo "  Uretilen dosyayi OKU: api/alembic/versions/ — autogenerate indeks ve tetikleyici kacirir"

seed: env-kontrol  ## Sentetik veriyi yukle (kasten bozukluk enjekte edilmis)
	docker compose exec api python -m app.services.seed

tarama: env-kontrol  ## Termin taramasini elle tetikle (demo icin)
	docker compose exec api python -m app.scheduler --bir-kez

test-hizli:  ## Uc TDD alaninin birim testleri — commit oncesi hook bunu kosar
	@if [ -x api/.venv/bin/pytest ]; then cd api && .venv/bin/pytest tests/birim -q --no-header; \
	else docker compose exec -T api pytest tests/birim -q --no-header; fi

olcum:  ## Asistan olcum seti — uydurma orani ve kaynak isabeti
	@if [ -x api/.venv/bin/python ]; then cd api && .venv/bin/python -m tests.olcum.kosum; \
	else docker compose exec -T api python -m tests.olcum.kosum; fi

test:  ## Tum test paketi — duman testleri CANLI veriye yazar, sonunda seed tazelenir
	@if [ -x api/.venv/bin/pytest ]; then cd api && .venv/bin/pytest -q; \
	else docker compose exec -T api pytest -q; fi
	@echo ""
	@echo "duman testleri demo veritabanina yazdi; tazeleniyor…"
	@$(MAKE) --no-print-directory demo-hazir

demo-hazir: env-kontrol  ## Demo verisini tazele: seed + termin taramasi
	@docker compose exec -T api python -m app.services.seed >/dev/null
	@docker compose exec -T api python -m app.scheduler --bir-kez 2>&1 | grep "tarama bitti" || true
	@echo "demo verisi hazir."

format:  ## Kodu bicimlendir
	@if [ -x api/.venv/bin/ruff ]; then cd api && .venv/bin/ruff format .; \
	else docker compose exec -T api ruff format .; fi
	cd web && npm run format

lint:  ## Linter
	@if [ -x api/.venv/bin/ruff ]; then cd api && .venv/bin/ruff check .; \
	else docker compose exec -T api ruff check .; fi
	cd web && npm run lint

temiz:  ## Konteyner ve veritabani birimini sil — VERI KAYBEDER
	docker compose down -v
