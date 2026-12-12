import { computed, ref, toValue } from 'vue'

Object.assign(globalThis, {
  ref,
  computed,
  toValue,
  useRoute: () => ({ fullPath: '/', params: {} }),
  useRuntimeConfig: () => ({ public: { apiBase: 'http://test/api/v1' } }),
  useAsyncData: async (_key: string, handler: () => unknown) => ({ data: ref(await handler()) }),
  useFetch: () => ({
    data: ref(null),
    pending: ref(false),
    error: ref(null),
  }),
})
