# Contexto
Trabajamos en la carpeta `backend/` (FastAPI + SQLAlchemy + Pydantic v2 + pytest). Antes de escribir código, lee:
- `backend/tests/conftest.py` (para reutilizar exactamente las fixtures de BD de test, `client` / `TestClient` y datos seed existentes)
- Los tests existentes en `backend/tests/api/` (para respetar la estructura, estilo y nomenclatura)
- El router donde está definido `GET /api/v1/games/{game_slug}/type-chart`
- El schema `TypeChartResponse` (en `backend/schemas/`)
- La función `get_generation_types_and_efficacies` en el repositorio correspondiente

# Objetivos
Crea o completa los tests automatizados del endpoint `GET /api/v1/games/{game_slug}/type-chart`:

1. **Respuesta correcta (`200 OK`) y estructura:**
   - Verifica que el JSON contiene `types` (lista de `TypeRead` con `id`, `slug`, `names`, etc.) y `matrix` (`dict[str, dict[str, float]]`).
   - Verifica que todas las combinaciones de `atk.slug` x `dfn.slug` para los tipos de esa generación están presentes en `matrix`.
2. **Conversión de factores (`damage_factor` → multiplicador `float`):**
   - Comprueba casos reales de eficacias (ej. `200` → `2.0`, `50` → `0.5`, `0` → `0.0`, y valor por defecto/neutro `100` → `1.0`).
   - Verifica que si una combinación no existe en `TypeEfficacy`, el endpoint devuelve `1.0` por defecto (sin errores `KeyError` ni `500`).
3. **Aislamiento por generación:**
   - Verifica que solo se incluyen los tipos con `introduced_generation_id <= generation_id` y `id < 10000` (ej. un tipo introducido en una generación posterior no aparece en un juego anterior).
   - Verifica que las eficacias corresponden a la `generation_id` del juego solicitado y no se mezclan con otra generación.
4. **Casos de error:**
   - Verifica que devuelve `404` si el `game_slug` no existe.

# Restricciones
- NO modifiques ningún archivo fuera de `backend/tests/` (salvo si detectas un bug real en el backend, en cuyo caso repórtalo antes de cambiarlo).
- No hagas llamadas HTTP externas a PokéAPI; usa únicamente los fixtures de `conftest.py` y datos locales en la BD de test.

# Verificación
Ejecuta `pytest -v` sobre el archivo de test creado (y luego `pytest backend/tests/api/ -v`) para confirmar que toda la suite de API pasa en verde.