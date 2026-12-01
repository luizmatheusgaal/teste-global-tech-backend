from datetime import date

from rest_framework import serializers

from .dtos import PessoaDTO
from .models import Pessoa
from .validators import cpf_valido, somente_digitos


class PessoaSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    nome = serializers.CharField(max_length=150)
    data_nasc = serializers.DateField()
    cpf = serializers.CharField(max_length=14)
    sexo = serializers.ChoiceField(choices=Pessoa.Sexo.choices)
    altura = serializers.FloatField(min_value=0.01)
    peso = serializers.FloatField(min_value=0.01)

    @staticmethod
    def _normalizar_altura(valor):
        """Converte altura informada em centímetros (inteiro > 3 sem '.' ou ',') para metros."""
        if isinstance(valor, bool):
            return valor
        if isinstance(valor, int):
            return valor / 100 if valor > 3 else valor
        if isinstance(valor, str):
            texto = valor.strip()
            if '.' not in texto and ',' not in texto:
                try:
                    numero = int(texto)
                except ValueError:
                    return valor
                return numero / 100 if numero > 3 else valor
        return valor

    def to_internal_value(self, data):
        if isinstance(data, dict):
            updates = {}
            if isinstance(data.get('sexo'), str):
                updates['sexo'] = data['sexo'].upper()
            if 'altura' in data:
                updates['altura'] = self._normalizar_altura(data['altura'])
            if updates:
                data = {**data, **updates}
        return super().to_internal_value(data)

    def validate_nome(self, value):
        return value.strip()

    def validate_cpf(self, value):
        if not cpf_valido(value):
            raise serializers.ValidationError('CPF inválido.')
        return somente_digitos(value)

    def validate_data_nasc(self, value):
        if value > date.today():
            raise serializers.ValidationError('Data de nascimento não pode ser futura.')
        return value

    def to_dto(self):
        return PessoaDTO(**self.validated_data)
