from abc import ABC, abstractmethod
from sqlalchemy.exc import IntegrityError
from app import db


class Repository(ABC):
    """Abstract base class that defines the repository interface."""

    @abstractmethod
    def add(self, obj):
        pass

    @abstractmethod
    def get(self, obj_id):
        pass

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def update(self, obj_id, data):
        pass

    @abstractmethod
    def delete(self, obj_id):
        pass

    @abstractmethod
    def get_by_attribute(self, attr_name, attr_value):
        pass


class InMemoryRepository(Repository):
    """Stores objects in a dictionary, using the object id as the key."""

    def __init__(self):
        self._storage = {}

    def add(self, obj):
        self._storage[obj.id] = obj

    def get(self, obj_id):
        return self._storage.get(obj_id)

    def get_all(self):
        return list(self._storage.values())

    def update(self, obj_id, data):
        obj = self.get(obj_id)
        if obj:
            obj.update(data)

    def delete(self, obj_id):
        if obj_id in self._storage:
            del self._storage[obj_id]

    def get_by_attribute(self, attr_name, attr_value):
        return next(
            (obj for obj in self._storage.values()
             if getattr(obj, attr_name) == attr_value),
            None)


class SQLAlchemyRepository(Repository):
    """Same interface as InMemoryRepository, but it uses the database."""

    def __init__(self, model):
        self.model = model

    def add(self, obj):
        db.session.add(obj)
        try:
            db.session.commit()
        except IntegrityError:
            # for example an email that is already in the database
            db.session.rollback()
            raise ValueError("the data breaks a database constraint")

    def get(self, obj_id):
        return db.session.get(self.model, obj_id)

    def get_all(self):
        return self.model.query.all()

    def update(self, obj_id, data):
        obj = self.get(obj_id)
        if obj:
            try:
                obj.update(data)
                db.session.commit()
            except (ValueError, IntegrityError):
                db.session.rollback()
                raise ValueError("invalid data")

    def delete(self, obj_id):
        obj = self.get(obj_id)
        if obj:
            db.session.delete(obj)
            db.session.commit()

    def get_by_attribute(self, attr_name, attr_value):
        return self.model.query.filter_by(**{attr_name: attr_value}).first()
