# Contexto
Trabajamos en la carpeta `frontend/` (Nuxt 3 + Vue 3 + TypeScript + Tailwind CSS). Antes de escribir código, lee:
- `frontend/pages/[game]/pokemon/[slug].vue` (conserva toda la lógica existente de sprite/shiny, `abilities`, `flavor_text`, `EvolutionChain`, `MatchupGrid`, `StatsChart` y la paleta oscura `#253259`, `#182039`, `#FFD700`, `slate-*`)
- `frontend/composables/useMegaDexApi.ts` (donde ya está implementado `usePokemonMoves`)
- `frontend/types/pokemon.ts` y `frontend/types/move.ts` (donde ya están definidos los tipos de `PokemonMoveItem` y `PokemonMovesResponse`)
- `frontend/pages/[game]/movements/index.vue` (para reutilizar el mismo estilo de badge de `damage_class`)
- `frontend/stores/gameContext.ts`

# Objetivos
1. Modifica **únicamente** `frontend/pages/[game]/pokemon/[slug].vue` para ajustar su diseño al boceto de `info megadex.pdf`:
   - Mantener la **tarjeta Hero** (nombre, número de Pokédex Nacional/Regional, sprite con toggle Normal/Shiny, tipos, altura, peso y habilidades enlazadas a `abilities`), la **descripción de la Pokédex** y la **línea evolutiva** (`EvolutionChain`).
   - Organizar la parte inferior en **3 pestañas principales** (`Localización`, `Movimientos`, `Debilidades y Stats`).

# Restricciones
- **NO modifiques ningún otro archivo** (ni backend, ni composables, ni tipos, ni otros componentes).
- NO inventes nombres de campos ni métodos: usa exactamente los que ya existen en `useMegaDexApi().usePokemonMoves(...)`, `PokemonMoveItem` y `PokemonMovesResponse`.
- Mantén el soporte bilingüe `es`/`en` usando `gameStore.locale` y `gameStore.localize(...)`.
- No muestres `power`, `accuracy` ni `pp` en la tabla de movimientos (no forman parte de `PokemonMoveItem`).

# Requisitos funcionales y de diseño
1. **Pestañas principales (`ref<'location' | 'moves' | 'stats'>`):**
   - Muestra una barra de 3 pestañas con estilo coherente (`#253259` / `#182039`, pestaña activa destacada con borde o fondo `#FFD700`):
     - **`Localización` / `Location`:** por ahora muestra un panel vacío/placeholder localizado indicando que la sección estará disponible próximamente.
     - **`Movimientos` / `Moves`:** muestra la tabla de aprendizaje conectada a `usePokemonMoves(slug)`.
     - **`Debilidades y Stats` / `Matchups & Stats`:** renderiza los componentes ya existentes `MatchupGrid` y `StatsChart` en grid de 2 columnas (`grid-cols-1 lg:grid-cols-2 gap-6`). Deja esta pestaña como la activa por defecto (`'stats'`).
2. **Contenido de la pestaña `Movimientos`:**
   - Llama a `usePokemonMoves(slug)` usando el `slug` reactivo del Pokémon.
   - Muestra **4 sub-pestañas** con su contador de movimientos:
     - `'level-up'` (*Por nivel* / *Level up*)
     - `'machine'` (*MT/MO* / *TM/HM*)
     - `'tutor'` (*Tutor* / *Tutor*)
     - `'egg'` (*Huevo* / *Egg*)
   - Al cambiar `slug` (por ejemplo al pulsar una evolución en `EvolutionChain`), resetea la sub-pestaña activa a `'level-up'`.
   - Dentro de la sub-pestaña activa, muestra una **tabla compacta** (con scroll horizontal en móvil `overflow-x-auto`):
     - **Columna 1 (condicional):**
       - En `'level-up'`: **Nivel** (`Nv. ${move.level_learned_at}` / `Lv. ${move.level_learned_at}`).
       - En `'machine'`: **MT/MO** (`move.machine_number ?? '—'`).
       - En `'tutor'` y `'egg'`: omite esta columna.
     - **Columna 2:** **Nombre** del movimiento localizado como `NuxtLink` a `` `/${gameStore.currentGameSlug}/movements/${move.slug}` `` (hover `#FFD700`).
     - **Columna 3:** componente `<TypeBadge :type="move.type" />`.
     - **Columna 4:** badge de **clase de daño** (`physical`, `special`, `status`) localizado, reutilizando el estilo de `movements/index.vue`.
   - Si el método activo no tiene movimientos (`length === 0`), muestra un mensaje localizado indicando que no aprende movimientos por ese método en este juego.
   - Gestiona también los estados de carga (`pending`) y error de `usePokemonMoves` dentro de la pestaña sin ocultar el resto de la ficha del Pokémon.

# Verificación
Ejecuta `npx nuxi typecheck` (o `npm run build` si procede) desde `frontend/` y comprueba que no hay errores de TypeScript en `frontend/pages/[game]/pokemon/[slug].vue`.