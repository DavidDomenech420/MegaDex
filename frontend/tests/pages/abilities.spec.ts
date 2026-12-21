import { beforeEach, describe, expect, it, vi } from 'vitest'
import { flushPromises } from '@vue/test-utils'
import { mockNuxtImport, mountSuspended } from '@nuxt/test-utils/runtime'
import { ref, toValue, type MaybeRefOrGetter } from 'vue'
import type { AbilityListItem, AbilityListParams } from '../../app/types/abilities'

const abilitiesData = ref({
  total: 3,
  limit: 12,
  offset: 0,
  items: [] as AbilityListItem[],
})
const abilityListParams = vi.fn()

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
    useAbilitiesList: (params: unknown) => {
      abilityListParams(params)
      return {
        data: abilitiesData,
        pending: ref(false),
        error: ref(null),
      }
    },
  })
})

import AbilitiesPage from '../../app/pages/[game]/abilities.vue'

const bulbasaur = {
  id: 1,
  slug: 'bulbasaur',
  names: { es: 'Bulbasaur', en: 'Bulbasaur' },
  sprite_url: '/sprites/bulbasaur.png',
  slot: 1,
}

const abilityFixtures: AbilityListItem[] = [
  {
    id: 65,
    slug: 'overgrow',
    names: { es: 'Espesura', en: 'Overgrow' },
    effect_entries: null,
    flavor_text: { es: 'Potencia los movimientos planta.', en: 'Boosts Grass moves.' },
    regular_pokemon: [bulbasaur],
    hidden_pokemon: [],
  },
  {
    id: 34,
    slug: 'chlorophyll',
    names: { es: 'Clorofila', en: 'Chlorophyll' },
    effect_entries: { es: 'Aumenta la velocidad con sol.', en: 'Boosts speed in sunlight.' },
    flavor_text: null,
    regular_pokemon: [],
    hidden_pokemon: [{ ...bulbasaur, slot: 3 }],
  },
  {
    id: 26,
    slug: 'empty-ability',
    names: { es: 'Sin Pokémon', en: 'No Pokémon' },
    effect_entries: null,
    flavor_text: null,
    regular_pokemon: [],
    hidden_pokemon: [],
  },
]

const stubs = {
  NuxtLink: {
    props: ['to'],
    template: '<a :href="to"><slot /></a>',
  },
}

async function mountAbilitiesPage() {
  const wrapper = await mountSuspended(AbilitiesPage, {
    route: '/esmeralda/abilities',
    global: { stubs },
  })
  await flushPromises()
  return wrapper
}

describe('abilities list page', () => {
  beforeEach(() => {
    abilitiesData.value = {
      total: 25,
      limit: 12,
      offset: 0,
      items: abilityFixtures,
    }
    abilityListParams.mockReset()
  })

  it('expands regular Pokémon and links to their Pokédex details', async () => {
    const wrapper = await mountAbilitiesPage()
    const overgrowButton = wrapper.findAll('button').find((button) =>
      button.text().includes('Overgrow'),
    )
    expect(overgrowButton).toBeDefined()

    await overgrowButton!.trigger('click')

    expect(wrapper.text()).toContain('Boosts Grass moves.')
    expect(wrapper.text()).toContain('Slot 1')
    expect(wrapper.find('a[href="/esmeralda/pokemon/bulbasaur"]').exists()).toBe(true)
    expect(wrapper.text()).not.toContain('Hidden ability')
  })

  it('shows hidden Pokémon, slot number, and an empty-group message', async () => {
    const wrapper = await mountAbilitiesPage()
    const chlorophyllButton = wrapper.findAll('button').find((button) =>
      button.text().includes('Chlorophyll'),
    )
    await chlorophyllButton!.trigger('click')
    expect(wrapper.text()).toContain('Hidden ability')
    expect(wrapper.text()).toContain('Slot 3')

    const emptyAbilityButton = wrapper.findAll('button').find((button) =>
      button.text().includes('No Pokémon'),
    )
    await emptyAbilityButton!.trigger('click')
    expect(wrapper.text()).toContain('No Pokémon in this game have this ability.')
  })

  it('sends the search term and resets pagination when search changes', async () => {
    const wrapper = await mountAbilitiesPage()
    const params = abilityListParams.mock.calls[0][0] as MaybeRefOrGetter<AbilityListParams>
    const nextButton = wrapper.findAll('button').find((button) => button.text().includes('Next'))
    await nextButton!.trigger('click')
    await wrapper.vm.$nextTick()
    expect(toValue(params).offset).toBe(12)

    const searchInput = wrapper.get('input[type="search"]')
    await searchInput.setValue('over')
    await wrapper.vm.$nextTick()
    expect(toValue(params).offset).toBe(0)
    await new Promise((resolve) => setTimeout(resolve, 320))

    expect(wrapper.text()).toContain('Clear search')
    expect(toValue(params).search).toBe('over')
  })
})
