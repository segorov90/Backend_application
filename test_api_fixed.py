import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/"


def print_section(title):
    print(f"\n{'=' * 50}")
    print(f"{title}")
    print(f"{'=' * 50}")


def test_api():
    print("ТЕСТИРОВАНИЕ API СИСТЕМЫ АУТЕНТИФИКАЦИИ И АВТОРИЗАЦИИ")

    # 1. Регистрация нового пользователя
    print_section("1. РЕГИСТРАЦИЯ")
    register_data = {
        "email": "testuser@example.com",
        "first_name": "Тест",
        "last_name": "Пользователь",
        "password": "testpassword123",
        "password_confirm": "testpassword123"
    }

    try:
        response = requests.post(f"{BASE_URL}register/", json=register_data)
        print(f"Статус: {response.status_code}")
        if response.status_code in [200, 201]:
            print("✓ Регистрация успешна")
            print(f"Ответ: {response.text}")
        else:
            print(f"✗ Ошибка регистрации: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    # 2. Логин пользователя
    print_section("2. ЛОГИН ПОЛЬЗОВАТЕЛЯ")
    login_data = {
        "email": "testuser@example.com",
        "password": "testpassword123"
    }

    token = None
    try:
        response = requests.post(f"{BASE_URL}login/", json=login_data)
        print(f"Статус: {response.status_code}")
        if response.status_code == 200:
            login_response = response.json()
            token = login_response.get('token')
            if token:
                print("✓ Токен получен успешно")
                print(f"Токен (первые 50 символов): {token[:50]}...")
            else:
                print("✗ Токен не получен")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    if not token:
        # Попробуем залогиниться как существующий пользователь
        print("Пробуем залогиниться как user@example.com...")
        login_data = {
            "email": "user@example.com",
            "password": "user123"
        }
        try:
            response = requests.post(f"{BASE_URL}login/", json=login_data)
            if response.status_code == 200:
                token = response.json().get('token')
                print(f"✓ Получен токен для user@example.com")
        except:
            print("Не удалось получить токен")

    if token:
        # Создаем сессию с токеном
        session = requests.Session()
        session.headers.update({"Authorization": f"Bearer {token}"})

        # 3. Получение профиля
        print_section("3. ПОЛУЧЕНИЕ ПРОФИЛЯ")
        try:
            response = session.get(f"{BASE_URL}me/")
            print(f"Статус: {response.status_code}")
            if response.status_code == 200:
                profile = response.json()
                print(f"✓ Профиль получен")
                print(f"  Имя: {profile.get('first_name')} {profile.get('last_name')}")
                print(f"  Email: {profile.get('email')}")
            elif response.status_code == 401:
                print("✗ Ошибка аутентификации")
            else:
                print(f"Ответ: {response.text}")
        except Exception as e:
            print(f"Ошибка: {e}")

        # 4. Доступ к mock продуктам
        print_section("4. ДОСТУП К MOCK ПРОДУКТАМ")
        try:
            response = session.get(f"{BASE_URL}mock/products/")
            print(f"Статус: {response.status_code}")
            if response.status_code == 200:
                products = response.json()
                print(f"✓ Получено продуктов: {len(products)}")
                for product in products[:2]:  # Показываем первые 2
                    print(f"  - {product.get('name')}: ${product.get('price')}")
            elif response.status_code == 403:
                print("✓ Доступ запрещен (как и ожидалось для обычного пользователя)")
            else:
                print(f"Ответ: {response.text}")
        except Exception as e:
            print(f"Ошибка: {e}")

    # 5. Логин админа
    print_section("5. ЛОГИН АДМИНА")
    admin_login_data = {
        "email": "admin@example.com",
        "password": "admin123"
    }

    admin_token = None
    try:
        response = requests.post(f"{BASE_URL}login/", json=admin_login_data)
        print(f"Статус: {response.status_code}")
        if response.status_code == 200:
            admin_response = response.json()
            admin_token = admin_response.get('token')
            if admin_token:
                print("✓ Админ токен получен")
            else:
                print("✗ Админ токен не получен")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    if admin_token:
        admin_session = requests.Session()
        admin_session.headers.update({"Authorization": f"Bearer {admin_token}"})

        # 6. Админка: получение ролей
        print_section("6. АДМИНКА: ПОЛУЧЕНИЕ РОЛЕЙ")
        try:
            response = admin_session.get(f"{BASE_URL}admin/roles/")
            print(f"Статус: {response.status_code}")
            if response.status_code == 200:
                roles = response.json()
                print(f"✓ Получено ролей: {len(roles)}")
                for role in roles:
                    print(f"  - {role.get('name')}: {role.get('description')}")
            elif response.status_code == 403:
                print("✗ Доступ запрещен (не хватает прав)")
            else:
                print(f"Ответ: {response.text}")
        except Exception as e:
            print(f"Ошибка: {e}")

    print_section("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("Основные функции системы проверены!")


if __name__ == "__main__":
    test_api()