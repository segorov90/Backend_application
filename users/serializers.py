# users/serializers.py
from rest_framework import serializers
from users.models import User, Role, BusinessElement, AccessRule, Session
from datetime import datetime, timedelta
from django.conf import settings


# Аутентификация
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'middle_name', 'password', 'password_confirm']

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Пароли не совпадают")
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User(**validated_data)
        user.set_password(validated_data['password'])

        try:
            user_role = Role.objects.get(name='user')
            user.role = user_role
        except Role.DoesNotExist:
            pass

        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        try:
            user = User.objects.get(email=email, is_active=True)
        except User.DoesNotExist:
            raise serializers.ValidationError("Неверный email или пароль")

        if not user.check_password(password):
            raise serializers.ValidationError("Неверный email или пароль")

        token = user.generate_jwt()
        expires_at = datetime.utcnow() + timedelta(days=settings.JWT_EXPIRATION_DAYS)

        Session.objects.create(
            user=user,
            token=token,
            expires_at=expires_at
        )

        data['user'] = user
        data['token'] = token
        return data


# Пользователь
class UserSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'middle_name',
                  'is_active', 'role', 'role_name', 'created_at', 'updated_at']
        read_only_fields = ['id', 'email', 'is_active', 'role', 'created_at', 'updated_at']


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'middle_name']


# Админка - Роли
class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['id', 'name', 'description']


# Админка - Бизнес-элементы
class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = ['id', 'name', 'description']


# Админка - Правила доступа
class AccessRuleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    element_name = serializers.CharField(source='element.name', read_only=True)
    role = serializers.PrimaryKeyRelatedField(queryset=Role.objects.all())
    element = serializers.PrimaryKeyRelatedField(queryset=BusinessElement.objects.all())

    class Meta:
        model = AccessRule
        fields = [
            'id', 'role', 'role_name', 'element', 'element_name',
            'can_read', 'can_read_all', 'can_create', 'can_update',
            'can_update_all', 'can_delete', 'can_delete_all'
        ]


class AccessRuleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessRule
        fields = [
            'role', 'element', 'can_read', 'can_read_all',
            'can_create', 'can_update', 'can_update_all',
            'can_delete', 'can_delete_all'
        ]

    def validate(self, data):
        # Проверяем, что правило для этой роли и элемента еще не существует
        role = data.get('role')
        element = data.get('element')

        if AccessRule.objects.filter(role=role, element=element).exists():
            # Если это обновление существующей записи
            if self.instance:
                return data
            raise serializers.ValidationError(
                "Правило доступа для этой роли и элемента уже существует"
            )
        return data