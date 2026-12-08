import psycopg, logging
from flask import Blueprint, jsonify, request as req
from db import get_connection
from psycopg.rows import dict_row
from limitador import limitar_concorrencia

api = Blueprint("api", __name__, url_prefix="/api")


@api.route("/servidores", methods=['GET'])
@limitar_concorrencia
def search():
    def safe_cast(param, tipo, default):
        try:
            return tipo(param)
        except (ValueError, TypeError):
            return default

    nome = req.args.get("nome")
    cargo = req.args.get("cargo")
    uf = req.args.get("uf")
    orgao = req.args.get("orgao")
    similar = req.args.get("similar")

    limite = safe_cast(req.args.get("limit"), int, 100)
    pagina = safe_cast(req.args.get("page"), int, 1)

    limite = max(1, min(limite, 100))
    pagina = max(1, pagina)

    combinacoes = []
    parametros = []

    if nome:
        combinacoes.append("nome ILIKE %s")
        parametros.append(nome if "%" in nome else f"%{nome}%")

    if cargo:
        combinacoes.append("cargo ILIKE %s")
        parametros.append(cargo if "%" in cargo else f"%{cargo}%")

    if uf:
        combinacoes.append("uf ILIKE %s")
        parametros.append(uf.upper() if "%" in uf else f"%{uf.upper()}%")

    if orgao:
        combinacoes.append("orgao ILIKE %s")
        parametros.append(orgao if "%" in orgao else f"%{orgao}%")

    if similar:
        combinacoes.append("nome ILIKE %s")
        parametros.append(similar if "%" in similar else f"%{similar}%")

    where = ""
    if combinacoes:
        where = " WHERE " + " AND ".join(combinacoes)

    query_dados = """
        SELECT nome, cpf, cargo, uf, orgao, remuneracao
        FROM servidores_busca
    """ + where

    query_total = "SELECT COUNT(*) AS total FROM servidores_busca" + where

    try:
        with get_connection() as conn:
            cur = conn.cursor(row_factory=dict_row)

            # Conta os registros diretamente no PostgreSQL
            cur.execute(query_total, parametros)
            total = cur.fetchone()["total"]

            # Busca somente os registros da página solicitada
            query_dados += " ORDER BY nome, fonte LIMIT %s OFFSET %s"

            parametros_dados = parametros + [
                limite,
                (pagina - 1) * limite
            ]

            cur.execute(query_dados, parametros_dados)
            result = cur.fetchall()

        return jsonify(total=total, data=result)

    except psycopg.Error as e:
        logging.error("Busca de servidores falhou: %s", e)
        return jsonify({
            "status": "error",
            "message": "Erro ao consultar banco!"
        }), 503
