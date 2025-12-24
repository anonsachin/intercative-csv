import ollama

r = ollama.generate(
    model='duckdb-nsql:7b-q4_0',
    system='''Here is the database schema that the SQL query will run on:
CREATE TABLE taxi (
    VendorID bigint,
    tpep_pickup_datetime timestamp,
    tpep_dropoff_datetime timestamp,
    passenger_count double,
    trip_distance double,
    fare_amount double,
    extra double,
    tip_amount double,
    tolls_amount double,
    improvement_surcharge double,
    total_amount double,
);''',
    prompt='get all columns ending with _amount from taxi table',
)

print(r['response'])

import duckdb
import polars as pl

df = pl.read_csv("Inventory-Table 1.csv")
df = df.rename({
    col: col.replace(" ", "_").replace("\n", "_") 
    for col in df.columns
})

duckdb.register("data", df)

schema = duckdb.sql("DESCRIBE TABLE data;").fetchall()
# Build CREATE TABLE statement
columns = [f"    \"{col[0]}\" {col[1]}" for col in schema]
create_sql = f"CREATE TABLE data (\n{',\n'.join(columns)}\n);"
resp = None
for i in range(3):

    system=f'''Here is the database schema that the SQL query will run on:
{create_sql}
'''
    r = ollama.generate(
    model='duckdb-nsql:7b-q4_0',
    system=system,
    prompt='give me the count of rows grouped by bg split column',
)
    try:
        resp = duckdb.sql(r['response'])
    except Exception :
        print(f"[[ERROR]] {system} {r['response']}")
        resp = r['response']
        # continue
        break
    break

print(r['response'])

print(resp)
