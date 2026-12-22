<script setup lang="ts">
import type { TypeRead } from '~/types/pokemon'

type ChartMode = 'defense' | 'attack'

interface EffectivenessGroup {
  multiplier: number
  label: string
  types: TypeRead[]
}

const gameStore = useGameStore()
const { useTypeChart } = useMegaDexApi()
const { data, pending, error } = await useTypeChart()

const activeMode = ref<ChartMode>('defense')
const selectedTypeSlugs = ref<string[]>([])
const selectionLimitReached = ref(false)

const selectedTypes = computed(() => {
  const availableTypes = data.value?.types ?? []
  return selectedTypeSlugs.value.flatMap((slug) => {
    const type = availableTypes.find((availableType) => availableType.slug === slug)
    return type ? [type] : []
  })
})

watch(activeMode, (mode) => {
  selectionLimitReached.value = false
  if (mode === 'attack' && selectedTypeSlugs.value.length > 1) {
    selectedTypeSlugs.value = selectedTypeSlugs.value.slice(0, 1)
  }
})

watch(
  [
    () => gameStore.currentGameSlug,
    () => data.value?.types.map((type) => type.slug).join(','),
  ],
  () => {
    const availableSlugs = new Set(data.value?.types.map((type) => type.slug) ?? [])
    selectedTypeSlugs.value = selectedTypeSlugs.value.filter((slug) => availableSlugs.has(slug))
    selectionLimitReached.value = false
  },
)

function toggleType(typeSlug: string) {
  selectionLimitReached.value = false
  if (selectedTypeSlugs.value.includes(typeSlug)) {
    selectedTypeSlugs.value = selectedTypeSlugs.value.filter((slug) => slug !== typeSlug)
    return
  }

  if (activeMode.value === 'attack') {
    selectedTypeSlugs.value = [typeSlug]
    return
  }

  if (selectedTypeSlugs.value.length >= 2) {
    selectionLimitReached.value = true
    return
  }

  selectedTypeSlugs.value = [...selectedTypeSlugs.value, typeSlug]
}

function clearSelection() {
  selectedTypeSlugs.value = []
  selectionLimitReached.value = false
}

function makeGroups(
  entries: { type: TypeRead; multiplier: number }[],
  specs: { multiplier: number; es: string; en: string }[],
): EffectivenessGroup[] {
  return specs
    .map(({ multiplier, es, en }) => ({
      multiplier,
      label: gameStore.locale === 'es' ? es : en,
      types: entries
        .filter((entry) => entry.multiplier === multiplier)
        .map((entry) => entry.type),
    }))
    .filter((group) => group.types.length > 0)
}

const defenseGroups = computed(() => {
  const chart = data.value
  if (!chart || selectedTypes.value.length === 0) return []

  const [firstDefender, secondDefender] = selectedTypes.value
  if (!firstDefender) return []
  const entries = chart.types.map((attacker) => {
    const firstMultiplier = chart.matrix[attacker.slug]?.[firstDefender.slug] ?? 1
    const secondMultiplier = secondDefender
      ? chart.matrix[attacker.slug]?.[secondDefender.slug] ?? 1
      : 1
    return { type: attacker, multiplier: firstMultiplier * secondMultiplier }
  })

  return makeGroups(entries, [
    { multiplier: 4, es: 'Sufre ×4', en: 'Takes ×4' },
    { multiplier: 2, es: 'Sufre ×2', en: 'Takes ×2' },
    { multiplier: 1, es: 'Sufre ×1', en: 'Takes ×1' },
    { multiplier: 0.5, es: 'Sufre ×0.5', en: 'Takes ×0.5' },
    { multiplier: 0.25, es: 'Sufre ×0.25', en: 'Takes ×0.25' },
    { multiplier: 0, es: 'Inmune (×0)', en: 'Immune (×0)' },
  ])
})

const attackGroups = computed(() => {
  const chart = data.value
  const attacker = selectedTypes.value[0]
  if (!chart || !attacker) return []

  const entries = chart.types.map((defender) => ({
    type: defender,
    multiplier: chart.matrix[attacker.slug]?.[defender.slug] ?? 1,
  }))

  return makeGroups(entries, [
    { multiplier: 2, es: 'Hace ×2', en: 'Deals ×2' },
    { multiplier: 1, es: 'Hace ×1', en: 'Deals ×1' },
    { multiplier: 0.5, es: 'Hace ×0.5', en: 'Deals ×0.5' },
    { multiplier: 0, es: 'No afecta (×0)', en: 'No effect (×0)' },
  ])
})

const resultGroups = computed(() =>
  activeMode.value === 'defense' ? defenseGroups.value : attackGroups.value,
)
</script>

