from flask import Blueprint, jsonify, request, url_for

from controllers.api_imagens import buscar_imagens
from models.database import (
    AvistamentoImg,
    ImgPassaro,
    Passaro,
    db,
)


api = Blueprint("api", __name__, url_prefix="/api/v1")

IMAGENS_CATALOGO = {
    "jacuguaçu": "imgs/jacuguaçu.png",
    "jacupemba": "imgs/jacupemba.png",
    "papagaio de cara roxa": "imgs/papagaio_de_cara_roxa.png",
    "papagaio de peito roxo": "imgs/papagaio_de_peito_roxo.png",
    "pixoxó": "imgs/pixoxó.png",
    "tiê sangue": "imgs/tie_sangue.png",
    "tucano": "imgs/tucano_de_bico_verde.png.jpg",
    "tucano de bico verde": "imgs/tucano_de_bico_verde.png.jpg",
    "tucanuçu": "imgs/tucanucu.png",
}


def _imagem_url(caminho):
    if not caminho:
        return None
    caminho = caminho.replace("\\", "/")
    if caminho.startswith(("https://", "http://")):
        return caminho
    if caminho.startswith("static/"):
        caminho = caminho[7:]
    return url_for("static", filename=caminho, _external=True)


def _imagem_to_dict(imagem):
    return {
        "id": imagem.img_passaro_id,
        "arquivo": imagem.img_passaro_filename,
        "url": _imagem_url(imagem.img_passaro_filepath),
        "tipo": imagem.img_passaro_filetype,
        "origem": imagem.img_passaro_origin,
    }


def _ave_to_dict(ave, incluir_detalhes=False):
    imagens = [_imagem_to_dict(imagem) for imagem in ave.imagens]
    imagem_principal = imagens[0]["url"] if imagens else None
    if imagem_principal is None:
        caminho_local = IMAGENS_CATALOGO.get(ave.nome_popular.lower())
        imagem_principal = _imagem_url(caminho_local)
    dados = {
        "id": ave.passaro_id,
        "nome_popular": ave.nome_popular,
        "nome_cientifico": ave.nome_binomial,
        "familia": ave.passaro_familia,
        "estado_conservacao": ave.estado_conservacao,
        "envergadura_cm": ave.envergadura_cm or None,
        "imagem_principal": imagem_principal,
    }
    if incluir_detalhes:
        dados["descricao"] = ave.passaro_descricao
        dados["imagens"] = imagens
        dados["cantos"] = [
            {
                "id": canto.canto_id,
                "nome": canto.canto_filename,
                "url": _imagem_url(canto.canto_filepath),
                "tipo": canto.canto_filetype,
            }
            for canto in ave.cantos
        ]
    return dados


def _avistamento_to_dict(registro):
    ave = registro.passaro
    return {
        "id": registro.avistamento_img_id,
        "status": "pendente",
        "descricao": registro.avistamento_img_descricao,
        "data": (
            registro.avistamento_img_date.isoformat()
            if registro.avistamento_img_date
            else None
        ),
        "latitude": (
            float(registro.avistamento_img_latitude)
            if registro.avistamento_img_latitude is not None
            else None
        ),
        "longitude": (
            float(registro.avistamento_img_longitude)
            if registro.avistamento_img_longitude is not None
            else None
        ),
        "arquivo": registro.avistamento_img_filename,
        "imagem_url": _imagem_url(registro.avistamento_img_filepath),
        "ave": _ave_to_dict(ave) if ave else None,
    }


@api.get("/health")
def health():
    try:
        db.session.execute(db.text("SELECT 1"))
        banco = "ok"
    except Exception:
        banco = "indisponivel"
    return jsonify({"status": "ok", "servico": "penelope-api", "banco": banco})


@api.get("/aves")
def listar_aves():
    pesquisa = request.args.get("q", "").strip()
    try:
        pagina = max(request.args.get("page", 1, type=int), 1)
        por_pagina = min(max(request.args.get("per_page", 12, type=int), 1), 50)
    except (TypeError, ValueError):
        return jsonify({"erro": "page e per_page devem ser números válidos."}), 400

    consulta = Passaro.query
    if pesquisa:
        consulta = consulta.filter(
            db.or_(
                Passaro.nome_popular.ilike(f"%{pesquisa}%"),
                Passaro.nome_binomial.ilike(f"%{pesquisa}%"),
                Passaro.passaro_familia.ilike(f"%{pesquisa}%"),
            )
        )

    paginacao = consulta.order_by(Passaro.nome_popular).paginate(
        page=pagina,
        per_page=por_pagina,
        error_out=False,
    )
    return jsonify({
        "dados": [_ave_to_dict(ave) for ave in paginacao.items],
        "paginacao": {
            "pagina": paginacao.page,
            "por_pagina": paginacao.per_page,
            "total": paginacao.total,
            "paginas": paginacao.pages,
        },
        "filtros": {"q": pesquisa},
    })


@api.get("/aves/<int:passaro_id>")
def detalhes_ave_api(passaro_id):
    ave = db.get_or_404(Passaro, passaro_id)
    return jsonify(_ave_to_dict(ave, incluir_detalhes=True))


@api.get("/imagens-aves")
def imagens_aves_api():
    nome = request.args.get("nome", "").strip()
    if not nome:
        return jsonify({"erro": "Informe o nome popular ou científico da ave."}), 400
    limite = min(max(request.args.get("limite", 6, type=int), 1), 12)
    imagens = buscar_imagens(nome, limite=limite)
    return jsonify({"passaro": nome, "total": len(imagens), "imagens": imagens})


@api.get("/avistamentos")
def listar_avistamentos_api():
    registros = AvistamentoImg.query.order_by(
        AvistamentoImg.avistamento_img_id.desc()
    ).all()
    return jsonify({
        "dados": [_avistamento_to_dict(registro) for registro in registros],
        "total": len(registros),
        "observacao": "A versão atual mantém os registros como pendentes.",
    })
