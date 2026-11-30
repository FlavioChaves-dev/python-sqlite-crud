import re
import sqlite3
from typing import Any, Dict, List, Optional


class DatabaseCRUD:
    """Camada genérica de acesso a dados (CRUD) utilizando SQLite."""

    _IDENTIFIER_PATTERN = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")

    def __init__(self, database: str, table: str) -> None:
        self._validate_identifier(table)
        self._database: str = database
        self._table: str = table
        self._conn: Optional[sqlite3.Connection] = None
        self._cursor: Optional[sqlite3.Cursor] = None

    def __enter__(self) -> "DatabaseCRUD":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.disconnect()

    @classmethod
    def _validate_identifier(cls, name: str) -> None:
        """Valida nomes de tabelas e colunas para prevenir SQL Injection."""
        if not name or not cls._IDENTIFIER_PATTERN.match(name):
            raise ValueError(f"Identificador SQL inválido: '{name}'")

    def _ensure_connection(self) -> None:
        """Garante que a conexão esteja ativa antes de executar operações."""
        if self._conn is None or self._cursor is None:
            raise RuntimeError(
                "Conexão com o banco não estabelecida. Chame connect() primeiro."
            )

    def connect(self) -> None:
        """Estabelece a conexão com o banco de dados SQLite."""
        if self._conn is None:
            self._conn = sqlite3.connect(self._database)
            self._conn.row_factory = sqlite3.Row
            self._cursor = self._conn.cursor()

    def disconnect(self) -> None:
        """Encerra a conexão com o banco de dados de forma segura."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None
            self._cursor = None

    def create(self, data: Dict[str, Any]) -> int:
        """Insere um novo registro e retorna o ID gerado."""
        self._ensure_connection()
        if not data:
            raise ValueError("Os dados para inserção não podem estar vazios.")

        for col in data.keys():
            self._validate_identifier(col)

        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        query = f"INSERT INTO {self._table} ({columns}) VALUES ({placeholders})"

        self._cursor.execute(query, tuple(data.values()))
        self._conn.commit()
        return self._cursor.lastrowid

    def read(self, record_id: int) -> Optional[Dict[str, Any]]:
        """Recupera um registro específico pelo seu ID."""
        self._ensure_connection()
        query = f"SELECT * FROM {self._table} WHERE id = ?"
        self._cursor.execute(query, (record_id,))
        row = self._cursor.fetchone()
        return dict(row) if row else None

    def read_all(self) -> List[Dict[str, Any]]:
        """Recupera todos os registros da tabela."""
        self._ensure_connection()
        query = f"SELECT * FROM {self._table}"
        self._cursor.execute(query)
        return [dict(row) for row in self._cursor.fetchall()]

    def update(self, record_id: int, data: Dict[str, Any]) -> int:
        """Atualiza um registro existente e retorna o número de linhas afetadas."""
        self._ensure_connection()
        if not data:
            raise ValueError("Os dados para atualização não podem estar vazios.")

        for col in data.keys():
            self._validate_identifier(col)

        set_clause = ", ".join(f"{col} = ?" for col in data.keys())
        query = f"UPDATE {self._table} SET {set_clause} WHERE id = ?"
        values = (*data.values(), record_id)

        self._cursor.execute(query, values)
        self._conn.commit()
        return self._cursor.rowcount

    def delete(self, record_id: int) -> int:
        """Remove um registro pelo ID e retorna o número de linhas afetadas."""
        self._ensure_connection()
        query = f"DELETE FROM {self._table} WHERE id = ?"
        self._cursor.execute(query, (record_id,))
        self._conn.commit()
        return self._cursor.rowcount

    def find(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Busca registros que correspondam a todos os filtros informados."""
        self._ensure_connection()
        if not filters:
            return self.read_all()

        for col in filters.keys():
            self._validate_identifier(col)

        where_clause = " AND ".join(f"{col} = ?" for col in filters.keys())
        query = f"SELECT * FROM {self._table} WHERE {where_clause}"
        self._cursor.execute(query, tuple(filters.values()))
        return [dict(row) for row in self._cursor.fetchall()]

    def count(self) -> int:
        """Retorna a quantidade total de registros na tabela."""
        self._ensure_connection()
        query = f"SELECT COUNT(*) FROM {self._table}"
        self._cursor.execute(query)
        return self._cursor.fetchone()[0]

    def exists(self, record_id: int) -> bool:
        """Verifica se um registro existe a partir do seu ID."""
        self._ensure_connection()
        query = f"SELECT 1 FROM {self._table} WHERE id = ? LIMIT 1"
        self._cursor.execute(query, (record_id,))
        return self._cursor.fetchone() is not None

    def create_many(self, records: List[Dict[str, Any]]) -> int:
        """Insere múltiplos registros em uma única operação e retorna a quantidade inserida."""
        self._ensure_connection()
        if not records:
            return 0

        columns_list = list(records[0].keys())
        for col in columns_list:
            self._validate_identifier(col)

        columns = ", ".join(columns_list)
        placeholders = ", ".join(["?"] * len(columns_list))
        query = f"INSERT INTO {self._table} ({columns}) VALUES ({placeholders})"
        values = [tuple(record[col] for col in columns_list) for record in records]

        self._cursor.executemany(query, values)
        self._conn.commit()
        return self._cursor.rowcount

    def delete_all(self) -> int:
        """Remove todos os registros da tabela e retorna a quantidade removida."""
        self._ensure_connection()
        query = f"DELETE FROM {self._table}"
        self._cursor.execute(query)
        self._conn.commit()
        return self._cursor.rowcount


# ==========================================
# EXEMPLO DE USO E TESTES
# ==========================================
if __name__ == "__main__":
    DB_NAME = "meubanco.db"
    TABLE_NAME = "usuarios"

    # Setup isolado da tabela (mantendo o encapsulamento da classe DatabaseCRUD)
    with sqlite3.connect(DB_NAME) as setup_conn:
        setup_conn.execute(f"""
            CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                idade INTEGER NOT NULL
            )
        """)

    # Uso com Context Manager (chama connect() e disconnect() automaticamente)
    with DatabaseCRUD(DB_NAME, TABLE_NAME) as db:
        db.delete_all()

        print("--- 1. Create ---")
        id_alice = db.create({"nome": "Alice", "idade": 30})
        id_bruno = db.create({"nome": "Bruno", "idade": 25})
        print(f"Inseridos com IDs: {id_alice}, {id_bruno}")

        print("\n--- 2. Create Many ---")
        qtd = db.create_many([
            {"nome": "Carla", "idade": 28},
            {"nome": "Diego", "idade": 25},
        ])
        print(f"{qtd} registros inseridos em lote.")

        print("\n--- 3. Read All e Count ---")
        print("Total de registros:", db.count())
        print("Todos os usuários:", db.read_all())

        print("\n--- 4. Find ---")
        print("Usuários com 25 anos:", db.find({"idade": 25}))

        print("\n--- 5. Exists e Read ---")
        print(f"ID {id_alice} existe?", db.exists(id_alice))
        print(f"Dados do ID {id_alice}:", db.read(id_alice))

        print("\n--- 6. Update ---")
        db.update(id_alice, {"idade": 31})
        print(f"ID {id_alice} atualizado:", db.read(id_alice))

        print("\n--- 7. Delete ---")
        db.delete(id_alice)
        print(f"ID {id_alice} ainda existe?", db.exists(id_alice))

        print("\n--- 8. Delete All ---")
        removidos = db.delete_all()
        print(f"Registros removidos: {removidos} | Total atual: {db.count()}")
