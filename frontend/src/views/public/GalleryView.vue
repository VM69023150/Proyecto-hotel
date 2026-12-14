<script setup>
import { ref, onMounted } from "vue";
import { fetchGallery } from "@/services/galleryService";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const images = ref([]);
const isLoading = ref(true);
const errorMessage = ref("");
const activeImage = ref(null);

const getImageUrl = (path) => {
  if (!path) return "";
  if (path.startsWith("http")) return path;
  return `${backendUrl}${path}`;
};

const loadGallery = async () => {
  isLoading.value = true;
  errorMessage.value = "";
  try {
    images.value = await fetchGallery();
  } catch (error) {
    console.error("Error al cargar galería:", error);
    errorMessage.value =
      error.response?.data?.detail ||
      "No se pudo cargar la galería de imágenes. Verifica que el backend esté activo.";
  } finally {
    isLoading.value = false;
  }
};

onMounted(loadGallery);
</script>

<template>
  <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <!-- Encabezado -->
    <div class="mb-8">
      <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
        Espacios e instalaciones
      </span>
      <h1 class="text-3xl font-bold text-slate-900 mt-1">
        Galería del Hotel
      </h1>
      <p class="text-sm text-slate-500 mt-1">
        Conoce nuestras instalaciones, zonas comunes y ambientes pensados para tu descanso.
      </p>
    </div>

    <!-- Cargando -->
    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
      <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
      <p class="text-sm font-medium">Cargando galería...</p>
    </div>

    <!-- Error -->
    <div
      v-else-if="errorMessage"
      class="rounded-2xl bg-red-50 border border-red-200 p-8 text-center text-red-700"
    >
      <i class="fa-solid fa-triangle-exclamation text-2xl mb-2"></i>
      <p class="font-medium">{{ errorMessage }}</p>
      <button
        type="button"
        @click="loadGallery"
        class="mt-4 inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 transition-colors"
      >
        <i class="fa-solid fa-rotate-right"></i>
        <span>Reintentar</span>
      </button>
    </div>

    <!-- Vacío -->
    <div
      v-else-if="images.length === 0"
      class="rounded-2xl bg-white border border-slate-200 p-12 text-center shadow-sm"
    >
      <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
        <i class="fa-solid fa-images"></i>
      </div>
      <h3 class="text-lg font-semibold text-slate-800">Aún no hay imágenes en la galería</h3>
      <p class="text-sm text-slate-500 mt-1">
        Pronto compartiremos fotografías de nuestras instalaciones.
      </p>
    </div>

    <!-- Grid -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
      <figure
        v-for="img in images"
        :key="img.id"
        @click="activeImage = img"
        class="group cursor-pointer overflow-hidden rounded-2xl bg-white border border-slate-200 shadow-sm hover:shadow-lg transition-all"
      >
        <div class="aspect-[4/3] bg-slate-100 overflow-hidden">
          <img
            :src="getImageUrl(img.url)"
            :alt="img.title || 'Imagen de galería'"
            class="h-full w-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
        </div>
        <figcaption class="px-4 py-3 flex items-center justify-between gap-2">
          <span class="text-sm font-medium text-slate-800 truncate">
            {{ img.title || "Instalaciones del hotel" }}
          </span>
          <i class="fa-solid fa-expand text-xs text-slate-400 group-hover:text-sky-600 transition-colors"></i>
        </figcaption>
      </figure>
    </div>

    <!-- Modal / Lightbox -->
    <div
      v-if="activeImage"
      @click.self="activeImage = null"
      class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/80 p-4"
    >
      <div class="relative max-w-4xl w-full rounded-2xl bg-white overflow-hidden shadow-2xl">
        <button
          type="button"
          @click="activeImage = null"
          class="absolute top-3 right-3 z-10 flex h-9 w-9 items-center justify-center rounded-full bg-slate-900/70 text-white hover:bg-slate-900 transition-colors"
          aria-label="Cerrar imagen"
        >
          <i class="fa-solid fa-xmark"></i>
        </button>
        <img
          :src="getImageUrl(activeImage.url)"
          :alt="activeImage.title || 'Imagen ampliada'"
          class="w-full max-h-[75vh] object-contain bg-slate-950"
        />
        <div class="px-5 py-3 bg-white border-t border-slate-100">
          <p class="text-sm font-semibold text-slate-800">
            {{ activeImage.title || "Instalaciones del hotel" }}
          </p>
        </div>
      </div>
    </div>
  </section>
</template>
