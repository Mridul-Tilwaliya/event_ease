from .db import Base, engine
from . import models


def init() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init()


