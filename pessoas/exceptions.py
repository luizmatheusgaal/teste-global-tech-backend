class PessoaError(Exception):
    pass


class PessoaNaoEncontrada(PessoaError):
    def __init__(self, pessoa_id):
        super().__init__(f'Pessoa com id {pessoa_id} não encontrada.')


class CpfJaCadastrado(PessoaError):
    def __init__(self, cpf):
        super().__init__(f'CPF {cpf} já cadastrado.')
