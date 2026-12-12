<script setup lang="ts">
import type { TypeEffectivenessItem } from '~/types/pokemon'

const gameStore = useGameStore()

const props = defineProps<{
  matchups: TypeEffectivenessItem[]
}>()


const groupedMatchups = computed(() => {
  const isEs = gameStore.locale === 'es'
  const groups = [
    {
      key: 'x4',
      label: isEs ? 'Muy débil (×4)' : '4× Weak',
      badgeClass: 'bg-red-500/20 text-red-300 border-red-500/40',
      items: props.matchups.filter((m) => m.multiplier === 4),
    },
    {
      key: 'x2',
      label: isEs ? 'Débil (×2)' : '2× Weak',
      badgeClass: 'bg-orange-500/20 text-orange-300 border-orange-500/40',
      items: props.matchups.filter((m) => m.multiplier === 2),
    },
    {
      key: 'x1',
      label: isEs ? 'Neutral (×1)' : '1× Neutral',
      badgeClass: 'bg-slate-500/20 text-slate-300 border-slate-500/40',
      items: props.matchups.filter((m) => m.multiplier === 1),
    },
    {
      key: 'x0.5',
      label: isEs ? 'Resistente (×½)' : '½× Resistant',
      badgeClass: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40',
      items: props.matchups.filter((m) => m.multiplier === 0.5),
    },
    {
      key: 'x0.25',
      label: isEs ? 'Muy resistente (×¼)' : '¼× Resistant',
      badgeClass: 'bg-teal-500/20 text-teal-300 border-teal-500/40',
      items: props.matchups.filter((m) => m.multiplier === 0.25),
    },
    {
      key: 'x0',
      label: isEs ? 'Inmune (×0)' : '0× Immune',
      badgeClass: 'bg-purple-600/30 text-purple-300 border-purple-500/40',
      items: props.matchups.filter((m) => m.multiplier === 0),
    },
  ]

  return groups.filter((group) => group.items.length > 0)
})
</script>

<template>
  <div class="bg-[#253259] p-5 rounded-2xl border border-slate-700/60 shadow-md">
    <h2 class="text-sm font-bold uppercase tracking-wider text-slate-300 mb-4">
      {{ gameStore.locale === 'es' ? 'Efectividad Defensiva (Reglas Gen 3)' : 'Defensive Matchups (Gen 3 Rules)' }}
    </h2>

    <div class="space-y-4">
      <div
        v-for="group in groupedMatchups"
        :key="group.key"
        class="p-3 rounded-xl bg-[#182039]/70 border border-slate-700/50"
      >
        <div class="mb-2">
          <span
            class="inline-block text-xs font-bold px-2.5 py-0.5 rounded-md border"
            :class="group.badgeClass"
          >
            {{ group.label }}
          </span>
        </div>

        <div class="flex flex-wrap gap-2">
          <TypeBadge
            v-for="item in group.items"
            :key="item.type.id"
            :type="item.type"
          />
        </div>
      </div>
    </div>
  </div>
</template>