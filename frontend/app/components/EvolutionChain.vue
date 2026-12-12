<script setup lang="ts">
import type { EvolutionStepRead, LocalizedMap } from '~/types/pokemon'

interface EvoNode {
  speciesId: number
  slug: string
  names: LocalizedMap
  conditionLabel: string | null
  children: EvoNode[]
}

const props = defineProps<{
  evolutions: EvolutionStepRead[]
  currentSlug: string
}>()

const gameStore = useGameStore()

function formatCondition(step: EvolutionStepRead): string {
  const isEs = gameStore.locale === 'es'
  const cond = step.conditions || {}
  const parts: string[] = []

  if (typeof cond.min_level === 'number') {
    parts.push(isEs ? `Nivel ${cond.min_level}` : `Level ${cond.min_level}`)
  } else if (typeof cond.item === 'string') {
    const item = cond.item.replace(/-/g, ' ')
    parts.push(isEs ? `Objeto: ${item}` : `Item: ${item}`)
  } else if (step.trigger === 'trade') {
    parts.push(isEs ? 'Intercambio' : 'Trade')
  }

  if (typeof cond.min_happiness === 'number') {
    parts.push(isEs ? `Amistad ${cond.min_happiness}+` : `Happiness ${cond.min_happiness}+`)
  }

  if (typeof cond.time_of_day === 'string' && cond.time_of_day !== '') {
    const timeLabels: Record<string, string> = isEs
      ? { day: 'de día', night: 'de noche' }
      : { day: 'Daytime', night: 'Nighttime' }
    parts.push(timeLabels[cond.time_of_day] ?? cond.time_of_day)
  }

  if (typeof cond.held_item === 'string') {
    const held = cond.held_item.replace(/-/g, ' ')
    parts.push(isEs ? `Equipado: ${held}` : `Held: ${held}`)
  }

  if (typeof cond.min_beauty === 'number') {
    parts.push(isEs ? `Belleza ${cond.min_beauty}+` : `Beauty ${cond.min_beauty}+`)
  }

  if (typeof cond.relative_physical_stats === 'number') {
    const statLabels: Record<number, string> = isEs
      ? { 1: 'Atq. mayor que Def.', '-1': 'Atq. menor que Def.', 0: 'Atq. igual a Def.' }
      : { 1: 'Atk higher than Def', '-1': 'Atk lower than Def', 0: 'Atk equal to Def' }
    parts.push(statLabels[cond.relative_physical_stats] ?? '')
  }

  if (parts.length === 0) {
    return step.trigger.replace(/-/g, ' ')
  }

  return parts.join(' · ')
}

// Reconstruye el árbol evolutivo a partir de las aristas (from -> to)
const rootNode = computed<EvoNode | null>(() => {
  if (props.evolutions.length === 0) return null

  const targetIds = new Set(props.evolutions.map((e) => e.to_species_id))
  const firstStep =
    props.evolutions.find((e) => !targetIds.has(e.from_species_id)) ?? props.evolutions[0]!

  function buildNode(
    speciesId: number,
    slug: string,
    names: LocalizedMap,
    conditionLabel: string | null,
  ): EvoNode {
    const outgoing = props.evolutions.filter((e) => e.from_species_id === speciesId)
    return {
      speciesId,
      slug,
      names,
      conditionLabel,
      children: outgoing.map((step) =>
        buildNode(step.to_species_id, step.to_slug, step.to_names, formatCondition(step)),
      ),
    }
  }

  return buildNode(firstStep.from_species_id, firstStep.from_slug, firstStep.from_names, null)
})

// Comprueba si toda la cadena es lineal (sin ramificaciones como Eevee o Wurmple)
const linearChain = computed<EvoNode[] | null>(() => {
  if (!rootNode.value) return null
  const nodes: EvoNode[] = []
  let current: EvoNode | undefined = rootNode.value

  while (current) {
    nodes.push(current)
    if (current.children.length > 1) return null // Tiene ramificación
    current = current.children[0]
  }
  return nodes
})
</script>

