import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises } from '@vue/test-utils'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { ref } from 'vue'
import type { MoveListItem } from '../../app/types/move'

const moveListData = ref({
  total: 1,
  limit: 12,
  offset: 0,
  items: [] as MoveListItem[],
})

mockNuxtImport('useMegaDexApi', () => {
  return () => ({
    getGames: async () => [{
      id: 9,
      slug: 'esmeralda',
      names: { es: 'Esmeralda', en: 'Emerald' },
      cover_url: null,
      generation_id: 3,
      generation_names: { es: 'Generacion III', en: 'Generation III' },
    }],
    useMovesList: () => ({
      data: moveListData,
      pending: ref(false),
      error: ref(null),
    }),
    useTypeList: () => ({
      data: ref([]),
      pending: ref(false),
      error: ref(null),
    }),
  })
})

import MovementsPage from '../../app/pages/[game]/movements/index.vue'

const earthquake: MoveListItem = {
  id: 89,
  slug: 'earthquake',
  names: { es: 'Terremoto', en: 'Earthquake' },
  type: {
    id: 5,
    slug: 'ground',
    names: { es: 'Tierra', en: 'Ground' },
  },
  damage_class: 'physical',
  power: 100,
  accuracy: 100,
  pp: 10,
  priority: 0,
}

describe('movements list route', () => {
  beforeEach(() => {
    moveListData.value = {
      total: 1,
      limit: 12,
      offset: 0,
      items: [earthquake],
    }
  })

  it('links each move card to its matching nested detail route', async () => {
    const wrapper = await mountSuspended(MovementsPage, {
      route: '/esmeralda/movements',
      global: {
        stubs: {
          NuxtLink: {
            props: ['to'],
            template: '<a :href="to"><slot /></a>',
          },
          TypeBadge: true,
        },
      },
    })
    await flushPromises()

    const moveLink = wrapper.get('a[href="/esmeralda/movements/earthquake"]')
    expect(moveLink.text()).toContain('Earthquake')
    expect(wrapper.html()).toContain('grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3')
  })
})
