<script setup lang="ts">
import { useGameStore } from '~/stores/gameContext'

const gameStore = useGameStore()
interface SectionCard {
  key: string
  label: { es: string; en: string }
  icon: string
  to: string
  enabled: boolean
}

const sections = computed<SectionCard[]>(() => {
  const slug = gameStore.currentGameSlug
  return [
    {
      key: 'pokedex',
      label: { 'es': 'Pokedex', 'en': 'Pokedex' },
      icon: '📖',
      to: `/${slug}/pokedex`,
      enabled: true,
    },
    {
      key: 'moves',
      label: { 'es': 'Movimientos', 'en': 'Moves' },
      icon: '💿',
      to: `/${slug}/movements`,
      enabled: true,
    },
    {
      key: 'abilities',
      label: { 'es': 'Habilidades', 'en': 'Abilities' },
      icon: '💫',
      to: `/${slug}/abilities`,
      enabled: true,
    },
    {
      key: 'region',
      label: { 'es': 'Region', 'en': 'Region' },
      icon: '🗾',
      to: `/${slug}/region`,
      enabled: false,
    },
    {
      key: 'type_chart',
      label: { 'es': 'Tabla de tipos', 'en': 'Type Chart' },
      icon: '📊',
      to: `/${slug}/type-chart`,
      enabled: true,
    },
    {
      key: 'items',
      label: { 'es': 'Objetos', 'en': 'Items' },
      icon: '🩹',
      to: `/${slug}/items`,
      enabled: false,
    },
  ]
})
</script>

<template>
  <div class="mx-auto max-w-5xl space-y-8 px-4 py-8">
    <header class="space-y-1">
      <h1 class="text-3xl font-bold text-yellow-500">
        Pokemon {{ gameStore.getGameTitle() }}
      </h1>
    </header>

    <div class="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
      <template v-for="section in sections" :key="section.key">
        <!-- Sección activa -->
        <NuxtLink
          v-if="section.enabled"
          :to="section.to"
          class="group flex flex-col justify-between rounded-2xl border border-slate-200 bg-slate-900 p-6 shadow-sm transition hover:-translate-y-1 hover:border-yellow-500 hover:shadow-md"
        >
          <div class="space-y-3 flex flex-row gap-5">
            <span class="inline-flex h-12 w-12 items-center justify-center rounded-xl bg-indigo-50 text-2xl">
              {{ section.icon }}
            </span>
            <h2 class="text-lg font-bold text-white-900 group-hover:text-yellow-500">
              {{ gameStore.localize(section.label, gameStore.locale, section.key) }}
            </h2>
          </div>
        </NuxtLink>

        <!-- Sección pendiente de futuras fases -->
        <div
          v-else
          aria-disabled="true"
          class="flex flex-col justify-between rounded-2xl border border-dashed border-slate-200 bg-slate-900/70 p-6 opacity-65"
        >
          <div class="space-y-3">
            <div class="flex items-center justify-between">
              <span class="inline-flex h-12 w-12 items-center justify-center rounded-xl bg-slate-200/70 text-2xl grayscale">
                {{ section.icon }}
              </span>
              <h2 class="text-lg font-bold text-slate-700">
                {{ gameStore.localize(section.label, gameStore.locale, section.key) }}
              </h2>
              <span class="rounded-full bg-slate-200 px-2.5 py-0.5 text-xs font-medium text-slate-600">
                {{ gameStore.locale === 'es' ? 'Próximamente' : 'Coming soon' }}
              </span>
            </div>
            
          </div>
        </div>
      </template>
    </div>
  </div>
</template>