
export interface GameRead {
    id: number
    slug: string
    names: LocalizedMap
    cover_url: string | null
    generation_id: number
    generation_names: LocalizedMap
}