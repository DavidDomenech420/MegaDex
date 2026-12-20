
export interface AbilityPokemonItem {
    id: number
    slug: string
    names: LocalizedMap
    sprite_url: string | null
    slot: number
}

export interface AbilityListItem {
    id: number
    slug: string
    names: LocalizedMap
    effect_entries: LocalizedMap | null
    flavor_text: LocalizedMap | null
    regular_pokemon: AbilityPokemonItem[]
    hidden_pokemon: AbilityPokemonItem[]
}

export interface PaginatedAbilityResponse {
    total: number
    limit: number
    offset: number
    items: AbilityListItem[]
}

export interface AbilityListParams {
    search?: string
    limit?: number
    offset?: number
}