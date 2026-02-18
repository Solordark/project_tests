import unittest
from api_client import *

class TestQuoteFeatures(unittest.TestCase):
    def setUp(self):
        # Szybki setup - potrzebujemy tylko tokenu dowolnego usera
        user = generate_random_string(8)
        register_user(user, f"{user}@q.com", "pass12345")
        self.token = email_login_user(f"{user}@q.com", "pass12345").json()['token']

    def test_quote_structure(self):
        """Sprawdza czy cytat ma wymagane pola (quote, author)."""
        res = send_api_request("GET", f"{BASE_URL}/quote/today", 
                             headers={"Authorization": f"Bearer {self.token}"})
        data = res.json()
        self.assertEqual(res.status_code, 200)
        self.assertIn("quote", data) 
        self.assertIn("author", data) 

    def test_quote_caching(self):
        """Sprawdza czy kolejne zapytania zwracaja ten sam cytat (cache)."""
        headers = {"Authorization": f"Bearer {self.token}"}
        
        # Zapytanie 1
        quote1 = send_api_request("GET", f"{BASE_URL}/quote/today", headers=headers).json()
        
        # Zapytanie 2
        quote2 = send_api_request("GET", f"{BASE_URL}/quote/today", headers=headers).json()
        
        # Musza byc identyczne 
        self.assertEqual(quote1['quote'], quote2['quote'])