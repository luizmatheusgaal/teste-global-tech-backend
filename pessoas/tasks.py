from dataclasses import asdict

from .dtos import PessoaDTO
from .exceptions import CpfJaCadastrado, PessoaNaoEncontrada
from .models import Pessoa


class PessoaTask:
    def incluir(self, dto):
        self._validar_cpf_disponivel(dto.cpf)
        pessoa = Pessoa.objects.create(**self._campos(dto))
        return PessoaDTO.from_model(pessoa)

    def alterar(self, pessoa_id, dto):
        pessoa = self._get(pessoa_id)
        self._validar_cpf_disponivel(dto.cpf, ignorar_id=pessoa.id)
        for campo, valor in self._campos(dto).items():
            setattr(pessoa, campo, valor)
        pessoa.save()
        return PessoaDTO.from_model(pessoa)

    def excluir(self, pessoa_id):
        self._get(pessoa_id).delete()

    def pesquisar(self, nome=None, cpf=None):
        queryset = Pessoa.objects.all()
        if nome:
            queryset = queryset.filter(nome__icontains=nome)
        if cpf:
            queryset = queryset.filter(cpf=cpf)
        return [PessoaDTO.from_model(pessoa) for pessoa in queryset]

    def buscar_por_id(self, pessoa_id):
        return PessoaDTO.from_model(self._get(pessoa_id))

    def calcular_peso_ideal(self, pessoa_id):
        return self._get(pessoa_id).calcular_peso_ideal()

    def _get(self, pessoa_id):
        try:
            return Pessoa.objects.get(id=pessoa_id)
        except Pessoa.DoesNotExist:
            raise PessoaNaoEncontrada(pessoa_id)

    def _validar_cpf_disponivel(self, cpf, ignorar_id=None):
        if Pessoa.objects.filter(cpf=cpf).exclude(id=ignorar_id).exists():
            raise CpfJaCadastrado(cpf)

    @staticmethod
    def _campos(dto):
        campos = asdict(dto)
        campos.pop('id')
        return campos
