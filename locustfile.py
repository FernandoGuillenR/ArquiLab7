from locust import HttpUser, task, between

class PaperUser(HttpUser):
    wait_time = between(0.2, 0.8)

    def on_start(self):
        self.client.post("/paper", json={
            "paper_id": "lx",
            "authors": ["Locust"],
            "abstract": "Load test",
            "citations": []
        })

    @task(3)
    def read_paper(self):
        self.client.get("/paper/lx")

    @task(1)
    def add_citation(self):
        self.client.post("/rank", params={"paper_id":"lx"})

    @task(1)
    def read_ranking(self):
        self.client.get("/ranking?top=10")
