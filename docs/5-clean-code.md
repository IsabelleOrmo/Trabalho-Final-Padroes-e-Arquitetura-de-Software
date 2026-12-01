# Clean Code

O projeto utiliza práticas de Clean Code com o objetivo de facilitar a leitura, a compreensão e a manutenção do código.

## Nomes claros

Os nomes das classes, métodos, atributos e exceções representam suas responsabilidades dentro do domínio do sistema.

Exemplo:

```python
class Perfil(Enum):
    PROFESSOR = "professor"
    ALUNO = "aluno"
    VISITANTE = "visitante"
```

Os nomes utilizados permitem identificar os perfis de usuários sem a necessidade de comentários adicionais.

Outro exemplo é o método `conflita_com`, cujo nome representa diretamente a operação realizada.

Referências:
- [models.py](../src/reservas/domain/models.py)
- [periodo.py](../src/reservas/domain/periodo.py)

## Funções pequenas e com responsabilidade única

O método `conflita_com` possui uma responsabilidade específica: identificar se dois períodos apresentam sobreposição.

```python
def conflita_com(self, outro: Periodo) -> bool:
    return self.inicio < outro.fim and outro.inicio < self.fim
```

O método possui apenas um parâmetro explícito além de `self` e retorna um valor booleano, facilitando sua compreensão, reutilização e teste.

Referência: [periodo.py](../src/reservas/domain/periodo.py).

## Ausência de duplicação relevante

As regras relacionadas à validação dos intervalos de tempo estão centralizadas na classe `Periodo`.

Essa organização permite reutilizar a validação de períodos em diferentes operações, evitando a necessidade de reproduzir as mesmas condições em outros componentes.

Essa abordagem contribui para prevenir o code smell denominado Duplicate Code, apresentado no catálogo do Refactoring Guru.

Não foi identificada uma refatoração anterior que tenha removido esse code smell na versão analisada.

Referência: [periodo.py](../src/reservas/domain/periodo.py).

## Baixo acoplamento e alta coesão

O domínio está organizado em módulos com responsabilidades relacionadas:

- `models.py`: representação das entidades e dos perfis de usuários.
- `periodo.py`: representação e validação dos intervalos de tempo.
- `errors.py`: definição das exceções do domínio.

A classe `Periodo` não depende diretamente de frameworks web ou mecanismos de armazenamento.

Essa separação contribui para o baixo acoplamento e permite que cada módulo concentre responsabilidades relacionadas, favorecendo a alta coesão.

Referência: [domínio do sistema](../src/reservas/domain/).

## Comentários que explicam o motivo

Os comentários devem complementar o código quando existe uma regra de negócio que precisa ser esclarecida.

Exemplo:

```python
def conflita_com(self, outro: Periodo) -> bool:
    # Períodos que apenas se tocam (10h-12h e 12h-14h) não conflitam.
    return self.inicio < outro.fim and outro.inicio < self.fim
```

O comentário esclarece uma decisão da regra de negócio: períodos consecutivos não são considerados conflitantes.

Referência: [periodo.py](../src/reservas/domain/periodo.py).

## Tratamento explícito de erros

O sistema utiliza exceções específicas para representar erros relacionados às regras de negócio.

```python
class ReservasError(Exception):
    """Erro base de todas as regras de negócio de reservas."""


class PeriodoInvalidoError(ReservasError):
    """O período informado não é válido."""
```

Essas exceções são utilizadas durante a validação dos períodos:

```python
def __post_init__(self) -> None:
    if self.inicio.tzinfo is None or self.fim.tzinfo is None:
        raise PeriodoInvalidoError("Informe data e hora com fuso horário.")
    if self.fim <= self.inicio:
        raise PeriodoInvalidoError("O fim deve ser posterior ao início.")
```

O tratamento explícito permite identificar a natureza do erro e impede a criação de objetos com períodos inválidos.

Referências:
- [errors.py](../src/reservas/domain/errors.py)
- [periodo.py](../src/reservas/domain/periodo.py)

## Linter

O projeto utiliza o Ruff para análise estática e padronização do código Python.

As configurações estão presentes no arquivo `pyproject.toml`.

### Regras habilitadas

| Código | Finalidade |
|---|---|
| E | Verificação de estilo Python |
| F | Identificação de erros comuns no código |
| I | Organização das importações |
| N | Convenções de nomenclatura |
| UP | Atualização de construções Python |
| B | Identificação de possíveis bugs |
| SIM | Simplificação do código |
| C90 | Controle da complexidade ciclomática |
| PL | Regras provenientes do Pylint |

A regra PLR2004, relacionada à utilização de valores numéricos em comparações, está configurada como exceção.

Outras configurações adotadas:

- Limite de 88 caracteres por linha.
- Complexidade ciclomática máxima de 8.
- Limite configurado de 5 argumentos por função.
- Utilização de aspas duplas na formatação.
- Python 3.12 como versão de referência.

### Comandos

Para executar o linter:

```bash
ruff check .
```

Para formatar o código:

```bash
ruff format .
```

Para verificar a formatação sem modificar os arquivos:

```bash
ruff format --check .
```

As verificações são executadas automaticamente pelo GitHub Actions em Pull Requests direcionados à branch main e em alterações incorporadas à main.

A confirmação da execução bem-sucedida na main deverá ser registrada após a integração das alterações.

Referências:
- [pyproject.toml](../pyproject.toml)
- [GitHub Actions](../.github/workflows/ci.yml)

## Testes

O projeto utiliza o pytest para execução de testes automatizados.

Para executar os testes:

```bash
pytest
```

Na versão inicial analisada, existe um teste básico de importação do pacote:

```python
import reservas


def test_pacote_importa():
    assert reservas.__doc__
```

Esse teste verifica se o pacote pode ser importado e possui documentação definida.

Ele não verifica as regras de negócio de reservas, cancelamentos ou conflitos entre períodos.

Referência: [test_smoke.py](../src/tests/test_smoke.py).

## Code smells e refatoração

As práticas de organização do código contribuem para prevenir os seguintes code smells:

- Duplicate Code: duplicação de regras de validação.
- Long Method: métodos excessivamente longos.
- Large Class: concentração excessiva de responsabilidades.
- Long Parameter List: funções com muitos parâmetros.

Esses itens representam práticas preventivas identificadas no código, e não refatorações cuja execução tenha sido comprovada pelo histórico do projeto.

## Referência

Refactoring Guru. Refactoring: Code Smells.
https://refactoring.guru/refactoring/smells

Refactoring Guru. Refactoring Techniques.
https://refactoring.guru/refactoring/techniques
