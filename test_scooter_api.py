import pytest
import requests
import allure
import json
from helpers import generate_random_string
from urls import CREATE_COURIER_URL, LOGIN_COURIER_URL, ORDERS_URL

HEADERS = {"Content-Type": "application/json"}

@pytest.fixture
@allure.step('Предусловие: Создание нового курьера')
def create_courier():
    payload = {
        "login": generate_random_string(10),
        "password": generate_random_string(10),
        "firstName": generate_random_string(10)
    }
   
    requests.post(CREATE_COURIER_URL, data=json.dumps(payload), headers=HEADERS)
    return payload

@allure.feature('Создание курьера')
class TestCreateCourier:
    
    @allure.title('Успешное создание курьера')
    def test_create_courier_success(self):
        payload = {
            "login": generate_random_string(10),
            "password": generate_random_string(10),
            "firstName": generate_random_string(10)
        }
        with allure.step('Отправляем POST-запрос на создание курьера'):
            response = requests.post(CREATE_COURIER_URL, data=json.dumps(payload), headers=HEADERS)
            
        with allure.step('Проверяем, что код ответа 201 и тело содержит {"ok": True}'):
            assert response.status_code == 201
            assert response.json() == {"ok": True}

    @allure.title('Ошибка при создании двух одинаковых курьеров')
    def test_create_duplicate_courier_fails(self, create_courier): 
        with allure.step('Пытаемся создать дубль курьера с теми же данными'):
            response_duplicate = requests.post(CREATE_COURIER_URL, data=json.dumps(create_courier), headers=HEADERS)
            
        with allure.step('Проверяем, что вернулась ошибка 409 и правильное сообщение'):
            assert response_duplicate.status_code == 409
            assert response_duplicate.json().get("message") == "Этот логин уже используется. Попробуйте другой."

    @allure.title('Ошибка при создании курьера без обязательного поля')
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_create_courier_missing_field_fails(self, missing_field):
        payload = {
            "login": generate_random_string(10),
            "password": generate_random_string(10),
            "firstName": generate_random_string(10)
        }
        del payload[missing_field]
        
        with allure.step(f'Отправляем запрос на создание курьера без поля: {missing_field}'):
            response = requests.post(CREATE_COURIER_URL, data=json.dumps(payload), headers=HEADERS)
            
        with allure.step('Проверяем код ошибки 400 и сообщение'):
            assert response.status_code == 400
            assert response.json().get("message") == "Недостаточно данных для создания учетной записи"


@allure.feature('Логин курьера')
class TestLoginCourier:

    @allure.title('Успешная авторизация')
    def test_login_courier_success(self, create_courier):
        with allure.step('Отправляем запрос на авторизацию курьера'):
            login_payload = {
                "login": create_courier["login"],
                "password": create_courier["password"]
            }
            response = requests.post(LOGIN_COURIER_URL, data=json.dumps(login_payload), headers=HEADERS)
            
        with allure.step('Проверяем код ответа 200 и возвращение id'):
            assert response.status_code == 200
            assert "id" in response.json()

    @allure.title('Ошибка авторизации при отсутствии обязательного поля')
    @pytest.mark.parametrize("missing_field", ["login", "password"])
    def test_login_missing_field_fails(self, missing_field):
        payload = {
            "login": generate_random_string(10),
            "password": generate_random_string(10)
        }
        del payload[missing_field]
        
        with allure.step(f'Отправляем запрос на логин без поля: {missing_field}'):
            response = requests.post(LOGIN_COURIER_URL, data=json.dumps(payload), headers=HEADERS)
            
        with allure.step('Проверяем код ошибки 400 и сообщение'):
            assert response.status_code == 400
            assert response.json().get("message") == "Недостаточно данных для входа"

    @allure.title('Ошибка при авторизации под несуществующим пользователем')
    def test_login_wrong_credentials_fails(self):
        payload = {
            "login": generate_random_string(20),
            "password": generate_random_string(20)
        }
        with allure.step('Отправляем запрос на логин с несуществующими данными'):
            response = requests.post(LOGIN_COURIER_URL, data=json.dumps(payload), headers=HEADERS)
            
        with allure.step('Проверяем код ошибки 404 и текст сообщения'):
            assert response.status_code == 404
            assert response.json().get("message") == "Учетная запись не найдена"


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
        with allure.step(f'Отправляем запрос на создание заказа с цветом: {colors}'):
            response = requests.post(ORDERS_URL, data=json.dumps(payload), headers=HEADERS)
            
        with allure.step('Проверяем код ответа 201 и наличие track в теле ответа'):
            assert response.status_code == 201
            assert "track" in response.json()


@allure.feature('Список заказов')
class TestOrderList:

    @allure.title('Получение списка заказов')
    def test_get_orders_list(self):
        with allure.step('Отправляем GET-запрос на получение списка заказов'):
            response = requests.get(ORDERS_URL)
            
        with allure.step('Проверяем код ответа 200 и что orders является списком'):
            assert response.status_code == 200
            assert isinstance(response.json().get("orders"), list)