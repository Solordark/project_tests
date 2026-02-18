import requests
import json
import random
import string
from typing import Optional, Dict, Any
from requests import Response

def send_api_request(
    method: str,
    url: str,
    headers: Optional[Dict[str, str]] = None,
    json_body: Optional[Dict[str, Any]] = None,
    params: Optional[Dict[str, Any]] = None,
) -> Response:    
    # Walidacja metody HTTP
    valid_methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']
    if method.upper() not in valid_methods:
        raise ValueError(f"Nieznana metoda HTTP: {method}. Dostepne: {valid_methods}")
    
    # Przygotowanie domyslnych naglowkow
    if headers is None:
        headers = {}
    
    # Jesli jest JSON body, ustaw Content-Type jesli nie jest ustawiony
    if json_body and 'Content-Type' not in headers:
        headers['Content-Type'] = 'application/json'
    
    try:
        # Wyslanie request'u
        response = requests.request(
            method=method.upper(),
            url=url,
            headers=headers,
            json=json_body,
            params=params
        )
        
        return response
        
    except requests.exceptions.RequestException as e:
        print(f"Blad requestu do {url}: {str(e)}")
        raise

def get_json_response(response: Response) -> Dict[str, Any]:
    try:
        return response.json()
    except json.JSONDecodeError:
        print(f"Nie mozna sparsowac JSON'a: {response.text}")
        return {}

# -----------------------------------

BASE_URL = "http://localhost:3000"


    #Rejestracja uzytkownika
def register_user(username: str, email: str, password: str) -> Response:
    url = f"{BASE_URL}/auth/register"
    body = {"username": username, "email": email, "password": password}
    return send_api_request("POST", url, json_body=body)

    #Logowanie uzytkownika
def email_login_user(email: str, password: str) -> Response:
    url = f"{BASE_URL}/auth/login"
    body = {"email": email, "password": password}
    return send_api_request("POST", url, json_body=body)


    #Pobiera informacje o aktualnie zalogowanym uzytkowniku
def get_user_info(token: str) -> Response:
    url = f"{BASE_URL}/auth/user"
    headers = {"Authorization": f"Bearer {token}"}
    return send_api_request("GET", url, headers=headers)

    #Aktualizuje dane uzytkownika
def update_user_info(token: str, new_data: Dict[str, Any]) -> Response:
    url = f"{BASE_URL}/auth/user"
    headers = {"Authorization": f"Bearer {token}"}
    return send_api_request("PUT", url, headers=headers, json_body=new_data)

    #Usuwa konto uzytkownika
def delete_user(token: str) -> Response:
    url = f"{BASE_URL}/auth/user"
    headers = {"Authorization": f"Bearer {token}"}
    return send_api_request("DELETE", url, headers=headers)

# -----------------------------------

def generate_random_string(length: int = 10) -> str:
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))
