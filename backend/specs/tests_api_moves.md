# Contexto
Trabajamos en la carpeta `backend/`. Antes de escribir código, lee:
- `backend/main.py`
- `backend/api/deps.py`
- `backend/api/v1/moves.py`
- `backend/repositories/move_repo.py`
- `backend/schemas/move.py`
- `backend/db/models/core.py`, `backend/db/models/pokemon.py` y `backend/db/models/combat.py`
- `backend/tests/conftest.py`

# Objetivos
1. Crea `backend/tests/api/test_moves_api.py` reutilizando los fixtures `client` y `db_session` ya configurados en `backend/tests/conftest.py` para validar los endpoints REST de Movimientos de MegaDex.

# Restricciones
- NO modifiques ningún archivo fuera de `backend/tests/`.
- NO te conectes a PostgreSQL ni realices peticiones externas: todo debe ejecutarse contra la base de datos SQLite en memoria de `conftest.py`.
- Respeta exactamente los nombres de rutas, query params y esquemas definidos en el router de movimientos y `backend/schemas/move.py`.

# Casos a cubrir en los tests de API
Crea un fixture `seed_moves_api_data(db_session)` que inserte:
- Generaciones `1`, `3` y `4`, `VersionGroup` `emerald` (`id=9`, `generation_id=3`) y `diamond-pearl` (`id=8`, `generation_id=4`), y juego `esmeralda` (`id=9`, `version_group_id=9`).
- Tipos necesarios: `1` (`normal`), `5` (`ground`), `11` (`water`).
- Movimientos:
  - **Earthquake** (`id=89`, tipo `ground`, `damage_class="physical"`, `introduced_generation_id=1`, `names={"es": "Terremoto", "en": "Earthquake"}`, `power=100`, `accuracy=100`, `pp=10`, `priority=0`).
  - **Absorb** (`id=71`, tipo `water` o el tipo correspondiente en el fixture, `damage_class="special"`, `introduced_generation_id=1`, `names={"es": "Absorber", "en": "Absorb"}`, `power=20`, `accuracy=100`, `pp=20`, `priority=0`).
  - **Splash** (`id=150`, tipo `normal`, `damage_class="status"`, `introduced_generation_id=1`, `names={"es": "Salpicadura", "en": "Splash"}`, `power=None`, `accuracy=None`, `pp=40`, `priority=0`).
  - **Roost** (`id=355`, tipo `normal`, `damage_class="status"`, `introduced_generation_id=4`, `names={"es": "Respiro", "en": "Roost"}`, `power=None`, `accuracy=None`, `pp=10`, `priority=0`) — para comprobar que **no** se filtra en Gen 3.
- Máquinas (`Machine`):
  - `earthquake` en `emerald` (`version_group_id=9`, `machine_number="TM26"`, `is_hm=False`).
  - `splash` únicamente en `diamond-pearl` (`version_group_id=8`, `machine_number="TM99"`, `is_hm=False`) — para validar que en `esmeralda` **no** aparece como MT.
- Al menos 2 Pokémon (`Species`, `Pokemon`, `PokemonGameData` para `game_id=9` con `sprites={"front_default": "..."}`):
  - **Bulbasaur** (`id=1`, `slug="bulbasaur"`).
  - **Charmander** (`id=4`, `slug="charmander"`).
- Entradas en `Learnset`:
  - `earthquake` aprendido por **Charmander (`id=4`)** vía `"level-up"` en `emerald` con `level_learned_at=5`.
  - `earthquake` aprendido por **Bulbasaur (`id=1`)** vía `"level-up"` en `emerald` con `level_learned_at=20` *(así se verifica que el orden es por `id` ascendente de Pokémon `[1, 4]` y no por nivel)*.
  - `earthquake` aprendido por **Bulbasaur (`id=1`)** vía `"machine"` en `emerald` (`level_learned_at=0`).
  - `earthquake` aprendido por **Charmander (`id=4`)** vía `"egg"` en `diamond-pearl` (`version_group_id=8`) — para comprobar que **no** se cuela en `esmeralda`.

Con esos datos, escribe tests para:
1. **Listado *game-aware* (`GET /api/v1/games/esmeralda/moves`):**
   - Sin filtros devuelve `total == 3` (`earthquake`, `absorb`, `splash`), excluyendo `roost` (Gen 4).
   - Verifica que cada ítem cumple el esquema `MoveListItem`.
2. **Filtros y paginación (`GET /api/v1/games/esmeralda/moves`):**
   - Filtro por `type=ground` devuelve únicamente `earthquake`.
   - Filtro por `damage_class=physical` / `special` / `status` devuelve únicamente los coincidentes.
   - Búsqueda `search` funcionando por `slug`, `names["es"]` (ej. `terrem`) y `names["en"]` (ej. `abs`).
   - Combinación simultánea de `type`, `damage_class` y `search`.
   - `?limit=1&offset=1` devuelve 1 elemento manteniendo el `total` global filtrado.
3. **Detalle y MT/MO condicional (`GET /api/v1/games/esmeralda/moves/{move_slug}`):**
   - `/earthquake` devuelve `machine == {"machine_number": "TM26", "is_hm": False}` y los campos de `MoveDetailResponse`.
   - `/absorb` (sin fila en `Machine`) devuelve `machine is None`.
   - `/splash` (es MT en `diamond-pearl`, pero no en `emerald`) devuelve `machine is None`.
4. **Agrupación y ordenación de `learners`:**
   - La respuesta siempre contiene las 4 claves: `"level-up"`, `"machine"`, `"tutor"` y `"egg"`.
   - En `/earthquake`, `"level-up"` devuelve `[bulbasaur (id=1), charmander (id=4)]` (ordenado estrictamente por `id` de Pokémon ascendente, **no** por `level_learned_at`).
   - En `/earthquake`, `"machine"` contiene a `bulbasaur` y `"egg"` está vacío `[]` (la entrada de `diamond-pearl` queda excluida).
   - Cada learner incluye `id`, `slug`, `names`, `sprite_url` y `level_learned_at`.
5. **Errores `404 Not Found`:**
   - Juego inexistente (`/api/v1/games/juego-inexistente/moves` y `/api/v1/games/juego-inexistente/moves/earthquake`) responde `404`.
   - Movimiento inexistente (`/api/v1/games/esmeralda/moves/movimiento-falso`) responde `404`.
   - Movimiento de Gen 4 bajo `esmeralda` (`/api/v1/games/esmeralda/moves/roost`) responde `404`.

# Verificación
Ejecuta `pytest -v` desde `backend/` y corrige cualquier fallo dentro de `backend/tests/` hasta que toda la suite (Pokémon + Movimientos) pase en verde.