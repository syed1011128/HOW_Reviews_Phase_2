from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base, utcnow
from app.models.enums import Platform, Tone


class Workspace(Base):
    """Ekjon seller-er ekta shop/page."""

    __tablename__ = "workspaces"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    shop_name: Mapped[str] = mapped_column(String(160))
    platform: Mapped[str] = mapped_column(String(20), default=Platform.FACEBOOK.value)
    default_reply_tone: Mapped[str] = mapped_column(String(20), default=Tone.FRIENDLY.value)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="workspaces")
    batches: Mapped[list["Batch"]] = relationship(
        back_populates="workspace", cascade="all, delete-orphan"
    )
