import os
from pathlib import Path

import zope.sqlalchemy
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker


def database_url():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    return URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "paw_library_db"),
    )


def includeme(config):
    settings = config.get_settings()
    engine = settings.get("dbengine")
    if engine is None:
        engine = create_engine(database_url(), pool_pre_ping=True)
    factory = sessionmaker(bind=engine)
    settings["tm.manager_hook"] = "pyramid_tm.explicit_manager"
    settings["tm.commit_veto"] = "pyramid_tm.default_commit_veto"
    config.include("pyramid_tm")

    def dbsession(request):
        session = factory()
        zope.sqlalchemy.register(session, transaction_manager=request.tm)
        return session

    config.add_request_method(dbsession, reify=True)
