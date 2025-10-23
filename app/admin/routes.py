from __future__ import annotations

from typing import List, Optional

from flask import jsonify, redirect, render_template, request, url_for, flash

from app import db
from app.admin import admin_bp
from app.models import Perigo, Pergunta, Opcao


@admin_bp.route("/perguntas")
def listar_perguntas():
    categoria = request.args.get("categoria", type=str)

    query = Pergunta.query
    if categoria:
        query = query.join(Perigo, isouter=True).filter(Perigo.titulo == categoria)

    perguntas = (
        query
        .outerjoin(Opcao)
        .add_columns(Pergunta.id, Pergunta.texto, Perigo.titulo.label("categoria"))
        .group_by(Pergunta.id)
        .all()
    )

    # Contagem de opções por pergunta
    counts = {
        p.id: Opcao.query.filter_by(pergunta_id=p.id).count() for _, p_id, _, p in []
    }

    # Alternativa: coletar ids e contar em lote
    pergunta_ids = [p.id for p in Pergunta.query.all()]
    opcao_counts = {
        pid: Opcao.query.filter_by(pergunta_id=pid).count() for pid in pergunta_ids
    }

    categorias = [c.titulo for c in Perigo.query.order_by(Perigo.titulo).all()]

    return render_template(
        "admin/perguntas_list.html",
        perguntas=Pergunta.query.all(),
        opcao_counts=opcao_counts,
        categorias=categorias,
        categoria_selecionada=categoria,
    )


@admin_bp.route("/perguntas/criar", methods=["GET", "POST"])
def criar_pergunta():
    if request.method == "POST":
        categoria_titulo = request.form.get("categoria", "").strip()
        texto = request.form.get("texto", "").strip()
        num_opcoes = int(request.form.get("num_opcoes", "0") or 0)

        if not texto:
            flash("Texto da pergunta é obrigatório", "error")
            return render_template("admin/pergunta_form.html")

        perigo: Optional[Perigo] = None
        if categoria_titulo:
            perigo = Perigo.query.filter_by(titulo=categoria_titulo).first()
            if not perigo:
                perigo = Perigo(titulo=categoria_titulo)
                db.session.add(perigo)

        pergunta = Pergunta(texto=texto, perigo=perigo)
        db.session.add(pergunta)
        db.session.flush()  # ensure pergunta.id

        # Coletar opções dinâmicas
        opcoes_textos: List[str] = []
        for i in range(num_opcoes):
            valor = request.form.get(f"opcao_{i}", "").strip()
            if valor:
                opcoes_textos.append(valor)

        for ordem, texto_op in enumerate(opcoes_textos):
            db.session.add(Opcao(texto=texto_op, ordem=ordem, pergunta_id=pergunta.id))

        db.session.commit()
        flash("Pergunta criada com sucesso", "success")
        return redirect(url_for("admin.listar_perguntas"))

    return render_template("admin/pergunta_form.html")


@admin_bp.route("/perguntas/<int:pergunta_id>/editar", methods=["GET", "POST"])
def editar_pergunta(pergunta_id: int):
    pergunta = Pergunta.query.get_or_404(pergunta_id)

    if request.method == "POST":
        categoria_titulo = request.form.get("categoria", "").strip()
        texto = request.form.get("texto", "").strip()

        if not texto:
            flash("Texto da pergunta é obrigatório", "error")
            return render_template("admin/pergunta_edit.html", pergunta=pergunta)

        pergunta.texto = texto

        perigo: Optional[Perigo] = None
        if categoria_titulo:
            perigo = Perigo.query.filter_by(titulo=categoria_titulo).first()
            if not perigo:
                perigo = Perigo(titulo=categoria_titulo)
                db.session.add(perigo)

        pergunta.perigo = perigo

        # Atualizar opções
        opcoes_ids = request.form.getlist("opcao_id")
        opcoes_textos = request.form.getlist("opcao_texto")

        # Limpa opções existentes e recria conforme ordem recebida
        Opcao.query.filter_by(pergunta_id=pergunta.id).delete()
        for ordem, texto_op in enumerate(opcoes_textos):
            if texto_op.strip():
                db.session.add(Opcao(texto=texto_op.strip(), ordem=ordem, pergunta_id=pergunta.id))

        db.session.commit()
        flash("Pergunta atualizada", "success")
        return redirect(url_for("admin.listar_perguntas"))

    categorias = [c.titulo for c in Perigo.query.order_by(Perigo.titulo).all()]
    return render_template("admin/pergunta_edit.html", pergunta=pergunta, categorias=categorias)


@admin_bp.route("/perguntas/<int:pergunta_id>/excluir", methods=["POST"]) 
def excluir_pergunta(pergunta_id: int):
    pergunta = Pergunta.query.get_or_404(pergunta_id)
    db.session.delete(pergunta)
    db.session.commit()
    flash("Pergunta excluída", "success")
    return redirect(url_for("admin.listar_perguntas"))
