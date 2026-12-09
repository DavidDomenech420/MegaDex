<script setup lang="ts">
import type { TypeRead } from '~/types/pokemon'
const GEN3_TYPES: TypeRead[] = [
  { id: 1, slug: 'normal', names: { es: 'Normal', en: 'Normal' } },
  { id: 2, slug: 'fighting', names: { es: 'Lucha', en: 'Fighting' } },
  { id: 3, slug: 'flying', names: { es: 'Volador', en: 'Flying' } },
  { id: 4, slug: 'poison', names: { es: 'Veneno', en: 'Poison' } },
  { id: 5, slug: 'ground', names: { es: 'Tierra', en: 'Ground' } },
  { id: 6, slug: 'rock', names: { es: 'Roca', en: 'Rock' } },
  { id: 7, slug: 'bug', names: { es: 'Bicho', en: 'Bug' } },
  { id: 8, slug: 'ghost', names: { es: 'Fantasma', en: 'Ghost' } },
  { id: 9, slug: 'steel', names: { es: 'Acero', en: 'Steel' } },
  { id: 10, slug: 'fire', names: { es: 'Fuego', en: 'Fire' } },
  { id: 11, slug: 'water', names: { es: 'Agua', en: 'Water' } },
  { id: 12, slug: 'grass', names: { es: 'Planta', en: 'Grass' } },
  { id: 13, slug: 'electric', names: { es: 'Eléctrico', en: 'Electric' } },
  { id: 14, slug: 'psychic', names: { es: 'Psíquico', en: 'Psychic' } },
  { id: 15, slug: 'ice', names: { es: 'Hielo', en: 'Ice' } },
  { id: 16, slug: 'dragon', names: { es: 'Dragón', en: 'Dragon' } },
  { id: 17, slug: 'dark', names: { es: 'Siniestro', en: 'Dark' } },
]

import PokemonCard from '~/components/PokemonCard.vue'

// 1. Estado reactivo de los filtros y la página actual
const searchInput = ref('')           // Lo que el usuario teclea en tiempo real
const debouncedSearch = ref('')       // Lo que realmente se envía a la API (tras 300ms)
const selectedType = ref<string | null>(null)
const onlyRegionalDex = ref(true)
const currentPage = ref(1)
const pageSize = 12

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
watch([selectedType, onlyRegionalDex], () => {
  currentPage.value = 1
})

// 4. Objeto computado de query params: Nuxt relanza useFetch cuando cualquiera cambia
const queryParams = computed(() => ({
  search: debouncedSearch.value || undefined,
  type: selectedType.value || undefined,
  only_reg_dex: onlyRegionalDex.value,
  limit: pageSize,
  offset: (currentPage.value - 1) * pageSize,
}))

// 5. Llamada reactiva al backend
const { usePokemonsList } = useMegaDexApi()
const { data, pending, error } = await usePokemonsList(queryParams)

// 6. Cálculos derivados para la paginación
const totalPages = computed(() => {
  if (!data.value) return 1
  return Math.max(1, Math.ceil(data.value.total / pageSize))
})

function toggleType(slug: string) {
  selectedType.value = selectedType.value === slug ? null : slug
}

function resetFilters() {
  searchInput.value = ''
  debouncedSearch.value = ''
  selectedType.value = null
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
          placeholder="Buscar por nombre o número..."
          class="w-full md:w-96 px-4 py-2 rounded-xl bg-[#182039] text-white border border-slate-600 focus:border-[#FFD700] focus:outline-none"
        />

        <!-- Interruptor Catálogo Local vs. Global -->
        <label class="inline-flex items-center gap-2.5 cursor-pointer select-none text-sm font-medium">
          <input
            v-model="onlyRegionalDex"
            type="checkbox"
            class="w-4 h-4 accent-[#FF4D4D] rounded"
          />
          <span>Solo Pokedex Regional</span>
        </label>
      </div>

      <!-- Botonera de categorías (puedes iterar tus 17 tipos con v-for) -->
      <div class="flex flex-wrap gap-2">
        <button
            v-for="t in GEN3_TYPES"
            :key="t.id"
            type="button"
            class="rounded-full transition-all duration-150 focus:outline-none"
            :class="[
            selectedType === t.slug
                ? 'ring-2 ring-[#FFD700] scale-105 opacity-100'
                : selectedType !== null
                ? 'opacity-45 hover:opacity-90'
                : 'opacity-90 hover:opacity-100 hover:scale-105'
            ]"
            @click="toggleType(t.slug)"
        >
            <TypeBadge :type="t" />
        </button>
        </div>
    </div>

    <!-- Contador de resultados -->
    <div v-if="data" class="flex justify-between items-center text-sm text-slate-300 mb-4">
      <span>Mostrando {{ data.items.length }} de {{ data.total }} resultados</span>
      <button
        v-if="debouncedSearch || selectedType || onlyRegionalDex"
        type="button"
        class="text-[#FFD700] hover:underline"
        @click="resetFilters"
      >
        Limpiar filtros
      </button>
    </div>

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
      class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-3 lg:grid-cols-6 gap-4"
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
        Anterior
      </button>

      <span class="text-sm font-mono">
        Página {{ currentPage }} de {{ totalPages }}
      </span>

      <button
        type="button"
        :disabled="currentPage >= totalPages"
        class="px-4 py-2 rounded-lg bg-[#253259] disabled:opacity-40 hover:border-[#FFD700] border border-slate-700"
        @click="currentPage++"
      >
        Siguiente
      </button>
    </nav>
  </section>
</template>