import unittest
from api_client import *

class TestMoodFeatures(unittest.TestCase):
    """ Testy funkcjonalnosci zwiazanych z nastrojami i poradami    """

    def setUp(self):
        # Tworzymy uzytkownika i logujemy go przed kazdym testem
        self.username = generate_random_string(8)
        self.email = f"{self.username}@test.com"
        self.password = "StrongPass123"
        register_user(self.username, self.email, self.password)
        
        login_resp = email_login_user(self.email, self.password)
        self.token = login_resp.json().get('token')
        
        self.today = "2026-02-03"


    #1. Testuje regule: 409 Conflict - wpis nastroju dla tej daty juz istnieje.
    def test_create_duplicate_mood_entry(self):

        # Dodajemy pierwszy wpis
        mood_body = {
            "moodTypeId": 1,
            "note": "First entry",
            "date": self.today
        }
        headers = {"Authorization": f"Bearer {self.token}"}
        
        res1 = send_api_request("POST", f"{BASE_URL}/mood", headers=headers, json_body=mood_body)
        self.assertEqual(res1.status_code, 201)

        # Probujemy dodac wpis na te sama date
        res2 = send_api_request("POST", f"{BASE_URL}/mood", headers=headers, json_body=mood_body)
        
        # Oczekujemy konfliktu
        self.assertEqual(res2.status_code, 409, 
                        f"System pozwolil na dwa wpisy tego samego dnia! Status: {res2.status_code}")


    #2. Testuje regule: notes max. 500 znakow.
    def test_mood_note_length_validation(self):

        long_note = "A" * 501 
        mood_body = {
            "moodTypeId": 1,
            "note": long_note,
            "date": "2026-05-20"
        }
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = send_api_request("POST", f"{BASE_URL}/mood", headers=headers, json_body=mood_body)
        
        # Oczekujemy bledu walidacji (Bad Request)
        self.assertEqual(response.status_code, 400, 
                        "API przyjelo notatke dluzsza niz 500 znakow")


    #3. Testuje logike biznesowa: 204 Not Found brak wpisow nastroju.
    def test_advice_no_data_204(self):         #blad w dokumentacji 204 != 404

        # Uzytkownik jest swiezy (z metody setUp), nie ma zadnych wpisow i probujemy pobrac porade.
        url = f"{BASE_URL}/advice?from=2026-01-01&to=2026-01-31"
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = send_api_request("GET", url, headers=headers)
        
        self.assertEqual(response.status_code, 204, 
                        "Powinien wystapic blad 204 przy braku wpisow nastroju do wypisania")