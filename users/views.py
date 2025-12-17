from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from users.serializers import (
    RegisterSerializer, LoginSerializer, UserSerializer, UserUpdateSerializer,
    RoleSerializer, BusinessElementSerializer, AccessRuleSerializer, AccessRuleCreateSerializer
)
from users.models import User, Role, BusinessElement, AccessRule, Session
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import json

# Импортируем только после создания модуля
from users.decorators import permission_required
from users.utils import check_permission


class RegisterView(APIView):
    @csrf_exempt
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'Пользователь успешно зарегистрирован',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    @csrf_exempt
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data['token']
            user = serializer.validated_data['user']

            return Response({
                'message': 'Успешный вход',
                'token': token,
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    @csrf_exempt
    def post(self, request):
        auth_header = request.headers.get('Authorization')
        if auth_header:
            parts = auth_header.split()
            if len(parts) == 2 and parts[0].lower() == 'bearer':
                token = parts[1]
                Session.objects.filter(token=token).delete()

        return Response({'message': 'Успешный выход'}, status=status.HTTP_200_OK)


class UserProfileView(APIView):
    def get(self, request):
        if not hasattr(request, 'user'):
            return Response({'error': 'Аутентификация required'}, status=status.HTTP_401_UNAUTHORIZED)

        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @method_decorator(permission_required('user', 'update'))
    def patch(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Профиль обновлен',
                'user': UserSerializer(request.user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @method_decorator(permission_required('user', 'delete'))
    def delete(self, request):
        request.user.is_active = False
        request.user.save()
        Session.objects.filter(user=request.user).delete()
        return Response({'message': 'Аккаунт деактивирован'}, status=status.HTTP_200_OK)


# Админские представления
class AdminRoleListView(APIView):
    @method_decorator(permission_required('user', 'read_all'))
    def get(self, request):
        roles = Role.objects.all()
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)

    @method_decorator(permission_required('user', 'create'))
    def post(self, request):
        serializer = RoleSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminAccessRuleListView(APIView):
    @method_decorator(permission_required('user', 'read_all'))
    def get(self, request):
        rules = AccessRule.objects.all()
        serializer = AccessRuleSerializer(rules, many=True)
        return Response(serializer.data)

    @method_decorator(permission_required('user', 'create'))
    def post(self, request):
        serializer = AccessRuleCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminAccessRuleDetailView(APIView):
    @method_decorator(permission_required('user', 'read_all'))
    def get(self, request, pk):
        try:
            rule = AccessRule.objects.get(pk=pk)
            serializer = AccessRuleSerializer(rule)
            return Response(serializer.data)
        except AccessRule.DoesNotExist:
            return Response({'error': 'Rule not found'}, status=status.HTTP_404_NOT_FOUND)

    @method_decorator(permission_required('user', 'update_all'))
    def put(self, request, pk):
        try:
            rule = AccessRule.objects.get(pk=pk)
            serializer = AccessRuleCreateSerializer(rule, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except AccessRule.DoesNotExist:
            return Response({'error': 'Rule not found'}, status=status.HTTP_404_NOT_FOUND)

    @method_decorator(permission_required('user', 'delete_all'))
    def delete(self, request, pk):
        try:
            rule = AccessRule.objects.get(pk=pk)
            rule.delete()
            return Response({'message': 'Rule deleted successfully'}, status=status.HTTP_204_NO_CONTENT)
        except AccessRule.DoesNotExist:
            return Response({'error': 'Rule not found'}, status=status.HTTP_404_NOT_FOUND)


# Mock представления
class MockProductListView(APIView):
    def get(self, request):
        if not hasattr(request, 'user'):
            return Response({'error': 'Authentication required'}, status=401)

        # Mock данные для продуктов
        mock_products = [
            {"id": 1, "name": "Ноутбук", "price": 1000, "owner_id": 1},
            {"id": 2, "name": "Телефон", "price": 500, "owner_id": 2},
            {"id": 3, "name": "Наушники", "price": 100, "owner_id": 1},
        ]

        # Фильтруем по правам
        if check_permission(request.user, 'product', 'read_all'):
            return Response(mock_products)
        elif check_permission(request.user, 'product', 'read'):
            user_products = [p for p in mock_products if p['owner_id'] == request.user.id]
            return Response(user_products)
        else:
            return Response({'error': 'Permission denied'}, status=403)


class MockOrderListView(APIView):
    def get(self, request):
        if not hasattr(request, 'user'):
            return Response({'error': 'Authentication required'}, status=401)

        # Mock данные для заказов
        mock_orders = [
            {"id": 1, "product": "Ноутбук", "status": "доставлен", "owner_id": 1},
            {"id": 2, "product": "Телефон", "status": "в обработке", "owner_id": 2},
            {"id": 3, "product": "Наушники", "status": "отменен", "owner_id": 1},
        ]

        # Фильтруем по правам
        if check_permission(request.user, 'order', 'read_all'):
            return Response(mock_orders)
        elif check_permission(request.user, 'order', 'read'):
            user_orders = [o for o in mock_orders if o['owner_id'] == request.user.id]
            return Response(user_orders)
        else:
            return Response({'error': 'Permission denied'}, status=403)
