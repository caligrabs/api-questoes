import sqlite3

from api_questoes import buscar_dica
from pilha import Pilha


class TentativaDicas:
    def __init__(self, pilha: Pilha) -> None:
        self._pilha = pilha

    @property
    def restantes(self) -> int:
        return len(self._pilha)

    def revelar_proxima_dica(self) -> str | None:
        return self._pilha.desempilhar()


class ModuloDicas:
    def __init__(self, banco: sqlite3.Connection) -> None:
        banco.execute("SELECT numero, dica FROM questoes LIMIT 0")
        self._banco = banco

    def cadastrar_dica(self, questao_id: int, ordem: int, texto: str) -> int:
        if ordem != 1:
            raise ValueError("Cada questão tem uma única dica, de ordem 1.")
        cursor = self._banco.execute(
            "UPDATE questoes SET dica = ? WHERE numero = ? AND dica IS NULL",
            (texto.strip(), questao_id),
        )
        if cursor.rowcount != 1:
            raise sqlite3.IntegrityError(f"Questão {questao_id} inexistente ou com dica cadastrada.")
        return questao_id

    def iniciar_tentativa(self, questao_id: int) -> TentativaDicas:
        questao = self._banco.execute(
            "SELECT dica FROM questoes WHERE numero = ?", (questao_id,)
        ).fetchone()
        if questao is None:
            raise ValueError(f"Questão {questao_id} não encontrada.")

        return _montar_tentativa(questao[0])


def iniciar_tentativa_supabase(questao_id: int) -> TentativaDicas:
    return _montar_tentativa(buscar_dica(questao_id))


def _montar_tentativa(texto: str | None) -> TentativaDicas:
    pilha = Pilha()
    if texto is not None:
        pilha.empilhar(texto)
    return TentativaDicas(pilha)
