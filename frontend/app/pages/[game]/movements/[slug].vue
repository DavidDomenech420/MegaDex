<script setup lang="ts">
import { useGameStore } from '~/stores/gameContext'
import type { DamageClass } from '~/types/move'

const route = useRoute()
const gameStore = useGameStore()
const { useMoveDetail } = useMegaDexApi()
const slug = computed(() => String(route.params.slug))
const { data: move, pending, error } = await useMoveDetail(slug)

const learnMethods = [
  { key: 'level-up', label: { es: 'Nivel', en: 'Level' } },
  { key: 'machine', label: { es: 'MT', en: 'TM' } },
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
      <header>
        <h1 class="text-3xl font-extrabold capitalize tracking-tight text-white">
          {{ gameStore.localize(move.names, gameStore.locale, move.slug) }}
        </h1>
      </header>

      <section class="space-y-5 rounded-2xl border border-slate-700/60 bg-[#253259] p-6">
        <div>
          <h2 class="mb-3 text-lg font-bold text-white">
            {{ gameStore.locale === 'es' ? 'Stats' : 'Stats' }}
          </h2>
          <div class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
            <div class="rounded-xl border border-slate-700 bg-[#182039] p-4">
              <span class="mb-2 block text-xs uppercase text-slate-400">{{ gameStore.locale === 'es' ? 'Tipo' : 'Type' }}</span>
              <TypeBadge :type="move.type" />
            </div>
            <div class="rounded-xl border border-slate-700 bg-[#182039] p-4">
              <span class="mb-2 block text-xs uppercase text-slate-400">{{ gameStore.locale === 'es' ? 'Clase' : 'Class' }}</span>
              <span class="rounded-full border border-slate-500 bg-slate-800 px-2.5 py-0.5 text-xs font-bold uppercase text-slate-200">
                {{ gameStore.localize(
                  damageClassLabels[move.damage_class],
                  gameStore.locale,
                  move.damage_class,
                ) }}
              </span>
            </div>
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
        </div>

      </section>

      <section class="space-y-3 rounded-2xl border border-slate-700/60 bg-[#253259] p-6">
        <h2 class="text-lg font-bold text-white">
          {{ gameStore.locale === 'es' ? 'Efecto' : 'Effect' }}
        </h2>
        <p class="text-sm leading-relaxed text-slate-200">
          {{ effectDescription ?? (gameStore.locale === 'es' ? 'Sin descripción disponible.' : 'No description available.') }}
        </p>
      </section>

      <section
        v-if="move.machine !== null"
        class="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-yellow-500/50 bg-[#253259] p-5"
      >
        <div>
          <h2 class="mb-2 text-lg font-bold text-white">
            {{ gameStore.locale === 'es' ? 'Obtención' : 'Obtain' }}
          </h2>
          <p class="font-semibold text-slate-300">
            {{ move.machine.is_hm
              ? (gameStore.locale === 'es' ? 'Movimiento de MO' : 'HM move')
              : (gameStore.locale === 'es' ? 'Movimiento de MT' : 'TM move') }}
          </p>
        </div>
        <div class="flex items-center gap-3">
          <span class="rounded-lg bg-[#182039] px-3 py-1.5 font-mono text-lg font-bold text-[#FFD700]">
            {{ move.machine.machine_number }}
          </span>
          <span
            aria-disabled="true"
            class="cursor-not-allowed rounded-lg border border-slate-600 px-4 py-2 text-sm text-slate-500"
            :title="gameStore.locale === 'es' ? 'La tienda de objetos aún no está disponible' : 'The items shop is not available yet'"
          >
            {{ gameStore.locale === 'es' ? 'Ver obtención' : 'View source' }}
          </span>
        </div>
      </section>

      <section class="space-y-4 rounded-2xl border border-slate-700/60 bg-[#253259] p-6">
        <h2 class="text-xl font-bold text-white">
          {{ gameStore.locale === 'es' ? 'Aprendizaje' : 'Learning' }}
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

        <div v-else class="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
          <NuxtLink
            v-for="learner in activeLearners"
            :key="learner.id"
            :to="`/${gameStore.currentGameSlug}/pokemon/${learner.slug}`"
            class="flex flex-col items-center gap-2 rounded-xl border border-slate-600 bg-slate-900 p-3 text-center transition hover:border-yellow-500"
          >
            <div class="flex h-40 w-40 items-center justify-center rounded-lg bg-[#182039]">
              <img
                v-if="learner.sprite_url"
                :src="learner.sprite_url"
                :alt="gameStore.localize(learner.names, gameStore.locale, learner.slug)"
                class="h-40 w-40 object-contain [image-rendering:pixelated]"
              />
              <span v-else class="text-xs text-slate-500">?</span>
            </div>
            <span class="font-semibold capitalize text-white">
              {{ gameStore.localize(learner.names, gameStore.locale, learner.slug) }}
            </span>
            <span v-if="activeMethod === 'level-up'" class="text-xs text-slate-300">
              {{ gameStore.locale === 'es' ? 'Nv.' : 'Lv.' }} {{ learner.level_learned_at }}
            </span>
          </NuxtLink>
        </div>
      </section>
    </div>
  </section>
</template>
