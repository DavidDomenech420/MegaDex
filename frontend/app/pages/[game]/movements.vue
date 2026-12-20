<script setup lang="ts">
import { useGameStore } from '~/stores/gameContext'
import type { DamageClass, MoveListParams } from '~/types/move'

const gameStore = useGameStore()
const searchInput = ref('')
const debouncedSearch = ref('')
const selectedType = ref('')
const selectedDamageClass = ref<DamageClass | ''>('')
const currentPage = ref(1)
const pageSize = 12

let debounceTimer: ReturnType<typeof setTimeout> | undefined
watch(searchInput, (newValue) => {
  clearTimeout(debounceTimer)
  currentPage.value = 1
  debounceTimer = setTimeout(() => {
    debouncedSearch.value = newValue.trim()
  }, 300)
})

watch([selectedType, selectedDamageClass], () => {
  currentPage.value = 1
})

onBeforeUnmount(() => clearTimeout(debounceTimer))

const queryParams = computed<MoveListParams>(() => ({
  search: debouncedSearch.value || undefined,
  type: selectedType.value || undefined,
  damage_class: selectedDamageClass.value || undefined,
  limit: pageSize,
  offset: (currentPage.value - 1) * pageSize,
}))

const { useMovesList, useTypeList } = useMegaDexApi()
const { data, pending, error } = await useMovesList(queryParams)
const { data: types } = await useTypeList()

const totalPages = computed(() =>
  data.value ? Math.max(1, Math.ceil(data.value.total / pageSize)) : 1,
)

const damageClasses: { value: DamageClass; label: { es: string; en: string } }[] = [
  { value: 'physical', label: { es: 'Físico', en: 'Physical' } },
  { value: 'special', label: { es: 'Especial', en: 'Special' } },
  { value: 'status', label: { es: 'Estado', en: 'Status' } },
]

const hasActiveFilters = computed(() =>
  Boolean(searchInput.value || selectedType.value || selectedDamageClass.value),
)

