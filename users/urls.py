from django.urls import path
from .views import (
    RegisterView, LoginView, LogoutView, UserProfileView,
    AdminRoleListView, AdminAccessRuleListView, AdminAccessRuleDetailView,
    MockProductListView, MockOrderListView
)

urlpatterns = [
    # Аутентификация
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('me/', UserProfileView.as_view(), name='user-profile'),

    # Админка
    path('admin/roles/', AdminRoleListView.as_view(), name='admin-roles'),
    path('admin/access-rules/', AdminAccessRuleListView.as_view(), name='admin-access-rules'),
    path('admin/access-rules/<int:pk>/', AdminAccessRuleDetailView.as_view(), name='admin-access-rule-detail'),

    # Mock объекты
    path('mock/products/', MockProductListView.as_view(), name='mock-products'),
    path('mock/orders/', MockOrderListView.as_view(), name='mock-orders'),
]