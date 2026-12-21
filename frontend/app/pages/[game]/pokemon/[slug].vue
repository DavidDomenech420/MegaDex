<script setup lang="ts">
import EvolutionChain from '~/components/EvolutionChain.vue'
import type { DamageClass } from '~/types/move'

const route = useRoute()
const gameStore = useGameStore()
const { usePokemonDetail, usePokemonMoves } = useMegaDexApi()

const slug = computed(() => String(route.params.slug))
const { data: pokemon, pending, error } = await usePokemonDetail(slug)
const {
  data: pokemonMoves,
  pending: movesPending,
  error: movesError,
} = await usePokemonMoves(slug)

const showShiny = ref(false)
const activeSection = ref<'location' | 'moves' | 'stats'>('stats')
const activeLearnMethod = ref<'level-up' | 'machine' | 'tutor' | 'egg'>('level-up')

const mainSections = [
  { key: 'location', label: { es: 'Localización', en: 'Location' } },
  { key: 'moves', label: { es: 'Movimientos', en: 'Moves' } },
  { key: 'stats', label: { es: 'Debilidades y Stats', en: 'Matchups & Stats' } },
] as const

const learnMethods = [
  { key: 'level-up', label: { es: 'Por nivel', en: 'Level up' } },
  { key: 'machine', label: { es: 'MT/MO', en: 'TM/HM' } },
  { key: 'tutor', label: { es: 'Tutor', en: 'Tutor' } },
  { key: 'egg', label: { es: 'Huevo', en: 'Egg' } },
] as const

const damageClassLabels: Record<DamageClass, { es: string; en: string }> = {
  physical: { es: 'Físico', en: 'Physical' },
  special: { es: 'Especial', en: 'Special' },
  status: { es: 'Estado', en: 'Status' },
}

const activeMoves = computed(() =>
  pokemonMoves.value?.[activeLearnMethod.value] ?? [],
)

