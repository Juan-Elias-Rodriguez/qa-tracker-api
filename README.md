# QA Tracker

[![tests](https://github.com/Juan-Elias-Rodriguez/qa-tracker-api/actions/workflows/tests.yml/badge.svg)](https://github.com/Juan-Elias-Rodriguez/qa-tracker-api/actions/workflows/tests.yml)

API REST para registrar **casos de prueba**, sus **ejecuciones** y los **bugs** que salen de ellas. Cada bug queda trazado hasta la ejecución fallida y el caso que lo originó.

Proyecto final del curso *Vibe coding con criterio profesional* (Coderhouse). Autor: Juan Elías Rodríguez.

## Qué hace

- Casos de prueba: crear, listar, consultar, actualizar y borrar (no se puede borrar un caso que ya tiene ejecuciones).
- Ejecuciones: registrar el resultado (`passed`, `failed` o `blocked`) de un caso.
- Bugs: abrir un bug **solo** desde una ejecución con resultado `failed`, filtrar por estado y cambiarlo.
- Documentación interactiva de la API en `/docs` (Swagger UI de FastAPI).

Fuera de alcance (a propósito): autenticación, interfaz web, adjuntos, reportes y despliegue. El detalle está en [`docs/PLAN.md`](docs/PLAN.md).

## Stack

Python 3.12, FastAPI, SQLModel, SQLite, pytest, ruff y GitHub Actions.

## Instalación

Requisitos: Python 3.12 y Git.

```bash
git clone https://github.com/Juan-Elias-Rodriguez/qa-tracker-api.git
cd qa-tracker-api
python -m venv .venv
source .venv/bin/activate          # En Windows (Git Bash): source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env
```

### Variables de entorno

| Variable | Qué es | Valor por defecto |
|---|---|---|
| `DATABASE_URL` | Ubicación de la base SQLite | `sqlite:///./qa_tracker.db` |

El archivo `.env.example` trae el valor de ejemplo. Para uso local alcanza con no definir nada: la base se crea sola al iniciar.

## Uso

```bash
uvicorn app.main:app --reload
```

Abrí http://127.0.0.1:8000/docs para probar la API. Ejemplo con `curl`:

```bash
# 1. Crear un caso
curl -X POST http://127.0.0.1:8000/cases -H "Content-Type: application/json" \
  -d '{"title": "Login válido", "priority": "high"}'

# 2. Registrar una ejecución fallida del caso 1
curl -X POST http://127.0.0.1:8000/cases/1/runs -H "Content-Type: application/json" \
  -d '{"result": "failed", "notes": "El botón no responde"}'

# 3. Abrir un bug desde esa ejecución
curl -X POST http://127.0.0.1:8000/runs/1/bugs -H "Content-Type: application/json" \
  -d '{"title": "Botón Enviar no responde", "severity": "major"}'

# 4. Ver los bugs abiertos y cerrar el primero
curl "http://127.0.0.1:8000/bugs?status=open"
curl -X PATCH http://127.0.0.1:8000/bugs/1 -H "Content-Type: application/json" -d '{"status": "closed"}'
```

### Endpoints

| Método y ruta | Qué hace | Respuestas |
|---|---|---|
| `POST /cases` | Crea un caso (status `draft`) | 201, 422 |
| `GET /cases`, `GET /cases/{id}` | Lista o consulta casos | 200, 404 |
| `PUT /cases/{id}` | Actualiza un caso | 200, 404, 422 |
| `DELETE /cases/{id}` | Borra un caso sin ejecuciones | 204, 404, 409 |
| `POST /cases/{id}/runs` | Registra una ejecución | 201, 404, 422 |
| `GET /cases/{id}/runs` | Lista las ejecuciones de un caso | 200, 404 |
| `POST /runs/{id}/bugs` | Abre un bug (solo si la ejecución falló) | 201, 400, 404, 422 |
| `GET /bugs?status=` | Lista bugs, filtrando por estado | 200, 422 |
| `PATCH /bugs/{id}` | Cambia el estado de un bug | 200, 404, 422 |

## Pruebas y calidad

```bash
pip install ruff pytest-cov
pytest -q --cov=app        # pruebas
ruff check .               # lint
ruff format --check .      # formato
```

Las pruebas usan una base SQLite en memoria, así que no tocan tu base real. Cada criterio de aceptación del plan tiene al menos una prueba; ver [`docs/PLAN.md`](docs/PLAN.md).

## Estructura

```
app/
  main.py          aplicación FastAPI y arranque
  database.py      conexión SQLite y sesión por request
  models.py        tablas y enums (TestCase, TestRun, Bug)
  schemas.py       datos de entrada validados
  routers/         endpoints de casos, ejecuciones y bugs
tests/             pruebas con pytest (base en memoria)
docs/PLAN.md       plan del proyecto (Preentrega 1)
CONTEXTO_IA.md     system prompt usado con el asistente
```

## Trazabilidad de los criterios de aceptación

Cada criterio definido en la Preentrega 1 (ver [`docs/PLAN.md`](docs/PLAN.md)) con su endpoint y la prueba que lo verifica.

| AC | Endpoint | Resultado esperado | Prueba |
|----|----------|--------------------|--------|
| AC1 | `POST /cases` | Título vacío: 422 | `test_create_case_with_empty_title_returns_422`, `test_create_case_with_whitespace_title_returns_422` |
| AC2 | `POST /cases` | Datos válidos: 201, `draft` | `test_create_case_returns_201_with_id_and_draft_status` |
| AC3 | `POST /cases/{id}/runs` | Resultado inválido: 422 | `test_create_run_with_invalid_result_returns_422` |
| AC4 | `POST /cases/{id}/runs` | Caso inexistente: 404 | `test_create_run_on_missing_case_returns_404` |
| AC5 | `POST /runs/{id}/bugs` | Solo desde `failed`: 201; si no, 400 | `test_create_bug_from_failed_run_returns_201`, `test_create_bug_from_passed_or_blocked_run_returns_400` |
| AC6 | `GET /bugs?status=` | Filtra por estado | `test_list_bugs_filters_by_status` |
| AC7 | `PATCH /bugs/{id}` | Cierra el bug; estado inválido: 422 | `test_patch_bug_closes_it_and_get_reflects_the_change`, `test_patch_bug_with_invalid_status_returns_422` |
| AC8 | `DELETE /cases/{id}` | Con ejecuciones: 409; sin: 204 | `test_delete_case_with_runs_returns_409`, `test_delete_case_without_runs_returns_204` |
| AC9 | `GET /docs` y `pytest` | 200 y todo en verde | `test_docs_page_is_available`, `test_openapi_lists_the_core_endpoints` |

## Bitácora de Vibe Coding (decisiones asistidas)

**Herramienta de IA:** usé Claude (asistente de Anthropic) en lugar de GitHub Copilot. Trabajé como indica el plan: tareas chicas, una por vez, con el contexto de [`CONTEXTO_IA.md`](CONTEXTO_IA.md) y los criterios de aceptación como guía.

**Cómo se distingue lo generado de lo corregido.** En `git log`, los commits con el trailer `Co-authored-by: Claude` son código que generó la IA. Los commits sin ese trailer (`fix`, `test`, `ci`, `chore`) son correcciones y pruebas agregadas al revisar esa salida.

**Decisiones de diseño**

- **Capas simples:** `routers` para HTTP, `models` para datos y `schemas` para validar la entrada. Sin una capa de servicios, porque la lógica es chica y no justifica más.
- **Reglas de negocio en el endpoint:** un bug solo nace de una ejecución `failed` (400) y un caso con ejecuciones no se borra (409). El chequeo es explícito porque SQLite, por defecto, no hace cumplir las claves foráneas.
- **Enums para los estados:** valores como `status` o `result` se validan con `StrEnum`; un valor inválido devuelve 422 sin escribir código extra.
- **Pruebas aisladas:** base en memoria por test, sin depender de la base real.
- **`httpx2` en `requirements.txt`:** el cliente de pruebas de Starlette 1.7 exige `httpx2` (con `httpx` funciona pero avisa que está en desuso). Lo cambié en el commit `448d9c6` después de ver esa advertencia al correr los tests.

**Correcciones hechas sobre el código generado**

1. **Lint (commit `7a70fe4`, `fix(lint)`).** El primer borrador pasaba `Depends(get_session)` como valor por defecto en cada endpoint (regla B008 de ruff), definía enums con `(str, Enum)` (UP042) e importaba algo sin usar (F401). Lo cambié a un alias `SessionDep` con `Annotated`, a `StrEnum` y eliminé el import.
2. **Título en blanco (commit `46409bf`, `fix(cases)`; el test que falla antes de la corrección está en `8daea30`).** Al escribir los casos límite apareció que `min_length=1` aceptaba un título de solo espacios (`"   "`). El test falló, y lo corregí recortando los espacios antes de validar.

**Qué revisé en cada diff:** que el código no use librerías fuera del stack, que no haya funciones ni comentarios sobrantes, que cada endpoint tenga schemas y códigos HTTP correctos, y que cada regla tenga su prueba.

## Evidencia de calidad

Salida real de las herramientas sobre la versión final.

```text
$ ruff check .
All checks passed!

$ ruff format --check .
18 files already formatted
```

```text
$ pytest -v --cov=app --cov-report=term-missing
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-9.2.0, pluggy-1.7.0 -- .venv/bin/python
cachedir: .pytest_cache
rootdir: /home/claude/qat
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.17.0, cov-7.1.0
collecting ... collected 29 items

tests/test_app.py::test_docs_page_is_available PASSED                    [  3%]
tests/test_app.py::test_openapi_lists_the_core_endpoints PASSED          [  6%]
tests/test_bugs.py::test_create_bug_from_failed_run_returns_201 PASSED   [ 10%]
tests/test_bugs.py::test_create_bug_from_passed_or_blocked_run_returns_400 PASSED [ 13%]
tests/test_bugs.py::test_create_bug_on_missing_run_returns_404 PASSED    [ 17%]
tests/test_bugs.py::test_create_bug_with_blank_title_returns_422 PASSED  [ 20%]
tests/test_bugs.py::test_list_bugs_filters_by_status PASSED              [ 24%]
tests/test_bugs.py::test_list_bugs_with_invalid_status_returns_422 PASSED [ 27%]
tests/test_bugs.py::test_patch_bug_closes_it_and_get_reflects_the_change PASSED [ 31%]
tests/test_bugs.py::test_patch_bug_with_invalid_status_returns_422 PASSED [ 34%]
tests/test_bugs.py::test_patch_missing_bug_returns_404 PASSED            [ 37%]
tests/test_cases.py::test_create_case_returns_201_with_id_and_draft_status PASSED [ 41%]
tests/test_cases.py::test_create_case_with_empty_title_returns_422 PASSED [ 44%]
tests/test_cases.py::test_create_case_with_whitespace_title_returns_422 PASSED [ 48%]
tests/test_cases.py::test_create_case_with_invalid_priority_returns_422 PASSED [ 51%]
tests/test_cases.py::test_get_case_by_id_returns_the_case PASSED         [ 55%]
tests/test_cases.py::test_get_missing_case_returns_404 PASSED            [ 58%]
tests/test_cases.py::test_list_cases_returns_all_created PASSED          [ 62%]
tests/test_cases.py::test_update_case_changes_status PASSED              [ 65%]
tests/test_cases.py::test_delete_case_without_runs_returns_204 PASSED    [ 68%]
tests/test_cases.py::test_delete_case_with_runs_returns_409 PASSED       [ 72%]
tests/test_cases.py::test_delete_missing_case_returns_404 PASSED         [ 75%]
tests/test_cases.py::test_update_missing_case_returns_404 PASSED         [ 79%]
tests/test_runs.py::test_create_run_returns_201_for_each_valid_result PASSED [ 82%]
tests/test_runs.py::test_create_run_with_invalid_result_returns_422 PASSED [ 86%]
tests/test_runs.py::test_create_run_without_result_returns_422 PASSED    [ 89%]
tests/test_runs.py::test_create_run_on_missing_case_returns_404 PASSED   [ 93%]
tests/test_runs.py::test_list_runs_returns_only_runs_of_that_case PASSED [ 96%]
tests/test_runs.py::test_list_runs_on_missing_case_returns_404 PASSED    [100%]

================================ tests coverage ================================
_______________ coverage: platform linux, python 3.12.3-final-0 ________________

Name                      Stmts   Miss  Cover   Missing
-------------------------------------------------------
app/__init__.py               0      0   100%
app/database.py              12      3    75%   14, 18-19
app/main.py                  12      2    83%   11-12
app/models.py                45      0   100%
app/routers/__init__.py       0      0   100%
app/routers/bugs.py          34      0   100%
app/routers/cases.py         43      0   100%
app/routers/runs.py          20      0   100%
app/schemas.py               19      0   100%
-------------------------------------------------------
TOTAL                       185      5    97%
============================== 29 passed in 1.24s ==============================
```
