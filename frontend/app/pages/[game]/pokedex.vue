<script setup lang="ts">

import PokemonCard from '~/components/PokemonCard.vue'

// 1. Estado reactivo de los filtros y la página actual
const searchInput = ref('')           // Lo que el usuario teclea en tiempo real
const debouncedSearch = ref('')       // Lo que realmente se envía a la API (tras 300ms)
const selectedTypes = ref<string[]>([])
const onlyRegionalDex = ref(true)
const currentPage = ref(1)
const pageSize = 12

type SortField =
  | 'dex_number'
  | 'hp'
  | 'attack'
  | 'defense'
  | 'special_attack'
  | 'special_defense'
  | 'speed'

const sortBy = ref<SortField>('dex_number')
const sortOrder = ref<'asc' | 'desc'>('asc')

const sortOptions: { value: SortField; label: { es: string; en: string } }[] = [
  { value: 'dex_number', label: { es: 'Nº Pokédex', en: 'Dex Number' } },
  { value: 'hp', label: { es: 'PS (HP)', en: 'HP' } },
  { value: 'attack', label: { es: 'Ataque', en: 'Attack' } },
  { value: 'defense', label: { es: 'Defensa', en: 'Defense' } },
  { value: 'special_attack', label: { es: 'At. Especial', en: 'Sp. Atk' } },
  { value: 'special_defense', label: { es: 'Def. Especial', en: 'Sp. Def' } },
  { value: 'speed', label: { es: 'Velocidad', en: 'Speed' } },
]

// 2. Debounce manual limpio: evita lanzar 1 petición HTTP por cada letra pulsada
let debounceTimer: ReturnType<typeof setTimeout> | undefined
watch(searchInput, (newVal) => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    debouncedSearch.value = newVal.trim()
    currentPage.value = 1 // Al cambiar búsqueda, volvemos a la página 1
  }, 300)
})

// 3. Si cambia el filtro de categoría o el interruptor local, reseteamos a página 1
watch([selectedTypes, onlyRegionalDex, sortBy, sortOrder], () => {
  currentPage.value = 1
})

// Ajuste de tipos
function toggleType(typeSlug: string) {
  const current = selectedTypes.value

  // 1. Si ya está seleccionado -> deseleccionar
  if (current.includes(typeSlug)) {
    selectedTypes.value = current.filter((t) => t !== typeSlug)
    return
  }

  // 2. Si hay menos de 2 -> añadir al final
  if (current.length < 2) {
    selectedTypes.value = [...current, typeSlug]
    return
  }

  // 3. Si ya hay 2 -> expulsar el primero (índice 0) y añadir el nuevo
  selectedTypes.value = [...current.slice(1), typeSlug]
}

// Ajuste de sistema de ordenamiento
function toggleSortOrder() {
  sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
}

// Al hacer el cambio de porque se ordena, solo si es por dex_number se hace de forma ascendente por defecto, si no es descendente
watch(sortBy, (newVal) => { sortOrder.value = newVal === 'dex_number' ? 'asc' : 'desc' })
// 4. Objeto computado de query params: Nuxt relanza useFetch cuando cualquiera cambia
const queryParams = computed(() => ({
  search: debouncedSearch.value || undefined,
 types: selectedTypes.value.length > 0 ? selectedTypes.value : undefined,
  only_reg_dex: onlyRegionalDex.value,
  sort_by: sortBy.value,
  order: sortOrder.value,
  limit: pageSize,
  offset: (currentPage.value - 1) * pageSize,
}))

// 5. Llamada reactiva al backend
const { usePokemonsList, useTypeList } = useMegaDexApi()
const { data, pending, error } = await usePokemonsList(queryParams)
const gameStore = useGameStore()

const {data: types_data} = await useTypeList()


// 6. Cálculos derivados para la paginación
const totalPages = computed(() => {
  if (!data.value) return 1
  return Math.max(1, Math.ceil(data.value.total / pageSize))
})

function resetFilters() {
  searchInput.value = ''
  debouncedSearch.value = ''
  selectedTypes.value = []
  onlyRegionalDex.value = false
  currentPage.value = 1
}
</script>

