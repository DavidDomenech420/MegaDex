# Contexto
Trabajamos en la carpeta `backend/`. Antes de escribir código, lee:
- `backend/main.py`
- `backend/api/deps.py`
- `backend/api/v1/pokemon.py`
- `backend/schemas/pokemon.py`
- `backend/db/models/core.py` y `backend/db/models/pokemon.py`
- `backend/tests/conftest.py`

# Objetivos
1. Actualiza `backend/tests/conftest.py` para:
   - Asegurar que el engine SQLite en memoria use `connect_args={"check_same_thread": False}` y `poolclass=StaticPool` (necesario porque `TestClient` de FastAPI ejecuta los endpoints síncronos en hilos secundarios).
   - Añadir un fixture `client(db_session)` que sobrescriba `app.dependency_overrides[get_db]` para inyectar `db_session`, entregue un `TestClient(app)` y limpie `app.dependency_overrides.clear()` al finalizar.
2. Crea `backend/tests/api/__init__.py` y `backend/tests/api/test_pokemon_api.py` para validar los endpoints REST de MegaDex usando `client` y `db_session`.

# Restricciones
- NO modifiques ningún archivo fuera de `backend/tests/`.
- NO te conectes a PostgreSQL ni realices peticiones externas: todo debe ejecutarse contra la base de datos SQLite en memoria de `conftest.py`.
- Respeta exactamente los nombres de rutas, query params y esquemas definidos en `backend/api/v1/pokemon.py` y `backend/schemas/pokemon.py`.

# Casos a cubrir en `backend/tests/api/test_pokemon_api.py`
Crea un fixture `seed_api_data(db_session)` que inserte:
- Generación `3`, `VersionGroup` `emerald` (`id=9`), `Game` `esmeralda` (`id=9`).
- Tipos de Gen 3 necesarios: `1` (`normal`), `5` (`ground`), `8` (`ghost`), `9` (`steel`), `13` (`electric`), `14` (`psychic`) y eficacias de Gen 3: `(8, 9) -> 50`, `(8, 14) -> 200`, `(5, 9) -> 200`.
- Especies y Pokémon con `is_default=True`, sus `PokemonStats` de Gen 3, `PokemonType` de Gen 3 y `PokemonGameData` para `game_id=9`:
  - **Pikachu** (`id=25`, tipo `electric`, `special_defense=40`, `regional_dex_number=156`).
  - **Metagross** (`id=376`, tipos `steel` slot 1 + `psychic` slot 2, `regional_dex_number=192`).
  - **Clefairy** (`id=35`, tipo `normal`, `regional_dex_number=None`).
  - **Eevee** (`id=133`, `evolution_chain_id=67`, `regional_dex_number=None`) y **Vaporeon** (`id=134`, `evolution_chain_id=67`, `regional_dex_number=None`), con su registro `Evolution` (`from_species_id=133`, `to_species_id=134`, `min_generation_id=1`, `trigger="use-item"`, `conditions={"item": "water-stone"}`).

Con esos datos, escribe tests para:
1. **`GET /health`:** Responde `200` con `{"status": "ok", "database": "connected"}`.
2. **Listado paginado (`GET /api/v1/games/esmeralda/pokemon`):**
   - Sin filtros devuelve `total == 5` en orden Nacional (`species_id` ascendente).
   - `?only_reg_dex=true` devuelve solo Pikachu (`156`) y Metagross (`192`), excluyendo a Clefairy, Eevee y Vaporeon.
   - `?type=steel` devuelve únicamente a Metagross.
   - `?search=pika` devuelve únicamente a Pikachu.
   - `?limit=2&offset=1` devuelve 2 elementos manteniendo `total == 5`.
3. **Detalle e historial Gen 3 (`GET /api/v1/games/esmeralda/pokemon/{pokemon_slug}`):**
   - `/pikachu` devuelve `stats.special_defense == 40`.
   - `/metagross` devuelve en `defensive_matchups` `multiplier == 1.0` para `ghost` y `multiplier == 2.0` para `ground`.
   - `/eevee` incluye en `evolutions` el paso hacia `vaporeon` con `trigger == "use-item"` y `conditions == {"item": "water-stone"}`.
4. **Errores `404 Not Found`:**
   - Juego inexistente (`/api/v1/games/juego-inexistente/pokemon`) responde `404`.
   - Pokémon inexistente (`/api/v1/games/esmeralda/pokemon/missingno`) responde `404`.

# Verificación
Ejecuta `pytest -v` desde `backend/` y corrige cualquier fallo dentro de `backend/tests/` hasta que toda la suite pase en verde.