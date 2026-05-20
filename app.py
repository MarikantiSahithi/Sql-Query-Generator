from __future__ import annotations

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI


APP_DIR = Path(__file__).resolve().parent
ENV_PATHS = [APP_DIR / ".env", APP_DIR.parent / ".env"]
MODEL_NAME = "gpt-5.4-mini"

for env_path in ENV_PATHS:
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=False)


def build_sql(client: OpenAI, schema_text: str, user_request: str, sql_dialect: str) -> str:
    instructions = (
        "You convert plain-English analytics requests into safe SQL. "
        f"Generate one {sql_dialect} query only. "
        "Do not include explanations. Do not wrap the answer in markdown fences. "
        "Use only tables and columns present in the provided schema. "
        "If the request is ambiguous, make the smallest reasonable assumption."
    )

    response = client.responses.create(
        model=MODEL_NAME,
        input=[
            {
                "role": "system",
                "content": [{"type": "input_text", "text": instructions}],
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": (
                            f"SQL dialect: {sql_dialect}\n\n"
                            f"Schema:\n{schema_text}\n\n"
                            f"Request:\n{user_request}"
                        ),
                    }
                ],
            },
        ],
    )
    return response.output_text.strip()


def main() -> None:
    st.set_page_config(page_title="LLM SQL Query Generator", page_icon="🗄️", layout="wide")
    st.title("LLM-Powered SQL Query Generator")
    st.write("Describe the query in plain English and generate SQL from your schema.")

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        st.error("Missing OPENAI_API_KEY in llm_sql_query_generator/.env or the workspace .env")
        st.stop()

    client = OpenAI(api_key=api_key)

    with st.sidebar:
        st.header("Generator Settings")
        sql_dialect = st.selectbox(
            "SQL dialect",
            options=["PostgreSQL", "MySQL", "SQLite", "Snowflake", "Redshift", "BigQuery"],
            index=0,
        )
        st.caption(f"Model: {MODEL_NAME}")

    sample_schema_path = APP_DIR / "sample_schema.sql"
    default_schema = sample_schema_path.read_text(encoding="utf-8") if sample_schema_path.exists() else ""

    schema_text = st.text_area(
        "Database schema",
        height=260,
        value=default_schema,
        placeholder="Paste CREATE TABLE statements or a schema summary here...",
    )
    user_request = st.text_area(
        "Ask for a query in plain English",
        height=160,
        placeholder="Example: Show the top 10 customers by total revenue in the last 90 days.",
    )

    if st.button("Generate SQL", type="primary", use_container_width=True):
        if not schema_text.strip() or not user_request.strip():
            st.warning("Provide both the schema and the query request.")
            st.stop()

        with st.spinner("Generating SQL..."):
            try:
                sql_query = build_sql(client, schema_text.strip(), user_request.strip(), sql_dialect)
            except Exception as exc:
                st.error(f"SQL generation failed: {exc}")
                st.stop()

        st.subheader("Generated SQL")
        st.code(sql_query, language="sql")
        st.download_button(
            label="Download SQL",
            data=sql_query,
            file_name="generated_query.sql",
            mime="text/sql",
            use_container_width=True,
        )


if __name__ == "__main__":
    main()