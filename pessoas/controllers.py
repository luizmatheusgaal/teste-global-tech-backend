from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .exceptions import CpfJaCadastrado, PessoaNaoEncontrada
from .serializers import PessoaSerializer
from .services import PessoaService


class BasePessoaController(APIView):
    service_class = PessoaService

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.service = self.service_class()

    def handle_exception(self, exc):
        if isinstance(exc, PessoaNaoEncontrada):
            return Response({'msg': str(exc)}, status=status.HTTP_404_NOT_FOUND)

        if isinstance(exc, CpfJaCadastrado):
            return Response({'msg': str(exc)}, status=status.HTTP_409_CONFLICT)

        return super().handle_exception(exc)

    @staticmethod
    def validar(data):
        serializer = PessoaSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        return serializer.to_dto()


class PessoaListController(BasePessoaController):
    def get(self, request):
        pessoas = self.service.pesquisar(
            nome=request.query_params.get('nome'),
            cpf=request.query_params.get('cpf'),
        )
        return Response([pessoa.to_dict() for pessoa in pessoas])

    def post(self, request):
        pessoa = self.service.incluir(self.validar(request.data))
        return Response(pessoa.to_dict(), status=status.HTTP_201_CREATED)


class PessoaDetailController(BasePessoaController):
    def get(self, request, pessoa_id):
        return Response(self.service.buscar_por_id(pessoa_id).to_dict())

    def put(self, request, pessoa_id):
        pessoa = self.service.alterar(pessoa_id, self.validar(request.data))
        return Response(pessoa.to_dict())

    def delete(self, request, pessoa_id):
        self.service.excluir(pessoa_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PessoaPesoIdealController(BasePessoaController):
    def get(self, request, pessoa_id):
        pessoa = self.service.buscar_por_id(pessoa_id)
        return Response({
            'id': pessoa.id,
            'nome': pessoa.nome,
            'peso_ideal': self.service.calcular_peso_ideal(pessoa_id),
        })
