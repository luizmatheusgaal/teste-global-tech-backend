from django.urls import path

from .controllers import LoginController, MeController, RefreshTokenController

urlpatterns = [
    path('login/', LoginController.as_view(), name='auth-login'),
    path('refresh/', RefreshTokenController.as_view(), name='auth-refresh'),
    path('me/', MeController.as_view(), name='auth-me'),
]
