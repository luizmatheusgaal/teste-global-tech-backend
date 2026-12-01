# Teste Global Tech - Backend

API REST em Django + Django REST Framework + PostgreSQL para o cadastro da entidade **Pessoa**.

## Arquitetura

O fluxo de uma requisição segue as camadas pedidas no teste:

```
HTTP (JSON) -> Controller -> Service (DTO) -> Task -> Model (ORM) -> PostgreSQL
```

| Camada            | Arquivo                   | Responsabilidade                                                                 |
|-------------------|---------------------------|----------------------------------------------------------------------------------|
| Controller        | `pessoas/controllers.py`  | Recebe a requisição REST, valida o JSON e converte em `PessoaDTO`.               |
| Serializer        | `pessoas/serializers.py`  | Validação e normalização de entrada (CPF, sexo, datas, altura, valores positivos). |
| DTO               | `pessoas/dtos.py`         | `PessoaDTO(nome, data_nasc, cpf, sexo, altura, peso)`.                           |
| Service           | `pessoas/services.py`     | Regras de orquestração, normalização de filtros e transações.                    |
| Task              | `pessoas/tasks.py`        | Executa incluir, alterar, excluir e pesquisar no banco.                          |
| Model (ORM)       | `pessoas/models.py`       | Mapeamento objeto-relacional e `calcular_peso_ideal()`.                          |
| Exception Handler | `config/exceptions.py`    | Padroniza todas as respostas de erro da API no formato `{"msg": "..."}`.         |

## Endpoints

| Método | URL                               | Ação                                   |
|--------|-----------------------------------|----------------------------------------|
| POST   | `/api/auth/login/`                | Autenticar usuário (JWT)               |
| POST   | `/api/auth/refresh/`              | Renovar access token                   |
| GET    | `/api/auth/me/`                   | Dados do usuário autenticado           |
| GET    | `/api/pessoas/?nome=&cpf=`        | Pesquisar (filtros opcionais)          |
| POST   | `/api/pessoas/`                   | Incluir                                |
| GET    | `/api/pessoas/{id}/`              | Buscar por id                          |
| PUT    | `/api/pessoas/{id}/`              | Alterar                                |
| DELETE | `/api/pessoas/{id}/`              | Excluir                                |
| GET    | `/api/pessoas/{id}/peso-ideal/`   | Calcular peso ideal                    |

Exemplo de payload:

```json
{
  "nome": "Maria Souza",
  "data_nasc": "1995-03-10",
  "cpf": "529.982.247-25",
  "sexo": "F",
  "altura": 1.65,
  "peso": 60.5
}
```

- Se `altura` for enviada sem `.` ou `,` e for maior que `3` (ex: `165`), o valor é automaticamente dividido por `100` (`1.65`).
- Códigos de retorno: `400` para dados inválidos, `401` para falha de autenticação, `404` para pessoa inexistente e `409` para CPF já cadastrado.
- Todas as respostas de erro seguem o formato:

```json
{
  "msg": "Mensagem descritiva do erro."
}
```

Fórmula do peso ideal:

- Homens: `(72.7 * altura) - 58`
- Mulheres: `(62.1 * altura) - 44.7`

## Como rodar

Pré-requisitos: Python 3.12+ e PostgreSQL.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # ajuste as variáveis e exporte-as no shell
createdb global_tech

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

A API ficará disponível em `http://localhost:8000/api/pessoas/`. O CORS já está liberado para o
frontend Angular em `http://localhost:4200` (configurável via `CORS_ALLOWED_ORIGINS`).

## Testes

O projeto foi desenvolvido com TDD usando `pytest` + `pytest-django`:

```bash
pytest
```
