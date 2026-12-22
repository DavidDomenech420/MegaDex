import { beforeEach, describe, expect, it } from 'vitest'
import { flushPromises } from '@vue/test-utils'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { ref } from 'vue'
import type { TypeChartResponse } from '../../app/types/pokemon'

const typeChartData = ref<TypeChartResponse | null>(null)

mockNuxtImport('useMegaDexApi', () => {
  return () => ({
    getGames: async () => [{
      id: 9,
      slug: 'esmeralda',
      names: { es: 'Esmeralda', en: 'Emerald' },
      cover_url: null,
      generation_id: 3,
      generation_names: { es: 'Generación III', en: 'Generation III' },
    }],
    useTypeChart: () => ({
      data: typeChartData,
      pending: ref(false),
      error: ref(null),
    }),
  })
})

import TypeChartPage from '../../app/pages/[game]/type-chart.vue'

const types: TypeChartResponse['types'] = [
  { id: 10, slug: 'fire', names: { es: 'Fuego', en: 'Fire' } },
  { id: 11, slug: 'water', names: { es: 'Agua', en: 'Water' } },
  { id: 12, slug: 'grass', names: { es: 'Planta', en: 'Grass' } },
]

const stubs = {
  TypeBadge: {
    props: ['type'],
    template: '<span>{{ type.names.en }}</span>',
  },
}

async function mountTypeChartPage() {
  const wrapper = await mountSuspended(TypeChartPage, {
    route: '/esmeralda/type-chart',
    global: { stubs },
  })
  await flushPromises()
  return wrapper
}

describe('type chart page', () => {
  beforeEach(() => {
    typeChartData.value = {
      types,
      matrix: {
        fire: { fire: 0.5, water: 0.5, grass: 2 },
        water: { fire: 2, water: 0.5, grass: 0.5 },
        grass: { fire: 0.5, water: 2, grass: 0.5 },
      },
    }
  })

  it('combines defensive multipliers for two selected types', async () => {
    const wrapper = await mountTypeChartPage()
    await wrapper.findAll('button').find((button) => button.text() === 'Fire')!.trigger('click')
    await wrapper.findAll('button').find((button) => button.text() === 'Grass')!.trigger('click')

    expect(wrapper.text()).toContain('Takes ×0.25')
    expect(wrapper.text()).toContain('Fire')
    expect(wrapper.text()).toContain('Takes ×1')
    expect(wrapper.text()).toContain('Water')
  })

  it('limits defense selection to two and keeps one type when switching to attack', async () => {
    const wrapper = await mountTypeChartPage()
    const buttons = wrapper.findAll('button')
    await buttons.find((button) => button.text() === 'Fire')!.trigger('click')
    await buttons.find((button) => button.text() === 'Water')!.trigger('click')
    await buttons.find((button) => button.text() === 'Grass')!.trigger('click')

    expect(wrapper.text()).toContain('You can select at most two defending types.')

    await wrapper.findAll('button').find((button) => button.text() === 'Attack')!.trigger('click')
    const selectedTypeButtons = wrapper.findAll('button[aria-pressed="true"]')
    expect(selectedTypeButtons).toHaveLength(1)
    expect(selectedTypeButtons[0]?.text()).toBe('Fire')
    expect(wrapper.text()).toContain('Deals ×2')
  })
})
