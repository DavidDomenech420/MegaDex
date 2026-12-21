<script setup lang="ts">
import EvolutionChain from '~/components/EvolutionChain.vue'

const route = useRoute()
const gameStore = useGameStore()
const { usePokemonDetail } = useMegaDexApi()

const slug = computed(() => String(route.params.slug))
const { data: pokemon, pending, error } = await usePokemonDetail(slug)

const showShiny = ref(false)

// Resetea el modo shiny al navegar hacia otra evolución dentro de la misma vista
watch(slug, () => {
  showShiny.value = false
})

const displayName = computed(() => {
  if (!pokemon.value) return slug.value
  return gameStore.localize(pokemon.value.names, gameStore.locale, pokemon.value.slug)
})

const activeSprite = computed(() => {
  const sprites = pokemon.value?.sprites
  if (!sprites) return null
  return showShiny.value
    ? sprites.front_shiny || sprites.front_default
    : sprites.front_default
})

const flavorDescription = computed(() => {
  if (!pokemon.value?.flavor_text) return null
  return gameStore.localize(pokemon.value.flavor_text, gameStore.locale, '')
})

const formattedHeight = computed(() =>
  pokemon.value ? `${(pokemon.value.height / 10).toFixed(1)} m` : '—',
)

const formattedWeight = computed(() =>
  pokemon.value ? `${(pokemon.value.weight / 10).toFixed(1)} kg` : '—',
)

</script>

<template>
  <section class="max-w-5xl mx-auto px-4 py-8">
    <!-- Navegación superior -->
    <div class="mb-6">
      <NuxtLink
        :to="`/${gameStore.currentGameSlug}/pokedex`"
        class="inline-flex items-center gap-2 text-sm font-semibold text-slate-300 hover:text-[#FFD700] transition"
      >
        <span>←</span>
        <span>{{ gameStore.locale === 'es' ? 'Volver a la Pokédex' : 'Back to Pokédex' }}</span>
      </NuxtLink>
    </div>

    <!-- Estados de carga y error -->
    <div v-if="pending && !pokemon" class="text-center py-20 text-slate-400">
      {{ gameStore.locale === 'es' ? 'Cargando datos del Pokémon...' : 'Loading Pokémon data...' }}
    </div>

    <div
      v-else-if="error || !pokemon"
      class="p-6 rounded-2xl bg-red-950/50 border border-[#FF4D4D] text-center"
    >
      <p class="font-bold text-lg mb-2">
        {{ gameStore.locale === 'es' ? 'Pokémon no encontrado en este juego' : 'Pokémon not found in this game' }}
      </p>
      <NuxtLink :to="`/${gameStore.currentGameSlug}/pokedex`" class="text-[#FFD700] underline text-sm">
        {{ gameStore.locale === 'es' ? 'Regresar al listado' : 'Return to list' }}
      </NuxtLink>
    </div>

    <!-- Contenido principal -->
    <div v-else class="space-y-6">
      <!-- Tarjeta Hero: identidad, sprite, tipos y descripción -->
      <div class="bg-[#253259] p-6 rounded-2xl border border-slate-700/60 shadow-lg grid grid-cols-1 md:grid-cols-3 gap-6 items-center">
        <!-- Columna sprite -->
        <div class="flex flex-col items-center">
          <div class="w-60 h-60 rounded-2xl bg-[#182039] border border-slate-700/60 flex items-center justify-center relative">
            <img
              v-if="activeSprite"
              :src="activeSprite"
              :alt="displayName"
              class="w-60 h-60 object-contain [image-rendering:pixelated]"
            />
            <span v-else class="text-slate-500 text-sm">Sin sprite</span>
          </div>

          <button
            v-if="pokemon.sprites?.front_shiny"
            type="button"
            class="mt-3 px-3 py-1 rounded-full text-xs font-bold border transition"
            :class="showShiny
              ? 'bg-[#FFD700] text-slate-950 border-[#FFD700]'
              : 'bg-[#182039] text-slate-300 border-slate-600 hover:border-[#FFD700]'"
            @click="showShiny = !showShiny"
          >
            {{ showShiny ? '★ Shiny' : '☆ Normal' }}
          </button>
        </div>

        <!-- Columna información -->
        <div class="md:col-span-2 space-y-4">
          <div class="flex flex-wrap items-baseline gap-3">
            <h1 class="text-3xl font-extrabold text-white capitalize tracking-tight">
              {{ displayName }}
            </h1>
            <span class="font-mono text-xl text-slate-400">
              #{{ String(pokemon.species_id).padStart(3, '0') }}
            </span>
            <span
              v-if="pokemon.regional_dex_number !== null"
              class="font-mono text-xl px-2 py-0.5 rounded bg-[#182039] text-[#FFD700]"
            >
              Reg Dex #{{ String(pokemon.regional_dex_number).padStart(3, '0') }}
            </span>
          </div>

          <!-- Zona de tipos del Pokemon -->
          <div class="flex flex-wrap gap-2">
            <TypeBadge
              v-for="t in pokemon.types"
              :key="t.id"
              :type="t"
            />
          </div>

          <!-- Descripcion de Pokedex -->
          <p v-if="flavorDescription" class="text-sm text-slate-200 leading-relaxed bg-[#182039]/60 p-3.5 rounded-xl border border-slate-700/40">
            {{ flavorDescription }}
          </p>

          <!-- Zona de Altura y Peso -->
          <div class="flex gap-6 text-sm pt-1">
            <div>
              <span class="text-slate-400 block text-xs uppercase">
                {{ gameStore.locale === 'es' ? 'Altura' : 'Height' }}
              </span>
              <span class="font-mono font-bold text-white">{{ formattedHeight }}</span>
            </div>
            <div>
              <span class="text-slate-400 block text-xs uppercase">
                {{ gameStore.locale === 'es' ? 'Peso' : 'Weight' }}
              </span>
              <span class="font-mono font-bold text-white">{{ formattedWeight }}</span>
            </div>
          </div>

          <!-- Zona de Habilidades -->
        <div v-if="pokemon.abilities?.length" class="pt-1">
          <span class="text-slate-400 block text-xs uppercase mb-1.5">
            {{ gameStore.locale === 'es' ? 'Habilidades' : 'Abilities' }}
          </span>
          <div class="flex flex-wrap gap-2">
            <NuxtLink
              v-for="ability in pokemon.abilities"
              :key="`${ability.id}-${ability.slot}`"
              :to="{
                path: `/${gameStore.currentGameSlug}/abilities`,
                query: { search: gameStore.localize(ability.names, gameStore.locale, ability.slug) },
              }"
              class="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg text-sm font-semibold bg-[#182039] text-white border border-slate-700/60 hover:border-[#FFD700] hover:text-[#FFD700] transition"
            >
              <span>{{ gameStore.localize(ability.names, gameStore.locale, ability.slug) }}</span>
              <span
                v-if="ability.is_hidden"
                class="text-[10px] font-bold uppercase px-1.5 py-0.5 rounded bg-[#FFD700]/20 text-[#FFD700]"
              >
                {{ gameStore.locale === 'es' ? 'Oculta' : 'Hidden' }}
              </span>
            </NuxtLink>
          </div>
        </div>
        </div>
      </div>

      <!-- Cadena evolutiva -->
      <EvolutionChain
        :evolutions="pokemon.evolutions"
        :current-slug="pokemon.slug"
      />

      <!-- Bloque medio: Estadísticas + Debilidades -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <MatchupGrid :matchups="pokemon.defensive_matchups" />
        <StatsChart :stats="pokemon.stats" />
      </div>

    </div>
  </section>
</template>