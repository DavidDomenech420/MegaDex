import { beforeEach, describe, expect, it } from 'vitest'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { ref } from 'vue'
import type { MoveDetailResponse } from '../../app/types/move'

const moveData = ref<MoveDetailResponse | null>(null)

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
    useMoveDetail: () => ({
      data: moveData,
      pending: ref(false),
      error: ref(null),
    }),
  })
})

import MovementDetailPage from '../../app/pages/[game]/movements/[slug].vue'

const baseMove: MoveDetailResponse = {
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
  effect_entries: { en: 'Deals damage to all adjacent Pokémon.' },
  machine: { machine_number: 'TM26', is_hm: false },
  learners: {
    'level-up': [],
    machine: [],
    tutor: [],
    egg: [],
  },
}

const stubs = {
  NuxtLink: {
    props: ['to'],
    template: '<a :href="to"><slot /></a>',
  },
  TypeBadge: true,
}

describe('movement detail page', () => {
  beforeEach(() => {
    moveData.value = null
  })

  it('displays the machine number for a TM move', async () => {
    moveData.value = { ...baseMove }
    const wrapper = await mountSuspended(MovementDetailPage, {
      route: '/esmeralda/movements/earthquake',
      global: { stubs },
    })

    expect(wrapper.text()).toContain('TM26')
    expect(wrapper.text()).toContain('TM move')
  })

  it('does not render a machine block for a move without a machine', async () => {
    moveData.value = {
      ...baseMove,
      id: 71,
      slug: 'absorb',
      names: { es: 'Absorber', en: 'Absorb' },
      machine: null,
    }
    const wrapper = await mountSuspended(MovementDetailPage, {
      route: '/esmeralda/movements/absorb',
      global: { stubs },
    })

    expect(wrapper.text()).toContain('Absorb')
    expect(wrapper.text()).not.toContain('TM26')
    expect(wrapper.text()).not.toContain('TM move')
  })
})
