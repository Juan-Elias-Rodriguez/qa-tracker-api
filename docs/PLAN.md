# QA Tracker: API para registrar casos de prueba, ejecuciones y bugs

## Descripción del problema

Quien hace QA manual suele llevar los casos de prueba, los resultados de cada ejecución y los bugs en planillas sueltas, y se pierde la relación entre ellos: no se sabe qué caso falló, cuándo, ni qué bug nació de esa falla. QA Tracker es una API REST pequeña que guarda casos de prueba, registra cada ejecución con su resultado y permite abrir un bug solo a partir de una ejecución fallida, de modo que cada bug queda trazado hasta el caso que lo originó.

## Stack tecnológico

- **Lenguaje:** Python 3.12
- **Framework web:** FastAPI (documentación automática en /docs)
- **Base de datos:** SQLite, con SQLModel como ORM
- **Pruebas:** pytest y el TestClient de FastAPI, con base de datos en memoria
- **Herramientas:** Git y GitHub, GitHub Actions para correr los tests, GitHub Copilot Chat como asistente de código
- **Configuración:** Variables en .env (con .env.example versionado)

## Modelo de datos

- **TestCase:** id, title, steps, expected_result, priority (low, medium, high), status (draft, ready, deprecated)
- **TestRun:** id, test_case_id, result (passed, failed, blocked), notes, executed_at
- **Bug:** id, test_run_id, title, description, severity (minor, major, critical), status (open, in_progress, closed)

## Contexto para la IA

Ver [CONTEXTO_IA.md](../CONTEXTO_IA.md).

## Criterios de aceptación

- **AC1:** POST /cases con título vacío responde 422 y no guarda nada.
- **AC2:** POST /cases con datos válidos responde 201 y devuelve el caso con un id y status "draft".
- **AC3:** POST /cases/{id}/runs con un resultado distinto de passed, failed o blocked responde 422.
- **AC4:** POST /cases/{id}/runs sobre un caso inexistente responde 404.
- **AC5:** POST /runs/{id}/bugs sobre una ejecución con resultado passed o blocked responde 400; con resultado failed responde 201.
- **AC6:** GET /bugs?status=open devuelve solo bugs con status open.
- **AC7:** PATCH /bugs/{id} con status "closed" cambia el estado, y un GET posterior lo devuelve como closed; con un estado inválido responde 422.
- **AC8:** DELETE /cases/{id} sobre un caso con ejecuciones responde 409; sobre un caso sin ejecuciones responde 204.
- **AC9:** pytest termina con todas las pruebas en verde (mínimo 15) y GET /docs responde 200.

## Roadmap de tareas

1. Crear entorno virtual, requirements.txt, estructura de carpetas y .env.example (30 min)
2. Configurar la conexión a SQLite con SQLModel y la sesión por request (45 min)
3. Definir el modelo TestCase y crear la tabla al iniciar (30 min)
4. Endpoints POST /cases, GET /cases y GET /cases/{id} con schemas (AC1, AC2) (60 min)
5. Endpoints PUT /cases/{id} y DELETE /cases/{id} con la regla de 409 (AC8) (45 min)
6. Modelo TestRun y endpoints POST y GET /cases/{id}/runs con validaciones (AC3, AC4) (60 min)
7. Modelo Bug y endpoint POST /runs/{id}/bugs con la regla de resultado failed (AC5) (45 min)
8. Endpoints GET /bugs con filtro por status y PATCH /bugs/{id} (AC6, AC7) (60 min)
9. Unificar el formato de errores (400, 404, 409, 422) en un manejador común (30 min)
10. Pruebas pytest de casos: fixtures, base en memoria y AC1, AC2, AC8 (60 min)
11. Pruebas pytest de ejecuciones y bugs: AC3 a AC7 (60 min)
12. Escribir el README con instalación, ejemplos con curl y cómo correr los tests (30 min)
13. Workflow de GitHub Actions que instala dependencias y corre pytest (AC9) (30 min)

## Restricciones y fuera de alcance

- Autenticación, usuarios y roles: la API es de uso local y de un solo usuario.
- Interfaz web o móvil: solo se usa la documentación automática de FastAPI.
- Archivos adjuntos o capturas en los bugs.
- Reportes, gráficos y exportaciones a PDF o Excel.
- Asignación de bugs a personas, comentarios y notificaciones.
- Integraciones con Jira, Trello u otras herramientas.
- Despliegue en producción, Docker y migraciones de base de datos.
