import requests
import random
import string
import json 

BASE_URL = 'https://qa-scooter.praktikum-services.ru'

def register_new_courier_and_return_login_password():
   
    def generate_random_string(length):
        letters = string.ascii_lowercase
        random_string = ''.join(random.choice(letters) for i in range(length))
        return random_string

  
    login = generate_random_string(10)
    password = generate_random_string(10)
    first_name = generate_random_string(10)


    payload = {
        "login": login,
        "password": password,
        "firstName": first_name
    }
    
    
    headers = {"Content-Type": "application/json"}

    
    response = requests.post(
        f'{BASE_URL}/api/v1/courier', 
        data=json.dumps(payload), 
        headers=headers
    )
    if response.status_code == 201:
        return [login, password, first_name]
  
    return []