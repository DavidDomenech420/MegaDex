from typing import Any, TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship


from db.database import Base

if TYPE_CHECKING:
    from db.models.core import VersionGroup
    from db.models.item import Item
    from db.models.pokemon import Pokemon

class Region(Base):
    __tablename__ = "regions"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    names: Mapped[dict[str, str]]
    
    # Relaciones
    locations: Mapped[list["Location"]] = relationship(back_populates="region")

class Location(Base):
    __tablename__ = "locations"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    names: Mapped[dict[str, str]]
    region_id: Mapped[int] = mapped_column(ForeignKey("regions.id", ondelete="RESTRICT"), index=True)
    
    # Relaciones
    region: Mapped["Region"] = relationship(back_populates="locations")
    areas: Mapped[list["LocationArea"]] = relationship(back_populates="location")
    location_items: Mapped[list["LocationItem"]] = relationship(back_populates="location")

class LocationArea(Base):
    __tablename__ = "location_areas"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    names: Mapped[dict[str, str]]
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id", ondelete="RESTRICT"), index=True)
    
    #Relaciones
    wild_encounters: Mapped[list["WildEncounter"]] = relationship(back_populates="location_area")
    location: Mapped["Location"] = relationship(back_populates="areas")

class WildEncounter(Base):
    __tablename__ = "wild_encounters"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version_group_id: Mapped[int] = mapped_column(ForeignKey("version_groups.id", ondelete="RESTRICT"), index=True)
    location_area_id: Mapped[int] = mapped_column(ForeignKey("location_areas.id", ondelete="RESTRICT"), index=True)
    pokemon_id: Mapped[int] = mapped_column(ForeignKey("pokemons.id", ondelete="CASCADE"), index=True)
    
    method: Mapped[str] = mapped_column(String(100), index=True)
    min_level: Mapped[int] = mapped_column(Integer)
    max_level: Mapped[int] = mapped_column(Integer)
    chance: Mapped[int] = mapped_column(Integer)
    condition_values: Mapped[list[str]]
    
    # Relaciones
    location_area: Mapped["LocationArea"] = relationship(back_populates="wild_encounters")
    pokemon: Mapped["Pokemon"] = relationship(back_populates="wild_encounters")
    version_group: Mapped["VersionGroup"] = relationship()
    
    # Restricciones
    __table_args__ = (
        UniqueConstraint("version_group_id", "location_area_id", "pokemon_id", "method", "min_level", "max_level", name="uq_locarea_pokemon_vg"),
    )

class LocationItem(Base):
    __tablename__ = "location_items"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version_group_id: Mapped[int] = mapped_column(ForeignKey("version_groups.id", ondelete="RESTRICT"), index=True)
    location_id: Mapped[int] = mapped_column(ForeignKey("locations.id", ondelete="RESTRICT"), index=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id", ondelete="CASCADE"), index=True)
    
    how_to_get: Mapped[dict[str, Any]]
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Relaciones
    item: Mapped["Item"] = relationship(back_populates="location_items")
    location: Mapped["Location"] = relationship(back_populates="location_items")
    version_group: Mapped["VersionGroup"] = relationship()
    
    # Restricciones
    __table_args__ = (
        UniqueConstraint("version_group_id", "location_id", "item_id", name="uq_location_item_vg"),
    )