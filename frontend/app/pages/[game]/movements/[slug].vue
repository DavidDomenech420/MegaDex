<script setup lang="ts">
import { useGameStore } from '~/stores/gameContext'
import type { DamageClass } from '~/types/move'

const route = useRoute()
const gameStore = useGameStore()
const { useMoveDetail } = useMegaDexApi()
const slug = computed(() => String(route.params.slug))
const { data: move, pending, error } = await useMoveDetail(slug)

const learnMethods = [
  { key: 'level-up', label: { es: 'Por nivel', en: 'Level up' } },
  { key: 'machine', label: { es: 'MT/MO', en: 'TM/HM' } },
  { key: 'tutor', label: { es: 'Tutor', en: 'Tutor' } },
  { key: 'egg', label: { es: 'Huevo', en: 'Egg' } },
] as const

type LearnMethod = (typeof learnMethods)[number]['key']
const activeMethod = ref<LearnMethod>('level-up')

const damageClassLabels: Record<DamageClass, { es: string; en: string }> = {
  physical: { es: 'Físico', en: 'Physical' },
  special: { es: 'Especial', en: 'Special' },
  status: { es: 'Estado', en: 'Status' },
}

const activeLearners = computed(() =>
  move.value?.learners[activeMethod.value] ?? [],
)

const effectDescription = computed(() => {
  const entries = move.value?.effect_entries
  if (!entries) return null
  return entries[gameStore.locale] || entries.en || entries.es || null
})
</script>

