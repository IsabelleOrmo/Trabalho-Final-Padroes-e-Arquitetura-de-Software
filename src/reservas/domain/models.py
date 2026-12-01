from dataclasses import dataclass
from enum import Enum


class Perfil(Enum):
    PROFESSOR = "professor"
    ALUNO = "aluno"
    VISITANTE = "visitante"


@dataclass(frozen=True)
class Sala:
    id: int
    nome: str
    capacidade: int


@dataclass(frozen=True)
class Usuario:
    id: int
    nome: str
    perfil: Perfil
