# LLM SQL Query Generator

Simple Streamlit app that converts plain-English requests into SQL using the OpenAI API and the `gpt-5.4-mini` model.

## Features

- Reads `OPENAI_API_KEY` from `.env` in this folder or the workspace root
- Paste database schema directly into the app
- Choose a target SQL dialect
- Generate a single SQL query from plain English
- Download the generated SQL

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create `.env` from the example, or use a workspace-root `.env`:

```bash
cp .env.example .env
```

4. Add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

## Run

```bash
streamlit run app.py
```

The app preloads a sample schema from `sample_schema.sql`. Replace it with your own tables and ask for a query in plain English.