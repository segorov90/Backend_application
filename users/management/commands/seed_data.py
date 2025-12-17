from django.core.management.base import BaseCommand
from users.models import Role, BusinessElement, AccessRule, User


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def handle(self, *args, **options):
        # Создаём роли
        admin_role, _ = Role.objects.get_or_create(name='admin', description='Администратор')
        user_role, _ = Role.objects.get_or_create(name='user', description='Обычный пользователь')

        # Создаём бизнес-элементы
        user_element, _ = BusinessElement.objects.get_or_create(
            name='user',
            description='Пользователи системы'
        )
        product_element, _ = BusinessElement.objects.get_or_create(
            name='product',
            description='Товары'
        )
        order_element, _ = BusinessElement.objects.get_or_create(
            name='order',
            description='Заказы'
        )

        # Настраиваем права для админа
        AccessRule.objects.get_or_create(
            role=admin_role,
            element=user_element,
            can_read=True,
            can_read_all=True,
            can_create=True,
            can_update=True,
            can_update_all=True,
            can_delete=True,
            can_delete_all=True
        )

        AccessRule.objects.get_or_create(
            role=admin_role,
            element=product_element,
            can_read=True,
            can_read_all=True,
            can_create=True,
            can_update=True,
            can_update_all=True,
            can_delete=True,
            can_delete_all=True
        )

        AccessRule.objects.get_or_create(
            role=admin_role,
            element=order_element,
            can_read=True,
            can_read_all=True,
            can_create=True,
            can_update=True,
            can_update_all=True,
            can_delete=True,
            can_delete_all=True
        )

        # Настраиваем права для обычного пользователя
        AccessRule.objects.get_or_create(
            role=user_role,
            element=user_element,
            can_read=True,
            can_read_all=False,
            can_create=False,
            can_update=True,
            can_update_all=False,
            can_delete=False,
            can_delete_all=False
        )

        AccessRule.objects.get_or_create(
            role=user_role,
            element=product_element,
            can_read=True,
            can_read_all=True,
            can_create=False,
            can_update=False,
            can_update_all=False,
            can_delete=False,
            can_delete_all=False
        )

        AccessRule.objects.get_or_create(
            role=user_role,
            element=order_element,
            can_read=True,
            can_read_all=False,
            can_create=True,
            can_update=True,
            can_update_all=False,
            can_delete=False,
            can_delete_all=False
        )

        # Создаём тестового админа
        if not User.objects.filter(email='admin@example.com').exists():
            admin = User(
                email='admin@example.com',
                first_name='Admin',
                last_name='System',
                is_active=True,
                role=admin_role
            )
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('Создан админ: admin@example.com / admin123'))

        # Создаём тестового пользователя
        if not User.objects.filter(email='user@example.com').exists():
            user = User(
                email='user@example.com',
                first_name='John',
                last_name='Doe',
                is_active=True,
                role=user_role
            )
            user.set_password('user123')
            user.save()
            self.stdout.write(self.style.SUCCESS('Создан пользователь: user@example.com / user123'))

        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы!'))