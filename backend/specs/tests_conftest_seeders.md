# Contexto
Trabajamos en la carpeta `backend/`. Antes de escribir código, lee:
- `backend/db/database.py`
- `backend/db/models/core.py` y `backend/db/models/pokemon.py`
- `backend/etl/seeders/seed_core.py` y `backend/etl/seeders/import_pokemon.py`

# Objetivos
1. Crea `backend/tests/conftest.py` con un engine SQLite en memoria (`sqlite:///:memory:`), registrando `@compiles(JSONB, "sqlite")` para que devuelva `"JSON"`, y un fixture `db_session` que cree las tablas con `Base.metadata.create_all` antes de cada test y las destruya al terminar.
2. Crea `backend/tests/etl/test_seed_and_import.py` usando `pytest`, `monkeypatch` y el fixture `db_session` para validar la lógica de `seed_core.py` e `import_pokemon.py`.

# Restricciones
- NO modifiques ningún archivo fuera de `backend/tests/`.
- NO te conectes a PostgreSQL ni hagas peticiones HTTP reales: parchea `fetch_json` directamente en `etl.seed_core.fetch_json` y `etl.import_pokemon.fetch_json` devolviendo diccionarios simulados según la URL solicitada.
- Respeta los nombres exactos de las funciones definidas en `seed_core.py` e `import_pokemon.py`.

# Casos a cubrir en `test_seed_and_import.py`
1. **Contexto base (`seed_core`):**
  - `seed_generations`, `seed_emerald_game` y `seed_types` insertan las 3 generaciones (`1..3`), el version-group/juego `esmeralda` (`id=9`) y únicamente los 17 tipos válidos hasta Gen 3 (ignorando el tipo Hada `id=18` o cualquier tipo de Gen 4+).
   - `seed_type_efficacies` aplica las relaciones históricas de `past_damage_relations` con generación `>= 3` (ej. Fantasma `id=8` contra Acero `id=9` guarda `damage_factor = 50`).
   - **Idempotencia:** ejecutar las funciones de `seed_core` dos veces seguidas no duplica registros ni lanza error.

2. **Ingesta de Pokémon (`import_pokemon`):**
- **Filtrado de variedades:** `import_variety` guarda la forma base y formas válidas de Gen 3, pero ignora cualquier variedad cuyo nombre contenga `-mega`, `-gmax`, `-alola`, `-galar`, `-hisui` o `-paldea`.
- **Stats históricos (`past_stats`):** si un Pokémon tiene un cambio en `past_stats` con generación `>= 3` (ej. Pikachu `id=25`), `PokemonStats` guarda el valor histórico (`special_defense = 40`) en lugar del actual (`50`).
- **Tipos históricos (`past_types`):** si un Pokémon tiene un cambio en `past_types` con generación `>= 3` (ej. Clefairy `id=35`), `PokemonType` guarda el tipo histórico (`type_id = 1`, Normal) en lugar de Hada (`18`).
- **Datos de Esmeralda (`PokemonGameData`):** guarda el número de Pokédex regional de Hoenn (`regional_dex_number`, o `None` si no aparece en Hoenn), el `flavor_text` limpio de `\f` y `\n` para `"emerald"` y los sprites de `generation-iii/emerald` con `game_id=9`.
- **Evoluciones (`evolutions`):** guarda las evoluciones válidas hasta Gen 3 (ej. Eevee `133` -> Vaporeon `134` con `trigger="use-item"` y `conditions={"item": "water-stone"}`) pero ignora cualquier rama cuya especie destino tenga `id > 386` (ej. Eevee -> Leafeon `470` o Rhydon `112` -> Rhyperior `464`).
- **Idempotencia:** ejecutar la importación dos veces sobre la misma especie/variedad actualiza sin duplicar filas en `pokemon_species`, `pokemons`, `pokemon_stats`, `pokemon_types`, `pokemon_game_data` ni `evolutions`.

# Verificación
Ejecuta `pytest -v` desde `backend/` y corrige cualquier fallo en `backend/tests/` hasta que todos los tests pasen en verde.