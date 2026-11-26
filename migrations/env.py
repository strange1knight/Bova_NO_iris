from alembic import context
from sqlalchemy import create_engine

from iris.config import database_url
from iris.infra.database import Base

with create_engine(database_url()).connect() as conn:
    context.configure(connection=conn, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
