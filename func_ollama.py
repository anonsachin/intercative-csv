import json
from rich import print
from ollama import chat

# MODEL_NAME = "functiongemma:latest"
MODEL_NAME = "llama3-groq-tool-use:8b"
TABLE_NAME = "sales_table"

# Columns schema
COLUMNS = {
    "country": "str",
    "sales": "int",
    "year": "int"
}

# ------------------- Tool Function -------------------
def build_query_intent(select=None, aggregations=None, group_by=None, filters=None):
    """
    Tool function for FunctionGemma.
    Returns a structured SQL intent as JSON.
    """
    intent = {
        "name": "build_query_intent",
        "parameters": {
            "select": select or [],
            "aggregations": aggregations or {},
            "group_by": group_by or [],
            "filters": filters or {}
        }
    }
    return json.dumps(intent)

# ------------------- SQL Converter -------------------
def convert_to_sql(intent_json, table_name=TABLE_NAME):
    """Convert FunctionGemma JSON intent to SQL."""
    args = intent_json.get("parameters", {})
    select_cols = args.get("select", [])
    aggregations = args.get("aggregations", {})
    group_by = args.get("group_by", [])
    filters = args.get("filters", {})

    select_clause = []
    for col in select_cols:
        if col in aggregations:
            select_clause.append(f"{aggregations[col]}({col}) AS {col}_{aggregations[col].lower()}")
        else:
            select_clause.append(col)
    select_clause = ", ".join(select_clause) if select_clause else "*"

    where_clause = " AND ".join([f"{k} = {repr(v)}" for k, v in filters.items()]) if filters else ""
    group_clause = ", ".join(group_by) if group_by else ""

    sql = f"SELECT {select_clause} FROM {table_name}"
    if where_clause:
        sql += f" WHERE {where_clause}"
    if group_clause:
        sql += f" GROUP BY {group_clause}"
    sql += ";"
    return sql

# ------------------- Main -------------------
def main():
    user_request = "show me which county has the highest sales"

    columns_text = ", ".join([f"{col} ({dtype})" for col, dtype in COLUMNS.items()])
    example_call = {
        "name": "build_query_intent",
        "parameters": {
            "select": ["sales"],
            "aggregations": {"sales": "AVG"},
            "group_by": ["country"],
            "filters": {"year": 1999}
        }
    }

    # ------------------- Prompt -------------------
    prompt = f"""
You have access to functions. If you decide to invoke any of the function(s),
you MUST put it in the format of {{"name": function name, "parameters": dictionary of argument name and its value}}
You SHOULD NOT include any other text if you call a function.

Available functions:
[{{"name": "build_query_intent", "description": "Generates a structured intent for an SQL SELECT query. Outputs select columns, aggregations, group_by columns, and filters.", 
"parameters": {{ "type": "object", 
"properties": {{"select": {{"type": "array", "items": {{"type": "string","enum":{[c for c in COLUMNS.keys()]}}}}}, 
"aggregations": {{"type": "object", "additionalProperties": {{"type": "string","enum":["AVG","SUM","COUNT","MIN","MAX"]}}}}, 
"group_by": {{"type": "array", "items": {{"type": "string","enum":{[c for c in COLUMNS.keys()]}}}}}, 
"filters": {{"type": "object", "additionalProperties": {{}}}}}}, "required": ["select"] }}}}]]
Valid columns with types: {columns_text}

Example function call (must follow exactly):
{json.dumps(example_call)}

User request: {user_request}

Rules:
- Always use arrays for "select" and "group_by".
- Always use dicts for "aggregations" and "filters".
- DO NOT output literal strings like "max sales" or "country".
- Only return JSON in the exact function call format.
"""

    messages = [{"role": "user", "content": prompt.strip()}]
    print("[bold green]Prompt:[/bold green]", messages[0]["content"])

    # ------------------- Model Call -------------------
# Include top_k and top_p in the call
    response = chat(
        model=MODEL_NAME,
        messages=messages,
        tools=[build_query_intent],
        options={
            "top_k": 64,
            "top_p": 0.95,
            "temperature": 0,  # CRITICAL for JSON/Tools
        }
    )


    if response.message.tool_calls:
        tool_call = response.message.tool_calls[0]
        print(f"[bold blue]Tool Call:[/bold blue] {tool_call.function.name}({tool_call.function.arguments})")

        # Execute the tool
        result = build_query_intent(**tool_call.function.arguments)
        print(f"[bold magenta]Tool Result:[/bold magenta] {result}")

        # Convert to SQL
        intent_json = json.loads(result)
        sql_query = convert_to_sql(intent_json)
        print("[bold yellow]Generated SQL:[/bold yellow]", sql_query)
    else:
        print("[bold red]Model Response (no tool call):[/bold red]", response.message.content)

if __name__ == "__main__":
    main()
