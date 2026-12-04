
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Sequence
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional
import datetime

Base = declarative_base()


class Tools(Base):
    __tablename__ = "tools"

    id = Column(Integer, Sequence("tools_seq"), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[float] = mapped_column(Float)
    date_added: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.now
    )
    promote = Column(Boolean, default=False)


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    firstname: Mapped[str] = mapped_column(String(100))
    password: Mapped[str] = mapped_column(String(100))

    posts: Mapped[List["Post"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan"
    )

    profile: Mapped[Optional["Profile"]] = relationship(
        back_populates="user",
        uselist=False
    )


class Type(Base):
    __tablename__ = "types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(100))

    def __repr__(self) -> str:
        return f"Type(id={self.id}, name={self.name!r})"
