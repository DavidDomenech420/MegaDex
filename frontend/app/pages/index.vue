<script setup lang="ts">
import { useGameStore } from '~/stores/gameContext'
import type { GameRead } from '~/types/game'

const gameStore = useGameStore()
const { getGames } = useMegaDexApi()


const failedCovers = ref<Record<string, boolean>>({})

// Carga compatible con SSR: rellena Pinia si aún está vacío
await useAsyncData('games-catalog', async () => {
  if (gameStore.games.length === 0) {
    const list = await getGames()
    gameStore.setGames(list)
  }
  return gameStore.games
})

// Filtra por el buscador y agrupa por década manteniendo el orden
const gamesByGeneration = computed(() => {
  const groups = new Map<
    number,
    { generation_id: number; generation_name: string; items: GameRead[] }
  >()

  for (const game of gameStore.games) {
    if (!groups.has(game.generation_id)) {
      groups.set(game.generation_id, {
        generation_id: game.generation_id,
        generation_name: gameStore.localize(game.generation_names, gameStore.locale, `Generation ${game.generation_id}`),
        items: [],
      })
    }
    groups.get(game.generation_id)!.items.push(game)
  }

  return Array.from(groups.values())
})

function markCoverError(slug: string) {
  failedCovers.value[slug] = true
}
</script>

<template>
  <div class="mx-auto max-w-6xl space-y-8 px-4 py-8">
    <!-- Cabecera y buscador -->
    <header class="space-y-4 text-center">
      <h1 class="text-3xl font-bold tracking-tight">
        {{ gameStore.locale === 'es' ? 'Elige una Juego' : 'Choose Game' }}
      </h1>
    </header>

    <!-- Estado vacío si no hay resultados -->
    <p v-if="gamesByGeneration.length === 0" class="text-center text-slate-500">
      {{ gameStore.locale === 'es' ? 'No se encontraron juegos.' : 'Games Not Found' }}
    </p>

    <!-- Bloques por década -->
    <section
      v-for="group in gamesByGeneration"
      :key="group.generation_id"
      class="space-y-4"
    >
      <h2 class="border-b border-slate-200 pb-2 text-xl font-semibold text-white-800">
        {{ group.generation_name }}
      </h2>

      <div class="grid grid-cols-2 gap-5 sm:grid-cols-3 md:grid-cols-4">
        <NuxtLink
          v-for="game in group.items"
          :key="game.id"
          :to="`/${game.slug}`"
          class="group flex flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition hover:-translate-y-1 hover:border-indigo-400 hover:shadow-md"
        >
          <!-- Contenedor de portada con fallback si falta el archivo -->
          <div class="flex aspect-[3/4] w-full items-center justify-center bg-slate-100 p-3">
            <img
              v-if="!failedCovers[game.slug]"
              :src="`/posters/${game.slug}.png`"
              :alt="game.names[gameStore.locale] || game.names.es"
              class="h-full w-full object-contain transition group-hover:scale-105"
              @error="markCoverError(game.slug)"
            />
            <span v-else class="text-center text-sm font-semibold text-slate-400">
              {{ gameStore.localize(game.names, gameStore.locale, game.slug) }}
            </span>
          </div>

          <div class="p-3 text-center">
            <p class="font-semibold text-slate-800 group-hover:text-indigo-600">
              {{ gameStore.localize(game.names, gameStore.locale, game.slug) }}
            </p>
          </div>
        </NuxtLink>
      </div>
    </section>
  </div>
</template>