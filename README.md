# TCC-PENELOPE-WEB — versão corrigida

Aplicação Flask para catálogo de aves e registro de avistamentos.

## Requisitos

- Python 3.10 ou superior
- Para o modo padrão, nenhum servidor de banco é necessário: o projeto usa SQLite.

## Instalação no Windows PowerShell

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

No VS Code, selecione o interpretador `.venv\\Scripts\\python.exe` em **Python: Select Interpreter**.

## Execução

A partir da pasta `TCC-PENELOPE-WEB` que contém `app.py`:

```powershell
python app.py
```

A aplicação ficará disponível em `http://127.0.0.1:5000` e criará o banco `penelope.db` automaticamente.

## Configuração

O banco padrão é SQLite. Para usar outro banco, defina `DATABASE_URL` antes de iniciar:

```powershell
$env:DATABASE_URL = "mysql+pymysql://usuario:senha@localhost/penelope?charset=utf8mb4"
python app.py
```

Consulte `.env.example` para exemplos. O projeto não carrega `.env` automaticamente; as variáveis devem ser definidas no terminal ou por uma ferramenta de ambiente.

## Diagnóstico

```powershell
python -m compileall .
python -m pip check
python -c "from flask_sqlalchemy import SQLAlchemy; print('Flask-SQLAlchemy OK')"
```
