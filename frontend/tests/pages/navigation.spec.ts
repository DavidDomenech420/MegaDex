import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises } from '@vue/test-utils'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { createPinia, setActivePinia } from 'pinia'
import { ref } from 'vue'
import { readFileSync } from 'node:fs'

const getGames = vi.fn()

mockNuxtImport('useMegaDexApi', () => {
  return () => ({ getGames })
})
vi.mock('../../app/composables/useMegaDexApi', () => ({
  useMegaDexApi: () => ({ getGames }),
}))

import IndexPage from '../../app/pages/index.vue'
import GameIndexPage from '../../app/pages/[game]/index.vue'
import DefaultLayout from '../../app/layouts/default.vue'
import { useGameStore } from '../../app/stores/gameContext'

const games = [
  { id: 1, slug: 'rojo', names: { es: 'Rojo', en: 'Red' }, cover_url: null, generation_id: 1, generation_names: { es: 'Generacion I', en: 'Generation I' } },
  { id: 9, slug: 'esmeralda', names: { es: 'Esmeralda', en: 'Emerald' }, cover_url: null, generation_id: 3, generation_names: { es: 'Generacion III', en: 'Generation III' } },
]

const NuxtLinkStub = {
  props: ['to'],
  template: '<a :href="to"><slot /></a>',
}

describe('navigation and main views', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    getGames.mockReset()
  })

  it('groups games and links to each game from the index', async () => {
    getGames.mockResolvedValue(games)
    const pinia = createPinia()
    setActivePinia(pinia)
    const setupStore = useGameStore(pinia)
    setupStore.setLocale('es')
    const wrapper = await mountSuspended(IndexPage, {
      global: {
        plugins: [pinia],
        stubs: { NuxtLink: NuxtLinkStub },
      },
    })
    await flushPromises()

    const store = useGameStore(pinia)
    expect(store.games).toEqual(games)
    const headings = wrapper.findAll('h2').map((heading) => heading.text())
    expect(headings).toEqual(['Generacion I', 'Generacion III'])

    const links = wrapper.findAll('a').map((link) => link.attributes('href'))
    expect(links).toContain('/rojo')
    expect(links).toContain('/esmeralda')
  })

  it('renders six game sections and disables future sections', async () => {
    const source = readFileSync(
      'app/pages/[game]/index.vue',
      'utf8',
    )

    expect(source).toContain("key: 'pokedex'")
    expect(source).toContain('to: `/${slug}/pokedex`')
    expect(source.match(/key: '/g)?.length).toBe(6)
    expect(source.match(/enabled: false/g)?.length).toBe(3)
    expect(source).toContain('aria-disabled="true"')
    expect(source).toContain('Movimientos')
    expect(source).toContain('Habilidades')
    expect(source).toContain('Region')
    expect(source).toContain('Tabla de tipos')
    expect(source).toContain('Objetos')
  })

  it('hides the sidebar outside a game', async () => {
    const source = readFileSync(
      'app/layouts/default.vue',
      'utf8',
    )

    expect(source).toContain('const isInsideGame = computed(() =>')
    expect(source).toContain('Boolean(gameStore.currentGameSlug && gameStore.currentGame)')
    expect(source).toContain('v-if="isInsideGame"')
    expect(source).toContain("gameStore.currentGameSlug && gameStore.currentGame")
  })

  it('shows the sidebar and active game name inside a game', async () => {
    const source = readFileSync(
      'app/layouts/default.vue',
      'utf8',
    )

    expect(source).toContain('v-if="isInsideGame"')
    expect(source).toContain('gameStore.currentGame.names')
    expect(source).toContain('gameStore.localize(gameStore.currentGame.names')
  })
})
