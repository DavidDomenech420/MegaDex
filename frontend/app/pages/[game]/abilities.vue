<script setup lang="ts">
import { useGameStore } from '~/stores/gameContext'
import type { AbilityListParams, AbilityListItem } from '~/types/abilities'


const route = useRoute()
const initialSearch = typeof route.query.search === 'string'
  ? route.query.search
  : ''
const gameStore = useGameStore()
const searchInput = ref(initialSearch)
const debouncedSearch = ref(initialSearch)
const currentPage = ref(1)
const pageSize = 6
const expandedAbilityIds = ref(new Set<number>())
const router = useRouter()

let debounceTimer: ReturnType<typeof setTimeout> | undefined
watch(searchInput, (newValue) => {
  clearTimeout(debounceTimer)
  currentPage.value = 1
  expandedAbilityIds.value = new Set()
  debounceTimer = setTimeout(() => {
    debouncedSearch.value = newValue.trim()
  }, 300)
})

watch(
  () => route.query.search,
  (newSearch) => {
    const value = typeof newSearch === 'string' ? newSearch : ''
    if (value !== searchInput.value) {
      searchInput.value = value
      currentPage.value = 0
    }
  },
)

onBeforeUnmount(() => clearTimeout(debounceTimer))

const queryParams = computed<AbilityListParams>(() => ({
  search: debouncedSearch.value || undefined,
  limit: pageSize,
  offset: (currentPage.value - 1) * pageSize,
}))

const { useAbilitiesList } = useMegaDexApi()
const { data, pending, error } = await useAbilitiesList(queryParams)

const totalPages = computed(() =>
  data.value ? Math.max(1, Math.ceil(data.value.total / pageSize)) : 1,
)

const hasSearch = computed(() => Boolean(searchInput.value || debouncedSearch.value))

function clearSearch() {
  searchInput.value = ''
  debouncedSearch.value = ''
  currentPage.value = 1
  expandedAbilityIds.value = new Set()
  if (route.query.search) {
    router.replace({ query: { ...route.query, search: undefined } })
  }
}

function toggleAbility(abilityId: number) {
  const expanded = new Set(expandedAbilityIds.value)
  if (expanded.has(abilityId)) {
    expanded.delete(abilityId)
  } else {
    expanded.add(abilityId)
  }
  expandedAbilityIds.value = expanded
}

function abilityDescription(ability: AbilityListItem): string {
  const effect = gameStore.localize(ability.effect_entries ?? undefined, gameStore.locale, '')
  if (effect) return effect

  const flavorText = gameStore.localize(ability.flavor_text ?? undefined, gameStore.locale, '')
  return flavorText || (
    gameStore.locale === 'es'
      ? 'No hay descripción disponible.'
      : 'No description available.'
  )
}

function pokemonCount(ability: AbilityListItem): number {
  return ability.regular_pokemon.length + ability.hidden_pokemon.length
}

