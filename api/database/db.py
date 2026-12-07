from enum import StrEnum
from mysql.connector import MySQLConnection
from mysql.connector.pooling import PooledMySQLConnection
from mysql.connector.abstracts import MySQLConnectionAbstract
import mysql.connector as mysql
import sqlite3
from api.config.config import database
from api.config import config as db_config
import logging
DatabaseManagementSystem = db_config.DatabaseManagementSystem


class Table:
    TYPE = "TYPE"
    SIZE = "SIZE"
    FOREIGN_KEY = "foreign_key"
    REFERENCES_KEY = "references_key"
    REFERENCES_TABLE = "references_table"
    NULLABLE = "nullable"
    DEFAULT = "nullable"
    COLUMN = "column"
    OPERATOR = "column"
    FIRST_SEPARATOR = "first_sep"
    SECOND_SEPARATOR = "second_sep"
    VALUE = "value"

    def __init__(self, name: str) -> None:
        self.name = name
        self._colums: dict[str, dict[str, object]] = {}
        self._wheres: dict[str, dict[str, object]] = {}

    def _add_coloumn(self, name: str, type: str, size: int|None = None, foreign_key: bool=False, references_key:str|None = None, references_table:str|None = None, nullable: bool|None = None, default=None) -> Table:
        self._colums[name] = {
            Table.TYPE: type,
            Table.SIZE : size,
            Table.FOREIGN_KEY: foreign_key == True,
            Table.REFERENCES_KEY: references_key,
            Table.REFERENCES_TABLE: references_table,
            Table.NULLABLE: nullable,
            Table.DEFAULT: default
        }
        return self


    def primary_key(self, name:str = "id", key_type: type = int, size: int|None = None, unsigned: bool = True) -> Table:
        type_str = ""
        if type(key_type) == type(int):
            if DB.dms == DatabaseManagementSystem.sqlite:
                type_str = f"INTEGER PRIMARY KEY AUTOINCREMENT"
            else:
                type_str = f"{'UNSIGNED' if unsigned else ''} BIGINT({size if size is not None else 11}) PRIMARY KEY AUTO_INCREMENT"
        else:
            type_str = f"{size}) PRIMARY KEY AUTOINCREMENT"

        return self._add_coloumn(name=name, type=type_str)


    def add_string(self, name: str, size: int = 256, nullable: bool|None = None, default=None) -> Table:
        return self._add_coloumn(name=name, type="VARCHAR", size=size, nullable=nullable, default=default)

    def add_date(self, name: str, nullable: bool|None = None, default=None) -> Table:
        return self._add_coloumn(name=name, type="DATE", nullable=nullable, default=default)
    
    def add_int(self, name: str, size: int|None = None, unsigned: bool = False, nullable: bool|None = None, default=None):
        return self._add_coloumn(name=name, type=f"{'UNSIGNED' if unsigned else ''} INT", size=size, nullable=nullable, default=default)

    def add_double(self, name: str, size: int|None = None, unsigned: bool = False, nullable: bool|None = None, default=None):
        return self._add_coloumn(name=name, type=f"{'UNSIGNED' if unsigned else ''} DOUBLE", size=size, nullable=nullable, default=default)

    def foreign_key(self, colum: str, references: str, on: str):
        print(f"In: {colum in self._colums.keys()}")
        if colum in self._colums.keys():
            col = self._colums[colum]
            col[Table.REFERENCES_KEY] = references
            col[Table.REFERENCES_TABLE] = on
            col[Table.FOREIGN_KEY] = True
            self._colums[colum] = col
    

    def create(self):
        print(f"CREATING TABLE {self.name}\n")
        sql = f"CREATE TABLE IF NOT EXISTS {self.name}("
        ls_columns = []
        ls_fksql = []
        for column, type in self._colums.items():
            default = f"DEFAULT '{type[Table.DEFAULT]}'" if type[Table.DEFAULT] is not None else ""
            nullable = "NULL" if type[Table.NULLABLE] == True else ''
            ls_columns.append(f"\n\t{column} {type[Table.TYPE]}{('('+ str(type[Table.SIZE]) + ')') if type[Table.SIZE] is not None else ''} {nullable} {default}")
            if type[Table.FOREIGN_KEY] == True:
                fk_name = f"fk_{self.name}_{column}"
                fk_sql = f"CONSTRAINT {fk_name} FOREIGN KEY({column}) REFERENCES {type[Table.REFERENCES_TABLE]}({type[Table.REFERENCES_KEY]})"
                ls_fksql.append(fk_sql)
        sql += ",".join(ls_columns)
        if len(ls_fksql) > 0:
            sql = f"{sql},\n\t{",".join(ls_fksql)}\n)"
        else:
            sql += "\n)"
        connection = DB.get_connection()
        cursor = connection.cursor()
        print(f"Sql: {sql}")
        cursor.execute(sql)
        connection.commit()
        cursor.close()
        print(f"\nTABLE {self.name} CREATED\n")
        return self


    def insert(self, attributs: dict[str, object]) -> dict:
        columns = attributs.keys()
        values = [v for v in attributs.values()]
        sql = f"INSERT INTO {self.name} ({', '.join(columns)}) VALUES({','.join(['? ' for _ in range(len(columns))])})"
        cursor = DB.execute(sql=sql, args=values)
        if cursor.lastrowid is not None:
            attributs["id"] = cursor.lastrowid
        cursor.close()
        return attributs

    def update(self, attributs: dict[str, str|int]):
        sql = f"UPDATE {self.name}  SET {'=?,'.join(attributs.keys())}=?"
        ls_params = [i for i in attributs.values()]
        if len(self._wheres) > 0:
            sql += " WHERE "
            ls_where = []
            for key, where in self._wheres.items():
                ls_params.append(f"{where[Table.VALUE]}")
                sep1 = where[Table.FIRST_SEPARATOR]
                sep2 = where[Table.SECOND_SEPARATOR]
                ls_where.append(f"{sep1 if sep1 is not None else ''}{key}=?{sep2 if sep2 is not None else ''}")
            sql += " and ".join(ls_where)

        cursor = DB.execute(sql=sql, args=ls_params)
        if cursor.lastrowid is not None:
            attributs["id"] = cursor.lastrowid
        cursor.close()
        return attributs

    def find(self, id, id_name: str="id")-> dict|None:
        connection = DB.get_connection()
        cursor = connection.cursor()
        cursor.execute(f"SELECT * FROM {self.name} WHERE {id_name}=? LIMIT 1", [id])

        result = cursor.fetchone()
        cursor.close()
        return dict(result) if result else None # type: ignore

    def where(self, colum: str, operator: str, value, first_sep: str|None=None, secon_sep: str|None=None) -> Table:
        ls_sep = ["(", ")", None]
        assert first_sep in ls_sep and secon_sep in ls_sep
        self._wheres[colum] = {
            Table.FIRST_SEPARATOR: first_sep,
            Table.SECOND_SEPARATOR: secon_sep,
            Table.VALUE: value
        }
        return self

    def get(self, columns: list[str] = ["*"]) -> list[dict[str, object]]:
        connection = DB.get_connection()
        cursor = connection.cursor()
        sql = f"SELECT {','.join(columns)} FROM {self.name} ";
        ls_params = []
        if len(self._wheres) > 0:
            sql += "WHERE "
            ls_where = []
            for column, where in self._wheres.items():
                ls_params.append(where[Table.VALUE])
                sep1 = where[Table.FIRST_SEPARATOR]
                sep2 = where[Table.SECOND_SEPARATOR]
                ls_where.append(f"{sep1 if sep1 is not None else ''}{column}=?{sep2 if sep2 is not None else ''}")
            sql += " and ".join(ls_where)
        cursor.execute(sql, ls_params)
        
        result = cursor.fetchall()
        columns = [d[0] for d in (cursor.description if cursor.description is not None else []) ]
        cursor.close()
        return [dict(zip(columns, row)) for row in result]

    
    
class DB:

    _connection: sqlite3.Connection | MySQLConnection | None = None
    dms = db_config.dms
    def __init__(self) -> None:
        pass


    @staticmethod
    def get_connection() -> sqlite3.Connection | MySQLConnection:
        if DB._connection is not None:
            return DB._connection
        
        if DB.dms == DatabaseManagementSystem.sqlite:
            db_name = f"api/database/{db_config.database}"
            if not db_name.endswith(".sqlite"):
                db_name += ".sqlite"
            DB._connection = sqlite3.connect(db_name)
            DB._connection.execute("PRAGMA foreign_keys = ON")
        elif DB.dms in [DatabaseManagementSystem.mysql, DatabaseManagementSystem.maridb]:
            connection = MySQLConnection()
            connection.set_login(username=db_config.user, password=db_config.password)
            connection.connect(database=db_config.database);
            DB._connection = connection
        else:
            raise RuntimeError(f"Database {db_config.dms} not support")

        return DB._connection

    @staticmethod
    def execute(sql: str, args=[]):
        connection = DB.get_connection()
        cursor = connection.cursor()
        cursor.execute(sql, args)
        connection.commit()
        return cursor

    @staticmethod
    def table(name: str) -> Table:
        return Table(name=name)

