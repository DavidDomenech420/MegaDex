<script setup lang="ts">
import type { PokemonListItem } from '~/types/pokemon'
import TypeBadge from './TypeBadge.vue';
import { useGameStore } from '~/stores/gameContext.ts';

// 1. Recibimos el objeto completo de la tarjeta y un booleano opcional
const props = defineProps<{
  pokemon: PokemonListItem
  showRegionalNumber?: boolean
}>()

const gameStore = useGameStore()

// 2. Formateamos el número de pokedex a 3 dígitos (ej. 25 -> "#025")
const formattedNumber = computed(() => {
  const num = props.showRegionalNumber && props.pokemon.regional_dex_number !== null
    ? props.pokemon.regional_dex_number
    : props.pokemon.id

  return `#${String(num).padStart(3, '0')}`
})

// 3. Resolvemos el nombre según el idioma activo ('es' o 'en')
const displayName = computed(() => {
    return gameStore.localize(props.pokemon.names, gameStore.locale, props.pokemon.slug)
})
</script>

<template>
  <!-- <NuxtLink> convierte toda la tarjeta en un enlace SPA sin recargar la página -->
  <NuxtLink
    :to="`/${gameStore.currentGameSlug}/pokemon/${props.pokemon.slug}`"
    class="group flex flex-col items-center rounded-xl bg-[#253259] p-4 border border-slate-700/60 hover:border-[#FFD700] hover:-translate-y-1 transition-all duration-200 shadow-md"
  >
    <!-- Cabecera de tarjeta: número formateado alineado a la derecha -->
    <div class="w-full flex justify-between items-center text-xs font-mono text-slate-400">
      <span>{{ formattedNumber }}</span>
    </div>

    <!-- Contenedor de imagen con tamaño fijo para evitar saltos de layout (CLS) -->
    <div class="w-34 h-34 my-2 flex items-center justify-center rounded-lg bg-[#182039]/60">
      <img
        v-if="props.pokemon.sprite_url"
        :src="props.pokemon.sprite_url"
        :alt="displayName"
        loading="lazy"
        class="w-60 h-60 object-contain [image-rendering:pixelated] group-hover:scale-110 transition-transform duration-200"
      />
      <!-- Fallback visual si algún registro no tuviera imagen -->
      <span v-else class="text-slate-500 text-xs">N/A</span>
    </div>

    <!-- Nombre traducido -->
    <h2 class="text-base font-bold text-white capitalize tracking-wide mb-2 text-center">
      {{ displayName }}
    </h2>

    <!-- Bucle v-for para pintar las 1 o 2 etiquetas hijas -->
    <div class="flex flex-wrap justify-center gap-1.5 mt-auto">
      <TypeBadge
        v-for="type in props.pokemon.types"
        :key="type.id"
        :type="type"
      />
    </div>
    <div class="flex w-full flex-wrap justify-center gap-1.5 mt-auto">
      <StatsChart
        :stats="props.pokemon.stats"
      />
    </div>
  </NuxtLink>
</template>