import time, statistics, httpx, threading, uvicorn
from app.main import app, PAPERS, RANKING
from fastapi import status

def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="warning")

def ensure_server():
    t = threading.Thread(target=run_server, daemon=True)
    t.start()
    time.sleep(0.5)

def test_ff01_index_under_200ms():
    ensure_server()
    client = httpx.Client(base_url="http://127.0.0.1:8001")
    t0 = time.perf_counter()
    r = client.post("/paper", json={
        "paper_id": "p1",
        "authors": ["A", "B"],
        "abstract": "Test",
        "citations": []
    })
    assert r.status_code == status.HTTP_200_OK
    dt = (time.perf_counter() - t0) * 1000
    assert dt <= 200, f"Index time too high: {dt} ms"

def test_ff02_query_p95_under_50ms():
    ensure_server()
    client = httpx.Client(base_url="http://127.0.0.1:8001")
    client.get("/paper/p1")
    latencies = []
    for _ in range(30):
        t0 = time.perf_counter()
        r = client.get("/paper/p1")
        assert r.status_code == 200
        latencies.append((time.perf_counter() - t0) * 1000)
    latencies.sort()
    p95 = latencies[int(0.95 * len(latencies)) - 1]
    assert p95 <= 50, f"p95 too high: {p95} ms"

def test_ff03_determinism_same_query_same_ranking():
    ensure_server()
    client = httpx.Client(base_url="http://127.0.0.1:8001")
    client.post("/paper", json={"paper_id":"d1","authors":[],"abstract":"","citations":[]})
    for _ in range(3):
        client.post("/rank", params={"paper_id":"d1"})
    r1 = client.get("/ranking").json()
    r2 = client.get("/ranking").json()
    assert r1 == r2, "Ranking must be deterministic (no randomness)"
