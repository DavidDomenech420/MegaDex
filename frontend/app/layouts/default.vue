<script setup lang="ts">
import { useGameStore } from '~/stores/gameContext'

const route = useRoute()
const gameStore = useGameStore()

const isSidebarOpen = ref(false)

// Detecta si el usuario está navegando dentro de un curso concreto
const isInsideGame = computed(() =>
  Boolean(gameStore.currentGameSlug && gameStore.currentGame)
)

// Cierra el menú lateral móvil automáticamente al cambiar de página
watch(
  () => route.fullPath,
  () => {
    isSidebarOpen.value = false
  }
)

interface NavSection {
  key: string
  label: { es: string; en: string }
  icon: string
  to: string
  enabled: boolean
  exact?: boolean
}

const navSections = computed<NavSection[]>(() => {
  const slug = gameStore.currentGameSlug
  if (!slug) return []

  return [
    {
      key: 'home',
      label: { 'es': 'Inicio', 'en': 'Home' },
      icon: '🏠',
      to: `/${slug}`,
      enabled: true,
      exact: true, // Solo activa cuando la URL es exactamente /<slug>
    },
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

function toggleLocale() {
  gameStore.setLocale(gameStore.locale === 'es' ? 'en' : 'es')
}
</script>

<template>
  <div class="min-h-screen bg-slate-850 text-white-900">
    <!-- Cabecera fija superior -->
    <header class="sticky top-0 z-30 border-b border-slate-600 bg-slate-950/95 backdrop-blur">
      <div class="mx-auto flex h-16 items-center justify-between px-4">
        <!-- Bloque izquierdo: Hamburguesa (móvil) + Marca + Contexto activo -->
        <div class="flex items-center gap-3">
          <button
            v-if="isInsideGame"
            type="button"
            aria-label="Abrir menú de navegación"
            class="inline-flex h-10 w-10 items-center justify-center rounded-lg border border-slate-200 text-white-700 hover:border-yellow-500 hover:text-yellow-500 md:hidden"
            @click="isSidebarOpen = !isSidebarOpen"
          >
            <span class="text-lg">{{ isSidebarOpen ? '✕' : '☰' }}</span>
          </button>

          <NuxtLink
            to="/"
            class="text-xl font-extrabold tracking-tight text-indigo-600"
          >
            MegaDex
          </NuxtLink>

          <!-- Indicador del juego activo (solo visible dentro de /<game>/...) -->
          <template v-if="isInsideGame && gameStore.currentGame">
            <span class="hidden text-slate-300 sm:inline">/</span>
            <div class="flex items-center gap-2">
              <span class="rounded-lg border border-yellow-500 px-2.5 py-1 text-sm font-semibold text-indigo-700">
                {{ gameStore.localize(gameStore.currentGame.names, gameStore.locale, gameStore.currentGame.slug) }}
              </span>
              <NuxtLink
                to="/"
                class="hidden text-xs font-medium text-slate-500 underline-offset-2 hover:text-indigo-600 hover:underline sm:inline"
              >
                {{ gameStore.locale === 'es' ? 'Cambiar' : 'Change' }}
              </NuxtLink>
            </div>
          </template>
        </div>

        <!-- Bloque derecho: Selector de idioma -->
        <div class="flex items-center gap-2">
          <button
            type="button"
            class="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-bold uppercase tracking-wider text-white transition hover:border-yellow-500 hover:text-yellow-500"
            @click="toggleLocale"
          >
            {{ gameStore.locale === 'es' ? 'ES 🇪🇸' : 'EN 🇬🇧' }}
          </button>
        </div>
      </div>
    </header>

    <!-- Cuerpo principal: Sidebar opcional + Contenido de página -->
    <div class="mx-auto flex items-start">
      <!-- Backdrop oscuro en móvil cuando el drawer está abierto -->
      <div
        v-if="isInsideGame && isSidebarOpen"
        class="fixed inset-0 z-20 bg-slate-900/40 md:hidden"
        @click="isSidebarOpen = false"
      />

      <!-- Barra lateral (solo renderizada dentro de un curso) -->
      <aside
        v-if="isInsideGame"
        :class="[
          'fixed top-16 bottom-0 left-0 z-20 w-60 border-r border-slate-600 bg-slate-950 p-4 transition-transform duration-200 md:sticky md:top-16 md:block md:min-h-[calc(100vh-4rem)] md:translate-x-0 md:overflow-y-auto',
          isSidebarOpen ? 'translate-x-0' : '-translate-x-full',
        ]"
      >
        <nav class="space-y-1">
          <template v-for="item in navSections" :key="item.key">
            <!-- Enlace activo -->
            <NuxtLink
              v-if="item.enabled"
              :to="item.to"
              :exact-active-class="item.exact ? 'border border-yellow-500 text-indigo-600 font-bold' : ''"
              :active-class="!item.exact ? 'border border-yellow-500 text-indigo-600 font-bold' : ''"
              class="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm text-white hover:border hover:border-yellow-500 hover:text-indigo-600"
            >
              <span>{{ item.icon }}</span>
              <span>{{ gameStore.localize(item.label, gameStore.locale, item.label["en"])}}</span>
            </NuxtLink>

            <!-- Sección futura deshabilitada -->
            <div
              v-else
              aria-disabled="true"
              class="flex items-center justify-between rounded-xl px-3 py-2.5 text-sm text-slate-400"
            >
              <span class="flex items-center gap-3">
                <span class="grayscale">{{ item.icon }}</span>
                <span>{{ gameStore.localize(item.label, gameStore.locale, item.label["en"])}}</span>
              </span>
              <span class="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] text-black font-medium uppercase">
                {{ gameStore.locale === 'es' ? 'Pronto' : 'Soon' }}
              </span>
            </div>
          </template>
        </nav>

        <!-- Acceso rápido inferior para volver al selector de cursos en móvil -->
        <div class="mt-6 border-t border-slate-100 pt-4 md:hidden">
          <NuxtLink
            to="/"
            class="flex items-center gap-2 rounded-xl px-3 py-2 text-sm font-medium text-white hover:text-yellow-500"
          >
            <span>←</span>
            <span>{{ gameStore.locale === 'es' ? 'Todos los juegos' : 'All games' }}</span>
          </NuxtLink>
        </div>
      </aside>

      <!-- Área principal donde Nuxt inyecta pages/... -->
      <main class="min-w-0 flex-1">
        <slot />
      </main>
    </div>
  </div>
</template>