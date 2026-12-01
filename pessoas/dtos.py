from dataclasses import asdict, dataclass
from datetime import date


@dataclass
class PessoaDTO:
    nome: str
    data_nasc: date
    cpf: str
    sexo: str
    altura: float
    peso: float
    id: int | None = None

    @classmethod
    def from_model(cls, pessoa):
        return cls(
            nome=pessoa.nome,
            data_nasc=pessoa.data_nasc,
            cpf=pessoa.cpf,
            sexo=pessoa.sexo,
            altura=pessoa.altura,
            peso=pessoa.peso,
            id=pessoa.id,
        )

    def to_dict(self):
        data = asdict(self)
        data['data_nasc'] = self.data_nasc.isoformat()
        return {'id': data.pop('id'), **data}
