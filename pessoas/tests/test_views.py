from datetime import date

import pytest
from rest_framework.test import APIClient

from pessoas.models import Pessoa

pytestmark = pytest.mark.django_db

URL = '/api/pessoas/'


def payload(**kwargs):
    data = {
        'nome': 'Fernanda Rocha',
        'data_nasc': '1992-07-04',
        'cpf': '529.982.247-25',
        'sexo': 'F',
        'altura': 1.70,
        'peso': 65.0,
    }
    data.update(kwargs)
    return data


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def pessoa():
    return Pessoa.objects.create(
        nome='Ricardo Nunes', data_nasc=date(1985, 2, 1), cpf='11144477735',
        sexo='M', altura=1.80, peso=85.0,
    )


class TestIncluir:
    def test_cria_pessoa(self, client):
        response = client.post(URL, payload(), format='json')

        assert response.status_code == 201
        body = response.json()
        assert body['id'] is not None
        assert body['cpf'] == '52998224725'
        assert body['data_nasc'] == '1992-07-04'
        assert Pessoa.objects.filter(id=body['id']).exists()

    def test_payload_invalido_retorna_400(self, client):
        response = client.post(URL, payload(cpf='123', sexo='X'), format='json')

        assert response.status_code == 400
        body = response.json()
        assert list(body.keys()) == ['msg']
        assert isinstance(body['msg'], str) and body['msg']

    def test_cpf_duplicado_retorna_409(self, client, pessoa):
        response = client.post(URL, payload(cpf=pessoa.cpf), format='json')

        assert response.status_code == 409
        body = response.json()
        assert list(body.keys()) == ['msg']
        assert isinstance(body['msg'], str) and body['msg']


class TestPesquisar:
    def test_lista_todos(self, client, pessoa):
        response = client.get(URL)

        assert response.status_code == 200
        assert [p['id'] for p in response.json()] == [pessoa.id]

    def test_filtra_por_nome_e_cpf(self, client, pessoa):
        client.post(URL, payload(), format='json')

        por_nome = client.get(URL, {'nome': 'fernanda'}).json()
        por_cpf = client.get(URL, {'cpf': '111.444.777-35'}).json()

        assert [p['nome'] for p in por_nome] == ['Fernanda Rocha']
        assert [p['nome'] for p in por_cpf] == ['Ricardo Nunes']

    def test_busca_por_id(self, client, pessoa):
        response = client.get(f'{URL}{pessoa.id}/')

        assert response.status_code == 200
        assert response.json()['nome'] == 'Ricardo Nunes'

    def test_busca_por_id_inexistente_retorna_404(self, client):
        response = client.get(f'{URL}999/')

        assert response.status_code == 404


class TestAlterar:
    def test_altera_pessoa(self, client, pessoa):
        response = client.put(
            f'{URL}{pessoa.id}/', payload(nome='Ricardo Alterado', cpf=pessoa.cpf, sexo='M'), format='json',
        )

        assert response.status_code == 200
        assert response.json()['nome'] == 'Ricardo Alterado'
        pessoa.refresh_from_db()
        assert pessoa.nome == 'Ricardo Alterado'

    def test_pessoa_inexistente_retorna_404(self, client):
        response = client.put(f'{URL}999/', payload(), format='json')

        assert response.status_code == 404

    def test_payload_invalido_retorna_400(self, client, pessoa):
        response = client.put(f'{URL}{pessoa.id}/', payload(altura=-1), format='json')

        assert response.status_code == 400
        body = response.json()
        assert list(body.keys()) == ['msg']
        assert isinstance(body['msg'], str) and body['msg']


class TestExcluir:
    def test_exclui_pessoa(self, client, pessoa):
        response = client.delete(f'{URL}{pessoa.id}/')

        assert response.status_code == 204
        assert not Pessoa.objects.filter(id=pessoa.id).exists()

    def test_pessoa_inexistente_retorna_404(self, client):
        response = client.delete(f'{URL}999/')

        assert response.status_code == 404


class TestPesoIdeal:
    def test_retorna_peso_ideal(self, client, pessoa):
        response = client.get(f'{URL}{pessoa.id}/peso-ideal/')

        assert response.status_code == 200
        assert response.json() == {'id': pessoa.id, 'nome': 'Ricardo Nunes', 'peso_ideal': 72.86}

    def test_pessoa_inexistente_retorna_404(self, client):
        response = client.get(f'{URL}999/peso-ideal/')

        assert response.status_code == 404
