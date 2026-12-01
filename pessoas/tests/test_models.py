from datetime import date

import pytest

from pessoas.models import Pessoa


def make_pessoa(**kwargs):
    data = {
        'nome': 'João da Silva',
        'data_nasc': date(1990, 5, 20),
        'cpf': '12345678909',
        'sexo': 'M',
        'altura': 1.80,
        'peso': 80.0,
    }
    data.update(kwargs)
    return Pessoa(**data)


def test_calcular_peso_ideal_masculino():
    pessoa = make_pessoa(sexo='M', altura=1.80)
    assert pessoa.calcular_peso_ideal() == pytest.approx(72.7 * 1.80 - 58, abs=0.01)


def test_calcular_peso_ideal_feminino():
    pessoa = make_pessoa(sexo='F', altura=1.65)
    assert pessoa.calcular_peso_ideal() == pytest.approx(62.1 * 1.65 - 44.7, abs=0.01)


def test_calcular_peso_ideal_retorna_duas_casas_decimais():
    pessoa = make_pessoa(sexo='F', altura=1.70)
    assert pessoa.calcular_peso_ideal() == 60.87


@pytest.mark.django_db
def test_cpf_deve_ser_unico():
    from django.db import IntegrityError

    make_pessoa().save()

    with pytest.raises(IntegrityError):
        make_pessoa().save()
