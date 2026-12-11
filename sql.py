
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, Date, String, Float, DateTime, Boolean, ForeignKey, Sequence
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
    email: Mapped[str] = mapped_column(String(50))
    phone: Mapped[str] = mapped_column(String(11))



class Type(Base):
    __tablename__ = "types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(100))

    def __repr__(self) -> str:
        return f"Type(id={self.id}, name={self.name!r})"

class Loan(Base):
    __tablename__ = "loan"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(String(100))
    tool_id: Mapped[str] = mapped_column(String(100))
    date_start: Mapped[str] = mapped_column(String(100))
    date_end: Mapped[str] = mapped_column(String(50))
    starus: Mapped[str] = mapped_column(String(11))

class Reservation(Base):
    __tablename__ = "reservation"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(String(100))
    tool_id: Mapped[str] = mapped_column(String(100))
    date_start: Mapped[str] = mapped_column(String(100))
    date_end: Mapped[str] = mapped_column(String(50))
    starus: Mapped[str] = mapped_column(String(11))