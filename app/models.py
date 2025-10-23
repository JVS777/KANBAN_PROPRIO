from __future__ import annotations

from typing import List

from . import db


class Perigo(db.Model):
    __tablename__ = "perigos"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.Text, unique=True, nullable=False)

    perguntas = db.relationship(
        "Pergunta",
        back_populates="perigo",
        cascade="all, delete",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Perigo {self.id} {self.titulo!r}>"


class Pergunta(db.Model):
    __tablename__ = "perguntas"

    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.Text, nullable=False)

    perigo_id = db.Column(
        db.Integer,
        db.ForeignKey("perigos.id", ondelete="SET NULL"),
        nullable=True,
    )

    perigo = db.relationship("Perigo", back_populates="perguntas")

    opcoes = db.relationship(
        "Opcao",
        back_populates="pergunta",
        cascade="all, delete-orphan",
        order_by="Opcao.ordem.asc()",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Pergunta {self.id} {self.texto[:30]!r}>"


class Opcao(db.Model):
    __tablename__ = "opcoes"

    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.Text, nullable=False)
    ordem = db.Column(db.Integer, nullable=False, default=0)

    pergunta_id = db.Column(
        db.Integer,
        db.ForeignKey("perguntas.id", ondelete="CASCADE"),
        nullable=False,
    )

    pergunta = db.relationship("Pergunta", back_populates="opcoes")

    def __repr__(self) -> str:
        return f"<Opcao {self.id} ordem={self.ordem} {self.texto[:30]!r}>"
