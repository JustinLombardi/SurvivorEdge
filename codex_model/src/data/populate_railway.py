"""Load the verified local SurvivorEdge database into Railway PostgreSQL."""

import argparse
import os
import sqlite3
from contextlib import closing
from getpass import getpass
from pathlib import Path

from build_database import verify_database


ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
TABLES = (
    ("teams", "team_code"),
    ("games", "game_id"),
    ("weekly_audit", "season week"),
    ("survivor_picks", "season week team_code"),
    ("team_week_features", "season week team_code"),
)


def read_source(database):
    with closing(sqlite3.connect(f"{database.resolve().as_uri()}?mode=ro", uri=True)) as source:
        verify_database(source)
        for table, key in TABLES:
            records = source.execute(f"SELECT * FROM {table}")
            columns = [column[0] for column in records.description]
            yield table, key.split(), columns, records.fetchall()


def load_table(cursor, sql, table, key, columns, rows):
    target = sql.Identifier("public", table)
    staging_name = sql.Identifier(f"import_{table}")
    staging = sql.Identifier("pg_temp", f"import_{table}")
    fields = sql.SQL(", ").join(map(sql.Identifier, columns))
    keys = sql.SQL(", ").join(map(sql.Identifier, key))
    cursor.execute(sql.SQL("CREATE TEMP TABLE {} (LIKE {}) ON COMMIT DROP").format(
        staging_name, target
    ))
    with cursor.copy(sql.SQL("COPY {} ({}) FROM STDIN").format(staging, fields)) as copy:
        for row in rows:
            copy.write_row(row)

    cursor.execute(sql.SQL(
        "INSERT INTO {} ({}) SELECT {} FROM {} WHERE TRUE ON CONFLICT ({}) DO NOTHING"
    ).format(target, fields, fields, staging, keys))
    inserted = cursor.rowcount
    cursor.execute(sql.SQL(
        "SELECT EXISTS (SELECT {} FROM {} EXCEPT SELECT {} FROM {})"
    ).format(fields, staging, fields, target))
    if cursor.fetchone()[0]:
        raise ValueError(f"Existing rows in {table} differ from the local data. Import rolled back.")
    return inserted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=REPO / "data" / "survivoredge.sqlite3")
    args = parser.parse_args()
    try:
        import psycopg
        from psycopg import sql
    except ImportError:
        parser.exit(1, 'Install the PostgreSQL driver with: python -m pip install "psycopg[binary]"\n')

    try:
        tables = list(read_source(args.source))
        url = (
            os.environ.get("DATABASE_URL")
            or os.environ.get("DATABASE_PUBLIC_URL")
            or getpass("PostgreSQL connection URL: ")
        )
        if not url.strip():
            raise ValueError("A Railway PostgreSQL connection URL is required.")
        with psycopg.connect(url.strip(), connect_timeout=10) as connection:
            with connection.cursor() as cursor:
                summary = [
                    (table, len(rows), load_table(cursor, sql, table, key, columns, rows))
                    for table, key, columns, rows in tables
                ]
    except (sqlite3.Error, psycopg.Error, ValueError) as error:
        parser.exit(1, f"{error}\n")

    for table, verified, inserted in summary:
        print(f"{table}: {verified:,} rows verified, {inserted:,} newly inserted")
    print("Import committed.")


if __name__ == "__main__":
    main()
