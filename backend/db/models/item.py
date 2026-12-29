from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.database import Base

if TYPE_CHECKING:
    from db.models.combat import Machine
    from db.models.location import LocationItem

class ItemCategory(Base):
    __tablename__ = "item_categories"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    names: Mapped[dict[str, str]]
    
    # Relaciones
    items: Mapped[list["Item"]] = relationship("Item", back_populates="category")

class Item (Base):
    __tablename__ = "items"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    names: Mapped[dict[str, str]]
    category_id: Mapped[int] = mapped_column(ForeignKey("item_categories.id", ondelete="RESTRICT"), index=True)
    cost: Mapped[int] = mapped_column(Integer, default=0)
    sprite_url: Mapped[str | None] = mapped_column(String)
    effect_entries: Mapped[dict[str, str]]
    introduced_generation_id: Mapped[int] = mapped_column(ForeignKey("generations.id", ondelete="RESTRICT"), index=True)
    
    # Relaciones
    category: Mapped["ItemCategory"] = relationship(back_populates="items")
    machines: Mapped[list["Machine"]] = relationship(back_populates="item")
    location_items: Mapped[list["LocationItem"]] = relationship(back_populates="item")