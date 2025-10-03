# Paperly POC — Lab 07

POC mínimo de navegación de papers con `/paper` y `/ranking`, logs, 2+ Fitness Functions en GitHub Actions, y archivo de carga con Locust.

## Endpoints
- `POST /paper`  → crea/actualiza un paper: `{ "paper_id": "p1", "authors": [...], "abstract": "...", "citations": ["p2", "p3"] }`
- `GET /paper/{paper_id}` → devuelve el paper
- `GET /ranking` → ranking por citas (contador)
- `POST /rank` → incrementa contador de citas de un `paper_id`

## Correr local
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Pruebas (incluyen Fitness Functions)
```bash
pytest -q
```

## Locust (perf test)
```bash
locust -f locustfile.py --headless -u 50 -r 5 -t 1m --host http://127.0.0.1:8000
```

## Disponibilidad / Confiabilidad
En `scripts/availability.py` hay una utilidad para calcular disponibilidad y confiabilidad a partir de un CSV con columnas:
`timestamp,status` (status=1 para “up”, 0 para “down”). Incluye un `uptime_sample.csv` de ejemplo.


## Cómo funciona

1. **Almacenamiento en memoria**  
   El sistema usa dos diccionarios (`PAPERS` y `RANKING`) como una base NoSQL simplificada.  
   - `PAPERS` guarda la metadata de cada paper (id, autores, abstract, citas).  
   - `RANKING` guarda un contador de citas por `paper_id`.

2. **Endpoints principales**  
   - `POST /paper` → inserta o actualiza un paper en `PAPERS`.  
   - `GET /paper/{paper_id}` → devuelve los datos de un paper.  
   - `POST /rank?paper_id=x` → incrementa en 1 la cuenta de citas de ese paper en `RANKING`.  
   - `GET /ranking?top=N` → devuelve el ranking de los N más citados.

3. **Logs estructurados**  
   Cada operación genera un log JSON (`paper_upserted`, `paper_fetched`, `paper_cited`, `ranking_fetched`) usando `structlog`.  
   Esto permite auditar el comportamiento en pruebas y en producción.

4. **Fitness Functions (FF)**  
   - FF-01: Indexación (POST /paper) ≤ 200 ms.  
   - FF-02: Latencia p95 (GET /paper/{id}) ≤ 50 ms.  
   - FF-03: Determinismo del ranking (misma consulta, mismo resultado).  

5. **Perf test con Locust**  
   El archivo `locustfile.py` simula usuarios que crean, leen y citan papers. Permite medir throughput y latencias bajo carga.

6. **Disponibilidad y Confiabilidad**  
   El script `scripts/availability.py` calcula Availability, MTBF y MTTR a partir de un CSV con muestras de uptime/downtime.


## Ejemplos de uso con curl

```bash
# crear/actualizar un paper
curl -X POST http://127.0.0.1:8000/paper \
  -H "Content-Type: application/json" \
  -d '{"paper_id":"p1","authors":["Ada Lovelace","A. Turing"],"abstract":"Demo abstract","citations":[]}'

# leer un paper
curl http://127.0.0.1:8000/paper/p1

# sumar una cita (impacta en ranking)
curl -X POST "http://127.0.0.1:8000/rank?paper_id=p1"

# ver ranking (top 10)
curl "http://127.0.0.1:8000/ranking?top=10"
```
