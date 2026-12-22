# Contexto
Trabajamos en la carpeta `frontend/` (Nuxt 3 + Vue 3 + TypeScript + Tailwind CSS). Antes de escribir código, lee:
- `frontend/composables/useMegaDexApi.ts` (para seguir exactamente el mismo patrón en el nuevo helper `useTypeChart` si no existe aún)
- `frontend/types/` (para reutilizar `TypeRead` y añadir `TypeChartResponse`)
- `frontend/stores/gameContext.ts` (para `currentGameSlug`, `locale` y `localize`)
- `frontend/components/TypeBadge.vue` (para reutilizarlo en los resultados)
- `frontend/pages/[game]/pokemon/[slug].vue` o `frontend/pages/[game]/movements/index.vue` (para mantener la paleta oscura `#253259`, `#182039`, `#FFD700`, `slate-*`)
- `frontend/layouts/default.vue` (para comprobar si ya existe el enlace a `/{game}/type-chart` en la navegación y activarlo si corresponde)

# Objetivos
Crear la vista **`frontend/pages/[game]/type-chart.vue`** conectada al endpoint `GET /api/v1/games/{game_slug}/type-chart`, siguiendo el diseño de **Ataque y Defensa** de `info megadex.pdf`:

1. **Tipos y Composable (si aún no existen):**
   - Añade `TypeChartResponse` (`types: TypeRead[]`, `matrix: Record<string, Record<string, number>>`).
   - Añade `useTypeChart()` en `useMegaDexApi.ts` con `{ watch: [() => store.currentGameSlug] }`.
2. **Estructura y diseño en `type-chart.vue`:**
   - **Cabecera** con título localizado (`Tabla de tipos` / `Type Chart`) y **dos pestañas principales**:
     - **`Defensa` / `Defense`** (por defecto): permite seleccionar **hasta 2 tipos**.
     - **`Ataque` / `Attack`**: permite seleccionar **1 solo tipo**.
   - Al cambiar de pestaña:
     - Si pasas a `Ataque` y había 2 tipos seleccionados, conserva solo el primero.
     - Al cambiar de juego (`gameStore.currentGameSlug`), limpia cualquier tipo seleccionado que no exista en la nueva generación.
   - **Layout de 2 columnas en escritorio (`grid-cols-1 lg:grid-cols-12 gap-6`):**
     - **Columna izquierda (selector de tipos):**
       - Grid de botones con los tipos disponibles en el juego (`data.types`), mostrando su color/badge y estado visual claro cuando está seleccionado (borde/anillo `#FFD700`).
       - Botón **"Limpiar selección" / "Clear selection"** visible cuando haya al menos 1 tipo seleccionado.
       - Lógica de selección:
         - En **`Ataque`**: clic en un tipo lo selecciona (o lo deselecciona si ya estaba activo); solo puede haber 1.
         - En **`Defensa`**: clic en un tipo no seleccionado lo añade si hay menos de 2 (o reemplaza el más antiguo / bloquea con aviso visual si ya hay 2); clic en uno seleccionado lo quita.
     - **Columna derecha (resultados en vivo):**
       - Si no hay ningún tipo seleccionado, muestra un estado vacío claro invitando a elegir uno o dos tipos.
       - En **`Defensa`**: para cada tipo atacante `atk` de `data.types`, calcula el multiplicador (`matrix[atk.slug][def1]` o `matrix[atk.slug][def1] * matrix[atk.slug][def2]`) y agrupa los resultados en bloques:
         - **Sufre x4** / **Takes x4**
         - **Sufre x2** / **Takes x2**
         - **Sufre x1** / **Takes x1**
         - **Sufre x0.5** / **Takes x0.5**
         - **Sufre x0.25** / **Takes x0.25**
         - **Inmune (x0)** / **Immune (x0)**
       - En **`Ataque`**: para el tipo atacante seleccionado `atk`, recorre todos los tipos defensores `dfn` y agrupa `matrix[atk][dfn.slug]` en bloques:
         - **Hace x2** / **Deals x2**
         - **Hace x1** / **Deals x1**
         - **Hace x0.5** / **Deals x0.5**
         - **No afecta (x0)** / **No effect (x0)**
       - Oculta los grupos que tengan 0 tipos (salvo si prefieres mostrarlos atenuados, pero ocultar los vacíos suele quedar más limpio, especialmente `x4` y `x0.25` cuando solo hay 1 tipo en Defensa).
       - Usa `<TypeBadge :type="t" />` dentro de cada grupo.
   - **Estados de carga y error:** gestiona `pending` y `error` con el mismo estilo que el resto de vistas de MegaDex.

# Restricciones
- NO modifiques ningún archivo del backend.
- Mantén soporte bilingüe `es`/`en` usando `gameStore.locale` y `gameStore.localize(...)`.
- Usa exactamente el contrato real del endpoint (`types` y `matrix` indexada por `slug`).

# Verificación
Ejecuta `npx nuxi typecheck` desde `frontend/` y comprueba que no hay errores de TypeScript en `type-chart.vue`, `useMegaDexApi.ts` ni en `types/`.