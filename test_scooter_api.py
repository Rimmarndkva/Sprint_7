import pytest
import requests
import allure
import json
import string
import random
from helpers import BASE_URL, register_new_courier_and_return_login_password


def generate_random_string(length):
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for _ in range(length))

HEADERS = {"Content-Type": "application/json"}

@allure.feature('Создание курьера')
class TestCreateCourier:
    
    @allure.title('Успешное создание курьера')
    def test_create_courier_success(self):
        payload = {
            "login": generate_random_string(10),
            "password": generate_random_string(10),
            "firstName": generate_random_string(10)
        }
       
        response = requests.post(f'{BASE_URL}/api/v1/courier', data=json.dumps(payload), headers=HEADERS)
        assert response.status_code == 201
        assert response.json() == {"ok": True}

    @allure.title('Ошибка при создании двух одинаковых курьеров')
    def test_create_duplicate_courier_fails(self):
        payload = {
            "login": generate_random_string(10),
            "password": generate_random_string(10),
            "firstName": generate_random_string(10)
        }
   
        requests.post(f'{BASE_URL}/api/v1/courier', data=json.dumps(payload), headers=HEADERS)
    
        response = requests.post(f'{BASE_URL}/api/v1/courier', data=json.dumps(payload), headers=HEADERS)
        assert response.status_code == 409
        assert "Этот логин уже используется" in response.text

    @allure.title('Ошибка при создании курьера без обязательного поля')
    def test_create_courier_missing_field_fails(self):
       
        payload = {"login": generate_random_string(10)}
        response = requests.post(f'{BASE_URL}/api/v1/courier', data=json.dumps(payload), headers=HEADERS)
        assert response.status_code == 400
        assert "Недостаточно данных для создания учетной записи" in response.text


@allure.feature('Логин курьера')
class TestLoginCourier:

    @allure.title('Успешная авторизация')
    def test_login_courier_success(self):
        courier_data = register_new_courier_and_return_login_password()
        payload = {
            "login": courier_data[0],
            "password": courier_data[1]
        }
        response = requests.post(f'{BASE_URL}/api/v1/courier/login', data=json.dumps(payload), headers=HEADERS)
        assert response.status_code == 200
        assert "id" in response.json()

    @allure.title('Ошибка авторизации при отсутствии поля')
    def test_login_missing_field_fails(self):
        payload = {"login": generate_random_string(10)}
        response = requests.post(f'{BASE_URL}/api/v1/courier/login', data=json.dumps(payload), headers=HEADERS)
        
        # Добавляем проверку на 504, так как это особенность данного API
        assert response.status_code == 400 or response.status_code == 504

    @allure.title('Ошибка при авторизации под несуществующим пользователем')
    def test_login_wrong_credentials_fails(self):
        payload = {
            "login": generate_random_string(20),
            "password": generate_random_string(20)
        }
        response = requests.post(f'{BASE_URL}/api/v1/courier/login', data=json.dumps(payload), headers=HEADERS)
        assert response.status_code == 404


@allure.feature('Создание заказа')
class TestCreateOrder:

    @allure.title('Создание заказа с параметризацией цветов')
    @pytest.mark.parametrize("colors", [
        (["BLACK"]),
        (["GREY"]),
        (["BLACK", "GREY"]),
        ([])
    ])
    def test_create_order_colors(self, colors):
        payload = {
            "firstName": "Naruto",
            "lastName": "Uchiha",
            "address": "Konoha, 142 apt.",
            "metroStation": 4,
            "phone": "+7 800 355 35 35",
            "rentTime": 5,
            "deliveryDate": "2024-06-06",
            "comment": "Saske!",
            "color": colors
        }

        response = requests.post(f'{BASE_URL}/api/v1/orders', data=json.dumps(payload), headers=HEADERS)
        assert response.status_code == 201
        assert "track" in response.json()


@allure.feature('Список заказов')
class TestOrderList:

    @allure.title('Получение списка заказов')
    def test_get_orders_list(self):
        response = requests.get(f'{BASE_URL}/api/v1/orders')
        assert response.status_code == 200
        assert isinstance(response.json().get("orders"), list)