Crea los tests en `pytest` para el endpoint `GET /api/v1/games/{game_slug}/items` siguiendo exactamente la misma estructura, fixtures y convenciones que usamos en los tests de `abilities` y `moves`.

## Contexto del endpoint
- **Ruta:** `GET /api/v1/games/{game_slug}/items`
- **Query params opcionales:**
  - `category` (filtro por `ItemCategory.slug`)
  - `search` (búsqueda `ilike` por `slug`, `names["es"]` o `names["en"]`)
  - `limit` (default `25`, rango `1..100`)
  - `offset` (default `0`, `>= 0`)
- **Respuesta:** `PaginatedItemResponse` con `total`, `limit`, `offset` e `items` (`list[ItemListItem]`).
- Cada `ItemListItem` incluye sus `locations` (`LocationItem` con `location_id`, `location_slug`, `location_names`, `how_to_get`, `is_hidden`), filtradas **exclusivamente por `game.id`** y ordenadas por `location_slug`.
- No hay endpoint de detalle; toda la información viene en el listado.

## Casos de test a cubrir
1. **Listado básico (`200`):** devuelve `total`, `limit`, `offset` y la lista de `items` con su categoría (`category_slug`, `category_names`) y `locations`.
2. **Paginación (`limit` y `offset`):** verifica que `total` refleja el total real de coincidencias y que `items` solo devuelve el subconjunto correspondiente, sin solaparse ni omitir registros.
3. **Filtro por categoría (`?category=...`):** devuelve únicamente los objetos de esa `ItemCategory` y actualiza correctamente `total`. Si la categoría no existe, devuelve `200` con `total: 0` e `items: []`.
4. **Búsqueda (`?search=...`):** funciona tanto por `slug` como por nombre en español (`names["es"]`) y en inglés (`names["en"]`), siendo *case-insensitive*.
5. **Combinación de filtros (`category` + `search`):** ambos filtros se aplican conjuntamente.
6. **Aislamiento de `LocationItem` por juego:** si un mismo objeto tiene un `LocationItem` en `emerald` y otro distinto en `firered` (o no tiene en el segundo juego), al consultar `GET /api/v1/games/emerald/items` solo deben aparecer las localizaciones de `emerald`, nunca las de otro juego.
7. **Juego inexistente (`404`):** `GET /api/v1/games/non-existent-game/items` devuelve `404` con el detalle esperado.
8. **Validación de query params (`422`):** `limit=0`, `limit=101`, `offset=-1` o `search=""` devuelven `422`.

## Reglas
- Reutiliza las fixtures existentes del proyecto (`conftest.py` / `db` / `client`).
- No modifiques ningún archivo de código de producción (`routers/`, `repositories/`, `schemas/`, `models/`).
- Asegúrate de que los tests sean deterministas e independientes del orden de ejecución.