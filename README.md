# PeopleOps

PeopleOps consolida registros sintéticos de jornada de filiais fictícias em um SQLite local. A primeira fatia importa CSV e mostra horas previstas, trabalhadas, ausências, extras e absenteísmo observado por filial e no total.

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

Abra a URL local indicada pelo Streamlit e importe `data/jornada.csv`. A aplicação inicializa o banco `peopleops.sqlite3` com duas filiais e três matrículas sintéticas. Na primeira importação, confira dois registros, 0,50 h extra e 6,25% de absenteísmo no total. As taxas esperadas de A e B são 0,00% e 12,50%. Ao importar novamente, a aplicação recusa a repetição e mantém os totais.

Em distribuições com Python 3.12 e pip disponíveis, mas sem `ensurepip`, crie o ambiente com `python3.12 -m venv --without-pip .venv` e use `python3.12 -m pip --python .venv install pip` antes de ativá-lo.

## Contrato e arquitetura

O Streamlit recebe CSV UTF-8 com vírgula e o cabeçalho da fixture. O importador valida os dados em Python e grava lote e fatos juntos no SQLite. A interface lê as agregações de `sql/metrics.sql`. O absenteísmo usa a razão das somas sobre os registros observados e aparece como N/D quando indefinido.

Uma linha inválida, duplicata ou conflito recusa o arquivo inteiro nesta fatia. Use somente dados sintéticos, até 10 MiB e 10.000 linhas não vazias. A demonstração roda na máquina do operador.

## Verificar

```bash
python -m ruff check .
python -m pytest -q
```

Os testes usam SQLite temporário. Para verificar a interface, use um banco de demonstração novo, confira o estado inicial, importe a fixture e repita a importação. Compare o resultado com o oráculo da TASK-01 e inspecione lote, fatos e vínculos no SQLite. Registre revisão candidata, ambiente, comandos, resultados e gates pendentes. O workflow GitHub Actions exige execução remota para comprovar seu resultado.
