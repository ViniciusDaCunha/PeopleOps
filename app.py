import logging
import sqlite3
from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from src.analytics import branches, dashboard, work_date_bounds
from src.database import DEFAULT_DB, initialize
from src.exporter import export_xlsx
from src.importer import DatabaseError, details, history, import_csv, import_xlsx
from src.validators import InvalidInput

MESSAGES = {
    "INVALID_FILE": "Arquivo inválido ou número de colunas incorreto.",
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
    st.write("Importe registros sintéticos de jornada em CSV ou XLSX no layout v1.")
    try:
        initialize(DEFAULT_DB)
    except (sqlite3.Error, OSError):
        logging.error("database initialization failed")
        st.error("Falha técnica ao inicializar o banco local.")
        return

    with st.form("import"):
        upload = st.file_uploader("Arquivo de jornada", type=["csv", "xlsx"])
        submitted = st.form_submit_button("Importar jornada")

    if submitted and upload is None:
        st.warning("Selecione um arquivo CSV ou XLSX.")
    elif submitted:
        try:
            importer = import_xlsx if upload.name.lower().endswith(".xlsx") else import_csv
            result = importer(DEFAULT_DB, upload.getvalue(), upload.name)
            action = "Reprocessamento identificado" if result["replay"] else "Importação concluída"
            st.success(
                f'{action} · Lote {result["id"]} · {result["accepted"]} aceitas, '
                f'{result["duplicates"]} duplicadas, {result["rejected"]} rejeitadas.'
            )
        except InvalidInput as error:
            prefix = f"Linha {error.line} · " if error.line is not None else ""
            st.error(prefix + MESSAGES[error.code])
        except DatabaseError:
            st.error("Falha técnica ao gravar a importação. Confira o banco local e tente novamente.")

    st.subheader("Histórico de importações")
    batches = []
    try:
        batches = history(DEFAULT_DB)
        if batches:
            st.dataframe(batches, hide_index=True)
            selected = st.selectbox("Lote para consultar", [batch["id"] for batch in batches])
            lines = details(DEFAULT_DB, selected)
            if lines:
                st.dataframe(lines, hide_index=True)
            else:
                st.caption("Lote anterior ao histórico por linha.")
        else:
            st.info("Nenhuma importação concluída.")
    except sqlite3.Error:
        logging.error("history query failed")
        st.error("Falha técnica ao consultar o histórico.")

    st.subheader("Indicadores de jornada")
    try:
        branch_options = branches(DEFAULT_DB)
        start_col, end_col, branch_col = st.columns(3)
        earliest, latest = work_date_bounds(DEFAULT_DB)
        year = date.today().year
        default_min = date(year - 10, 1, 1)
        default_max = date(year + 10, 12, 31)
        date_options = {
            "value": None,
            "format": "DD/MM/YYYY",
            "min_value": min(default_min, earliest or default_min),
            "max_value": max(default_max, latest or default_max),
        }
        start = start_col.date_input("Data inicial", **date_options)
        end = end_col.date_input("Data final", **date_options)
        branch = branch_col.selectbox(
            "Filial", [None, *branch_options], format_func=lambda code: code or "Todas"
        )
        rows, registered, series = dashboard(DEFAULT_DB, start, end, branch)
    except ValueError as error:
        st.warning(str(error))
        return
    except sqlite3.Error:
        logging.error("metrics query failed")
        st.error("Falha técnica ao consultar os indicadores.")
        return

    total = rows[0] if rows else {}
    st.write(
        f'{total.get("records", 0)} registros · '
        f'{total.get("employees_with_records", 0)} colaboradores com registros · '
        f'{registered} colaboradores cadastrados nas filiais selecionadas.'
    )
    st.caption("A cobertura considera apenas registros observados. Não existe calendário esperado.")
    if not rows:
        st.info("Nenhum registro de jornada neste recorte.")
        st.metric("Absenteísmo observado", "N/D")
    else:
        render_dashboard(rows, series)

    st.subheader("Exportação")
    quality_batch = st.selectbox(
        "Incluir qualidade do lote", [None, *(batch["id"] for batch in batches)],
        format_func=lambda batch: "Sem relatório de qualidade" if batch is None else f"Lote {batch}",
    )
    if st.button("Preparar XLSX"):
        try:
            document = export_xlsx(DEFAULT_DB, start, end, branch, quality_batch)
            st.download_button(
                "Baixar XLSX", document, "peopleops.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        except (sqlite3.Error, ValueError, OSError):
            logging.exception("export failed")
            st.error("Falha técnica ao gerar o arquivo XLSX.")


def render_dashboard(rows, series):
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

    st.subheader("Horas extras por filial")
    by_branch = pd.DataFrame([row for row in rows if row["branch"] is not None])
    st.bar_chart(by_branch, x="branch", y="overtime_hours", x_label="Filial", y_label="Horas extras")

    st.subheader("Absenteísmo mensal")
    series_frame = pd.DataFrame(series).astype({"absence_rate": "float64"})
    chart = (
        alt.Chart(series_frame)
        .mark_line(point=True, invalid="break-paths-show-domains")
        .encode(
            x=alt.X("month:O", title="Mês"),
            y=alt.Y("absence_rate:Q", title="Absenteísmo (%)"),
            tooltip=["month:O", alt.Tooltip("absence_rate:Q", format=".2f")],
        )
    )
    st.altair_chart(chart)
    st.table([
        {"Mês": row["month"], "Absenteísmo": display_value(row["absence_rate"], "%")}
        for row in series
    ])


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
