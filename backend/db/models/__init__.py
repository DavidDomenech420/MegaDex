from db.database import Base
from db.models.core import Game, Generation, VersionGroup, Type, TypeEfficacy
from db.models.pokemon import PokemonSpecies, Pokemon, Evolution, PokemonGameData, PokemonType, PokemonStats, PokemonAbility
from db.models.combat import Move, Ability, Learnset, Machine
from db.models.item import Item, ItemCategory
from db.models.location import Location, LocationArea, LocationItem, Region, WildEncounter