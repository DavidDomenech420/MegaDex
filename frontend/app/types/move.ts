export type DamageClass = 'physical' | 'special' | 'status'

export interface MoveListItem {
    id: number
    slug: string
    names: LocalizedMap
    type: TypeRead
    damage_class: DamageClass
    power: number | null
    accuracy: number | null
    pp: number | null
    priority: number
}

export interface PaginatedMoveResponse {
    total: number
    limit: number
    offset: number
    items: MoveListItem[]
}

export interface MachineInfoRead {
    machine_number: string
    is_hm: boolean
}

export interface MoveLearnerItem {
    id: number
    slug: string
    names: LocalizedMap
    sprite_url: string | null
    level_learned_at: number
}

export interface MoveDetailResponse {
    id: number
    slug: string
    names: LocalizedMap
    type: TypeRead
    damage_class: DamageClass
    power: number | null
    accuracy: number | null
    pp: number | null
    priority: number
    effect_entries: LocalizedMap | null
    machine: MachineInfoRead | null
    learners: Record<string, MoveLearnerItem[]>
}

export interface MoveListParams {
    search?: string
    type?: string
    damage_class?: string
    limit?: number
    offset?: number
}