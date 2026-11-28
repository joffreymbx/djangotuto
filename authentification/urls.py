from django.urls import path

from .views import LoginAPIView, LogoutAPIView, RefreshAPIView

urlpatterns = [
    path('auth/login/', LoginAPIView.as_view(), name='login'),
    path('auth/refresh/', RefreshAPIView.as_view(), name='token_refresh'),
    path('auth/logout/', LogoutAPIView.as_view(), name='logout'),
]
