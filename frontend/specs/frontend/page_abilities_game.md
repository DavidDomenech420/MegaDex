# Contexto
Trabajamos en la carpeta `frontend/` (Nuxt 3 + Vue 3 + TypeScript + Tailwind CSS). Antes de escribir código, lee:
- `frontend/composables/useMegaDexApi.ts`
- `frontend/stores/gameContext.ts`
- `frontend/types/ability.ts`
- `frontend/pages/[game]/movements.vue` (para replicar el estilo visual oscuro, barra de búsqueda, estados de carga/error y paginación)
- `frontend/pages/[game]/pokedex.vue`

# Objetivos
1. Crea `frontend/pages/[game]/abilities.vue` para implementar la pantalla de **Lista de habilidades** de MegaDex, conectada a `useMegaDexApi().useAbilitiesList(...)`.

# Restricciones
- NO modifiques ningún archivo del backend.
- NO inventes nombres de campos ni query params: usa exactamente los definidos en `frontend/types/ability.ts` y `frontend/composables/useMegaDexApi.ts` (incluyendo el campo `slot` en `AbilityPokemonItem`).
- Mantén el mismo diseño visual oscuro (`bg-slate-900`/`bg-slate-950`, bordes `border-slate-600`, acentos `yellow-500` / `indigo-600`) y soporte bilingüe `es`/`en` con `gameStore.locale` y `gameStore.localize(...)`.

# Requisitos funcionales y de diseño
1. **Cabecera y barra de búsqueda:**
   - Título localizado (`Habilidades` / `Abilities`).
   - **Buscador por texto** (nombre o slug) que resetee automáticamente la paginación (`offset = 0`) al escribir.
   - Botón o acción rápida para limpiar la búsqueda si tiene texto.
2. **Listado de tarjetas desplegables (acordeón):**
   - Cada habilidad se muestra en una tarjeta clicable (`bg-slate-900`, borde `border-slate-600`, hover `border-yellow-500`).
   - **Estado cerrado (siempre visible):**
     - Nombre de la habilidad localizado (`gameStore.localize(ability.names, gameStore.locale, ability.slug)`).
     - Descripción del efecto (`effect_entries` localizado, con fallback a `flavor_text` si no existe) debajo del nombre.
     - Indicador visual de despliegue (ej. chevron/flecha que rota al abrir) y contador de Pokémon que la tienen.
   - **Estado desplegado (gestionado con un `ref<Set<number>>` o similar):**
     - **Grupo 1 — Primaria / Secundaria (`regular_pokemon`):** lista de Pokémon en cuadrícula compacta.
     - **Grupo 2 — Habilidad oculta (`hidden_pokemon`):** se renderiza **únicamente si `hidden_pokemon.length > 0`** (en Gen 3 / Esmeralda vendrá vacía).
     - Si ambos grupos están vacíos, muestra un breve mensaje localizado indicando que ningún Pokémon del juego actual tiene esta habilidad.
3. **Tarjeta compacta de Pokémon dentro del desplegable:**
   - Enlace `NuxtLink` a `/${gameStore.currentGameSlug}/pokemon/${pokemon.slug}`.
   - Sprite (`pokemon.sprite_url` con fallback si es `null`).
   - Nombre localizado (`gameStore.localize(pokemon.names, gameStore.locale, pokemon.slug)`).
   - Badge/etiqueta discreta mostrando su **`slot`** (ej. `Slot ${pokemon.slot}`).
4. **Estados de UI:**
   - Estado de carga (`pending`) y estado de error (`error`).
   - Estado vacío cuando no haya coincidencias (`total === 0`).
5. **Paginación:**
   - Controles de **Anterior / Siguiente**, indicador de página actual / total de páginas y total de resultados, respetando el mismo patrón que en `movements.vue` / `pokedex.vue`.
   - Al cambiar `search`, resetear siempre `offset` a `0` y opcionalmente colapsar las tarjetas abiertas.

# Verificación
Comprueba que no haya errores de TypeScript (`npx nuxi typecheck` o `npm run build` si procede) y verifica en navegador que la búsqueda, el despliegue de habilidades, la navegación a Pokémon y la paginación funcionen correctamente.