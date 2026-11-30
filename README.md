# Python SQLite CRUD

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Native-003B57?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

Implementação de uma camada genérica de acesso a dados (`DatabaseCRUD`) em Python utilizando **SQLite**, projetada para abstrair e centralizar operações de persistência aplicando **Programação Orientada a Objetos (POO)** e **Clean Code**.

Projeto desenvolvido como atividade prática da disciplina de Programação Orientada a Objetos no curso de Engenharia de Software.

---

## Funcionalidades e Métodos

| Categoria | Método | Descrição |
| :--- | :--- | :--- |
| **Conexão** | `connect()` / `disconnect()` | Abre e encerra a conexão com o banco de forma segura. |
| **CRUD** | `create(data)` | Insere um novo registro e retorna o ID gerado. |
| **CRUD** | `read(record_id)` | Busca um registro específico pelo ID. |
| **CRUD** | `read_all()` | Retorna todos os registros da tabela. |
| **CRUD** | `update(record_id, data)` | Atualiza os dados de um registro existente. |
| **CRUD** | `delete(record_id)` | Remove um registro pelo ID. |
| **Extras** | `find(filters)` | Busca registros usando um ou mais filtros dinâmicos. |
| **Extras** | `count()` | Retorna a quantidade total de registros na tabela. |
| **Extras** | `exists(record_id)` | Verifica se um registro existe (`True` ou `False`). |
| **Extras** | `create_many(records)` | Insere múltiplos registros em lote em uma única operação. |
| **Extras** | `delete_all()` | Remove todos os registros da tabela. |

---

## Boas Práticas Aplicadas

* **Encapsulamento:** Atributos internos protegidos (`_database`, `_table`, `_conn`, `_cursor`) e validação de estado (`_ensure_connection`) antes de qualquer operação.
* **Segurança (Anti-SQL Injection):** Consultas parametrizadas com *placeholders* (`?`) para valores e validação via Regex para identificadores (nomes de tabelas e colunas).
* **Context Manager:** Suporte nativo ao bloco `with` (`__enter__` e `__exit__`), garantindo o fechamento automático da conexão mesmo em caso de exceção.
* **Clean Code:** Tipagem estática (*Type Hints*), *docstrings* descritivas, tratamento de entradas vazias e zero dependências externas.

---

## Pré-requisitos

* Python 3.8 ou superior (utiliza apenas bibliotecas nativas: `sqlite3`, `re` e `typing`).

---

## Como Executar

1. Clone o repositório:
   ```bash
   git clone [https://github.com/FlavioChaves-dev/python-sqlite-crud.git](https://github.com/FlavioChaves-dev/python-sqlite-crud.git)
   cd python-sqlite-crud