<template>
  <section class="mx-auto max-w-7xl px-4 py-8">
    <header class="mb-6">
      <h1 class="text-3xl font-bold text-yellow-500">
        {{ gameStore.locale === 'es' ? 'Tabla de tipos' : 'Type Chart' }}
      </h1>
    </header>

    <div
      class="mb-6 flex gap-2 rounded-2xl border border-slate-700/60 bg-[#182039] p-2"
      role="tablist"
      :aria-label="gameStore.locale === 'es' ? 'Modo de efectividad' : 'Effectiveness mode'"
    >
      <button
        type="button"
        role="tab"
        :aria-selected="activeMode === 'defense'"
        :class="activeMode === 'defense'
          ? 'border-[#FFD700] bg-[#FFD700] text-slate-950'
          : 'border-transparent text-slate-300 hover:border-slate-600 hover:text-white'"
        class="flex-1 rounded-xl border px-4 py-2.5 text-sm font-bold transition"
        @click="activeMode = 'defense'"
      >
        {{ gameStore.locale === 'es' ? 'Defensa' : 'Defense' }}
      </button>
      <button
        type="button"
        role="tab"
        :aria-selected="activeMode === 'attack'"
        :class="activeMode === 'attack'
          ? 'border-[#FFD700] bg-[#FFD700] text-slate-950'
          : 'border-transparent text-slate-300 hover:border-slate-600 hover:text-white'"
        class="flex-1 rounded-xl border px-4 py-2.5 text-sm font-bold transition"
        @click="activeMode = 'attack'"
      >
        {{ gameStore.locale === 'es' ? 'Ataque' : 'Attack' }}
      </button>
    </div>

    <div v-if="pending" class="py-16 text-center text-slate-400">
      {{ gameStore.locale === 'es' ? 'Cargando tabla de tipos...' : 'Loading type chart...' }}
    </div>

    <div
      v-else-if="error"
      class="rounded-xl border border-[#FF4D4D] bg-red-950/50 p-6 text-center"
    >
      {{ gameStore.locale === 'es'
        ? 'No se pudo cargar la tabla de tipos.'
        : 'The type chart could not be loaded.' }}
    </div>

    <div v-else-if="data" class="grid grid-cols-1 gap-6 lg:grid-cols-12">
      <section class="rounded-2xl border border-slate-700/60 bg-[#253259] p-5 shadow-lg lg:col-span-5">
        <div class="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 class="text-lg font-bold text-white">
            {{ gameStore.locale === 'es' ? 'Selecciona tipos' : 'Select types' }}
          </h2>
          <button
            v-if="selectedTypeSlugs.length > 0"
            type="button"
            class="rounded-lg border border-slate-500 px-3 py-1.5 text-xs font-semibold text-slate-200 transition hover:border-[#FFD700] hover:text-[#FFD700]"
            @click="clearSelection"
          >
            {{ gameStore.locale === 'es' ? 'Limpiar selección' : 'Clear selection' }}
          </button>
        </div>

        <p class="mb-4 text-xs text-slate-400">
          {{ activeMode === 'defense'
            ? (gameStore.locale === 'es' ? 'Elige hasta dos tipos defensivos.' : 'Choose up to two defending types.')
            : (gameStore.locale === 'es' ? 'Elige un tipo atacante.' : 'Choose one attacking type.') }}
        </p>

        <div class="grid grid-cols-2 gap-2 sm:grid-cols-3">
          <button
            v-for="type in data.types"
            :key="type.id"
            type="button"
            :aria-pressed="selectedTypeSlugs.includes(type.slug)"
            :class="selectedTypeSlugs.includes(type.slug)
              ? 'border-[#FFD700] ring-2 ring-[#FFD700]/50'
              : 'border-slate-600 hover:border-slate-400'"
            class="flex min-h-12 items-center justify-center rounded-xl border bg-[#182039] px-2 py-2 transition"
            @click="toggleType(type.slug)"
          >
            <TypeBadge :type="type" />
          </button>
        </div>

        <p
          v-if="selectionLimitReached"
          role="status"
          class="mt-4 rounded-lg border border-amber-500/50 bg-amber-950/30 px-3 py-2 text-sm text-amber-200"
        >
          {{ gameStore.locale === 'es'
            ? 'Puedes seleccionar como máximo dos tipos defensivos.'
            : 'You can select at most two defending types.' }}
        </p>
      </section>

      <section class="rounded-2xl border border-slate-700/60 bg-[#253259] p-5 shadow-lg lg:col-span-7">
        <template v-if="selectedTypes.length === 0">
          <div class="flex min-h-48 items-center justify-center rounded-xl border border-dashed border-slate-600 bg-[#182039]/60 p-6 text-center text-slate-400">
            {{ activeMode === 'defense'
              ? (gameStore.locale === 'es'
                ? 'Selecciona uno o dos tipos para consultar sus debilidades y resistencias.'
                : 'Select one or two types to see their weaknesses and resistances.')
              : (gameStore.locale === 'es'
                ? 'Selecciona un tipo para consultar sus efectividades ofensivas.'
                : 'Select a type to see its offensive effectiveness.') }}
          </div>
        </template>

        <div v-else-if="resultGroups.length" class="space-y-4">
          <div
            v-for="group in resultGroups"
            :key="group.multiplier"
            class="rounded-xl border border-slate-700/50 bg-[#182039]/70 p-4"
          >
            <h2 class="mb-3 text-sm font-bold uppercase tracking-wide text-slate-200">
              {{ group.label }}
            </h2>
            <div class="flex flex-wrap gap-2">
              <TypeBadge
                v-for="type in group.types"
                :key="type.id"
                :type="type"
              />
            </div>
          </div>
        </div>

        <div v-else class="flex min-h-48 items-center justify-center text-center text-slate-400">
          {{ gameStore.locale === 'es' ? 'No hay efectividades para mostrar.' : 'No effectiveness data to display.' }}
        </div>
      </section>
    </div>
  </section>
</template>
