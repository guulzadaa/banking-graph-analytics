"""Initial FinIG schema."""
from alembic import op
import sqlalchemy as sa
revision="0001"
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    op.create_table("users",sa.Column("id",sa.Integer,primary_key=True),sa.Column("name",sa.String(100),nullable=False),sa.Column("email",sa.String(254),nullable=False,unique=True),sa.Column("password_hash",sa.String(255)),sa.Column("google_sub",sa.String(255),unique=True))
    op.create_index("ix_users_email","users",["email"])
    op.create_table("login_sessions",sa.Column("token_hash",sa.String(64),primary_key=True),sa.Column("user_id",sa.Integer,sa.ForeignKey("users.id",ondelete="CASCADE"),nullable=False),sa.Column("expires_at",sa.DateTime,nullable=False))
    op.create_index("ix_login_sessions_user_id","login_sessions",["user_id"])
    op.create_table("accounts",sa.Column("id",sa.Integer,primary_key=True),sa.Column("user_id",sa.Integer,sa.ForeignKey("users.id",ondelete="CASCADE"),nullable=False),sa.Column("name",sa.String(100),nullable=False),sa.Column("type",sa.String(20),nullable=False),sa.Column("currency",sa.String(3),nullable=False),sa.UniqueConstraint("user_id","name","currency"))
    op.create_index("ix_accounts_user_id","accounts",["user_id"])
    op.create_table("statement_imports",sa.Column("id",sa.Integer,primary_key=True),sa.Column("user_id",sa.Integer,sa.ForeignKey("users.id",ondelete="CASCADE"),nullable=False),sa.Column("digest",sa.String(64),nullable=False),sa.Column("created_at",sa.DateTime,nullable=False),sa.UniqueConstraint("user_id","digest"))
    op.create_index("ix_statement_imports_user_id","statement_imports",["user_id"])
    op.create_table("transactions",sa.Column("id",sa.Integer,primary_key=True),sa.Column("account_id",sa.Integer,sa.ForeignKey("accounts.id",ondelete="CASCADE"),nullable=False),sa.Column("date",sa.Date,nullable=False),sa.Column("description",sa.String(200),nullable=False),sa.Column("category",sa.String(60),nullable=False),sa.Column("direction",sa.String(3),nullable=False),sa.Column("amount",sa.Numeric(18,2),nullable=False),sa.Column("source",sa.String(10),nullable=False),sa.Column("import_id",sa.Integer,sa.ForeignKey("statement_imports.id")),sa.Column("source_page",sa.Integer),sa.Column("source_row",sa.Integer),sa.CheckConstraint("amount > 0"),sa.CheckConstraint("direction IN ('in','out')"))
    op.create_index("ix_transactions_account_id","transactions",["account_id"])
    op.create_index("ix_transactions_date","transactions",["date"])
def downgrade():
    for name in ["transactions","statement_imports","accounts","login_sessions","users"]: op.drop_table(name)

