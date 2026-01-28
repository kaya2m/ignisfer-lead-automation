from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from ..models import Lead


class BaseRepository(ABC):
    def __init__(self, db: Session):
        self.db = db