function goToPage(page: number) {
  currentPage.value = Math.min(Math.max(page, 1), totalPages.value)
  expandedAbilityIds.value = new Set()
}
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-8">
    <header class="mb-6">
      <h1 class="text-3xl font-bold text-yellow-500">
        {{ gameStore.locale === 'es' ? 'Habilidades' : 'Abilities' }}
      </h1>
    </header>

    <div class="mb-6 flex flex-col gap-3 rounded-2xl border border-slate-700/60 bg-[#253259] p-4 sm:flex-row">
      <input
        v-model="searchInput"
        type="search"
        :placeholder="gameStore.locale === 'es' ? 'Buscar habilidad' : 'Search abilities'"
        class="w-full rounded-xl border border-slate-600 bg-[#182039] px-4 py-2 text-white focus:border-[#FFD700] focus:outline-none"
      />
      <button
        v-if="hasSearch"
        type="button"
        class="shrink-0 rounded-xl border border-yellow-500 px-4 py-2 text-sm font-semibold text-[#FFD700] transition hover:bg-yellow-500 hover:text-slate-950"
        @click="clearSearch"
      >
        {{ gameStore.locale === 'es' ? 'Limpiar búsqueda' : 'Clear search' }}
      </button>
    </div>

    <div v-if="data" class="mb-4 flex items-center justify-between text-sm text-slate-300">
      <span>
        {{ gameStore.locale === 'es'
          ? `Mostrando ${data.items.length} de ${data.total} habilidades`
          : `Showing ${data.items.length} of ${data.total} abilities` }}
      </span>
      <span v-if="data.total > 0" class="text-slate-400">
        {{ gameStore.locale === 'es' ? 'Página' : 'Page' }} {{ currentPage }} / {{ totalPages }}
      </span>
    </div>

    <nav
      v-if="data && totalPages > 1"
      class="mb-5 flex items-center justify-between gap-2"
      :aria-label="gameStore.locale === 'es' ? 'Paginación' : 'Pagination'"
    >
      <div class="flex items-center gap-2">
        <button
          type="button"
          :disabled="currentPage === 1"
          class="rounded-lg border border-slate-600 bg-[#253259] px-3 py-2 text-sm text-white transition hover:border-yellow-500 disabled:opacity-40"
          :aria-label="gameStore.locale === 'es' ? 'Primera página' : 'First page'"
          @click="goToPage(1)"
        >«</button>
        <button
          type="button"
          :disabled="currentPage === 1"
          class="rounded-lg border border-slate-600 bg-[#253259] px-3 py-2 text-sm text-white transition hover:border-yellow-500 disabled:opacity-40"
          @click="goToPage(currentPage - 1)"
        >‹ {{ gameStore.locale === 'es' ? 'Ant' : 'Prev' }}</button>
      </div>
      <span class="font-mono text-sm text-slate-300">{{ currentPage }} / {{ totalPages }}</span>
      <div class="flex items-center gap-2">
        <button
          type="button"
          :disabled="currentPage === totalPages"
          class="rounded-lg border border-slate-600 bg-[#253259] px-3 py-2 text-sm text-white transition hover:border-yellow-500 disabled:opacity-40"
          @click="goToPage(currentPage + 1)"
        >{{ gameStore.locale === 'es' ? 'Sig' : 'Next' }} ›</button>
        <button
          type="button"
          :disabled="currentPage === totalPages"
          class="rounded-lg border border-slate-600 bg-[#253259] px-3 py-2 text-sm text-white transition hover:border-yellow-500 disabled:opacity-40"
          :aria-label="gameStore.locale === 'es' ? 'Última página' : 'Last page'"
          @click="goToPage(totalPages)"
        >»</button>
      </div>
    </nav>

    <div v-if="pending && !data" class="py-16 text-center text-slate-400">
      {{ gameStore.locale === 'es' ? 'Cargando habilidades...' : 'Loading abilities...' }}
    </div>

    <div
      v-else-if="error"
      class="rounded-xl border border-[#FF4D4D] bg-red-950/50 p-6 text-center"
    >
      {{ gameStore.locale === 'es'
        ? 'No se pudieron cargar las habilidades.'
        : 'Abilities could not be loaded.' }}
    </div>

    <div
      v-else-if="data && data.total === 0"
      class="rounded-2xl border border-slate-700 bg-[#253259]/40 py-16 text-center"
    >
      {{ gameStore.locale === 'es'
        ? 'No se encontraron habilidades con esa búsqueda.'
        : 'No abilities match this search.' }}
    </div>

    <div v-else-if="data" class="grid grid-cols-1 gap-5 sm:grid-cols-1 lg:grid-cols-1">
      <article
        v-for="ability in data.items"
        :key="ability.id"
        class="h-fit overflow-hidden rounded-2xl border border-slate-600 bg-slate-900 transition hover:border-yellow-500"
      >
        <button
          type="button"
          class="flex w-full items-center gap-4 p-4 text-left"
          :aria-expanded="expandedAbilityIds.has(ability.id)"
          :aria-controls="`ability-panel-${ability.id}`"
          @click="toggleAbility(ability.id)"
        >
          <span
            class="text-xl text-yellow-500 transition-transform"
            :class="expandedAbilityIds.has(ability.id) ? 'rotate-90' : ''"
            aria-hidden="true"
          >›</span>
          <span class="min-w-0 flex-1">
            <span class="block text-lg font-bold capitalize text-white">
              {{ gameStore.localize(ability.names, gameStore.locale, ability.slug) }}
            </span>
            <span class="mt-1 block text-sm text-slate-300">
              {{ abilityDescription(ability) }}
            </span>
          </span>
          <span class="shrink-0 rounded-full bg-[#182039] px-3 py-1 text-xs font-semibold text-slate-200">
            {{ pokemonCount(ability) }}
            {{ gameStore.locale === 'es' ? 'Pokémon' : 'Pokémon' }}
          </span>
        </button>

        <div v-if="expandedAbilityIds.has(ability.id)" :id="`ability-panel-${ability.id}`" class="space-y-5 border-t border-slate-700 px-4 py-5">
          <p
            v-if="ability.regular_pokemon.length === 0 && ability.hidden_pokemon.length === 0"
            class="text-center text-sm text-slate-400"
          >
            {{ gameStore.locale === 'es'
              ? 'Ningún Pokémon de este juego tiene esta habilidad.'
              : 'No Pokémon in this game have this ability.' }}
          </p>

          <div v-if="ability.regular_pokemon.length > 0">
            <h2 class="mb-3 text-sm font-bold uppercase tracking-wide text-slate-300">
              {{ gameStore.locale === 'es' ? 'Primaria / Secundaria' : 'Primary / Secondary' }}
            </h2>
            <div class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
              <NuxtLink
                v-for="pokemon in ability.regular_pokemon"
                :key="pokemon.id"
                :to="`/${gameStore.currentGameSlug}/pokemon/${pokemon.slug}`"
                class="flex flex-col items-center gap-2 rounded-xl border border-slate-600 bg-[#182039] p-3 text-center transition hover:border-yellow-500"
              >
                <span class="flex h-40 w-40 shrink-0 items-center justify-center rounded-lg bg-slate-900">
                  <img
                    v-if="pokemon.sprite_url"
                    :src="pokemon.sprite_url"
                    :alt="gameStore.localize(pokemon.names, gameStore.locale, pokemon.slug)"
                    class="h-40 w-40 object-contain [image-rendering:pixelated]"
                  />
                  <span v-else class="text-xs text-slate-500">?</span>
                </span>
                <span class="min-w-0 max-w-full truncate font-semibold capitalize text-white">
                  {{ gameStore.localize(pokemon.names, gameStore.locale, pokemon.slug) }}
                </span>
                <span class="rounded bg-slate-800 px-2 py-1 text-xs text-slate-300">
                  {{ gameStore.locale === 'es' ? 'Ranura' : 'Slot' }} {{ pokemon.slot }}
                </span>
              </NuxtLink>
            </div>
          </div>

          <div v-if="ability.hidden_pokemon.length > 0">
            <h2 class="mb-3 text-sm font-bold uppercase tracking-wide text-slate-300">
              {{ gameStore.locale === 'es' ? 'Habilidad oculta' : 'Hidden ability' }}
            </h2>
            <div class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
              <NuxtLink
                v-for="pokemon in ability.hidden_pokemon"
                :key="pokemon.id"
                :to="`/${gameStore.currentGameSlug}/pokemon/${pokemon.slug}`"
                class="flex flex-col items-center gap-2 rounded-xl border border-slate-600 bg-[#182039] p-3 text-center transition hover:border-yellow-500"
              >
                <span class="flex h-40 w-40 shrink-0 items-center justify-center rounded-lg bg-slate-900">
                  <img
                    v-if="pokemon.sprite_url"
                    :src="pokemon.sprite_url"
                    :alt="gameStore.localize(pokemon.names, gameStore.locale, pokemon.slug)"
                    class="h-40 w-40 object-contain [image-rendering:pixelated]"
                  />
                  <span v-else class="text-xs text-slate-500">?</span>
                </span>
                <span class="min-w-0 max-w-full truncate font-semibold capitalize text-white">
                  {{ gameStore.localize(pokemon.names, gameStore.locale, pokemon.slug) }}
                </span>
                <span class="rounded bg-slate-800 px-2 py-1 text-xs text-slate-300">
                  {{ gameStore.locale === 'es' ? 'Ranura' : 'Slot' }} {{ pokemon.slot }}
                </span>
              </NuxtLink>
            </div>
          </div>
        </div>
      </article>
    </div>

  </section>
</template>
