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

## API pública

A API versionada está disponível em `/api/v1`:

- `GET /api/v1/health` — verifica API e banco;
- `GET /api/v1/aves?q=...&page=1&per_page=12` — catálogo paginado e pesquisável;
- `GET /api/v1/aves/<id>` — ficha completa com imagens e cantos;
- `GET /api/v1/imagens-aves?nome=...` — imagens externas com origem e licença;
- `GET /api/v1/avistamentos` — registros de imagem disponíveis para revisão.

A página `/api` apresenta exemplos de uso. A API pode ser consumida pelo site ou pelo aplicativo mobile.

## Validação dos avistamentos

O site documenta o fluxo apresentado na defesa: observar, registrar, validar e compartilhar. Na versão web atual, o envio exige sessão, espécie, foto e coordenadas dentro dos limites válidos; `/validacao` lista os registros pendentes e mostra a evidência enviada. A aprovação ou recusa ainda não é persistida, portanto os registros permanecem pendentes até essa funcionalidade ser implementada.
