import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

LOGIN_URL = '/api/auth/login/'
REFRESH_URL = '/api/auth/refresh/'
ME_URL = '/api/auth/me/'


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(
        username='admin',
        email='admin@example.com',
        password='strong-password-123',
        first_name='Admin',
        last_name='User',
    )


class TestLogin:
    def test_login_valido_retorna_tokens_jwt(self, client, user):
        response = client.post(
            LOGIN_URL,
            {'username': 'admin', 'password': 'strong-password-123'},
            format='json',
        )

        assert response.status_code == 200
        body = response.json()
        assert 'access' in body and isinstance(body['access'], str)
        assert 'refresh' in body and isinstance(body['refresh'], str)

    def test_login_senha_invalida_retorna_401(self, client, user):
        response = client.post(
            LOGIN_URL,
            {'username': 'admin', 'password': 'wrong-password'},
            format='json',
        )

        assert response.status_code == 401

    def test_login_usuario_inativo_retorna_401(self, client, user):
        user.is_active = False
        user.save()

        response = client.post(
            LOGIN_URL,
            {'username': 'admin', 'password': 'strong-password-123'},
            format='json',
        )

        assert response.status_code == 401

    def test_login_campos_ausentes_retorna_400(self, client):
        response = client.post(LOGIN_URL, {}, format='json')

        assert response.status_code == 400
        body = response.json()
        assert list(body.keys()) == ['msg']
        assert isinstance(body['msg'], str) and body['msg']


class TestRefresh:
    def test_refresh_valido_retorna_novo_access(self, client, user):
        login_resp = client.post(
            LOGIN_URL,
            {'username': 'admin', 'password': 'strong-password-123'},
            format='json',
        )
        refresh_token = login_resp.json()['refresh']

        response = client.post(REFRESH_URL, {'refresh': refresh_token}, format='json')

        assert response.status_code == 200
        assert 'access' in response.json()

    def test_refresh_invalido_retorna_401(self, client):
        response = client.post(REFRESH_URL, {'refresh': 'invalid-token'}, format='json')

        assert response.status_code == 401


class TestMe:
    def test_me_autenticado_retorna_usuario(self, client, user):
        login_resp = client.post(
            LOGIN_URL,
            {'username': 'admin', 'password': 'strong-password-123'},
            format='json',
        )
        access_token = login_resp.json()['access']

        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        response = client.get(ME_URL)

        assert response.status_code == 200
        assert response.json() == {
            'id': user.id,
            'username': 'admin',
            'email': 'admin@example.com',
            'first_name': 'Admin',
            'last_name': 'User',
        }

    def test_me_sem_token_retorna_401(self, client):
        response = client.get(ME_URL)

        assert response.status_code == 401

    def test_me_token_invalido_retorna_401(self, client):
        client.credentials(HTTP_AUTHORIZATION='Bearer invalid.jwt.token')
        response = client.get(ME_URL)

        assert response.status_code == 401
