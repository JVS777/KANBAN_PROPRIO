from __future__ import annotations

import os
from typing import List

from flask import Flask
from flask import render_template, request, redirect, url_for, flash, session

from models import db, Perigo, Pergunta, Opcao



def create_app() -> Flask:
    app = Flask(__name__)
    # In a real app, load from env var
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", f"sqlite:///ergopro_ni.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()

    register_admin_routes(app)

    @app.get("/")
    def index():
        return redirect(url_for("admin_list_perguntas"))

    return app


# --------- Admin (Doutor) routes ---------

def register_admin_routes(app: Flask) -> None:
    @app.get("/admin/perguntas")
    def admin_list_perguntas():
        perigo_id = request.args.get("perigo_id", type=int)
        perigos = Perigo.query.order_by(Perigo.titulo.asc()).all()
        query = Pergunta.query
        if perigo_id:
            query = query.filter(Pergunta.perigo_id == perigo_id)
        perguntas = (
            query.order_by(Pergunta.id.desc())
            .all()
        )
        # Preload counts efficiently
        perguntas_with_counts = [
            (p, len(p.opcoes)) for p in perguntas
        ]
        return render_template(
            "admin/perguntas/list.html",
            perguntas_with_counts=perguntas_with_counts,
            perigos=perigos,
            selected_perigo_id=perigo_id,
        )

    @app.get("/admin/perguntas/criar")
    def admin_criar_pergunta_step1():
        # Clear any previous wizard data
        session.pop("wizard", None)
        return render_template("admin/perguntas/create_step1.html")

    @app.post("/admin/perguntas/criar")
    def admin_criar_pergunta_step1_post():
        titulo = request.form.get("perigo_titulo", "").strip()
        texto = request.form.get("texto", "").strip()
        try:
            num_opcoes = int(request.form.get("num_opcoes", "0"))
        except ValueError:
            num_opcoes = 0

        errors: List[str] = []
        if not titulo:
            errors.append("Informe o título do perigo/categoria.")
        if not texto:
            errors.append("Informe o texto da pergunta.")
        if num_opcoes <= 0:
            errors.append("Informe um número de opções válido.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template(
                "admin/perguntas/create_step1.html",
                perigo_titulo=titulo,
                texto=texto,
                num_opcoes=num_opcoes,
            )

        session["wizard"] = {
            "perigo_titulo": titulo,
            "texto": texto,
            "num_opcoes": num_opcoes,
        }
        return redirect(url_for("admin_criar_pergunta_step2"))

    @app.get("/admin/perguntas/criar/opcoes")
    def admin_criar_pergunta_step2():
        wizard = session.get("wizard") or {}
        if not wizard:
            flash("Preencha os dados iniciais da pergunta.", "error")
            return redirect(url_for("admin_criar_pergunta_step1"))
        num_opcoes = int(wizard.get("num_opcoes", 3))
        opcoes = [""] * num_opcoes
        return render_template(
            "admin/perguntas/create_step2.html",
            pergunta_texto=wizard.get("texto", ""),
            perigo_titulo=wizard.get("perigo_titulo", ""),
            opcoes=opcoes,
        )

    @app.post("/admin/perguntas/criar/opcoes")
    def admin_criar_pergunta_step2_post():
        wizard = session.get("wizard") or {}
        if not wizard:
            flash("Sessão expirada. Recomece o cadastro.", "error")
            return redirect(url_for("admin_criar_pergunta_step1"))

        # Collect options preserving order
        opcoes: List[str] = []
        for key in sorted(request.form.keys()):
            if key.startswith("opcao_"):
                value = request.form.get(key, "").strip()
                if value:
                    opcoes.append(value)
        if not opcoes:
            flash("Adicione pelo menos uma opção.", "error")
            return redirect(url_for("admin_criar_pergunta_step2"))

        # Find or create Perigo
        perigo = Perigo.query.filter(Perigo.titulo == wizard["perigo_titulo"]).first()
        if not perigo:
            perigo = Perigo(titulo=wizard["perigo_titulo"])
            db.session.add(perigo)
            db.session.flush()

        pergunta = Pergunta(texto=wizard["texto"], perigo=perigo)
        db.session.add(pergunta)
        db.session.flush()

        for ordem, texto in enumerate(opcoes):
            db.session.add(Opcao(texto=texto, ordem=ordem, pergunta=pergunta))

        db.session.commit()
        session.pop("wizard", None)
        flash("Pergunta criada com sucesso!", "success")
        return redirect(url_for("admin_list_perguntas"))

    @app.get("/admin/perguntas/<int:pergunta_id>/editar")
    def admin_editar_pergunta(pergunta_id: int):
        pergunta = Pergunta.query.get_or_404(pergunta_id)
        perigos = Perigo.query.order_by(Perigo.titulo.asc()).all()
        return render_template(
            "admin/perguntas/edit.html",
            pergunta=pergunta,
            perigos=perigos,
        )

    @app.post("/admin/perguntas/<int:pergunta_id>/editar")
    def admin_editar_pergunta_post(pergunta_id: int):
        pergunta = Pergunta.query.get_or_404(pergunta_id)
        novo_texto = request.form.get("texto", "").strip()
        perigo_titulo = request.form.get("perigo_titulo", "").strip()

        if not novo_texto:
            flash("Texto da pergunta é obrigatório.", "error")
            return redirect(url_for("admin_editar_pergunta", pergunta_id=pergunta_id))

        # Update or create perigo by title
        if not perigo_titulo:
            flash("Título do perigo é obrigatório.", "error")
            return redirect(url_for("admin_editar_pergunta", pergunta_id=pergunta_id))

        perigo = Perigo.query.filter(Perigo.titulo == perigo_titulo).first()
        if not perigo:
            perigo = Perigo(titulo=perigo_titulo)
            db.session.add(perigo)
            db.session.flush()

        pergunta.texto = novo_texto
        pergunta.perigo = perigo

        # Sync options: collect in order
        submitted = []
        for key in sorted(request.form.keys()):
            if key.startswith("opcao_") and key.endswith("_texto"):
                prefix = key[:-6]  # remove _texto
                oid_raw = request.form.get(prefix + "_id", "").strip()
                texto_raw = request.form.get(key, "").strip()
                if texto_raw:
                    submitted.append((oid_raw or None, texto_raw))

        # Map existing by id
        existing_by_id = {str(o.id): o for o in pergunta.opcoes}
        kept_ids = set()
        ordem = 0
        for oid, texto in submitted:
            if oid and oid in existing_by_id:
                opt = existing_by_id[oid]
                opt.texto = texto
                opt.ordem = ordem
                kept_ids.add(opt.id)
            else:
                db.session.add(Opcao(texto=texto, ordem=ordem, pergunta=pergunta))
            ordem += 1

        # Delete removed options
        for opt in list(pergunta.opcoes):
            if opt.id not in kept_ids:
                # If option text was cleared or omitted, remove it
                db.session.delete(opt)

        db.session.commit()
        flash("Pergunta atualizada com sucesso!", "success")
        return redirect(url_for("admin_list_perguntas"))

    @app.post("/admin/perguntas/<int:pergunta_id>/excluir")
    def admin_excluir_pergunta(pergunta_id: int):
        pergunta = Pergunta.query.get_or_404(pergunta_id)
        db.session.delete(pergunta)
        db.session.commit()
        flash("Pergunta excluída com sucesso!", "success")
        return redirect(url_for("admin_list_perguntas"))


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
