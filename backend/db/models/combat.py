from typing import Any
from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING

from db.database import Base

if TYPE_CHECKING:
    from db.models.core import Type, VersionGroup
    from db.models.pokemon import Pokemon, PokemonAbility
    from db.models.item import Item

class Move(Base):
    __tablename__ = "moves"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    names: Mapped[dict[str, str]]
    
    effect_entries: Mapped[dict[str, str] | None]
    type_id: Mapped[int] = mapped_column(ForeignKey("types.id", ondelete="RESTRICT"), index=True)
    damage_class: Mapped[str] = mapped_column(String(20))
    power: Mapped[int | None] = mapped_column(Integer, nullable=True)
    accuracy: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pp: Mapped[int | None] = mapped_column(Integer)
    priority: Mapped[int] = mapped_column(Integer, default=0)
    introduced_generation_id: Mapped[int] = mapped_column(ForeignKey("generations.id", ondelete="RESTRICT"), index=True)
    
    # Relaciones
    type: Mapped["Type"] = relationship(back_populates="moves")
    learnsets: Mapped[list["Learnset"]] = relationship(back_populates="move")
    machines: Mapped[list["Machine"]] = relationship(back_populates="move")
    
    # Restricciones
    __table_args__ = (
        CheckConstraint("damage_class IN ('physical', 'special', 'status')", name="ck_pokemon_damage_class_valid"),
    )
    
class Learnset(Base):
    __tablename__ = "learnsets"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    pokemon_id: Mapped[int] = mapped_column(ForeignKey("pokemons.id", ondelete="CASCADE"), index=True)
    move_id: Mapped[int]  = mapped_column(ForeignKey("moves.id", ondelete="CASCADE"), index=True)
    version_group_id: Mapped[int] = mapped_column(ForeignKey("version_groups.id", ondelete="CASCADE"), index=True)
    
    learn_method: Mapped[str] = mapped_column(String(30), index=True)
    level_learned_at: Mapped[int] = mapped_column(Integer, default=0)
    
    # Relaciones
    pokemon: Mapped["Pokemon"] = relationship(back_populates="learnsets")
    move: Mapped["Move"] = relationship(back_populates="learnsets")
    version_group: Mapped["VersionGroup"] = relationship(back_populates="learnsets")
    
    # Restricciones
    __table_args__ = (
        UniqueConstraint("pokemon_id", "move_id", "version_group_id", "learn_method", "level_learned_at", name="uq_learnset_entry"),
    )

class Machine(Base):
    __tablename__ = "machines"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    version_group_id: Mapped[int] = mapped_column(ForeignKey("version_groups.id", ondelete="CASCADE"), index=True)
    move_id: Mapped[int] = mapped_column(ForeignKey("moves.id", ondelete="CASCADE"), index=True)
    machine_number: Mapped[str] = mapped_column(String(20)) # Ej: "TM26" o "HM03"
    is_hm: Mapped[bool] = mapped_column(Boolean, default=False)
    item_id: Mapped[int | None] = mapped_column(ForeignKey("items.id", ondelete="SET NULL"), nullable=True, index=True)
   
    # Relaciones
    version_group: Mapped["VersionGroup"] = relationship(back_populates="machines")
    move: Mapped["Move"] = relationship(back_populates="machines")
    item: Mapped["Item"] = relationship(back_populates="machines")
    
    # Restricciones
    __table_args__ = (
        UniqueConstraint("version_group_id", "machine_number", name="uq_machine_vg_number"),
    )

class Ability(Base):
    __tablename__ = "abilities"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    names: Mapped[dict[str, str]]
    effect_entries: Mapped[dict[str, str] | None] # Descripcion larga de efecto dentro y fuera de combate
    flavor_text: Mapped[dict[str, str] | None] # Descripcion corta de dentro del juego
    introduced_generation_id: Mapped[int] = mapped_column(ForeignKey("generations.id", ondelete="RESTRICT"), index=True)
    
    # Relaciones
    pokemon_abilities: Mapped[list["PokemonAbility"]] = relationship(back_populates="ability")