import unittest
from api_client import *

class TestAdviceFeatures(unittest.TestCase):
    def setUp(self):
        self.user = generate_random_string(8)
        self.email = f"{self.user}@adv.com"
        self.password = "pass12345"
        register_user(self.user, self.email, self.password)
        self.token = email_login_user(self.email, self.password).json()['token']


    def test_advice_generation_flow(self):
        # 1. Dodaj wpis
        send_api_request("POST", f"{BASE_URL}/mood", 
                       headers={"Authorization": f"Bearer {self.token}"},
                       json_body={"moodTypeId": 1, "note": "ok", "date": "2026-01-02"})
        
        # 2. Pobierz porade
        res = send_api_request("GET", f"{BASE_URL}/advice?from=2026-01-01&to=2026-01-31",
                             headers={"Authorization": f"Bearer {self.token}"})
        
        self.assertEqual(res.status_code, 200)
        self.assertIn("content", res.json()) 