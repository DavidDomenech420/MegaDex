# Contexto
Trabajamos en la carpeta `frontend/` del proyecto MegaDex (Nuxt 3 + Vue 3 + TypeScript + Pinia).
Antes de escribir ningún test, lee los siguientes archivos para respetar exactamente los nombres de variables, funciones, tipos y estructuras del proyecto:
- `frontend/package.json` (para comprobar el runner y dependencias instaladas, p. ej. `vitest`, `@vue/test-utils`, `@nuxt/test-utils`, `pinia`)
- `frontend/types/game.ts` y `frontend/types/pokemon.ts`
- `frontend/stores/gameContext.ts`
- `frontend/composables/useMegaDexApi.ts`
- `frontend/middleware/game.global.ts`
- `frontend/layouts/default.vue`
- `frontend/pages/index.vue`
- `frontend/pages/[game]/index.vue`
- `frontend/pages/[game]/pokedex.vue`

# Objetivos
1. Configurar Vitest en `frontend/` (creando `frontend/vitest.config.ts` y añadiendo el script `"test": "vitest run"` en `frontend/package.json` si aún no existen, instalando únicamente dependencias de desarrollo de testing como `vitest`, `@vue/test-utils` y `happy-dom` si faltan).
2. Crear una suite de tests automatizados bajo `frontend/tests/` que verifique toda la funcionalidad implementada en el Hito 2B sin levantar servidores externos ni llamar al backend real (mockeando `useMegaDexApi` / `$fetch` / `useFetch`):
   - `frontend/tests/stores/gameContext.spec.ts`
   - `frontend/tests/middleware/game.global.spec.ts`
   - `frontend/tests/pages/pokedex.filters.spec.ts`
   - `frontend/tests/pages/navigation.spec.ts`

# Restricciones
- NO modifiques el código de producción (`stores/`, `middleware/`, `pages/`, `layouts/`, `composables/`) salvo que detectes un bug real bloqueante (en cuyo caso explícalo antes).
- NO realices peticiones HTTP reales al backend: mockea las llamadas a la API devolviendo datos de prueba controlados (por ejemplo: juegos `rojo` de Gen 1 y `esmeralda` de Gen 3; tipos `water`, `ground`, `fire`; y Pokémon de muestra).
- Mantén los tests rápidos, deterministas y aislados entre sí (`setActivePinia(createPinia())` en `beforeEach`).

# Casos de prueba obligatorios

1. **Store de juego (`frontend/tests/stores/gameContext.spec.ts`):**
   - Estado inicial vacío (`games = []`, `currentGameSlug = null`, `currentGame = null`).
   - `setGames(...)` almacena el catálogo y `setCurrentGame('esmeralda')` resuelve `currentGame` al objeto correspondiente.
   - Si `currentGameSlug` apunta a un slug inexistente, `currentGame` devuelve `null`.
   - Cambio de idioma (`setLocale('en')` / `setLocale('es')`) y helper `localize(...)` devuelven el nombre traducido correcto con fallback a inglés/español/slug.

2. **Middleware global (`frontend/tests/middleware/game.global.spec.ts`):**
   - Ruta sin parámetro de juego (`to.params = {}`, como `/`): limpia `currentGameSlug` (`null`), no llama a `getGames()` y permite continuar sin error.
   - Ruta con juego válido (`to.params = { game: 'esmeralda' }`): si `store.games` está vacío llama una vez a `getGames()`, guarda el catálogo en el store y establece `currentGameSlug = 'esmeralda'`.
   - Segunda navegación con el catálogo ya cargado en Pinia: reutiliza `store.games` sin volver a invocar `getGames()`.
   - Ruta con juego inexistente (`to.params = { game: 'juego-falso' }`): aborta la navegación devolviendo un error `404`.
   - Fallo de red al llamar a `getGames()`: aborta la navegación devolviendo un error `502`.

3. **Filtros y ordenación en Pokédex (`frontend/tests/pages/pokedex.filters.spec.ts`):**
   - **Selección multi-tipo con máximo 2 y cola FIFO:**
     - Al seleccionar `water`, `selectedTypes` pasa a `['water']`.
     - Al seleccionar `ground`, `selectedTypes` pasa a `['water', 'ground']`.
     - Al seleccionar un tercer tipo (`fire`), se deselecciona automáticamente el primero (`water`) y quedan `['ground', 'fire']`.
     - Al volver a pulsar un tipo ya activo (`ground`), se elimina y queda solo `['fire']`.
     - Al limpiar tipos, vuelve a `[]` y envía `types: undefined` en los parámetros de consulta.
   - **Ordenación dinámica (`sort_by` y `order`):**
     - Valor inicial por defecto `dex_number` y `asc`.
     - Al cambiar `sort_by` a `speed` y alternar el sentido a `desc`, los query params enviados a `usePokemonsList` reflejan `sort_by: 'speed'` y `order: 'desc'`.
     - Cambiar filtros (`types`, `search`, `only_reg_dex`) u ordenación resetea la paginación (`offset = 0`).

4. **Navegación y vistas principales (`frontend/tests/pages/navigation.spec.ts`):**
   - `pages/index.vue`: agrupa los juegos por `generation_id` / `generation_names` y genera enlaces `<NuxtLink>` apuntando a `/${game.slug}` (ej. `/rojo`, `/esmeralda`).
   - `pages/[game]/index.vue`: renderiza las 6 secciones del diseño (*Pokédex*, *Movimientos*, *Habilidades*, *Región*, *Tabla de tipos*, *Objetos*), con *Pokédex* enlazando a `/${game.slug}/pokedex` y las 5 secciones futuras deshabilitadas (`aria-disabled="true"`).
   - `layouts/default.vue`: oculta la barra lateral en `/` (`isInsideGame === false`) y la muestra con el nombre del juego activo cuando `currentGameSlug` y `currentGame` están definidos.

# Verificación
Ejecuta `npm test` (o `npx vitest run`) desde `frontend/` y corrige cualquier error de configuración o mocking hasta que todos los archivos de test pasen en verde.