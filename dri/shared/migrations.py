from pathlib import Path

from django.db import migrations, connection


class DisableTriggersOperation(migrations.RunSQL):

    def __init__(
        self,
        tables: list[str],
        state_operations=None,
        hints=None,
        elidable=False,
    ):
        super().__init__(state_operations, hints, elidable)

        sql = ""
        reverse_sql = ""

        for table in tables:
            sql += f"ALTER TABLE {table} DISABLE TRIGGER USER;"
            reverse_sql += f"ALTER TABLE {table} ENABLE TRIGGER USER;"

        sql += "SET session_replication_role = replica;"
        reverse_sql += "SET session_replication_role = DEFAULT;"

        self.sql = sql
        self.reverse_sql = reverse_sql


class EnableTriggersOperation(migrations.RunSQL):

    def __init__(
        self,
        tables: list[str],
        state_operations=None,
        hints=None,
        elidable=False,
    ):
        super().__init__(state_operations, hints, elidable)

        sql = ""
        reverse_sql = ""

        for table in tables:
            sql += f"ALTER TABLE {table} ENABLE TRIGGER USER;"
            reverse_sql += f"ALTER TABLE {table} DISABLE TRIGGER USER;"

        reverse_sql += "SET session_replication_role = replica;"
        sql += "SET session_replication_role = DEFAULT;"

        self.sql = sql
        self.reverse_sql = reverse_sql


class RunSqlScriptOperation(migrations.RunPython):

    def __init__(
        self,
        forward_script_path: str | Path,
        reverse_script_path: str | Path = None,
        atomic=None,
        hints=None,
        elidable=False,
        reverse_sql=None,
    ):
        assert (
            reverse_script_path is None or reverse_sql is None
        ), "Both reverse_script_path and reverse_sql cannot be provided."

        def _load_data_from_sql(file_path: str):
            sql_statement = open(file_path, encoding="utf-8").read()
            with connection.cursor() as c:
                c.execute(sql_statement)

        def _forward(apps, schema_editor):
            _load_data_from_sql(forward_script_path)

        def _reverse(apps, schema_editor):
            if reverse_script_path:
                _load_data_from_sql(reverse_script_path)

            if reverse_sql:
                with connection.cursor() as c:
                    c.execute(reverse_sql)
                return

            return None

        self.code = _forward
        self.reverse_code = _reverse

        super().__init__(
            code=_forward,
            reverse_code=_reverse,
            atomic=atomic,
            hints=hints,
            elidable=elidable,
        )
