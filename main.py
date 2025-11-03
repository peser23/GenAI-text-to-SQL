from sqlalchemy import create_engine, inspect
import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import sqlite3
import os

DB_URL = "sqlite:///havenstore.db"

def extract_schema(db_url):
    engine = create_engine(db_url)
    inspector = inspect(engine)
    schema = {}

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        schema[table_name] = [col['name'] for col in columns]
    return json.dumps(schema)

# Load environment variables from .env file
load_dotenv()

def text_to_sql(schema, user_prompt):
    SYSTEM_PROMPT = """
    You are an expert SQL generator. Given a database schema and a user prompt, generate a valid SQL query that answers the prompt. 
    Only use the tables and columns provided in the schema. ALWAYS ensure the SQL syntax is correct and avoid using any unsupported features. 
    Output only the SQL as your response will be directly used to query data from the database. No preamble please. Do not use <think> tags.
    """
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("user", "Schema:\n{schema}\n\nQuestion: {user_prompt}\n\nSQL Query:")
    ])
    llm = ChatGroq(
        temperature=0,
        groq_api_key=os.environ.get("GROQ_API_KEY"),
        model_name="openai/gpt-oss-20b",
        )
    parser = StrOutputParser()
    
    chain = prompt_template | llm | parser

    response = chain.invoke({"schema": schema, "user_prompt": user_prompt})
    print(response)
    return response

def get_data_from_database(prompt):
    schema = extract_schema(DB_URL)
    sql_query = text_to_sql(schema, prompt)
    conn = sqlite3.connect("havenstore.db")
    cursor = conn.cursor()
    res = cursor.execute(sql_query)
    results = res.fetchall()
    conn.close()
    return results


if __name__ == "__main__":
    results = get_data_from_database("get customer name with most orders")
    print(results)
