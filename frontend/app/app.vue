<script setup lang="ts">
const gameStore = useGameContextStore()
const { usePokemonsList } = useMegaDexApi()

const params = ref({
  only_reg_dex: true,
  limit: 10,
  offset: 0,
})

const { data, pending, error } = await usePokemonsList(params)
</script>

<template>
  <main class="min-h-screen bg-[#182039] text-white p-8 font-sans">
    <h1 class="text-2xl font-bold text-[#FFD700] mb-4">
      Smoke Test — {{ gameStore.currentGameSlug }}
    </h1>

    <p v-if="pending">Cargando desde FastAPI...</p>
    <pre v-else-if="error" class="text-[#FF4D4D]">{{ error }}</pre>

    <div v-else-if="data">
      <p class="mb-4 text-sm text-slate-300">
        Total en Dex de Hoenn: <strong>{{ data.total }}</strong>
      </p>
      <ul class="space-y-2">
        <li
          v-for="poke in data.items"
          :key="poke.id"
          class="flex items-center gap-3 bg-[#253259] p-3 rounded-lg"
        >
          <img
            v-if="poke.sprite_url"
            :src="poke.sprite_url"
            :alt="poke.slug"
            class="w-12 h-12 [image-rendering:pixelated]"
          />
          <span>#{{ poke.regional_dex_number }} — {{ gameStore.localize(poke.names, 'es') }}</span>
        </li>
      </ul>
    </div>
  </main>
</template>