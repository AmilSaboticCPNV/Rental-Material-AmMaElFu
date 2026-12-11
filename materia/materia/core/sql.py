
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, Date, String, Float, DateTime, Boolean, ForeignKey, Sequence
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional
import datetime


Base = declarative_base()


class Tools(Base):
    __tablename__ = "tools"

    id = Column(Integer, Sequence("tools_seq"), primary_key=True)
    type_id: Mapped[int] = mapped_column(ForeignKey("types.id"))
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[float] = mapped_column(Float)
    date_added: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.now
    )
    promote = Column(Boolean, default=False)
    loans: Mapped[List["Loan"]] = relationship(back_populates="tool")
    reservations: Mapped[List["Reservation"]] = relationship(back_populates="tool")
    type: Mapped["Type"] = relationship(back_populates="tools")


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    firstname: Mapped[str] = mapped_column(String(100))
    password: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(50))
    phone: Mapped[str] = mapped_column(String(11))
    loans: Mapped[List["Loan"]] = relationship(back_populates="user")
    reservations: Mapped[List["Reservation"]] = relationship(back_populates="user")



class Type(Base):
    __tablename__ = "types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(100))
    tools: Mapped[List["Tools"]] = relationship(back_populates="type")
    def __repr__(self) -> str:
        return f"Type(id={self.id}, name={self.name!r})"


class Loan(Base):
    __tablename__ = "loan"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    tool_id: Mapped[int] = mapped_column(ForeignKey("tools.id"))
    date_start: Mapped[datetime.date] = mapped_column(Date)
    date_end: Mapped[datetime.date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(50), default="En cours")
    user: Mapped["User"] = relationship(back_populates="loans")
    tool: Mapped["Tools"] = relationship(back_populates="loans")

class Reservation(Base):
    __tablename__ = "reservation"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))
    tool_id: Mapped[int] = mapped_column(ForeignKey("tools.id"))
    date_start: Mapped[datetime.date] = mapped_column(Date)
    date_end: Mapped[datetime.date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(50), default="En attente")
    user: Mapped["User"] = relationship(back_populates="reservations")
    tool: Mapped["Tools"] = relationship(back_populates="reservations")