import jwt
from django.conf import settings
from django.http import JsonResponse
from users.models import User, Session
from datetime import datetime


class JWTAuthenticationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        # Публичные эндпоинты, не требующие аутентификации
        self.public_paths = [
            '/api/register/',
            '/api/login/',
        ]

    def __call__(self, request):
        # Если путь публичный - пропускаем аутентификацию
        if request.path in self.public_paths:
            request.user = None
            return self.get_response(request)

        # Получаем токен из заголовка Authorization
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return JsonResponse({'error': 'Authorization header missing'}, status=401)

        # Проверяем формат Bearer <token>
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return JsonResponse({'error': 'Invalid Authorization header format'}, status=401)

        token = parts[1]

        try:
            # Декодируем JWT
            payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
            user_id = payload.get('user_id')

            # Проверяем существование пользователя и активность
            try:
                user = User.objects.get(id=user_id, is_active=True)
            except User.DoesNotExist:
                return JsonResponse({'error': 'User not found or inactive'}, status=401)

            # Проверяем сессию
            try:
                session = Session.objects.get(token=token, user=user)
                if session.is_expired():
                    session.delete()
                    return JsonResponse({'error': 'Token expired'}, status=401)
            except Session.DoesNotExist:
                pass

            # Добавляем пользователя в request
            request.user = user

        except jwt.ExpiredSignatureError:
            return JsonResponse({'error': 'Token expired'}, status=401)
        except jwt.InvalidTokenError:
            return JsonResponse({'error': 'Invalid token'}, status=401)
        except Exception as e:
            return JsonResponse({'error': f'Authentication error: {str(e)}'}, status=401)

        return self.get_response(request)