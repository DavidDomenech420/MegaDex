export type LocaleCode = 'es' | 'en'
export type LocalizedMap = Record<string, string>


export interface TypeRead {
    id: number
    slug: string
    names: LocalizedMap
}

export interface TypeChartResponse {
    types: TypeRead[]
    matrix: Record<string, Record<string, number>>
}

export interface PokemonListItem {
    id: number
    species_id: number
    slug: string
    names: LocalizedMap
    regional_dex_number: number | null
    sprite_url: string | null
    types: TypeRead[]
    stats: PokemonStatsRead
}

export interface PaginatedPokemonResponse {
    total: number
    limit: number
    offset: number
    items: PokemonListItem[]
}

export interface PokemonStatsRead{
    hp: number
    attack: number
    defense: number
    special_attack: number
    special_defense: number
    speed: number
}

export interface EvolutionStepRead {
    from_species_id: number
    from_slug: string
    from_names: LocalizedMap
    to_species_id: number
    to_slug: string
    to_names: LocalizedMap
    trigger: string
    conditions: Record<string, unknown>
}

export interface TypeEffectivenessItem {
    type: TypeRead
    multiplier: number
}

export interface PokemonAbilityItem {
    id: number
    slug: string
    names: LocalizedMap
    slot: number
    is_hidden: boolean  
}

export interface PokemonDetailResponse {
    id: number
    species_id: number
    slug: string
    names: LocalizedMap
    is_legendary: boolean
    is_mythical: boolean
    height: number
    weight: number
    regional_dex_number: number | null
    abilities: PokemonAbilityItem[]
    flavor_text: LocalizedMap | null
    sprites: Record<string, string | null> | null
    types: TypeRead[]
    stats: PokemonStatsRead
    defensive_matchups: TypeEffectivenessItem[]
    evolutions: EvolutionStepRead[]
}

export interface PokemonListParams {
    search?: string
    type?: string
    only_reg_dex?: boolean
    limit?: number
    offset?: number
}

export interface PokemonMoveItem {
    id: number
    slug: string
    names: LocalizedMap
    type: TypeRead
    damage_class: DamageClass
    level_learned_at: number
    machine_number: string | null
}

export interface PokemonMovesResponse {
    'level-up': PokemonMoveItem[]
    machine: PokemonMoveItem[]
    tutor: PokemonMoveItem[]
    egg: PokemonMoveItem[]
}