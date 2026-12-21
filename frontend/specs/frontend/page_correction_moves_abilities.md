# Contexto
Trabajamos en la carpeta `frontend/` (Nuxt 3 + Vue 3 + TypeScript + Tailwind CSS). Antes de escribir código, lee:
- `frontend/pages/[game]/movements.vue` (si existe)
- `frontend/pages/[game]/movements/[slug].vue`
- `frontend/pages/[game]/abilities.vue`
- `frontend/pages/[game]/pokedex.vue` (para mantener la paleta oscura, bordes y estilos de botones/badges existentes)
- `frontend/stores/gameContext.ts`
- `frontend/composables/useMegaDexApi.ts`

# Objetivos
1. **Corregir la navegación a `movements/[slug].vue`:**
   - Renombra/mueve `frontend/pages/[game]/movements.vue` a `frontend/pages/[game]/movements/index.vue` para evitar que Nuxt 3 lo trate como ruta padre sin `<NuxtPage />`.
   - Comprueba que el `NuxtLink` de cada tarjeta apunte exactamente a `` `/${gameStore.currentGameSlug}/movements/${move.slug}` ``.
2. **Ajustar `frontend/pages/[game]/movements/index.vue` al diseño de `info megadex.pdf`:**
   - Buscador centrado arriba y botón `Filtros` al lado (desplegando los filtros de tipo y clase de daño).
   - Paginación arriba del grid con `<<`, `< Ant` a la izquierda y `Sig >`, `>>` a la derecha.
   - Grid de **3 columnas** en escritorio (`grid-cols-1 sm:grid-cols-2 lg:grid-cols-3`) con tarjetas horizontales:
     - Nombre en grande arriba al centro.
     - Abajo a la izquierda: `Pot` y `Prec` (uno debajo del otro).
     - Abajo a la derecha: badge de `Tipo` y debajo badge de `Clase`.
3. **Ajustar `frontend/pages/[game]/movements/[slug].vue` al diseño de `info megadex.pdf`:**
   - Nombre del movimiento arriba.
   - Sección **Stats** ordenada en grid limpio (`Tipo`, `Clase`, `Potencia`, `Precisión`, `PP`, `Prioridad`) y debajo sección **Efecto**.
   - Sección **Obtención** condicional (solo si `machine !== null`) mostrando el número de MT/MO y el enlace de obtención (si aún no existe la ruta de objetos/MT, deja el enlace preparado o deshabilitado visualmente sin romper la navegación).
   - Sección **Aprendizaje** con pestañas superiores (`Nivel`, `MT`, `Tutor`, `Huevo`) y grid de **5 columnas** en escritorio (`grid-cols-2 sm:grid-cols-3 lg:grid-cols-5`) con tarjetas pequeñas (sprite arriba, nombre abajo; en `Nivel` puede ir el nivel junto al nombre).
4. **Ajustar `frontend/pages/[game]/abilities.vue` al diseño de `info megadex.pdf`:**
   - Buscador centrado arriba y paginación `<<`, `< Ant` / `Sig >`, `>>` arriba del grid.
   - Grid de **3 columnas** en escritorio de tarjetas clicables (nombre grande + efecto debajo).
   - Al desplegar una tarjeta, mostrar hacia abajo dos apartados: **Primaria/Secundaria** (`regular_pokemon`) y **Oculta** (`hidden_pokemon`, solo si tiene elementos), cada uno con tarjetas pequeñas de Pokémon (sprite + nombre + `slot`).

# Restricciones
- NO modifiques ningún archivo del backend.
- Mantén el soporte bilingüe `es`/`en` usando `gameStore.locale` y `gameStore.localize(...)`.
- Usa exactamente los tipos definidos en `frontend/types/move.ts` y `frontend/types/ability.ts`.

# Verificación
Ejecuta `npx nuxi typecheck` (o `npm run build` si procede) desde `frontend/` y comprueba que al hacer clic en un movimiento desde `/${game}/movements` navegue correctamente a `/${game}/movements/${move.slug}`.