# Contexto
Trabajamos en la carpeta `backend/`. Antes de escribir código, lee:
- `backend/main.py`
- `backend/api/deps.py`
- `backend/api/v1/abilities.py`
- `backend/repositories/ability_repo.py`
- `backend/schemas/ability.py`
- `backend/db/models/core.py`, `backend/db/models/pokemon.py` y `backend/db/models/combat.py`
- `backend/tests/conftest.py`

# Objetivos
1. Crea `backend/tests/api/test_abilities_api.py` reutilizando los fixtures `client` y `db_session` ya configurados en `backend/tests/conftest.py` para validar el endpoint REST de Habilidades de MegaDex.

# Restricciones
- NO modifiques ningún archivo fuera de `backend/tests/`.
- NO te conectes a PostgreSQL ni realices peticiones externas: todo debe ejecutarse contra la base de datos SQLite en memoria de `conftest.py`.
- Respeta exactamente los nombres de rutas, query params y esquemas definidos en `backend/api/v1/abilities.py` y `backend/schemas/ability.py` (incluyendo el campo `slot` en `AbilityPokemonItem`).

# Casos a cubrir en los tests de API
Crea un fixture `seed_abilities_api_data(db_session)` que inserte:
- Generaciones `3` y `5`, `VersionGroup` `emerald` (`id=9`, `generation_id=3`) y `black-white` (`id=11`, `generation_id=5`), y juego `esmeralda` (`id=9`, `version_group_id=9`).
- Habilidades (`Ability`):
  - **Overgrow** (`id=65`, `slug="overgrow"`, `names={"es": "Espesura", "en": "Overgrow"}`, `introduced_generation_id=3`, `effect_entries={...}`, `flavor_text={...}`).
  - **Levitate** (`id=26`, `slug="levitate"`, `names={"es": "Levitación", "en": "Levitate"}`, `introduced_generation_id=3`, `effect_entries={...}`, `flavor_text={...}`).
  - **Chlorophyll** (`id=34`, `slug="chlorophyll"`, `names={"es": "Clorofila", "en": "Chlorophyll"}`, `introduced_generation_id=3`, `effect_entries={...}`, `flavor_text={...}`).
  - **Prankster** (`id=158`, `slug="prankster"`, `names={"es": "Bromista", "en": "Prankster"}`, `introduced_generation_id=5`, `effect_entries={...}`, `flavor_text={...}`) — para verificar que **no** aparece en Gen 3.
- Al menos 3 Pokémon (`Species`, `Pokemon`, `PokemonGameData` para `game_id=9` con `sprites={"front_default": "..."}`):
  - **Bulbasaur** (`id=1`, `slug="bulbasaur"`).
  - **Gengar** (`id=94`, `slug="gengar"`).
  - **Gastly** (`id=92`, `slug="gastly"`).
- Entradas en `PokemonAbility`:
  - `overgrow` asignada a **Bulbasaur (`id=1`)** en `emerald` (`version_group_id=9`, `slot=1`, `is_hidden=False`).
  - `levitate` asignada a **Gengar (`id=94`)** en `emerald` (`version_group_id=9`, `slot=1`, `is_hidden=False`) y a **Gastly (`id=92`)** en `emerald` (`version_group_id=9`, `slot=1`, `is_hidden=False`) *(insertados en desorden para verificar que se devuelven ordenados por `id` ascendente: `[92, 94]`)*.
  - `chlorophyll` asignada a **Bulbasaur (`id=1`)** en `emerald` (`version_group_id=9`, `slot=3`, `is_hidden=True`) — para comprobar que se clasifica en `hidden_pokemon` y conserva `slot == 3`.
  - `chlorophyll` asignada a **Gengar (`id=94`)** en `black-white` (`version_group_id=11`, `slot=2`, `is_hidden=False`) — para comprobar que las relaciones de otro `version_group` quedan excluidas en `esmeralda`.

Con esos datos, escribe tests para:
1. **Listado *game-aware* (`GET /api/v1/games/esmeralda/abilities`):**
   - Sin filtros devuelve `total == 3` (`levitate`, `chlorophyll`, `overgrow`), excluyendo `prankster` (Gen 5).
   - Verifica que cada ítem cumple el esquema `AbilityListItem` (`id`, `slug`, `names`, `effect_entries`, `flavor_text`, `regular_pokemon`, `hidden_pokemon`) y que cada elemento de `regular_pokemon`/`hidden_pokemon` incluye `id`, `slug`, `names`, `sprite_url` y `slot`.
2. **Clasificación, `slot`, ordenación y aislamiento por `version_group`:**
   - En `levitate`, `regular_pokemon` contiene `[gastly (id=92), gengar (id=94)]` ordenados por `id` ascendente, cada uno con `slot == 1`, y `hidden_pokemon == []`.
   - En `overgrow`, `regular_pokemon` contiene a `bulbasaur` con `slot == 1` y `sprite_url` correcto.
   - En `chlorophyll`, `hidden_pokemon` contiene a `bulbasaur` con `slot == 3`, y `regular_pokemon == []` (excluyendo la entrada de `black-white` de `gengar`).
3. **Búsqueda y paginación (`GET /api/v1/games/esmeralda/abilities`):**
   - `?search=levit` (por `slug` / `en` / `es`, ej. `espes` y `over`) devuelve únicamente la habilidad coincidente y actualiza `total`.
   - `?limit=1&offset=1` devuelve exactamente 1 elemento manteniendo `total == 3`.
4. **Error `404 Not Found`:**
   - Juego inexistente (`/api/v1/games/juego-inexistente/abilities`) responde `404`.

# Verificación
Ejecuta `pytest -v` desde `backend/` y corrige cualquier fallo dentro de `backend/tests/` hasta que toda la suite (Pokémon + Movimientos + Habilidades) pase en verde.