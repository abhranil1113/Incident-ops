from __future__ import annotations

from typing import Any
from sqlalchemy.orm import Session


class GenericRepository:
    def __init__(self, db: Session, model: type):
        self.db = db
        self.model = model

    def list(self) -> list[Any]:
        return self.db.query(self.model).all()

    def get(self, entity_id: str):
        return self.db.get(self.model, entity_id)

    def create(self, **kwargs):
        obj = self.model(**kwargs)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj, **kwargs):
        for key, value in kwargs.items():
            if value is not None:
                setattr(obj, key, value)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj) -> None:
        self.db.delete(obj)
        self.db.commit()
