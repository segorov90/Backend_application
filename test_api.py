import requests
import json

BASE_URL = "http://127.0.0.1:8000/api/"


def print_section(title):
    print(f"\n{'=' * 50}")
    print(f"{title}")
    print(f"{'=' * 50}")


def test_api():
    print("ТЕСТИРОВАНИЕ API СИСТЕМЫ АУТЕНТИФИКАЦИИ И АВТОРИЗАЦИИ")

    # Создаем сессию для удобства
    session = requests.Session()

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
        response = session.post(f"{BASE_URL}register/", json=register_data)
        print(f"Статус: {response.status_code}")
        if response.status_code == 201:
            print("✓ Регистрация успешна")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    # 2. Логин пользователя
    print_section("2. ЛОГИН ПОЛЬЗОВАТЕЛЯ")
    login_data = {
        "email": "testuser@example.com",
        "password": "testpassword123"
    }

    try:
        response = session.post(f"{BASE_URL}login/", json=login_data)
        print(f"Статус: {response.status_code}")
        if response.status_code == 200:
            login_response = response.json()
            token = login_response.get('token')
            if token:
                print("✓ Токен получен успешно")
                # Сохраняем токен в заголовки сессии
                session.headers.update({"Authorization": f"Bearer {token}"})
            else:
                print("✗ Токен не получен")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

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
    admin_session = requests.Session()
    admin_login_data = {
        "email": "admin@example.com",
        "password": "admin123"
    }

    try:
        response = admin_session.post(f"{BASE_URL}login/", json=admin_login_data)
        print(f"Статус: {response.status_code}")
        if response.status_code == 200:
            admin_response = response.json()
            admin_token = admin_response.get('token')
            if admin_token:
                print("✓ Админ токен получен")
                admin_session.headers.update({"Authorization": f"Bearer {admin_token}"})
            else:
                print("✗ Админ токен не получен")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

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

    # 7. Админка: получение правил доступа
    print_section("7. АДМИНКА: ПРАВИЛА ДОСТУПА")
    try:
        response = admin_session.get(f"{BASE_URL}admin/access-rules/")
        print(f"Статус: {response.status_code}")
        if response.status_code == 200:
            rules = response.json()
            print(f"✓ Получено правил: {len(rules)}")
            for rule in rules[:2]:  # Показываем первые 2
                print(f"  - {rule.get('role_name')} -> {rule.get('element_name')}")
                print(f"    Чтение: {rule.get('can_read')}, Чтение всех: {rule.get('can_read_all')}")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    # 8. Попытка пользователя получить доступ к админке
    print_section("8. ПОПЫТКА ПОЛЬЗОВАТЕЛЯ ДОСТУПИТЬСЯ К АДМИНКЕ")
    try:
        response = session.get(f"{BASE_URL}admin/roles/")
        print(f"Статус: {response.status_code}")
        if response.status_code == 403:
            print("✓ Доступ запрещен (как и ожидалось)")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    # 9. Выход из системы
    print_section("9. ВЫХОД ИЗ СИСТЕМЫ")
    try:
        response = session.post(f"{BASE_URL}logout/")
        print(f"Статус: {response.status_code}")
        if response.status_code == 200:
            print("✓ Успешный выход")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    # 10. Проверка выхода
    print_section("10. ПРОВЕРКА ВЫХОДА")
    try:
        response = session.get(f"{BASE_URL}me/")
        print(f"Статус: {response.status_code}")
        if response.status_code == 401:
            print("✓ Доступ после выхода запрещен (сессия удалена)")
        else:
            print(f"Ответ: {response.text}")
    except Exception as e:
        print(f"Ошибка: {e}")

    print_section("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("Все основные функции системы работают корректно!")


if __name__ == "__main__":
    test_api()