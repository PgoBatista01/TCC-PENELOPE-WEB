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

Ao iniciar `app.py`, o catálogo inclui automaticamente 12 fichas com identificação respaldada por fontes. A carga é idempotente: reiniciar a aplicação não duplica as espécies ou imagens. Três nomes da lista original — Jacuaçu, Gavião-de-penacho e Bico-de-pimenta — permanecem pendentes de desambiguação; não foram associados a uma espécie por suposição. Consulte [`docs/catalogo_pesquisa.json`](docs/catalogo_pesquisa.json) para o levantamento completo e [`TCC-PENELOPE-WEB/data/catalogo_aves.json`](TCC-PENELOPE-WEB/data/catalogo_aves.json) para os dados consumidos pela aplicação.

Quando uma fonte consultada não informa envergadura, o campo não é estimado a partir do comprimento corporal: aparece como “Não informada” no site e `null` na API. As imagens são limitadas às que têm licença de reutilização verificada; atribuições, licenças e eventuais limitações estão em [`docs/creditos_imagens.md`](docs/creditos_imagens.md). A foto da Maria-leque-do-sudeste é carregada de uma URL externa; a do Pula-pula-ribeirinho está armazenada localmente.

Para executar os testes automatizados na raiz do repositório, instale `requirements.txt` no ambiente e rode `python -m pytest -q -W error`. A suíte cobre saúde e respostas da API, carga idempotente, campos ausentes e validação de coordenadas.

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

### Erro do Pylance: `Import "flask_sqlalchemy" could not be resolved`

O pacote da dependência se chama `Flask-SQLAlchemy`, mas o nome usado no código é `flask_sqlalchemy`. No PowerShell, na raiz do repositório, instale-o no ambiente virtual do projeto e teste o mesmo interpretador:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "from flask_sqlalchemy import SQLAlchemy; print('Flask-SQLAlchemy OK')"
```

No VS Code, abra a pasta raiz do repositório e execute **Python: Select Interpreter**. Escolha `.venv\Scripts\python.exe` e depois use **Developer: Reload Window** para o Pylance reindexar o ambiente. Se o comando de teste passar, mas o aviso continuar, confira se o interpretador selecionado é o mesmo usado no comando.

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
