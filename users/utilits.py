from users.models import AccessRule, BusinessElement


def check_permission(user, element_name, action, object_owner_id=None):
    """
    Проверяет, есть ли у пользователя право на действие с объектом.

    :param user: объект User
    :param element_name: имя бизнес-элемента (например, 'product')
    :param action: действие ('read', 'create', 'update', 'delete')
    :param object_owner_id: ID владельца объекта (для проверки прав на свои объекты)
    :return: bool
    """
    if not user.role:
        return False

    try:
        element = BusinessElement.objects.get(name=element_name)
    except BusinessElement.DoesNotExist:
        return False

    try:
        rule = AccessRule.objects.get(role=user.role, element=element)
    except AccessRule.DoesNotExist:
        return False

    # Определяем, какое право проверять
    if action == 'read':
        if rule.can_read_all:
            return True
        elif rule.can_read and object_owner_id and user.id == object_owner_id:
            return True
        return False

    elif action == 'create':
        return rule.can_create

    elif action == 'update':
        if rule.can_update_all:
            return True
        elif rule.can_update and object_owner_id and user.id == object_owner_id:
            return True
        return False

    elif action == 'delete':
        if rule.can_delete_all:
            return True
        elif rule.can_delete and object_owner_id and user.id == object_owner_id:
            return True
        return False

    return False