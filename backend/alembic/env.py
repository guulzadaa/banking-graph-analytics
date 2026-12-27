from alembic import context
from sqlalchemy import create_engine
from app.db import Base,DATABASE_URL
from app import models
def offline():
    context.configure(url=DATABASE_URL,target_metadata=Base.metadata,literal_binds=True)
    with context.begin_transaction(): context.run_migrations()
def online():
    with create_engine(DATABASE_URL).connect() as conn:
        context.configure(connection=conn,target_metadata=Base.metadata)
        with context.begin_transaction(): context.run_migrations()
if context.is_offline_mode(): offline()
else: online()