<template>
  <section class="mx-auto max-w-5xl px-4 py-8">
    <div class="mb-6">
      <NuxtLink
        :to="`/${gameStore.currentGameSlug}/movements`"
        class="inline-flex items-center gap-2 text-sm font-semibold text-slate-300 transition hover:text-[#FFD700]"
      >
        <span>←</span>
        <span>{{ gameStore.locale === 'es' ? 'Volver a movimientos' : 'Back to moves' }}</span>
      </NuxtLink>
    </div>

    <div v-if="pending && !move" class="py-20 text-center text-slate-400">
      {{ gameStore.locale === 'es' ? 'Cargando movimiento...' : 'Loading move...' }}
    </div>

    <div
      v-else-if="error || !move"
      class="rounded-2xl border border-[#FF4D4D] bg-red-950/50 p-6 text-center"
    >
      <p class="mb-3 text-lg font-bold">
        {{ gameStore.locale === 'es' ? 'Movimiento no encontrado en este juego' : 'Move not found in this game' }}
      </p>
      <NuxtLink
        :to="`/${gameStore.currentGameSlug}/movements`"
        class="text-sm text-[#FFD700] underline"
      >
        {{ gameStore.locale === 'es' ? 'Regresar al listado' : 'Return to moves' }}
      </NuxtLink>
    </div>

    <div v-else class="space-y-6">
      <header class="rounded-2xl border border-slate-700/60 bg-[#253259] p-6 shadow-lg">
        <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <h1 class="text-3xl font-extrabold capitalize tracking-tight text-white">
            {{ gameStore.localize(move.names, gameStore.locale, move.slug) }}
          </h1>
          <div class="flex flex-wrap gap-2">
            <TypeBadge :type="move.type" />
            <span class="rounded-full border border-slate-500 bg-slate-800 px-2.5 py-0.5 text-xs font-bold uppercase text-slate-200">
              {{ gameStore.localize(
                damageClassLabels[move.damage_class],
                gameStore.locale,
                move.damage_class,
              ) }}
            </span>
          </div>
        </div>
      </header>

      <section class="space-y-4 rounded-2xl border border-slate-700/60 bg-[#253259] p-6">
        <h2 class="text-lg font-bold text-white">
          {{ gameStore.locale === 'es' ? 'Estadísticas' : 'Stats' }}
        </h2>
        <div class="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div class="rounded-xl border border-slate-700 bg-[#182039] p-4">
            <span class="block text-xs uppercase text-slate-400">{{ gameStore.locale === 'es' ? 'Potencia' : 'Power' }}</span>
            <span class="font-mono text-xl font-bold text-white">{{ move.power ?? '—' }}</span>
          </div>
          <div class="rounded-xl border border-slate-700 bg-[#182039] p-4">
            <span class="block text-xs uppercase text-slate-400">{{ gameStore.locale === 'es' ? 'Precisión' : 'Accuracy' }}</span>
            <span class="font-mono text-xl font-bold text-white">{{ move.accuracy !== null ? `${move.accuracy}%` : '—' }}</span>
          </div>
          <div class="rounded-xl border border-slate-700 bg-[#182039] p-4">
            <span class="block text-xs uppercase text-slate-400">PP</span>
            <span class="font-mono text-xl font-bold text-white">{{ move.pp ?? '—' }}</span>
          </div>
          <div class="rounded-xl border border-slate-700 bg-[#182039] p-4">
            <span class="block text-xs uppercase text-slate-400">{{ gameStore.locale === 'es' ? 'Prioridad' : 'Priority' }}</span>
            <span class="font-mono text-xl font-bold text-white">{{ move.priority }}</span>
          </div>
        </div>

        <div class="rounded-xl border border-slate-700 bg-[#182039]/60 p-4">
          <h3 class="mb-2 text-sm font-bold uppercase text-slate-300">
            {{ gameStore.locale === 'es' ? 'Efecto' : 'Effect' }}
          </h3>
          <p class="text-sm leading-relaxed text-slate-200">
            {{ effectDescription ?? (gameStore.locale === 'es' ? 'Sin descripción disponible.' : 'No description available.') }}
          </p>
        </div>
      </section>

      <section
        v-if="move.machine !== null"
        class="flex flex-wrap items-center gap-3 rounded-2xl border border-yellow-500/50 bg-[#253259] p-5"
      >
        <span class="rounded-lg bg-[#182039] px-3 py-1.5 font-mono text-lg font-bold text-[#FFD700]">
          {{ move.machine.machine_number }}
        </span>
        <p class="font-semibold text-white">
          {{ move.machine.is_hm
            ? (gameStore.locale === 'es' ? 'Movimiento de MO' : 'HM move')
            : (gameStore.locale === 'es' ? 'Movimiento de MT' : 'TM move') }}
        </p>
      </section>

      <section class="space-y-4 rounded-2xl border border-slate-700/60 bg-[#253259] p-6">
        <h2 class="text-xl font-bold text-white">
          {{ gameStore.locale === 'es' ? 'Pokémon que aprenden este movimiento' : 'Pokémon that learn this move' }}
        </h2>

        <div
          class="flex flex-wrap gap-2 border-b border-slate-600"
          role="tablist"
          :aria-label="gameStore.locale === 'es' ? 'Métodos de aprendizaje' : 'Learn methods'"
        >
          <button
            v-for="method in learnMethods"
            :key="method.key"
            type="button"
            role="tab"
            :aria-selected="activeMethod === method.key"
            :class="activeMethod === method.key
              ? 'border-b-2 border-yellow-500 text-yellow-500'
              : 'text-slate-400 hover:text-white'"
            class="px-3 py-2 text-sm font-semibold transition"
            @click="activeMethod = method.key"
          >
            {{ gameStore.localize(method.label, gameStore.locale, method.key) }}
            <span class="ml-1 rounded-full bg-slate-800 px-1.5 py-0.5 text-xs">
              {{ move.learners[method.key]?.length ?? 0 }}
            </span>
          </button>
        </div>

        <div v-if="activeLearners.length === 0" class="py-8 text-center text-sm text-slate-400">
          {{ gameStore.locale === 'es'
            ? 'Ningún Pokémon aprende este movimiento con este método.'
            : 'No Pokémon learn this move by this method.' }}
        </div>

        <div v-else class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <NuxtLink
            v-for="learner in activeLearners"
            :key="learner.id"
            :to="`/${gameStore.currentGameSlug}/pokemon/${learner.slug}`"
            class="flex items-center gap-3 rounded-xl border border-slate-600 bg-slate-900 p-3 transition hover:border-yellow-500"
          >
            <div class="flex h-14 w-14 shrink-0 items-center justify-center rounded-lg bg-[#182039]">
              <img
                v-if="learner.sprite_url"
                :src="learner.sprite_url"
                :alt="gameStore.localize(learner.names, gameStore.locale, learner.slug)"
                class="h-12 w-12 object-contain [image-rendering:pixelated]"
              />
              <span v-else class="text-xs text-slate-500">?</span>
            </div>
            <span class="font-semibold capitalize text-white">
              {{ gameStore.localize(learner.names, gameStore.locale, learner.slug) }}
            </span>
            <span v-if="activeMethod === 'level-up'" class="ml-auto text-sm text-slate-300">
              {{ gameStore.locale === 'es' ? 'Nv.' : 'Lv.' }} {{ learner.level_learned_at }}
            </span>
          </NuxtLink>
        </div>
      </section>
    </div>
  </section>
</template>