<template>
  <section class="max-w-7xl mx-auto px-4 py-8">
    <!-- Barra superior de filtros -->
    <div class="bg-[#253259] p-4 rounded-2xl border border-slate-700/60 mb-6 space-y-4">
      <div class="flex flex-col md:flex-row gap-4 justify-between">
        <!-- Input de búsqueda -->
        <input
          v-model="searchInput"
          type="search"
          placeholder="Search by Name"
          class="w-full md:w-96 px-4 py-2 rounded-xl bg-[#182039] text-white border border-slate-600 focus:border-[#FFD700] focus:outline-none"
        />

        <!-- Select de Orden -->
        <div class="flex items-center gap-2">
          <label for="pokedex-sort" class="text-xs font-medium text-white-900">
            {{ gameStore.locale === 'es' ? 'Ordenar por:' : 'Sort by:' }}
          </label>

          <select
            id="pokedex-sort"
            v-model="sortBy"
            class="rounded-xl border border-yellow-500 bg-[#182039] px-3 py-2 text-sm text-white shadow-sm focus:border-indigo-500 focus:outline-none"
          >
            <option
              v-for="opt in sortOptions"
              :key="opt.value"
              :value="opt.value"
            >
              {{ gameStore.localize(opt.label, gameStore.locale, opt.label.en) }}
            </option>
          </select>

          <button
            type="button"
            :aria-label="sortOrder === 'asc' ? 'Orden ascendente' : 'Orden descendente'"
            :title="sortOrder === 'asc' ? 'Ascendente (A-Z / 1-9)' : 'Descendente (Z-A / 9-1)'"
            class="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-yellow-500 bg-[#182039] text-sm font-bold text-yellow-500 shadow-sm transition hover:border-indigo-400 hover:text-indigo-600"
            @click="toggleSortOrder"
          >
            {{ sortOrder === 'asc' ? '↑' : '↓' }}
          </button>
        </div>

        <!-- Interruptor Catálogo Local vs. Global -->
        <label class="inline-flex items-center gap-2.5 cursor-pointer select-none text-sm font-medium">
          <input
            v-model="onlyRegionalDex"
            type="checkbox"
            class="w-4 h-4 accent-[#FF4D4D] rounded"
          />
          <span>{{ gameStore.locale === 'es' ? 'Solo Pokedex Regional' : 'Only Regional Pokedex' }}</span>
        </label>
      </div>

      <!-- Botonera de categorías (puedes iterar tus 17 tipos con v-for) -->
      <div class="flex flex-wrap items-center gap-2">
        <button
          v-for="typeItem in types_data"
          :key="typeItem.slug"
          type="button"
          :aria-pressed="selectedTypes.includes(typeItem.slug)"
          :class="[
            'text-xs font-semibold capitalize transition',
            selectedTypes.includes(typeItem.slug)
              ? 'border-yellow-500 border-2 rounded-full text-white shadow-sm'
              : '',
          ]"
          @click="toggleType(typeItem.slug)"
        >
          <TypeBadge
            :type="typeItem"
          />
        </button>
      </div>
    </div>

    <!-- Contador de resultados -->
    <div v-if="data" class="flex justify-between items-center text-sm text-slate-300 mb-4">
      <span>{{ gameStore.locale === 'es' ? `Mostrando ${data.items.length} de ${data.total } resultados` : `Showing ${data.items.length} of ${data.total } results` }}</span>
      <button
        v-if="debouncedSearch || selectedTypes || onlyRegionalDex"
        type="button"
        class="text-[#FFD700] hover:underline"
        @click="resetFilters"
      >
        {{ gameStore.locale === 'es' ? 'Limpiar filtros' : 'Clean Filters' }}
      </button>
    </div>

    <!-- Controles de paginación -->
    <nav
      v-if="data && totalPages > 1"
      class="mt-8 mb-8 flex items-center justify-center gap-4"
    >
      <button
        type="button"
        :disabled="currentPage <= 1"
        class="px-4 py-2 rounded-lg bg-[#253259] disabled:opacity-40 hover:border-[#FFD700] border border-slate-700"
        @click="currentPage--"
      >
        {{ gameStore.locale === 'es' ? 'Anterior' : 'Previous' }}
      </button>

      <span class="text-lg font-mono">
        {{ currentPage }}/{{ totalPages }}
      </span>

      <button
        type="button"
        :disabled="currentPage >= totalPages"
        class="px-4 py-2 rounded-lg bg-[#253259] disabled:opacity-40 hover:border-[#FFD700] border border-slate-700"
        @click="currentPage++"
      >
        {{ gameStore.locale === 'es' ? 'Siguiente' : 'Next' }}
      </button>
    </nav>

    <!-- Estados de carga, error, vacío y cuadrícula -->
    <div v-if="pending && !data" class="text-center py-16 text-slate-400">
      Cargando catálogo...
    </div>

    <div v-else-if="error" class="p-6 rounded-xl bg-red-950/50 border border-[#FF4D4D] text-center">
      No se pudo conectar con el servidor.
    </div>

    <div
      v-else-if="data && data.items.length === 0"
      class="text-center py-16 bg-[#253259]/40 rounded-2xl border border-slate-700"
    >
      <p class="text-lg font-semibold mb-2">No hay resultados con esos filtros</p>
      <button type="button" class="text-[#FFD700] underline" @click="resetFilters">
        Restablecer búsqueda
      </button>
    </div>

    <div
      v-else-if="data"
      class="grid grid-cols-1 sm:grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5"
    >
      <PokemonCard
        v-for="pokemon in data.items"
        :key="pokemon.id"
        :pokemon="pokemon"
        :showRegionalNumber="onlyRegionalDex"
      />
    </div>

    <!-- Controles de paginación -->
    <nav
      v-if="data && totalPages > 1"
      class="mt-8 flex items-center justify-center gap-4"
    >
      <button
        type="button"
        :disabled="currentPage <= 1"
        class="px-4 py-2 rounded-lg bg-[#253259] disabled:opacity-40 hover:border-[#FFD700] border border-slate-700"
        @click="currentPage--"
      >
        {{ gameStore.locale === 'es' ? 'Anterior' : 'Previous' }}
      </button>

      <span class="text-lg font-mono">
        {{ currentPage }}/{{ totalPages }}
      </span>

      <button
        type="button"
        :disabled="currentPage >= totalPages"
        class="px-4 py-2 rounded-lg bg-[#253259] disabled:opacity-40 hover:border-[#FFD700] border border-slate-700"
        @click="currentPage++"
      >
        {{ gameStore.locale === 'es' ? 'Siguiente' : 'Next' }}
      </button>
    </nav>
  </section>
</template>