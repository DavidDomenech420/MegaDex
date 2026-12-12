import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises } from '@vue/test-utils'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { createPinia, setActivePinia } from 'pinia'
import { ref, toValue } from 'vue'

const pokemonsListParams = vi.fn()

const types = [
  { id: 11, slug: 'water', names: { es: 'Agua', en: 'Water' } },
  { id: 5, slug: 'ground', names: { es: 'Tierra', en: 'Ground' } },
  { id: 10, slug: 'fire', names: { es: 'Fuego', en: 'Fire' } },
]

const listData = ref({
  total: 3,
  limit: 12,
  offset: 0,
  items: [],
})

mockNuxtImport('useMegaDexApi', () => {
  return () => ({
    usePokemonsList: (params: unknown) => {
      pokemonsListParams(toValue(params))
      return {
        data: listData,
        pending: ref(false),
        error: ref(null),
      }
    },
    useTypeList: () => ({
      data: ref(types),
      pending: ref(false),
      error: ref(null),
    }),
  })
})

import PokedexPage from '../../app/pages/[game]/pokedex.vue'
import { useGameStore } from '../../app/stores/gameContext'

const NuxtLinkStub = {
  props: ['to'],
  template: '<a :href="to"><slot /></a>',
}

async function mountPage() {
  const wrapper = await mountSuspended(PokedexPage, {
    global: {
      stubs: {
        NuxtLink: NuxtLinkStub,
        PokemonCard: true,
        TypeBadge: {
          props: ['type'],
          template: '<span>{{ type.slug }}</span>',
        },
      },
    },
  })
  await flushPromises()
  return wrapper
}

describe('Pokedex filters and sorting', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    const store = useGameStore()
    store.setGames([
      { id: 9, slug: 'esmeralda', names: { es: 'Esmeralda', en: 'Emerald' }, cover_url: null, generation_id: 3, generation_names: { es: 'Generacion III', en: 'Generation III' } },
    ])
    store.setCurrentGame('esmeralda')
    pokemonsListParams.mockReset()
  })

  it('uses FIFO multi-type selection with a maximum of two', async () => {
    const wrapper = await mountPage()

    wrapper.vm.toggleType('water')
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.selectedTypes).toEqual(['water'])

    wrapper.vm.toggleType('ground')
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.selectedTypes).toEqual(['water', 'ground'])

    wrapper.vm.toggleType('fire')
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.selectedTypes).toEqual(['ground', 'fire'])

    wrapper.vm.toggleType('ground')
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.selectedTypes).toEqual(['fire'])

    wrapper.vm.resetFilters()
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.selectedTypes).toEqual([])
  })

  it('sends the default sort and clears types to undefined', async () => {
    const wrapper = await mountPage()
    wrapper.vm.toggleType('water')
    await wrapper.vm.$nextTick()
    wrapper.vm.resetFilters()
    await wrapper.vm.$nextTick()

    expect(wrapper.vm.sortBy).toBe('dex_number')
    expect(wrapper.vm.sortOrder).toBe('asc')
    expect(wrapper.vm.queryParams.types).toBeUndefined()
  })

  it('reflects dynamic sorting in query params', async () => {
    const wrapper = await mountPage()
    wrapper.vm.sortBy = 'speed'
    await wrapper.vm.$nextTick()

    expect(wrapper.vm.queryParams.sort_by).toBe('speed')
    expect(wrapper.vm.queryParams.order).toBe('desc')
  })

  it('resets pagination when filters or sorting change', async () => {
    const wrapper = await mountPage()
    wrapper.vm.currentPage = 3
    await wrapper.vm.$nextTick()

    wrapper.vm.toggleType('water')
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.currentPage).toBe(1)

    wrapper.vm.currentPage = 2
    wrapper.vm.searchInput = 'pik'
    await wrapper.vm.$nextTick()
    await new Promise((resolve) => setTimeout(resolve, 320))
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.currentPage).toBe(1)

    wrapper.vm.currentPage = 2
    wrapper.vm.onlyRegionalDex = false
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.currentPage).toBe(1)

    wrapper.vm.currentPage = 2
    wrapper.vm.sortBy = 'speed'
    await wrapper.vm.$nextTick()
    expect(wrapper.vm.currentPage).toBe(1)
  })
})
