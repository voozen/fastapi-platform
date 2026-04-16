from sqlalchemy.orm import Session
from sqlalchemy import select

from app.REST.model.forbidden_name_orm import ForbiddenNameORM


def get_forbidden_names(db: Session):
    query = select(ForbiddenNameORM)
    result = db.execute(query)
    return [row.name for row in result.scalars().all()]
