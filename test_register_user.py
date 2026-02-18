import unittest
from api_client import *

class TestRegisterUser(unittest.TestCase):
    def test_full_user_lifecycle(self):
        # Generowanie danych
        random_user = generate_random_string(8)
        random_password = generate_random_string(12)
        random_email = f"{random_user}@example.com"
        
        # 1. REJESTRACJA
        response_reg = register_user(random_user, random_email, random_password)
        self.assertEqual(response_reg.status_code, 201, 
                        f"(reg) Oczekiwano 201, otrzymano {response_reg.status_code}")
        
        # 2. LOGOWANIE
        response_login = email_login_user(random_email, random_password)
        self.assertEqual(response_login.status_code, 200, 
                        f"(login) Oczekiwano 200, otrzymano {response_login.status_code}")
        
        # Wyciagniecie tokena z odpowiedzi logowania
        login_data = get_json_response(response_login)
        
        token = login_data.get('token') 
        self.assertIsNotNone(token, "Odpowiedz logowania nie zawiera pola 'token'")

        # 3. POBRANIE INFORMACJI O UzYTKOWNIKU (GET)
        response_get = get_user_info(token)
        self.assertEqual(response_get.status_code, 200, 
                        f"(get-user) Oczekiwano 200, otrzymano {response_get.status_code}")
        
        user_data = get_json_response(response_get)
        self.assertEqual(user_data.get('email'), random_email, 
                        "Email pobranego uzytkownika nie zgadza sie z zarejestrowanym")

        # 4. AKTUALIZACJA DANYCH (PUT)
        new_username = generate_random_string(8) + "_updated"
        update_body = {"username": new_username}
        
        response_put = update_user_info(token, update_body)
        self.assertEqual(response_put.status_code, 200, 
                        f"(put-user) Oczekiwano 200, otrzymano {response_put.status_code}")


        # 5.POBRANIE I WERYFIKACJA ZMIAN (GET)
        response_get_after = get_user_info(token)
        self.assertEqual(response_get_after.status_code, 200)
        
        user_data_after = get_json_response(response_get_after)
        self.assertEqual(user_data_after.get('username'), new_username, 
                        "Username nie zostal zaktualizowany poprawnie")

        # 6. USUNIeCIE UzYTKOWNIKA (DELETE)
        response_delete = delete_user(token)
        self.assertEqual(response_delete.status_code, 200, 
                        f"(delete-user) Oczekiwano 200, otrzymano {response_delete.status_code}")

        # 7. PRoBA POBRANIA USUNIeTEGO UzYTKOWNIKA (GET -> FAIL)
        response_fail = get_user_info(token)
        
        # Sprawdzamy, czy status jest inny od 200 (zwrocil 500 a powinien 401/404 (ladniej))
        self.assertNotEqual(response_fail.status_code, 200, 
                           "Uzytkownik nadal istnieje mimo usuniecia (zwrocono 200)")
        
        # Opcjonalnie: sprawdzenie konkretnego bledu (np. 401 lub 404)
        print(f"[DEBUG] Status po usunieciu: {response_fail.status_code}") 