# Contexto
Trabajamos en la carpeta `frontend/` (Nuxt 3 + Vue 3 + TypeScript + Tailwind CSS). Antes de escribir código, lee:
- `frontend/composables/useMegaDexApi.ts`
- `frontend/stores/gameContext.ts`
- `frontend/types/move.ts` y `frontend/types/pokemon.ts`
- `frontend/pages/[game]/movements.vue` (para reutilizar el estilo de badges de tipo, clase de daño y paleta de colores)
- `frontend/pages/[game]/pokemon/[slug].vue` (para replicar la estructura de página de detalle, enlace de volver, tarjetas y manejo de `pending`/`error`)

# Objetivos
1. Crea `frontend/pages/[game]/movements/[slug].vue` para implementar la pantalla de **Detalle de movimiento** de MegaDex, conectada a `useMegaDexApi().useMoveDetail(...)`.

# Restricciones
- NO modifiques ningún archivo del backend.
- NO inventes nombres de campos ni rutas: usa exactamente los definidos en `frontend/types/move.ts` y `frontend/composables/useMegaDexApi.ts`.
- Mantén el mismo diseño visual oscuro (`bg-slate-900`/`bg-slate-950`, bordes `border-slate-600`, acentos `yellow-500` / `indigo-600`) y soporte bilingüe `es`/`en` con `gameStore.locale` y `gameStore.localize(...)`.

# Requisitos funcionales y de diseño
1. **Navegación y cabecera:**
   - Botón/enlace para volver a `/${gameStore.currentGameSlug}/movements`.
   - Nombre del movimiento localizado (`gameStore.localize(move.names, gameStore.locale, move.slug)`) como `<h1>`.
   - Badges de **tipo** y **clase de daño** (`physical`, `special`, `status`), reutilizando el mismo estilo o componente que en `movements.vue`.
2. **Panel de estadísticas y efecto:**
   - Tarjetas o grid compacto con: **Potencia** (`power ?? '—'`), **Precisión** (`accuracy !== null ? `${accuracy}%` : '—'`), **PP** (`pp ?? '—'`) y **Prioridad** (`priority`).
   - Descripción del efecto (`effect_entries`) localizada con fallback seguro si no existe en el idioma activo.
3. **Bloque condicional de MT/MO:**
   - Se renderiza **únicamente si `move.machine !== null`**.
   - Diferencia claramente si es **MO** (`is_hm === true`) o **MT** (`is_hm === false`), mostrando `move.machine.machine_number` (ej. `TM26` / `HM03`) con texto localizado (`es`/`en`).
4. **Sección de Pokémon que lo aprenden (`learners`):**
   - Agrupada por los 4 métodos: `"level-up"` (*Por nivel* / *Level up*), `"machine"` (*MT/MO* / *TM/HM*), `"tutor"` (*Tutor*) y `"egg"` (*Huevo* / *Egg*).
   - Usa pestañas (tabs) con contador de Pokémon por método (ocultando o deshabilitando/mostrando estado vacío en los métodos sin Pokémon).
   - Cada Pokémon se muestra en una tarjeta compacta (`NuxtLink` a `/${gameStore.currentGameSlug}/pokemon/${learner.slug}`) con:
     - Sprite (`learner.sprite_url`, con fallback si es `null`).
     - Nombre localizado (`gameStore.localize(learner.names, gameStore.locale, learner.slug)`).
     - En la pestaña `"level-up"`, mostrar también el nivel en que lo aprende (`Nv. ${learner.level_learned_at}` / `Lv. ${learner.level_learned_at}`).
5. **Estados de UI:**
   - Estado de carga (`pending`).
   - Estado de error / 404 (`error`) con enlace para volver al listado de movimientos.

# Verificación
Comprueba que no haya errores de TypeScript (`npx nuxi typecheck` o `npm run build` si procede) y verifica la carga de un movimiento que sea MT/MO (ej. `earthquake` / `surf`) y uno que no lo sea (ej. `absorb`).