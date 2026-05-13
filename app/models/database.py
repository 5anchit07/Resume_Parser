from sqlmodel import Session, SQLModel, create_engine

from ..core.config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


def get_session():
    return Session(engine)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
