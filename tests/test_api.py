import sys
import os
import unittest
from dotenv import load_dotenv
from fastapi.testclient import TestClient

# Add root to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

# These tests start the real RAG engine, which needs a Gemini key.
# Without one (for example in the monthly data-refresh workflow), they are
# reported as skipped, so the data refresh never depends on Gemini.
load_dotenv()
HAS_KEY = bool(os.getenv("GEMINI_API_KEY"))


@unittest.skipUnless(HAS_KEY, "GEMINI_API_KEY not set: skipping live API tests")
class TestAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from phase5_ui.api import app
        cls.client = TestClient(app)

    def test_frontend_load(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Mutual fund Assistant", response.text)

    def test_api_chat_valid(self):
        response = self.client.post("/api/chat", json={"query": "What is the exit load of Liquid Fund?"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("answer", data)
        self.assertIn("sources", data)

    def test_api_chat_empty(self):
        response = self.client.post("/api/chat", json={"query": ""})
        self.assertEqual(response.status_code, 400)

    def test_api_chat_guardrail(self):
        response = self.client.post("/api/chat", json={"query": "Should I invest?"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("factual information", data["answer"])


if __name__ == "__main__":
    unittest.main()
