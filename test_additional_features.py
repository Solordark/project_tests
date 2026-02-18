import unittest
from api_client import *

class TestAdditionalFeatures(unittest.TestCase):
    
    def setUp(self):
        # Setup standardowy z poprawnym, dlugim haslem
        self.username = generate_random_string(8)
        self.email = f"{self.username}@test.com"
        self.old_password = "OldPassword123!"
        
        register_user(self.username, self.email, self.old_password)
        resp = email_login_user(self.email, self.old_password)
        self.token = resp.json()['token']
        self.headers = {"Authorization": f"Bearer {self.token}"}

    # 1. TEST PODSUMOWANIA (Statystyki)
    def test_mood_summary_calculation(self):
        """
        Sprawdza endpoint /mood/summary.
        Dodaje 2 wpisy tego samego typu i sprawdza, czy API poprawnie je zlicza.
        """
        # Dodajemy dwa wpisy z moodTypeId = 1
        dates = ["2026-04-01", "2026-04-02"]
        for date in dates:
            body = {"moodTypeId": 1, "note": "Test stats", "date": date}
            send_api_request("POST", f"{BASE_URL}/mood", headers=self.headers, json_body=body)

        # Pobieramy podsumowanie
        url = f"{BASE_URL}/mood/summary?from=2026-04-01&to=2026-04-30"
        res = send_api_request("GET", url, headers=self.headers)
        
        self.assertEqual(res.status_code, 200)
        data = res.json()
        
        # Oczekujemy listy wynikow
        self.assertIsInstance(data, list, "Endpoint summary powinien zwracac liste")
        
        # Znajdujemy statystyke dla moodTypeId 1
        stat = next((item for item in data if item["moodTypeId"] == 1), None)
        self.assertIsNotNone(stat, "Brak statystyk dla dodanego typu nastroju")
        self.assertEqual(stat['count'], 2, "Licznik wpisow (count) jest nieprawidlowy")

    # 2. TEST WALIDACJI PARAMETRoW URL
    def test_get_moods_validation_missing_params(self):
        """
        Sprawdza, czy API zwraca 400 Bad Request, gdy brakuje parametrow 'from' i 'to'.
        Dokumentacja  mowi: 'brak lub niepoprawne parametry'.
        """
        # Wywolanie bez parametrow ?from=...
        url = f"{BASE_URL}/mood" 
        res = send_api_request("GET", url, headers=self.headers)
        
        self.assertEqual(res.status_code, 400, 
                        f"API nie wymusza parametrow 'from'/'to'. Status: {res.status_code}")

    # 3. TEST ZMIANY HASlA
    def test_update_user_password_flow(self):
        """
        Sprawdza zmiane hasla:
        1. Zmien haslo na nowe.
        2. Sprobuj zalogowac sie starym.
        3. Zaloguj sie nowym.
        """
        new_password = "NewStrongPassword123!"
        update_body = {"password": new_password} # 
        
        # 1. Zmiana hasla
        res_put = update_user_info(self.token, update_body)
        self.assertEqual(res_put.status_code, 200, "Nie udalo sie zaktualizowac hasla")

        # 2. Proba logowania STARYM haslem
        res_fail = email_login_user(self.email, self.old_password)
        self.assertEqual(res_fail.status_code, 401, 
                        "Stare haslo nadal dziala po zmianie!")

        # 3. Proba logowania NOWYM haslem
        res_success = email_login_user(self.email, new_password)
        self.assertEqual(res_success.status_code, 200, 
                        "Nowe haslo nie dziala!")

    # 4. TEST LIMIToW NAZWY UzYTKOWNIKA
    def test_register_username_length_limits(self):
        """
        Sprawdza walidacje dlugości username (3-30 znakow).
        """
        # Za krotki (2 znaki)
        short_user = "ab"
        res_short = register_user(short_user, f"{short_user}@t.pl", "Pass1234!")
        self.assertEqual(res_short.status_code, 400, "Zarejestrowano uzytkownika z nazwa < 3 znaki")

        # Za dlugi (31 znakow)
        long_user = "a" * 31
        res_long = register_user(long_user, f"long@t.pl", "Pass1234!")
        self.assertEqual(res_long.status_code, 400, "Zarejestrowano uzytkownika z nazwa > 30 znakow")

    # 5. TEST EDYCJI WlASNEGO NASTROJU (Happy Path)
    def test_update_own_mood(self):
        """
        Sprawdza, czy uzytkownik moze edytowac swoj wlasny wpis (np. zmienic notatke).
        """
        # 1. Utworz wpis
        date = "2026-08-01"
        body = {"moodTypeId": 1, "note": "Original note", "date": date}
        send_api_request("POST", f"{BASE_URL}/mood", headers=self.headers, json_body=body)

        # Pobierz ID
        res_get = send_api_request("GET", f"{BASE_URL}/mood?from={date}&to={date}", headers=self.headers)
        mood_id = res_get.json()[0]['id']

        # 2. Wykonaj edycje (PUT)
        update_body = {
            "id": mood_id,
            "moodTypeId": 2, # Zmieniamy typ nastroju
            "note": "Updated note" # Zmieniamy notatke
        }
        res_put = send_api_request("PUT", f"{BASE_URL}/mood", headers=self.headers, json_body=update_body)
        self.assertEqual(res_put.status_code, 200)

        # 3. Sprawdz czy zmiana sie zapisala
        res_check = send_api_request("GET", f"{BASE_URL}/mood/{mood_id}", headers=self.headers)
        data = res_check.json()
        self.assertEqual(data['note'], "Updated note")
        self.assertEqual(data['moodTypeId'], 2)