import unittest
from api_client import *

class TestAuthErrors(unittest.TestCase):
    """Testy bledow - sprawdzamy, czy API poprawnie odrzuca
    bledne rzadania (bledne haslo, duplikaty, brak tokena).     """

    def setUp(self): #generowanie danych dla testowania funkcji
        self.username = generate_random_string(8)
        self.password = generate_random_string(12)
        self.email = f"{self.username}@example.com"


    #1. testowanie rejestracji dwoch kont na jeden email
    def test_register_duplicate_email(self):
        # 1. Pierwsza rejestracja (powinna sie udac)
        res1 = register_user(self.username, self.email, self.password)
        self.assertEqual(res1.status_code, 201, "Pierwsza rejestracja powinna sie udac...")

        # 2. Druga rejestracja na te same dane (powinna sie nie udac)
        res2 = register_user(self.username, self.email, self.password)
        
        self.assertIn(res2.status_code, [400, 409], 
                      f"System pozwolil na duplikat emaila! Status: {res2.status_code}")



    #2. Sprawdza logowanie z poprawnym e-mailem, ale blednym haslem
    def test_login_wrong_password(self):
        register_user(self.username, self.email, self.password)

        response = email_login_user(self.email, "WrongPass123")

        # Oczekujemy 401 (Unauthorized) lub 403 (Forbidden)
        self.assertIn(response.status_code, [401, 403], 
                      f"Zalogowano mimo blednego hasla! Status: {response.status_code}")


    #3. Sprawdza logowanie na konto, ktore nie istnieje.
    def test_login_non_existent_email(self):
        response = email_login_user("ghost_user@nowhere.com", "any_password")

        # Oczekujemy 404 (Not Found) lub 401 (Unauthorized)
        self.assertIn(response.status_code, [401, 404], 
                      f"Oczekiwano bledu logowania dla nieistniejacego maila, status: {response.status_code}")



    #4. Sprawdza walidacje formatu adresu e-mail przy rejestracji
    def test_register_invalid_email_format(self):
        bad_email = "jan-kowalski-bez-malpy.pl"
        
        response = register_user(self.username, bad_email, self.password)

        # Oczekujemy 400 (Bad Request) - blad walidacji
        self.assertEqual(response.status_code, 400, 
                        f"API przyjelo bledny format e-maila. Status: {response.status_code}")



    #5. Proba dostepu do chronionego zasobu (GET /auth/user) bez tokena
    def test_access_without_token(self):
        url = f"{BASE_URL}/auth/user"
        # Puste naglowki (brak Authorization)
        response = send_api_request("GET", url, headers={})

        # Oczekujemy 401 (Unauthorized)
        self.assertEqual(response.status_code, 401, 
                        f"Dostep bez tokena powinien byc zabroniony. Status: {response.status_code}")


    #6. Proba dostepu z wymyslonym ciagiem znakow jako tokenem
    def test_access_with_fake_token(self):
        fake_token = "to.nie.jest.prawdziwy.token"
        
        response = get_user_info(fake_token)

        # Oczekujemy 401 (Unauthorized) lub 403 (Forbidden)
        self.assertIn(response.status_code, [401, 403], 
                      f"Falszywy token zadzialal! Status: {response.status_code}")