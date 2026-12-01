from django.db import models


class Pessoa(models.Model):
    class Sexo(models.TextChoices):
        MASCULINO = 'M', 'Masculino'
        FEMININO = 'F', 'Feminino'

    nome = models.CharField(max_length=150)
    data_nasc = models.DateField()
    cpf = models.CharField(max_length=11, unique=True)
    sexo = models.CharField(max_length=1, choices=Sexo.choices)
    altura = models.FloatField()
    peso = models.FloatField()

    class Meta:
        db_table = 'pessoa'
        ordering = ['nome']

    def __str__(self):
        return f'{self.nome} ({self.cpf})'

    def calcular_peso_ideal(self):
        if self.sexo == self.Sexo.MASCULINO:
            return round((72.7 * self.altura) - 58, 2)
        return round((62.1 * self.altura) - 44.7, 2)
