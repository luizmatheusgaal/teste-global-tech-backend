from datetime import date

import pytest

from pessoas.dtos import PessoaDTO
from pessoas.exceptions import CpfJaCadastrado, PessoaNaoEncontrada
from pessoas.models import Pessoa
from pessoas.tasks import PessoaTask

pytestmark = pytest.mark.django_db


def make_dto(**kwargs):
    data = {
        'nome': 'Carlos Lima',
        'data_nasc': date(1988, 1, 15),
        'cpf': '52998224725',
        'sexo': 'M',
        'altura': 1.75,
        'peso': 78.0,
    }
    data.update(kwargs)
    return PessoaDTO(**data)


@pytest.fixture
def task():
    return PessoaTask()


class TestIncluir:
    def test_persiste_e_retorna_dto_com_id(self, task):
        dto = task.incluir(make_dto())

        assert dto.id is not None
        assert Pessoa.objects.filter(id=dto.id, cpf='52998224725').exists()

    def test_nao_permite_cpf_duplicado(self, task):
        task.incluir(make_dto())
        with pytest.raises(CpfJaCadastrado):
            task.incluir(make_dto(nome='Outro'))


class TestAlterar:
    def test_atualiza_campos(self, task):
        criado = task.incluir(make_dto())
        alterado = task.alterar(criado.id, make_dto(nome='Carlos Alterado', peso=82.5))

        assert alterado.id == criado.id
        assert alterado.nome == 'Carlos Alterado'
        pessoa = Pessoa.objects.get(id=criado.id)
        assert pessoa.nome == 'Carlos Alterado'
        assert pessoa.peso == 82.5

    def test_pessoa_inexistente(self, task):
        with pytest.raises(PessoaNaoEncontrada):
            task.alterar(999, make_dto())

    def test_nao_permite_cpf_de_outra_pessoa(self, task):
        task.incluir(make_dto())
        outra = task.incluir(make_dto(cpf='11144477735'))

        with pytest.raises(CpfJaCadastrado):
            task.alterar(outra.id, make_dto(cpf='52998224725'))

    def test_permite_manter_o_proprio_cpf(self, task):
        criado = task.incluir(make_dto())
        alterado = task.alterar(criado.id, make_dto(altura=1.80))
        assert alterado.altura == 1.80


class TestExcluir:
    def test_remove_pessoa(self, task):
        criado = task.incluir(make_dto())
        task.excluir(criado.id)
        assert not Pessoa.objects.filter(id=criado.id).exists()

    def test_pessoa_inexistente(self, task):
        with pytest.raises(PessoaNaoEncontrada):
            task.excluir(999)


class TestPesquisar:
    @pytest.fixture(autouse=True)
    def pessoas(self, task):
        task.incluir(make_dto(nome='Ana Paula', cpf='52998224725', sexo='F'))
        task.incluir(make_dto(nome='Bruno Alves', cpf='11144477735'))
        task.incluir(make_dto(nome='Paulo Mendes', cpf='39053344705'))

    def test_sem_filtros_retorna_todos_ordenados_por_nome(self, task):
        resultado = task.pesquisar()
        assert [p.nome for p in resultado] == ['Ana Paula', 'Bruno Alves', 'Paulo Mendes']

    def test_filtra_por_nome_parcial_sem_diferenciar_maiusculas(self, task):
        resultado = task.pesquisar(nome='paul')
        assert [p.nome for p in resultado] == ['Ana Paula', 'Paulo Mendes']

    def test_filtra_por_cpf(self, task):
        resultado = task.pesquisar(cpf='11144477735')
        assert [p.nome for p in resultado] == ['Bruno Alves']

    def test_retorna_lista_vazia_sem_resultado(self, task):
        assert task.pesquisar(nome='inexistente') == []


class TestBuscarPorId:
    def test_retorna_dto(self, task):
        criado = task.incluir(make_dto())
        assert task.buscar_por_id(criado.id) == criado

    def test_pessoa_inexistente(self, task):
        with pytest.raises(PessoaNaoEncontrada):
            task.buscar_por_id(999)


class TestCalcularPesoIdeal:
    def test_retorna_peso_ideal_da_pessoa(self, task):
        criado = task.incluir(make_dto(sexo='M', altura=1.80))
        assert task.calcular_peso_ideal(criado.id) == 72.86

    def test_pessoa_inexistente(self, task):
        with pytest.raises(PessoaNaoEncontrada):
            task.calcular_peso_ideal(999)
