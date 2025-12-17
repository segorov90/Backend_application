from django.http import JsonResponse
from functools import wraps
from users.utils import check_permission


def permission_required(element_name, action):
    """
    Декоратор для проверки прав доступа к эндпоинту.

    :param element_name: имя бизнес-элемента
    :param action: действие ('read', 'create', 'update', 'delete')
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            if not hasattr(request, 'user'):
                return JsonResponse({'error': 'Authentication required'}, status=401)

            # Для действий с конкретными объектами можно передать owner_id
            object_owner_id = kwargs.get('owner_id', None)

            if check_permission(request.user, element_name, action, object_owner_id):
                return view_func(request, *args, **kwargs)
            else:
                return JsonResponse({'error': 'Permission denied'}, status=403)

        return wrapped_view

    return decorator