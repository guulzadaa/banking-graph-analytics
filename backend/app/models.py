from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import String, Integer, ForeignKey, Date, DateTime, Numeric, UniqueConstraint, CheckConstraint, Text
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base
class User(Base):
    __tablename__="users"
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(100))
    email: Mapped[str]=mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[str|None]=mapped_column(String(255), nullable=True)
    google_sub: Mapped[str|None]=mapped_column(String(255), unique=True, nullable=True)
class LoginSession(Base):
    __tablename__="login_sessions"
    token_hash: Mapped[str]=mapped_column(String(64), primary_key=True)
    user_id: Mapped[int]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    expires_at: Mapped[datetime]=mapped_column(DateTime)
class Account(Base):
    __tablename__="accounts"
    id: Mapped[int]=mapped_column(primary_key=True)
    user_id: Mapped[int]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    name: Mapped[str]=mapped_column(String(100))
    type: Mapped[str]=mapped_column(String(20))
    currency: Mapped[str]=mapped_column(String(3))
    __table_args__=(UniqueConstraint("user_id","name","currency"),)
class StatementImport(Base):
    __tablename__="statement_imports"
    id: Mapped[int]=mapped_column(primary_key=True)
    user_id: Mapped[int]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    digest: Mapped[str]=mapped_column(String(64))
    created_at: Mapped[datetime]=mapped_column(DateTime)
    __table_args__=(UniqueConstraint("user_id","digest"),)
class Transaction(Base):
    __tablename__="transactions"
    id: Mapped[int]=mapped_column(primary_key=True)
    account_id: Mapped[int]=mapped_column(ForeignKey("accounts.id",ondelete="CASCADE"),index=True)
    date: Mapped[date]=mapped_column(Date,index=True)
    description: Mapped[str]=mapped_column(String(200))
    category: Mapped[str]=mapped_column(String(60))
    direction: Mapped[str]=mapped_column(String(3))
    amount: Mapped[Decimal]=mapped_column(Numeric(18,2))
    source: Mapped[str]=mapped_column(String(10),default="Manual")
    import_id: Mapped[int|None]=mapped_column(ForeignKey("statement_imports.id"),nullable=True)
    source_page: Mapped[int|None]=mapped_column(Integer,nullable=True)
    source_row: Mapped[int|None]=mapped_column(Integer,nullable=True)
    __table_args__=(CheckConstraint("amount > 0"),CheckConstraint("direction IN ('in','out')"))

