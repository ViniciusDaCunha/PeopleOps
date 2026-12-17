# PeopleOps

PeopleOps consolida registros sintéticos de jornada de filiais fictícias em um SQLite local. O fluxo importa CSV ou XLSX, concilia o resultado por linha e exporta a jornada filtrada com os indicadores e, opcionalmente, a qualidade de um lote.

![Dashboard do PeopleOps com dados da fixture sintética](docs/dashboard.png)

## Executar com Python 3.12

No Linux ou WSL, use um Python com suporte a `venv` e `ensurepip`.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

No Windows PowerShell, o equivalente é `py -3.12 -m venv .venv` seguido de `.\.venv\Scripts\Activate.ps1`.

Com o ambiente ativado:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abra a URL local indicada pelo Streamlit. A aplicação inicializa `peopleops.sqlite3` com duas filiais e três matrículas sintéticas. Use um banco novo para reproduzir este cenário.

1. Importe `data/jornada-mista.csv`. Confira 7 linhas, 2 aceitas, 1 duplicada e 4 rejeitadas.
2. Consulte o lote no histórico e repita a importação. O mesmo lote reaparece com os mesmos totais.
3. Confira 0,50 h extra e 6,25% de absenteísmo no total. Filtre pela filial B para obter 12,50% e um registro.
4. Selecione o lote no relatório de qualidade, prepare o XLSX e baixe o arquivo. As abas `Resumo` e `Registros` seguem o filtro selecionado. A aba `Qualidade` descreve o lote inteiro.

Em distribuições com Python 3.12 e pip disponíveis, mas sem `ensurepip`, crie o ambiente com `python3.12 -m venv --without-pip .venv` e use `python3.12 -m pip --python .venv install pip` antes de ativá-lo.

## Contrato e arquitetura

Use CSV UTF-8 com vírgula ou XLSX com uma aba `attendance` e o cabeçalho da fixture. Use somente dados sintéticos, até 10 MiB e 10.000 linhas não vazias. Fórmulas em campos de minutos rejeitam a linha correspondente. Arquivos XLSX com macros são recusados.

O Streamlit chama o importador Python, que valida cada linha e grava lote, resultados e fatos em uma única transação SQLite. Arquivos são identificados pelo SHA-256 dos bytes. Uma matrícula e data identificam um único fato imutável. O arquivo estruturalmente válido pode aceitar algumas linhas e rejeitar outras.

As consultas de `sql/filtered.sql` e `sql/metrics.sql` são compartilhadas entre dashboard e exportação. O absenteísmo é a razão das somas sobre os registros observados. Taxas indefinidas aparecem como N/D e meses sem dados permanecem como lacunas. A cobertura descreve cadastros e ocorrências observadas, sem um calendário esperado.

O banco da primeira fatia migra automaticamente para o schema 2, preservando os fatos e seus lotes. Esses lotes anteriores continuam consultáveis com suas contagens, mas sem detalhe por linha. A aplicação é local e usa cadastro fixo. Correções de jornada e histórico de transferências ficam fora do MVP.

## Verificar

```bash
python -m ruff check .
python -m pytest -q
```

Os testes usam SQLite temporário. O workflow em `.github/workflows/ci.yml` instala as dependências e roda Ruff e Pytest no Python 3.12. Consulte [TASK.md](TASK.md) para as evidências do smoke, da carga sintética e do CI.
