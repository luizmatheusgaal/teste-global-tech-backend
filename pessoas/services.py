from django.db import transaction

from .tasks import PessoaTask
from .validators import somente_digitos


class PessoaService:
    def __init__(self, task=None):
        self.task = task or PessoaTask()

    @transaction.atomic
    def incluir(self, dto):
        return self.task.incluir(dto)

    @transaction.atomic
    def alterar(self, pessoa_id, dto):
        return self.task.alterar(pessoa_id, dto)

    @transaction.atomic
    def excluir(self, pessoa_id):
        self.task.excluir(pessoa_id)

    def pesquisar(self, nome=None, cpf=None):
        nome = (nome or '').strip() or None
        cpf = somente_digitos(cpf) or None
        return self.task.pesquisar(nome=nome, cpf=cpf)

    def buscar_por_id(self, pessoa_id):
        return self.task.buscar_por_id(pessoa_id)

    def calcular_peso_ideal(self, pessoa_id):
        return self.task.calcular_peso_ideal(pessoa_id)
