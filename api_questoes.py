"""Consulta de questões e dicas para o servidor do jogo."""

import json
import os
import re
from http import HTTPStatus
from http.client import HTTPSConnection, HTTPException
from urllib.parse import urlencode, urlsplit


CAMPOS_BANCO = ("numero", "enunciado", "dificuldade", "alt_a", "alt_b", "alt_c", "alt_d")
CAMPOS_ALTERNATIVAS = ("alt_a", "alt_b", "alt_c", "alt_d")


class ErroConsultaSupabase(RuntimeError):
    def __init__(self, status: HTTPStatus, mensagem: str):
        super().__init__(mensagem)
        self.status = status


def buscar_questao(numero: int) -> dict | None:
    """Busca uma questão pelo número a partir do backend da integração."""
    questao = _buscar_registro(numero, CAMPOS_BANCO)
    if questao is None:
        return None

    alternativas = [questao[campo] for campo in CAMPOS_ALTERNATIVAS]

    return {
        "id": questao["numero"],
        "numero": questao["numero"],
        "enunciado": questao["enunciado"],
        "alternativas": alternativas,
        "pontuacao": None,
        "dificuldade": questao["dificuldade"],
    }


def buscar_correta(numero: int) -> int:
    """Busca apenas o índice da alternativa correta para validação no servidor."""
    questao = _buscar_registro(numero, ("numero", "correta"))
    if questao is None:
        raise ValueError(f"Questão {numero} não encontrada.")
    correta = questao["correta"]
    if type(correta) is not int:
        raise ErroConsultaSupabase(HTTPStatus.BAD_GATEWAY, "Resposta correta inválida no Supabase.")
    return correta


def buscar_dica(numero: int) -> str | None:
    """Lê a dica da questão pelo backend, após a migração no Supabase."""
    questao = _buscar_registro(numero, ("numero", "dica"))
    if questao is None:
        raise ValueError(f"Questão {numero} não encontrada.")
    dica = questao["dica"]
    if dica is not None and not isinstance(dica, str):
        raise ErroConsultaSupabase(HTTPStatus.BAD_GATEWAY, "Dica inválida recebida do Supabase.")
    return dica


def _buscar_registro(numero: int, campos: tuple[str, ...]) -> dict | None:
    if type(numero) is not int or numero <= 0:
        raise ValueError("Informe um número de questão inteiro positivo.")
    chave = os.environ.get("SUPABASE_SECRET_KEY", "").strip()
    if not chave.startswith("sb_secret_"):
        raise ValueError("Configure SUPABASE_SECRET_KEY no servidor do jogo.")
    endereco = urlsplit(os.environ.get("SUPABASE_URL", "").strip())
    if (
        endereco.scheme != "https"
        or not re.fullmatch(r"[a-z0-9-]+\.supabase\.co", endereco.netloc)
        or endereco.path not in ("", "/")
        or endereco.query
        or endereco.fragment
    ):
        raise ValueError("Configure SUPABASE_URL com a URL HTTPS original do projeto Supabase.")

    consulta = urlencode({
        "select": ",".join(campos),
        "numero": f"eq.{numero}",
        "limit": 2,
    })
    cabecalhos = {"apikey": chave, "Accept": "application/json"}

    conexao = HTTPSConnection(endereco.hostname, endereco.port, timeout=60)
    try:
        conexao.request("GET", f"/rest/v1/questoes?{consulta}", headers=cabecalhos)
        resposta = conexao.getresponse()
        if resposta.status == 401:
            raise ErroConsultaSupabase(HTTPStatus.UNAUTHORIZED, "Acesso ao Supabase não autenticado.")
        if resposta.status == 403:
            raise ErroConsultaSupabase(HTTPStatus.FORBIDDEN, "Consulta sem permissão no Supabase.")
        if resposta.status != 200:
            raise ErroConsultaSupabase(HTTPStatus.BAD_GATEWAY, "O Supabase não conseguiu devolver a questão.")
        resultados = json.loads(resposta.read())
    except TimeoutError as erro:
        raise ErroConsultaSupabase(HTTPStatus.GATEWAY_TIMEOUT, "O Supabase demorou para responder.") from erro
    except (OSError, HTTPException, ValueError) as erro:
        raise ErroConsultaSupabase(HTTPStatus.BAD_GATEWAY, "Falha ao consultar o Supabase.") from erro
    finally:
        conexao.close()

    if resultados == []:
        return None
    if (
        not isinstance(resultados, list)
        or len(resultados) != 1
        or not isinstance(resultados[0], dict)
        or not all(campo in resultados[0] for campo in campos)
        or str(resultados[0]["numero"]) != str(numero)
    ):
        raise ErroConsultaSupabase(HTTPStatus.BAD_GATEWAY, "Resposta inesperada do Supabase.")

    return resultados[0]