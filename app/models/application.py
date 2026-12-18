from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Text,
    DateTime
)

from datetime import datetime, timezone

from app.database import Base
from app.utils.constants import ApplicationStatus
from sqlalchemy.orm import relationship


class Application(Base):

    __tablename__ = "applications"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    company = Column(String, nullable=False)

    job_title = Column(String, nullable=False)

    location = Column(String, nullable=True)

    job_url = Column(String, nullable=True)

    status = Column(
        String,
        default=ApplicationStatus.APPLIED.value,
        nullable=False
    )

    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    user = relationship(
    "User",
    back_populates="applications"
)