<script setup lang="ts">
import type { PokemonStatsRead } from '~/types/pokemon'

const props = defineProps<{
  stats: PokemonStatsRead
}>()
const gameStore = useGameStore()


const statRows = computed(() => {
  const isEs = gameStore.locale === 'es'
  return [
    { key: 'hp', label: isEs ? 'PS' : 'HP', value: props.stats.hp },
    { key: 'attack', label: isEs ? 'Ataque' : 'Attack', value: props.stats.attack },
    { key: 'defense', label: isEs ? 'Defensa' : 'Defense', value: props.stats.defense },
    { key: 'special_attack', label: isEs ? 'At. Esp.' : 'Sp. Atk', value: props.stats.special_attack },
    { key: 'special_defense', label: isEs ? 'Def. Esp.' : 'Sp. Def', value: props.stats.special_defense },
    { key: 'speed', label: isEs ? 'Velocidad' : 'Speed', value: props.stats.speed },
  ]
})

const totalStats = computed(() =>
  statRows.value.reduce((acc, row) => acc + row.value, 0),
)

function getBarWidth(val: number): string {
  const pct = Math.min(100, Math.round((val / 255) * 100))
  return `${pct}%`
}

function getBarColor(val: number): string {
  if (val >= 120) return 'bg-emerald-400'
  if (val >= 90) return 'bg-lime-400'
  if (val >= 60) return 'bg-[#FFD700]'
  return 'bg-[#FF4D4D]'
}
</script>

<template>
  <!-- w-full fuerza a la tarjeta a ocupar siempre el 100% de su columna -->
  <div class="w-full bg-[#253259] p-5">
    <div class="w-full space-y-3">
      <div
        v-for="row in statRows"
        :key="row.key"
        class="w-full flex items-center gap-1"
      >
        <span class="w-20 text-sm font-semibold uppercase text-slate-300 shrink-0">
          {{ row.label }}
        </span>

        <span class="w-9 text-right font-mono text-sm font-bold text-white shrink-0">
          {{ row.value }}
        </span>

        <!-- flex-1 + min-w-0 asegura que la pista gris siempre ocupe el resto de la fila -->
        <div class="flex-1 min-w-0 h-3.5 rounded-full bg-[#182039] overflow-hidden">
          <div
            class="h-full rounded-full transition-all duration-500"
            :class="getBarColor(row.value)"
            :style="{ width: getBarWidth(row.value) }"
          />
        </div>
      </div>
      <div class="flex items-center gap-1">
        <span class="w-20 text-xs font-semibold uppercase text-slate-300 shrink-0">
            Total
          </span>
  
          <span class="w-9 text-right font-mono text-sm font-bold text-white shrink-0">
            {{ totalStats }}
          </span>
      </div>
    </div>
  </div>
</template>