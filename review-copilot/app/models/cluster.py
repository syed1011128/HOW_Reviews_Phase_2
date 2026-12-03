from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Cluster(Base):
    """Complaint theme (delivery, quality, price, size, packaging, service, other)."""

    __tablename__ = "clusters"

    id: Mapped[int] = mapped_column(primary_key=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("batches.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(40))
    summary: Mapped[str] = mapped_column(Text, default="")
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    severity: Mapped[int] = mapped_column(Integer, default=1)  # 1-5

    batch: Mapped["Batch"] = relationship(back_populates="clusters")
    reviews: Mapped[list["Review"]] = relationship(back_populates="cluster")
    action_items: Mapped[list["ActionItem"]] = relationship(
        back_populates="cluster", cascade="all, delete-orphan"
    )
