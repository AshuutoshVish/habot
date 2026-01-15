from sqlalchemy import Column, Integer, String, DateTime, Index
from datetime import datetime, timezone
from .database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    department = Column(String(50), nullable=True)
    role = Column(String(50), nullable=True)
    date_joined = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_employee_email", "email"),
    )
