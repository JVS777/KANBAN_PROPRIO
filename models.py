from __future__ import annotations

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, Text, ForeignKey


db = SQLAlchemy()


# Enable SQLite foreign key constraints
@event.listens_for(Engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):  # type: ignore[no-redef]
    try:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    except Exception:
        # Non-SQLite engines or older versions can ignore
        pass


class Perigo(db.Model):
    __tablename__ = "perigos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    titulo: Mapped[str] = mapped_column(Text, unique=True, nullable=False)

    perguntas: Mapped[list[Pergunta]] = relationship(
        back_populates="perigo", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Perigo id={self.id} titulo={self.titulo!r}>"


class Pergunta(db.Model):
    __tablename__ = "perguntas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    texto: Mapped[str] = mapped_column(Text, nullable=False)
    perigo_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("perigos.id", ondelete="CASCADE"), nullable=False
    )

    perigo: Mapped[Perigo] = relationship(back_populates="perguntas")
    opcoes: Mapped[list[Opcao]] = relationship(
        back_populates="pergunta",
        cascade="all, delete-orphan",
        order_by="Opcao.ordem.asc()",
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Pergunta id={self.id} perigo_id={self.perigo_id} texto={self.texto!r}>"


class Opcao(db.Model):
    __tablename__ = "opcoes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    texto: Mapped[str] = mapped_column(Text, nullable=False)
    ordem: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    pergunta_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("perguntas.id", ondelete="CASCADE"), nullable=False
    )

    pergunta: Mapped[Pergunta] = relationship(back_populates="opcoes")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Opcao id={self.id} pergunta_id={self.pergunta_id} ordem={self.ordem} texto={self.texto!r}>"
