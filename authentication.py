import requests

AUTH_URL = "https://web.socem.plymouth.ac.uk/COMP2001/auth/api/users"

def authenticate_user(email: str, password: str):
    response = requests.post(AUTH_URL, json={"email": email, "password": password}, timeout=10)
    if response.status_code != 200:
        return False
    json_data = response.json()
    return json_data == ["Verified", "True"]