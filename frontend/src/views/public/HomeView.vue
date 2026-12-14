<script setup>
import { ref, onMounted } from "vue";
import { fetchConfig } from "@/services/configService";
import { fetchRooms } from "@/services/roomService";
import { fetchGallery } from "@/services/galleryService";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const site = ref({});
const featuredRooms = ref([]);
const galleryPreview = ref([]);
const isLoading = ref(true);

const getImageUrl = (path) => {
  if (!path) return "";
  if (path.startsWith("http")) return path;
  return `${backendUrl}${path}`;
};

const formatCurrency = (value) => {
  return new Intl.NumberFormat("es-CO", {
    style: "currency",
    currency: "COP",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));
};

onMounted(async () => {
  isLoading.value = true;
  try {
    const [configRes, roomsRes, galleryRes] = await Promise.allSettled([
      fetchConfig(),
      fetchRooms(),
      fetchGallery(),
    ]);

    if (configRes.status === "fulfilled" && configRes.value) {
      site.value = configRes.value;
    }
    if (roomsRes.status === "fulfilled" && Array.isArray(roomsRes.value)) {
      featuredRooms.value = roomsRes.value.slice(0, 6);
    }
    if (galleryRes.status === "fulfilled" && Array.isArray(galleryRes.value)) {
      galleryPreview.value = galleryRes.value.slice(0, 4);
    }
  } finally {
    isLoading.value = false;
  }
});
</script>

<template>
  <div>
    <!-- Hero -->
    <section class="bg-slate-900 text-white">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 sm:py-24">
        <div class="max-w-2xl">
          <span class="inline-flex items-center gap-2 rounded-full bg-sky-500/15 border border-sky-400/30 px-3.5 py-1 text-xs font-semibold text-sky-300">
            <i class="fa-solid fa-hotel"></i>
            <span>Bienvenido a {{ site.hotel_name || "nuestro hotel" }}</span>
          </span>
          <h1 class="mt-4 text-3xl sm:text-5xl font-bold tracking-tight leading-tight">
            Descanso, naturaleza y confort en un solo lugar
          </h1>
          <p class="mt-4 text-base text-slate-300 leading-relaxed">
            Explora nuestras habitaciones disponibles y conoce los espacios diseñados para que disfrutes una estadía inolvidable.
          </p>
          <div class="mt-8 flex flex-wrap gap-3">
            <router-link
              to="/rooms"
              class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-sky-500 transition-colors"
            >
              <i class="fa-solid fa-bed"></i>
              <span>Ver habitaciones</span>
            </router-link>
            <router-link
              to="/gallery"
              class="inline-flex items-center gap-2 rounded-lg border border-slate-600 px-5 py-3 text-sm font-semibold text-slate-200 hover:bg-slate-800 hover:text-white transition-colors"
            >
              <i class="fa-solid fa-images"></i>
              <span>Explorar galería</span>
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Habitaciones destacadas -->
    <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14">
      <div class="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-3 mb-8">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
            Selección destacada
          </span>
          <h2 class="text-2xl sm:text-3xl font-bold text-slate-900 mt-1">
            Habitaciones disponibles
          </h2>
        </div>
        <router-link
          to="/rooms"
          class="inline-flex items-center gap-2 text-sm font-semibold text-sky-600 hover:text-sky-700"
        >
          <span>Ver todas las habitaciones</span>
          <i class="fa-solid fa-arrow-right text-xs"></i>
        </router-link>
      </div>

      <div v-if="isLoading" class="flex justify-center py-12 text-slate-500">
        <i class="fa-solid fa-circle-notch fa-spin text-2xl text-sky-600"></i>
      </div>

      <div
        v-else-if="featuredRooms.length === 0"
        class="rounded-2xl bg-white border border-slate-200 p-10 text-center text-slate-500"
      >
        No hay habitaciones registradas por el momento.
      </div>

      <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        <article
          v-for="room in featuredRooms"
          :key="room.id"
          class="group flex flex-col overflow-hidden rounded-2xl bg-white border border-slate-200 shadow-sm hover:shadow-lg transition-shadow"
        >
          <div class="relative aspect-[16/10] bg-slate-100 overflow-hidden">
            <img
              v-if="room.images && room.images.length > 0"
              :src="getImageUrl(room.images[0])"
              :alt="`Habitación ${room.room_number}`"
              class="h-full w-full object-cover group-hover:scale-105 transition-transform duration-300"
            />
            <div v-else class="h-full w-full flex items-center justify-center text-slate-400 text-3xl">
              <i class="fa-solid fa-bed"></i>
            </div>
            <span class="absolute top-3 left-3 rounded-full bg-slate-900/80 px-3 py-1 text-xs font-semibold text-white">
              {{ room.type }}
            </span>
          </div>

          <div class="flex flex-1 flex-col p-5">
            <div class="flex items-center justify-between gap-2 mb-1.5">
              <h3 class="text-lg font-bold text-slate-900">
                Habitación #{{ room.room_number }}
              </h3>
              <span class="text-xs text-slate-500">
                <i class="fa-solid fa-user-group text-sky-600 mr-1"></i>
                {{ room.capacity }}
              </span>
            </div>
            <p class="text-sm text-slate-600 line-clamp-2 mb-4">
              {{ room.description || "Habitación equipada para tu comodidad." }}
            </p>
            <div class="mt-auto pt-3 border-t border-slate-100 flex items-center justify-between">
              <div>
                <span class="text-base font-bold text-slate-900">
                  {{ formatCurrency(room.price_per_night) }}
                </span>
                <span class="text-xs text-slate-400"> / noche</span>
              </div>
              <router-link
                :to="`/rooms/${room.id}`"
                class="text-sm font-semibold text-sky-600 hover:text-sky-700 inline-flex items-center gap-1"
              >
                <span>Detalles</span>
                <i class="fa-solid fa-chevron-right text-[10px]"></i>
              </router-link>
            </div>
          </div>
        </article>
      </div>
    </section>

    <!-- Vista previa de Galería -->
    <section
      v-if="galleryPreview.length > 0"
      class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-10"
    >
      <div class="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-3 mb-6">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
            Galería
          </span>
          <h2 class="text-2xl sm:text-3xl font-bold text-slate-900 mt-1">
            Conoce nuestras instalaciones
          </h2>
        </div>
        <router-link
          to="/gallery"
          class="inline-flex items-center gap-2 text-sm font-semibold text-sky-600 hover:text-sky-700"
        >
          <span>Ver galería completa</span>
          <i class="fa-solid fa-arrow-right text-xs"></i>
        </router-link>
      </div>

      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <router-link
          v-for="img in galleryPreview"
          :key="img.id"
          to="/gallery"
          class="group relative aspect-[4/3] overflow-hidden rounded-2xl bg-slate-100 border border-slate-200 shadow-sm"
        >
          <img
            :src="getImageUrl(img.url)"
            :alt="img.title || 'Galería'"
            class="h-full w-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
          <div class="absolute inset-x-0 bottom-0 bg-gradient-to-t from-slate-900/75 to-transparent p-3">
            <p class="text-xs font-medium text-white truncate">
              {{ img.title || "Instalaciones" }}
            </p>
          </div>
        </router-link>
      </div>
    </section>
  </div>
</template>