// Resetea el modo shiny al navegar hacia otra evolución dentro de la misma vista
watch(slug, () => {
  showShiny.value = false
  activeLearnMethod.value = 'level-up'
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

function getDamageClassLabel(damageClass?: string | null) {
  if (!damageClass) return '—'
  const key = damageClass.toLowerCase() as DamageClass
  const entry = damageClassLabels[key]
  return entry ? gameStore.localize(entry, gameStore.locale, key) : damageClass
}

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

      <section class="overflow-hidden rounded-2xl border border-slate-700/60 bg-[#253259] shadow-lg">
        <div
          class="flex flex-wrap gap-2 border-b border-slate-700 bg-[#182039] p-3"
          role="tablist"
          :aria-label="gameStore.locale === 'es' ? 'Información del Pokémon' : 'Pokémon information'"
        >
          <button
            v-for="section in mainSections"
            :key="section.key"
            type="button"
            role="tab"
            :aria-selected="activeSection === section.key"
            :class="activeSection === section.key
              ? 'border-[#FFD700] bg-[#FFD700] text-slate-950'
              : 'border-slate-600 bg-[#253259] text-slate-300 hover:border-[#FFD700] hover:text-white'"
            class="rounded-xl border px-4 py-2 text-sm font-bold transition"
            @click="activeSection = section.key"
          >
            {{ gameStore.localize(section.label, gameStore.locale, section.key) }}
          </button>
        </div>

        <div v-if="activeSection === 'location'" class="p-8 text-center text-slate-400">
          {{ gameStore.locale === 'es'
            ? 'La información de localización estará disponible próximamente.'
            : 'Location information will be available soon.' }}
        </div>

        <div v-else-if="activeSection === 'moves'" class="space-y-5 p-4 sm:p-6">
          <div
            class="flex flex-wrap gap-2 border-b border-slate-700"
            role="tablist"
            :aria-label="gameStore.locale === 'es' ? 'Métodos de aprendizaje' : 'Learn methods'"
          >
            <button
              v-for="method in learnMethods"
              :key="method.key"
              type="button"
              role="tab"
              :aria-selected="activeLearnMethod === method.key"
              :class="activeLearnMethod === method.key
                ? 'border-b-2 border-[#FFD700] text-[#FFD700]'
                : 'text-slate-400 hover:text-white'"
              class="px-3 py-2 text-sm font-semibold transition"
              @click="activeLearnMethod = method.key"
            >
              {{ gameStore.localize(method.label, gameStore.locale, method.key) }}
            </button>
          </div>

          <div v-if="movesPending" class="py-10 text-center text-slate-400">
            {{ gameStore.locale === 'es' ? 'Cargando movimientos...' : 'Loading moves...' }}
          </div>

          <div
            v-else-if="movesError"
            class="rounded-xl border border-[#FF4D4D] bg-red-950/50 p-5 text-center text-sm text-red-200"
          >
            {{ gameStore.locale === 'es'
              ? 'No se pudieron cargar los movimientos de este Pokémon.'
              : 'Could not load this Pokémon’s moves.' }}
          </div>

          <div v-else-if="activeMoves.length === 0" class="py-10 text-center text-sm text-slate-400">
            {{ gameStore.locale === 'es'
              ? 'Este Pokémon no aprende movimientos por este método en este juego.'
              : 'This Pokémon does not learn moves by this method in this game.' }}
          </div>

          <div v-else class="overflow-x-auto">
            <table class="w-full min-w-[560px] border-collapse text-left text-sm">
              <thead>
                <tr class="border-b border-slate-600 text-xs uppercase tracking-wide text-slate-400">
                  <th v-if="activeLearnMethod === 'level-up'" class="px-3 py-3">
                    {{ gameStore.locale === 'es' ? 'Nivel' : 'Level' }}
                  </th>
                  <th v-else-if="activeLearnMethod === 'machine'" class="px-3 py-3">
                    {{ gameStore.locale === 'es' ? 'MT/MO' : 'TM/HM' }}
                  </th>
                  <th class="px-3 py-3">{{ gameStore.locale === 'es' ? 'Nombre' : 'Name' }}</th>
                  <th class="px-3 py-3">{{ gameStore.locale === 'es' ? 'Tipo' : 'Type' }}</th>
                  <th class="px-3 py-3">{{ gameStore.locale === 'es' ? 'Clase' : 'Class' }}</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="learnedMove in activeMoves"
                  :key="learnedMove.id"
                  class="border-b border-slate-700/70 last:border-0"
                >
                  <td v-if="activeLearnMethod === 'level-up'" class="whitespace-nowrap px-3 py-3 font-mono text-slate-300">
                    {{ gameStore.locale === 'es' ? 'Nv.' : 'Lv.' }} {{ learnedMove.level_learned_at }}
                  </td>
                  <td v-else-if="activeLearnMethod === 'machine'" class="whitespace-nowrap px-3 py-3 font-mono text-slate-300">
                    {{ learnedMove.machine_number ?? '—' }}
                  </td>
                  <td class="px-3 py-3">
                    <NuxtLink
                      :to="`/${gameStore.currentGameSlug}/movements/${learnedMove.slug}`"
                      class="font-semibold text-white transition hover:text-[#FFD700]"
                    >
                      {{ gameStore.localize(learnedMove.names, gameStore.locale, learnedMove.slug) }}
                    </NuxtLink>
                  </td>
                  <td class="px-3 py-3">
                    <TypeBadge :type="learnedMove.type" />
                  </td>
                  <td class="px-3 py-3">
                    <span class="inline-flex rounded-full border border-slate-500 bg-slate-800 px-2.5 py-0.5 text-xs font-bold uppercase text-slate-200">
                      {{ getDamageClassLabel(learnedMove.damage_class) }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div v-else class="grid grid-cols-1 gap-6 p-4 sm:p-6 lg:grid-cols-2">
          <MatchupGrid :matchups="pokemon.defensive_matchups" />
          <StatsChart :stats="pokemon.stats" />
        </div>
      </section>

    </div>
  </section>
</template>