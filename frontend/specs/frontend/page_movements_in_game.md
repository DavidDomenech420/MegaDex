# Contexto
Trabajamos en la carpeta `frontend/` (Nuxt 3 + Vue 3 + TypeScript + Tailwind CSS). Antes de escribir código, lee:
- `frontend/composables/useMegaDexApi.ts`
- `frontend/stores/gameContext.ts`
- `frontend/types/move.ts` y `frontend/types/pokemon.ts`
- `frontend/pages/[game]/pokedex.vue` (para replicar exactamente tu estilo visual, paleta oscura `bg-slate-900`/`bg-slate-950`, bordes `border-slate-600`, acentos `yellow-500` / `indigo-600`, manejo de carga/error, paginación y debounce/búsqueda)
- `frontend/pages/[game]/index.vue`

# Objetivos
1. Crea `frontend/pages/[game]/movements.vue` para implementar la pantalla de **Lista de movimientos** de MegaDex, conectada al composable `useMegaDexApi().useMovesList(...)` y `useTypeList()`.

# Restricciones
- NO modifiques ningún archivo del backend.
- NO inventes nombres de campos ni query params: usa exactamente los definidos en `frontend/types/move.ts` y `frontend/composables/useMegaDexApi.ts`.
- Sigue el mismo diseño visual y convenciones que `frontend/pages/[game]/pokedex.vue` (incluyendo soporte bilingüe `es`/`en` usando `gameStore.locale` y `gameStore.localize(...)`).

# Requisitos funcionales y de diseño
1. **Cabecera y barra de filtros:**
   - Título de la sección localizado (`Movimientos` / `Moves`).
   - **Buscador por texto** (nombre o slug) con reset automático a la página 1 (`offset = 0`) al escribir.
   - **Selector de tipo** poblado dinámicamente con `useTypeList()` (opción `"Todos"` + cada tipo localizado según `gameStore.locale`).
   - **Selector / botones de clase de daño (`damage_class`):** `"Todos"`, `"physical"` (`Físico` / `Physical`), `"special"` (`Especial` / `Special`) y `"status"` (`Estado` / `Status`).
   - Botón o acción rápida para limpiar filtros si hay alguno activo.
2. **Listado de tarjetas horizontales (`NuxtLink`):**
   - Cada tarjeta enlaza a `/${gameStore.currentGameSlug}/movements/${move.slug}` y tiene hover consistente con el proyecto (`hover:border-yellow-500`).
   - Distribución interna de la tarjeta:
     - **Arriba al centro:** nombre del movimiento localizado (`gameStore.localize(move.names, gameStore.locale, move.slug)`).
     - **Abajo a la izquierda:** **Potencia** (`power ?? '—'`) y **Precisión** (`accuracy !== null ? `${accuracy}%` : '—'`), con etiquetas localizadas (`POT` / `PWR`, `PRE` / `ACC`).
     - **Abajo a la derecha:** badge de **tipo** (usando los colores/componente de tipo que ya tengas en el proyecto si existe) y badge/etiqueta de **clase de daño** (`physical`, `special`, `status`).
3. **Estados de UI:**
   - Estado de carga (`pending`) y estado de error (`error`).
   - Estado vacío cuando no haya coincidencias (`total === 0`), con mensaje localizado.
4. **Paginación:**
   - Controles de **Anterior / Siguiente**, indicador de página actual / total de páginas y total de resultados, respetando el mismo patrón que uses en `pokedex.vue`.
   - Al cambiar `search`, `type` o `damage_class`, resetear siempre `offset` a `0`.

# Verificación
Comprueba que no haya errores de TypeScript (`npx nuxi typecheck` o `npm run build` si procede) y verifica que la vista cargue, filtre y pagine correctamente contra el backend.