function clearFilters() {
  searchInput.value = ''
  debouncedSearch.value = ''
  selectedType.value = ''
  selectedDamageClass.value = ''
  currentPage.value = 1
}
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-8">
    <header class="mb-6">
      <h1 class="text-3xl font-bold text-yellow-500">
        {{ gameStore.locale === 'es' ? 'Movimientos' : 'Moves' }}
      </h1>
    </header>

    <div class="mb-6 space-y-4 rounded-2xl border border-slate-700/60 bg-[#253259] p-4">
      <div class="flex flex-col justify-between gap-4 md:flex-row">
        <input
          v-model="searchInput"
          type="search"
          :placeholder="gameStore.locale === 'es' ? 'Buscar movimiento' : 'Search moves'"
          class="w-full rounded-xl border border-slate-600 bg-[#182039] px-4 py-2 text-white focus:border-[#FFD700] focus:outline-none md:w-96"
        />

        <div class="flex flex-col gap-3 sm:flex-row">
          <label class="sr-only" for="moves-type-filter">
            {{ gameStore.locale === 'es' ? 'Tipo' : 'Type' }}
          </label>
          <select
            id="moves-type-filter"
            v-model="selectedType"
            class="rounded-xl border border-slate-600 bg-[#182039] px-3 py-2 text-white focus:border-yellow-500 focus:outline-none"
          >
            <option value="">
              {{ gameStore.locale === 'es' ? 'Todos los tipos' : 'All types' }}
            </option>
            <option v-for="typeItem in types ?? []" :key="typeItem.id" :value="typeItem.slug">
              {{ gameStore.localize(typeItem.names, gameStore.locale, typeItem.slug) }}
            </option>
          </select>

          <label class="sr-only" for="moves-damage-filter">
            {{ gameStore.locale === 'es' ? 'Clase de daño' : 'Damage class' }}
          </label>
          <select
            id="moves-damage-filter"
            v-model="selectedDamageClass"
            class="rounded-xl border border-slate-600 bg-[#182039] px-3 py-2 text-white focus:border-yellow-500 focus:outline-none"
          >
            <option value="">
              {{ gameStore.locale === 'es' ? 'Todas las clases' : 'All classes' }}
            </option>
            <option v-for="damageClass in damageClasses" :key="damageClass.value" :value="damageClass.value">
              {{ gameStore.localize(damageClass.label, gameStore.locale, damageClass.value) }}
            </option>
          </select>
        </div>
      </div>

      <div v-if="hasActiveFilters" class="flex justify-end">
        <button
          type="button"
          class="text-sm font-semibold text-[#FFD700] hover:underline"
          @click="clearFilters"
        >
          {{ gameStore.locale === 'es' ? 'Limpiar filtros' : 'Clear filters' }}
        </button>
      </div>
    </div>

    <div v-if="data" class="mb-4 flex items-center justify-between text-sm text-slate-300">
      <span>
        {{ gameStore.locale === 'es'
          ? `Mostrando ${data.items.length} de ${data.total} movimientos`
          : `Showing ${data.items.length} of ${data.total} moves` }}
      </span>
      <span v-if="data.total > 0" class="text-slate-400">
        {{ gameStore.locale === 'es' ? 'Página' : 'Page' }} {{ currentPage }} / {{ totalPages }}
      </span>
    </div>

    <div v-if="pending && !data" class="py-16 text-center text-slate-400">
      {{ gameStore.locale === 'es' ? 'Cargando movimientos...' : 'Loading moves...' }}
    </div>

    <div
      v-else-if="error"
      class="rounded-xl border border-[#FF4D4D] bg-red-950/50 p-6 text-center"
    >
      {{ gameStore.locale === 'es'
        ? 'No se pudieron cargar los movimientos.'
        : 'Moves could not be loaded.' }}
    </div>

    <div
      v-else-if="data && data.total === 0"
      class="rounded-2xl border border-slate-700 bg-[#253259]/40 py-16 text-center"
    >
      <p class="text-lg font-semibold">
        {{ gameStore.locale === 'es'
          ? 'No se encontraron movimientos con esos filtros.'
          : 'No moves match these filters.' }}
      </p>
    </div>

    <div v-else-if="data" class="space-y-3">
      <NuxtLink
        v-for="move in data.items"
        :key="move.id"
        :to="`/${gameStore.currentGameSlug}/movements/${move.slug}`"
        class="group grid grid-cols-1 items-center gap-4 rounded-2xl border border-slate-600 bg-slate-900 p-4 transition hover:border-yellow-500 sm:grid-cols-[1fr_auto_1fr]"
      >
        <div class="order-2 flex items-center gap-5 text-sm text-slate-300 sm:order-1">
          <span>
            {{ gameStore.locale === 'es' ? 'POT' : 'PWR' }}:
            <strong class="text-white">{{ move.power ?? '—' }}</strong>
          </span>
          <span>
            {{ gameStore.locale === 'es' ? 'PRE' : 'ACC' }}:
            <strong class="text-white">{{ move.accuracy !== null ? `${move.accuracy}%` : '—' }}</strong>
          </span>
        </div>

        <h2 class="order-1 text-center text-lg font-bold text-white group-hover:text-yellow-500 sm:order-2">
          {{ gameStore.localize(move.names, gameStore.locale, move.slug) }}
        </h2>

        <div class="order-3 flex items-center justify-center gap-2 sm:justify-end">
          <TypeBadge :type="move.type" />
          <span class="rounded-full border border-slate-500 bg-slate-800 px-2.5 py-0.5 text-xs font-bold uppercase text-slate-200">
            {{ gameStore.localize(
              damageClasses.find((item) => item.value === move.damage_class)?.label,
              gameStore.locale,
              move.damage_class,
            ) }}
          </span>
        </div>
      </NuxtLink>
    </div>

    <nav
      v-if="data && totalPages > 1"
      class="mt-8 flex items-center justify-center gap-4"
      :aria-label="gameStore.locale === 'es' ? 'Paginación' : 'Pagination'"
    >
      <button
        type="button"
        :disabled="currentPage <= 1"
        class="rounded-lg border border-slate-700 bg-[#253259] px-4 py-2 hover:border-[#FFD700] disabled:opacity-40"
        @click="currentPage--"
      >
        {{ gameStore.locale === 'es' ? 'Anterior' : 'Previous' }}
      </button>
      <span class="font-mono text-lg">{{ currentPage }} / {{ totalPages }}</span>
      <button
        type="button"
        :disabled="currentPage >= totalPages"
        class="rounded-lg border border-slate-700 bg-[#253259] px-4 py-2 hover:border-[#FFD700] disabled:opacity-40"
        @click="currentPage++"
      >
        {{ gameStore.locale === 'es' ? 'Siguiente' : 'Next' }}
      </button>
    </nav>
  </section>
</template>
