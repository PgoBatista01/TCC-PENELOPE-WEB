"""Dados e carga inicial do catálogo de espécies verificadas."""

import json
from pathlib import Path
from urllib.parse import urlparse

from models.database import ImgPassaro, Passaro, db


ARQUIVO_CATALOGO = Path(__file__).resolve().parent / "data" / "catalogo_aves.json"


def carregar_dados_catalogo():
    with ARQUIVO_CATALOGO.open(encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    if dados.get("schema_version") != 1:
        raise ValueError("Versão do catálogo não suportada.")
    return dados


def fontes_por_binomio():
    return {
        especie["nome_binomial"]: especie.get("fontes", [])
        for especie in carregar_dados_catalogo()["species"]
    }


def carregar_catalogo_no_banco():
    """Insere espécies e imagens creditadas sem duplicar dados existentes.

    A coluna histórica de envergadura é NOT NULL. O valor 0 é usado somente
    internamente quando a medida não foi verificada; a interface e a API o
    apresentam como informação ausente, nunca como uma medida real.
    """
    dados = carregar_dados_catalogo()
    especies_inseridas = 0
    imagens_inseridas = 0

    for registro in dados["species"]:
        campos = (
            registro["nome_popular"],
            registro["nome_binomial"],
            registro["passaro_familia"],
            registro["estado_conservacao"],
            registro["passaro_descricao"],
        )
        if not all(campos):
            raise ValueError(
                f"Registro incompleto no catálogo: {registro.get('nome_popular')}"
            )

        especie = db.session.scalar(
            db.select(Passaro).where(
                Passaro.nome_binomial == registro["nome_binomial"]
            )
        )
        if especie is None:
            envergadura = registro.get("envergadura_cm")
            especie = Passaro(
                nome_popular=registro["nome_popular"],
                nome_binomial=registro["nome_binomial"],
                passaro_familia=registro["passaro_familia"],
                estado_conservacao=registro["estado_conservacao"],
                passaro_descricao=registro["passaro_descricao"],
                envergadura_cm=envergadura if envergadura is not None else 0,
            )
            db.session.add(especie)
            db.session.flush()
            especies_inseridas += 1

        imagem = registro.get("imagem")
        if not imagem or not imagem.get("caminho"):
            continue

        ja_cadastrada = db.session.scalar(
            db.select(ImgPassaro).where(
                ImgPassaro.passaro_id == especie.passaro_id,
                ImgPassaro.img_passaro_filepath == imagem["caminho"],
            )
        )
        if ja_cadastrada is not None:
            continue

        origem = (
            f"{imagem['autor']}. {imagem['licenca']}. "
            f"{imagem['alteracoes']} Fonte: {imagem['fonte_url']} "
            f"Licença: {imagem['licenca_url']}"
        )
        if len(origem) > 255:
            raise ValueError(
                f"Crédito da imagem excede 255 caracteres: {registro['nome_popular']}"
            )

        nome_arquivo = Path(urlparse(imagem["caminho"]).path).name
        db.session.add(
            ImgPassaro(
                passaro_id=especie.passaro_id,
                img_passaro_filename=nome_arquivo,
                img_passaro_filepath=imagem["caminho"],
                img_passaro_filetype="image/jpeg",
                img_passaro_origin=origem,
            )
        )
        imagens_inseridas += 1

    db.session.commit()
    return {
        "especies_inseridas": especies_inseridas,
        "imagens_inseridas": imagens_inseridas,
    }
