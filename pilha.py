from __future__ import annotations

from dataclasses import dataclass


@dataclass
class _No:
    dica: str
    anterior: _No | None


class Pilha:
    def __init__(self) -> None:
        self._topo: _No | None = None
        self._tamanho = 0

    def __len__(self) -> int:
        return self._tamanho

    def empilhar(self, dica: str) -> None:
        self._topo = _No(dica, self._topo)
        self._tamanho += 1

    def desempilhar(self) -> str | None:
        topo = self._topo
        if topo is None:
            return None

        self._topo = topo.anterior
        self._tamanho -= 1
        return topo.dica
