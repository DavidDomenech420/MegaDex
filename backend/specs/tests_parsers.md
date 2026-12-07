# Contexto
Trabajamos en la carpeta `backend/` de este repositorio. Lee primero `backend/etl/parsers.py` para respetar las firmas exactas y las estructuras de entrada de todas sus funciones.

# Objetivos
Crea la suite de tests unitarios en `backend/tests/etl/test_parsers.py` (creando `backend/tests/__init__.py` y `backend/tests/etl/__init__.py` si no existen) usando `pytest` para validar todas las funciones de `etl/parsers.py`.

# Restricciones
- NO modifiques `backend/etl/parsers.py` ni ningún otro archivo fuera de `backend/tests/`.
- NO hagas llamadas de red ni uses conexiones a base de datos; usa únicamente datos simulados en memoria.
- Importa las funciones usando `from etl.parsers import ...` asumiendo que `pytest` se ejecuta desde `backend/`.

# Casos a cubrir
1. `extract_bilingual`:
   - Lista de entradas con idiomas `"es"`, `"en"`, `"it"` y `"ja"` -> devuelve `{"es": valor_es, "en": valor_en}`.
   - Lista de entradas sin `"es"` (solo `"en"`, `"it"`, `"ja"`) -> hace fallback y devuelve `{"es": valor_en, "en": valor_en}`.
2. `clean_text`:
   - Cadena con saltos de línea `\n` y saltos de página `\f` -> devuelve el texto limpio reemplazándolos por espacios simples (`" "`) sin espacios dobles ni bordes sucios.
3. `extract_id_from_url`:
   - URL de PokéAPI con barra final (ej. `"https://pokeapi.co/api/v2/pokemon/25/"`) y sin barra final -> devuelve el entero `25`.
4. `extract_game_flavor_text`:
   - Entradas para `"emerald"` con versión en `"es"` -> devuelve el texto limpio en español.
   - Entradas para `"emerald"` solo en `"en"` -> hace fallback al texto limpio en inglés.
   - Juego inexistente en la lista -> devuelve `None`.

# Verificación
Ejecuta `pytest -v` desde el directorio `backend/` y asegúrate de que todos los tests pasan en verde antes de finalizar.