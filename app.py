import logging
import sqlite3

import streamlit as st

from src.analytics import metrics
from src.database import DEFAULT_DB, initialize
from src.importer import DatabaseError, import_csv
from src.validators import InvalidInput

MESSAGES = {
    "INVALID_FILE": "CSV inválido ou número de colunas incorreto.",
    "INVALID_HEADER": "O cabeçalho deve conter exatamente as seis colunas do layout v1.",
    "EMPTY_FILE": "O arquivo não contém registros.",
    "LIMIT_EXCEEDED": "Use até 10 MiB e 10.000 linhas de dados.",
    "MISSING_FIELD": "Preencha todos os campos.",
    "INVALID_DATE": "Informe uma data válida no formato AAAA-MM-DD.",
    "INVALID_MINUTES": "Informe minutos inteiros entre 0 e 1.440.",
    "UNKNOWN_EMPLOYEE": "A matrícula não consta no cadastro sintético.",
    "INCONSISTENT_ATTENDANCE": "Os minutos informados são incompatíveis com a jornada.",
    "DUPLICATE": "O arquivo ou registro já foi encontrado.",
    "CONFLICT_EXISTING": "Já existe uma jornada diferente para essa matrícula e data.",
}


def display_value(value, suffix=""):
    if value is None:
        return "N/D"
    return f"{value:.2f}".replace(".", ",") + suffix


def main():
    st.title("PeopleOps")
    st.write("Importe registros sintéticos de jornada em CSV no layout v1.")
    st.caption("Nesta versão, uma linha inválida, duplicata ou conflito recusa o arquivo inteiro.")
    try:
        initialize(DEFAULT_DB)
    except (sqlite3.Error, OSError):
        logging.error("database initialization failed")
        st.error("Falha técnica ao inicializar o banco local.")
        return

    with st.form("import"):
        upload = st.file_uploader("Arquivo de jornada", type=["csv"])
        submitted = st.form_submit_button("Importar CSV")

    if submitted and upload is None:
        st.warning("Selecione um arquivo CSV.")
    elif submitted:
        try:
            batch, accepted = import_csv(DEFAULT_DB, upload.getvalue(), upload.name)
            st.success(f"Lote {batch} concluído · {accepted} registros aceitos.")
        except InvalidInput as error:
            prefix = f"Linha {error.line} · " if error.line is not None else ""
            st.error(prefix + MESSAGES[error.code])
        except DatabaseError:
            st.error("Falha técnica ao gravar a importação. Confira o banco local e tente novamente.")

    st.subheader("Indicadores de jornada")
    try:
        rows = metrics(DEFAULT_DB)
    except sqlite3.Error:
        logging.error("metrics query failed")
        st.error("Falha técnica ao consultar os indicadores.")
        return
    if not rows:
        st.info("Nenhum registro de jornada importado.")
        st.metric("Absenteísmo observado", "N/D")
        return

    st.table([
        {
            "Recorte": row["branch"] or "Total",
            "Registros": row["records"],
            "Previstas (h)": display_value(row["scheduled_hours"]),
            "Trabalhadas (h)": display_value(row["worked_hours"]),
            "Ausências (h)": display_value(row["absence_hours"]),
            "Extras (h)": display_value(row["overtime_hours"]),
            "Absenteísmo": display_value(row["absence_rate"], "%"),
        }
        for row in rows
    ])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
