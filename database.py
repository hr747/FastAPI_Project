
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base
SQLALCHEMY_DATABASE_URL = "postgresql+psycopg2://YOUR_USERNAME:YOUR_PASSWORD@YOUR_HOST:5432/postgres"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL
)

sessionlocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

base = declarative_base()
