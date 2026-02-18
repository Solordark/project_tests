import unittest
from api_client import *

class TestMoodSecurity(unittest.TestCase):
    """
    Testy sprawdzajace izolacje danych miedzy uzytkownikami.
    """

    def setUp(self):
        # Ta metoda wykona sie przed kazdym testem w tej klasie.

        # 1. Przygotowanie uzytkownika A
        v_user = generate_random_string(6)
        register_user(v_user, f"{v_user}@v.com", "pass123456")
        self.token_USERA = email_login_user(f"{v_user}@v.com", "pass123456").json()['token']

        # 2. Tworzenie wpisu
        headers_v = {"Authorization": f"Bearer {self.token_USERA}"}
        send_api_request("POST", f"{BASE_URL}/mood", headers=headers_v,
                       json_body={"moodTypeId": 1, "note": "Secret", "date": "2026-05-01"})
        
        # Musimy wyciagnac ID tego wpisu
        res = send_api_request("GET", f"{BASE_URL}/mood?from=2026-05-01&to=2026-05-01", headers=headers_v)
        self.USERA_entry_id = res.json()[0]['id']

        # 3. Przygotowanie uzytkowika B
        h_user = generate_random_string(6)
        register_user(h_user, f"{h_user}@h.com", "pass123456")
        self.token_USERB = email_login_user(f"{h_user}@h.com", "pass123456").json()['token']
        self.headers_USERB = {"Authorization": f"Bearer {self.token_USERB}"}

    def test_USERB_cannot_get_USERA_entry(self):
        url = f"{BASE_URL}/mood/{self.USERA_entry_id}"
        res = send_api_request("GET", url, headers=self.headers_USERB)
        
        self.assertIn(res.status_code, [403, 404], 
                     f"USERB pobral cudzy wpis! Status: {res.status_code}")

    def test_USERB_cannot_update_USERA_entry(self):
        url = f"{BASE_URL}/mood"
        body = {
            "id": self.USERA_entry_id,
            "moodTypeId": 2,
            "note": "HACKED"
        }
        res = send_api_request("PUT", url, headers=self.headers_USERB, json_body=body)
        
        self.assertIn(res.status_code, [403, 404],
                     f"USERB zedytowal cudzy wpis! Status: {res.status_code}")

    def test_USERB_cannot_delete_USERA_entry(self):
        url = f"{BASE_URL}/mood/{self.USERA_entry_id}"
        res = send_api_request("DELETE", url, headers=self.headers_USERB)
        
        self.assertIn(res.status_code, [403, 404],
                     f"USERB usunal cudzy wpis! Status: {res.status_code}")
    


        #4. Testuje bezpieczenstwo: wpis nie nalezy do uzytkownika.
    def test_security_access_other_user_mood(self):

        # 1. User A (self.token) tworzy wpis
        mood_body = {"moodTypeId": 1, "note": "Private", "date": "2026-06-01"}
        headers_A = {"Authorization": f"Bearer {self.token_USERA}"}
        
        create_res = send_api_request("POST", f"{BASE_URL}/mood", headers=headers_A, json_body=mood_body)
        self.assertEqual(create_res.status_code, 201)
        
        get_res = send_api_request("GET", f"{BASE_URL}/mood?from=2026-06-01&to=2026-06-01", headers=headers_A)
        mood_id = get_res.json()[0]['id'] # Pobieramy ID wpisu Usera A

        # 2. Tworzymy i logujemy Usera B
        User_B = generate_random_string(8)
        User_B_pass = "Att123"
        register_user(User_B, f"{User_B}@att.com", User_B_pass)
        login_res_B = email_login_user(f"{User_B}@att.com", User_B_pass)
        token_B = login_res_B.json().get('token')
        
        # 3. User B probuje pobrac wpis Usera A po ID
        headers_B = {"Authorization": f"Bearer {token_B}"}
        access_res = send_api_request("GET", f"{BASE_URL}/mood/{mood_id}", headers=headers_B)

        # Oczekujemy 403 lub 404
        self.assertIn(access_res.status_code, [401, 403, 404], 
                     f"User B uzyskal dostep do zasobu Usera A! Status: {access_res.status_code}")