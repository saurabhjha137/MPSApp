from app.extensions import db


class BaseRepository:
    def __init__(self, model):
        self.model = model

    def get(self, entity_id):
        return self.model.query.get(entity_id)

    def all(self):
        return self.model.query.all()

    def add(self, entity):
        db.session.add(entity)
        return entity

    def delete(self, entity):
        db.session.delete(entity)

    def commit(self):
        db.session.commit()

