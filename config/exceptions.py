from rest_framework.views import exception_handler


def _extrair_mensagens(data):
    """Extrai mensagens de erro legíveis a partir da estrutura retornada pelo DRF."""
    if isinstance(data, dict):
        if 'detail' in data:
            return [str(data['detail'])]
        mensagens = []
        for valor in data.values():
            mensagens.extend(_extrair_mensagens(valor))
        return mensagens
    if isinstance(data, list):
        mensagens = []
        for item in data:
            mensagens.extend(_extrair_mensagens(item))
        return mensagens
    return [str(data)]


def custom_exception_handler(exc, context):
    """Padroniza respostas de erro da API no formato {'msg': '...'}."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    mensagens = list(dict.fromkeys(_extrair_mensagens(response.data)))
    response.data = {'msg': ' '.join(mensagens)}
    return response
