from django.urls import path

from .controllers import PessoaDetailController, PessoaListController, PessoaPesoIdealController

urlpatterns = [
    path('', PessoaListController.as_view(), name='pessoa-list'),
    path('<int:pessoa_id>/', PessoaDetailController.as_view(), name='pessoa-detail'),
    path('<int:pessoa_id>/peso-ideal/', PessoaPesoIdealController.as_view(), name='pessoa-peso-ideal'),
]
