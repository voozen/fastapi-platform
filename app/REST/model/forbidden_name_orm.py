from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String

from app.REST.data.database import Base


class ForbiddenNameORM(Base):
    __tablename__ = "forbidden_names"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