<template>
  <div class="w-full bg-[#253259] p-5 rounded-2xl border border-slate-700/60 shadow-md">
    <h2 class="text-sm font-bold uppercase tracking-wider text-slate-300 mb-4">
      {{ gameStore.locale === 'es' ? 'Línea Evolutiva' : 'Evolution Chain' }}
    </h2>

    <p v-if="!rootNode" class="text-sm text-slate-400">
      {{ gameStore.locale === 'es' ? 'Este Pokémon no tiene evoluciones.' : 'This Pokémon does not evolve.' }}
    </p>

    <!-- MODO 1: Cadena lineal continua sin duplicados (ej. Treecko -> Grovyle -> Sceptile) -->
    <div
      v-else-if="linearChain"
      class="flex flex-wrap items-center justify-center gap-3 p-4 rounded-xl bg-[#182039] border border-slate-700/60"
    >
      <template v-for="(node, idx) in linearChain" :key="node.speciesId">
        <!-- Flecha + método entre etapas -->
        <div v-if="idx > 0" class="flex flex-col items-center px-2 text-center">
          <span class="text-sm font-mono text-white-400">
            {{ node.conditionLabel }}
          </span>
          <span class="text-[#FFD700] text-lg font-bold leading-none">→</span>
        </div>

        <!-- Nodo Pokémon único -->
        <NuxtLink
          :to="`/${gameStore.currentGameSlug}/pokemon/${node.slug}`"
          class="px-4 py-2.5 rounded-xl border text-sm font-bold capitalize transition"
          :class="node.slug === props.currentSlug
            ? 'bg-[#253259] border-[#FFD700] text-[#FFD700] shadow-sm'
            : 'bg-[#253259]/50 border-slate-700 text-white hover:border-[#FFD700] hover:text-[#FFD700]'"
        >
          {{ gameStore.localize(node.names, gameStore.locale, node.slug) }}
        </NuxtLink>
      </template>
    </div>

    <!-- MODO 2: Cadena ramificada en un mismo bloque (ej. Eevee o Wurmple) -->
    <div
      v-else
      class="flex flex-col md:flex-row items-center justify-center gap-6 p-4 rounded-xl bg-[#182039] border border-slate-700/60"
    >
      <!-- Pokémon base a la izquierda -->
      <NuxtLink
        :to="`/${gameStore.currentGameSlug}/pokemon/${rootNode.slug}`"
        class="px-4 py-2.5 rounded-xl border text-sm font-bold capitalize transition shrink-0"
        :class="rootNode.slug === props.currentSlug
          ? 'bg-[#253259] border-[#FFD700] text-[#FFD700]'
          : 'bg-[#253259]/50 border-slate-700 text-white hover:border-[#FFD700] hover:text-[#FFD700]'"
      >
        {{ gameStore.localize(rootNode.names, gameStore.locale, rootNode.slug) }}
      </NuxtLink>

      <!-- Lista vertical de ramas a la derecha -->
      <div class="flex flex-col gap-2.5 w-full md:w-auto">
        <div
          v-for="branch in rootNode.children"
          :key="branch.speciesId"
          class="flex flex-wrap items-center gap-2.5"
        >
          <div class="flex items-center gap-1.5 text-sm font-mono text-slate-400 min-w-[140px] justify-end">
            <span class="text-sm font-mono text-white-400">{{ branch.conditionLabel }}</span>
            <span class="text-[#FFD700] text-lg font-bold">→</span>
          </div>

          <NuxtLink
            :to="`/${gameStore.currentGameSlug}/pokemon/${branch.slug}`"
            class="px-3.5 py-2 rounded-xl border text-sm font-bold capitalize transition"
            :class="branch.slug === props.currentSlug
              ? 'bg-[#253259] border-[#FFD700] text-[#FFD700]'
              : 'bg-[#253259]/50 border-slate-700 text-white hover:border-[#FFD700] hover:text-[#FFD700]'"
          >
            {{ gameStore.localize(branch.names, gameStore.locale, branch.slug) }}
          </NuxtLink>

          <!-- Tercera etapa si la rama sigue (ej. Wurmple -> Silcoon -> Beautifly) -->
          <template v-for="sub in branch.children" :key="sub.speciesId">
            <div class="flex items-center gap-1.5 text-xs font-mono text-slate-400">
              <span class="text-sm font-mono text-white-400">{{ sub.conditionLabel }}</span>
              <span class="text-[#FFD700] text-lg font-bold">→</span>
            </div>

            <NuxtLink
              :to="`/${gameStore.currentGameSlug}/pokemon/${sub.slug}`"
              class="px-3.5 py-2 rounded-xl border text-sm font-bold capitalize transition"
              :class="sub.slug === props.currentSlug
                ? 'bg-[#253259] border-[#FFD700] text-[#FFD700]'
                : 'bg-[#253259]/50 border-slate-700 text-white hover:border-[#FFD700] hover:text-[#FFD700]'"
            >
              {{ gameStore.localize(sub.names, gameStore.locale, sub.slug) }}
            </NuxtLink>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>