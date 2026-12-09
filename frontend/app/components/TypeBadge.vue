<script setup lang="ts">
    import type { TypeRead } from "~/types/pokemon"

    // Datos que recibimos del padre
    const props = defineProps<{
        type: TypeRead
    }>()

    // Traemos el idioma activo
    const { locale } = useI18n()
    const gameStore = useGameContextStore()

    // Diccionario que mapea cada slug con su clase de Tailwindcss
    const BADGE_COLORS: Record<string, string> = {
        normal: 'bg-[#9FA19F] text-white',
        fire: 'bg-[#E62829] text-white',
        water: 'bg-[#2980EF] text-white',
        electric: 'bg-[#FAC000] text-white',
        grass: 'bg-[#3FA129] text-white',
        ice: 'bg-[#3FD8FF] text-white',
        fighting: 'bg-[#FF8000] text-white',
        poison: 'bg-[#8F41CB] text-white',
        ground: 'bg-[#915121] text-white',
        flying: 'bg-[#81B9EF] text-white',
        psychic: 'bg-[#EF4179] text-white',
        bug: 'bg-[#91A119] text-white',
        rock: 'bg-[#AFA981] text-white',
        ghost: 'bg-[#704170] text-white',
        dragon: 'bg-[#5061E1] text-white',
        dark: 'bg-[#50413F] text-white',
        steel: 'bg-[#60A1B8] text-white',
        fairy: 'bg-[#EF71EF] text-white',
    }

    // Propiedades calculados, se actualizan solas si cambia el slug
    const badgeClasses = computed (() => {
        return BADGE_COLORS[props.type.slug] ?? 'bg-slate-700 text-white border-slate-500'
    })

    const displayName = computed(() => {
        return gameStore.localize(props.type.names, locale.value, props.type.slug)
    })
</script>

<template>
    <!-- :class permite inyectar clases dinámicas desde un computed -->
     <span
        class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider border shadow-sm"
        :class="badgeClasses"
     >
        {{ displayName }}
     </span>
</template>