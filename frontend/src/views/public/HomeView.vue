<script setup>
import { ref, onMounted } from "vue";
import { fetchConfig } from "@/services/configService";
import { fetchRooms } from "@/services/roomService";
import { fetchGallery } from "@/services/galleryService";
import { getAmenityIcon } from "@/utils/amenityIcons";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const site = ref({});
const featuredRooms = ref([]);
const galleryPreview = ref([]);
const isLoading = ref(true);
const roomsCarouselRef = ref(null);
const galleryCarouselRef = ref(null);

const scrollRooms = (direction) => {
  const container = roomsCarouselRef.value;
  if (!container) return;
  const amount = Math.min(container.clientWidth * 0.85, 360);
  container.scrollBy({ left: direction * amount, behavior: "smooth" });
};

const scrollGallery = (direction) => {
  const container = galleryCarouselRef.value;
  if (!container) return;
  const amount = Math.min(container.clientWidth * 0.85, 360);
  container.scrollBy({ left: direction * amount, behavior: "smooth" });
};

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

const statusConfig = (status) => {
  switch (status) {
    case "disponible":
      return {
        label: "Disponible",
        badge: "bg-emerald-100 text-emerald-800 border-emerald-200",
        dot: "bg-emerald-500",
      };
    case "ocupada":
      return {
        label: "Ocupada",
        badge: "bg-amber-100 text-amber-800 border-amber-200",
        dot: "bg-amber-500",
      };
    case "mantenimiento":
      return {
        label: "Mantenimiento",
        badge: "bg-rose-100 text-rose-800 border-rose-200",
        dot: "bg-rose-500",
      };
    default:
      return {
        label: status || "Sin estado",
        badge: "bg-slate-100 text-slate-700 border-slate-200",
        dot: "bg-slate-400",
      };
  }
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
      featuredRooms.value = roomsRes.value;
    }
    if (galleryRes.status === "fulfilled" && Array.isArray(galleryRes.value)) {
      galleryPreview.value = galleryRes.value;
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
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-20">
        <div class="max-w-2xl">
          <span class="inline-flex items-center gap-2 rounded-full bg-sky-500/15 border border-sky-400/30 px-3.5 py-1 text-xs font-semibold text-sky-300">
            <i class="fa-solid fa-hotel"></i>
            <span>Bienvenido a {{ site.hotel_name || "nuestro hotel" }}</span>
          </span>
          <h1 class="mt-4 text-3xl sm:text-5xl font-bold tracking-tight leading-tight">
            Descanso, naturaleza y confort en un solo lugar
          </h1>
          <p class="mt-4 text-base text-slate-300 leading-relaxed">
            Explora nuestras habitaciones disponibles y reserva en segundos el espacio ideal para tu próxima estadía.
          </p>
          <div class="mt-8 flex flex-wrap gap-3">
            <router-link
              to="/rooms"
              class="inline-flex items-center gap-2 rounded-xl bg-sky-600 px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-sky-500 transition-colors"
            >
              <i class="fa-solid fa-bed"></i>
              <span>Explorar habitaciones</span>
            </router-link>
            <router-link
              to="/gallery"
              class="inline-flex items-center gap-2 rounded-xl border border-slate-600 px-5 py-3 text-sm font-semibold text-slate-200 hover:bg-slate-800 hover:text-white transition-colors"
            >
              <i class="fa-solid fa-images"></i>
              <span>Ver galería</span>
            </router-link>
          </div>
        </div>
      </div>
    </section>

    <!-- Habitaciones destacadas (carrusel horizontal) -->
    <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-14">
      <div class="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-3 mb-5">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
            Selección destacada
          </span>
          <h2 class="text-2xl sm:text-3xl font-bold text-slate-900 mt-1">
            Habitaciones disponibles
          </h2>
        </div>

        <div class="flex items-center justify-between sm:justify-end gap-3">
          <div v-if="featuredRooms.length > 1" class="hidden sm:flex items-center gap-1.5">
            <button
              type="button"
              @click="scrollRooms(-1)"
              class="inline-flex h-9 w-9 items-center justify-center rounded-full border border-slate-300 bg-white text-slate-700 hover:bg-sky-600 hover:border-sky-600 hover:text-white transition-colors shadow-2xs"
              aria-label="Anterior habitación"
            >
              <i class="fa-solid fa-chevron-left text-xs"></i>
            </button>
            <button
              type="button"
              @click="scrollRooms(1)"
              class="inline-flex h-9 w-9 items-center justify-center rounded-full border border-slate-300 bg-white text-slate-700 hover:bg-sky-600 hover:border-sky-600 hover:text-white transition-colors shadow-2xs"
              aria-label="Siguiente habitación"
            >
              <i class="fa-solid fa-chevron-right text-xs"></i>
            </button>
          </div>
          <span class="sm:hidden text-xs text-slate-400 inline-flex items-center gap-1">
            <i class="fa-solid fa-arrows-left-right text-[10px]"></i>
            <span>Desliza para ver más</span>
          </span>
          <router-link
            to="/rooms"
            class="inline-flex items-center gap-2 text-sm font-semibold text-sky-600 hover:text-sky-700 whitespace-nowrap"
          >
            <span>Ver todas</span>
            <i class="fa-solid fa-arrow-right text-xs"></i>
          </router-link>
        </div>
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

      <div
        v-else
        ref="roomsCarouselRef"
        class="flex gap-4 sm:gap-5 overflow-x-auto snap-x snap-mandatory scroll-smooth pb-4 -mx-4 px-4 sm:mx-0 sm:px-0"
      >
        <article
          v-for="room in featuredRooms"
          :key="room.id"
          class="group shrink-0 snap-start w-[82vw] max-w-[310px] sm:w-[320px] lg:w-[340px] flex flex-col overflow-hidden rounded-2xl bg-white border border-slate-200 shadow-sm hover:shadow-xl hover:border-sky-200 transition-all duration-200"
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
            <span class="absolute top-3 left-3 rounded-full bg-slate-900/85 px-3 py-1 text-xs font-semibold text-white">
              Hab. #{{ room.room_number }} · {{ room.type }}
            </span>
            <span
              class="absolute top-3 right-3 inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold"
              :class="statusConfig(room.status).badge"
            >
              <span class="h-1.5 w-1.5 rounded-full" :class="statusConfig(room.status).dot"></span>
              <span>{{ statusConfig(room.status).label }}</span>
            </span>
          </div>

          <div class="flex flex-1 flex-col p-4 sm:p-5">
            <div class="flex items-start justify-between gap-2 mb-2">
              <h3 class="text-lg font-bold text-slate-900">
                {{ room.type }} <span class="text-slate-400 font-semibold">#{{ room.room_number }}</span>
              </h3>
              <span class="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700 shrink-0">
                <i class="fa-solid fa-user-group text-sky-600"></i>
                <span>{{ room.capacity }} {{ room.capacity === 1 ? "persona" : "personas" }}</span>
              </span>
            </div>

            <p class="text-sm text-slate-600 line-clamp-2 mb-4">
              {{ room.description || "Habitación equipada para tu comodidad." }}
            </p>

            <!-- Amenidades clave con íconos -->
            <div
              v-if="room.amenities && room.amenities.length > 0"
              class="flex flex-wrap gap-1.5 mb-5"
            >
              <span
                v-for="(amenity, idx) in room.amenities.slice(0, 4)"
                :key="idx"
                class="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-100 px-2.5 py-1 text-xs font-medium text-sky-800"
              >
                <i :class="getAmenityIcon(amenity)" class="text-[11px] text-sky-600"></i>
                <span>{{ amenity }}</span>
              </span>
            </div>

            <div class="mt-auto pt-4 border-t border-slate-100 space-y-3.5">
              <div>
                <span class="text-xs uppercase tracking-wide text-slate-400 font-semibold block">
                  Tarifa por noche
                </span>
                <span class="text-2xl font-extrabold text-slate-900 tracking-tight">
                  {{ formatCurrency(room.price_per_night) }}
                </span>
              </div>

              <div class="grid grid-cols-2 gap-2">
                <router-link
                  :to="`/rooms/${room.id}`"
                  class="inline-flex items-center justify-center gap-1.5 rounded-xl border border-slate-300 bg-white px-2.5 sm:px-3 py-2 text-xs sm:text-sm font-semibold text-slate-700 hover:bg-slate-50 hover:border-slate-400 transition-colors whitespace-nowrap"
                >
                  <i class="fa-regular fa-eye text-xs"></i>
                  <span>Ver detalles</span>
                </router-link>
                <router-link
                  :to="`/rooms/${room.id}#reservar`"
                  class="inline-flex items-center justify-center gap-1.5 rounded-xl bg-sky-600 px-2.5 sm:px-3 py-2 text-xs sm:text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors whitespace-nowrap"
                >
                  <i class="fa-solid fa-calendar-check text-xs"></i>
                  <span>Reservar ahora</span>
                </router-link>
              </div>
            </div>
          </div>
        </article>
      </div>
    </section>

    <!-- Vista previa de Galería (carrusel horizontal) -->
    <section
      v-if="galleryPreview.length > 0"
      class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-10"
    >
      <div class="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-3 mb-5">
        <div>
          <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
            Galería
          </span>
          <h2 class="text-2xl sm:text-3xl font-bold text-slate-900 mt-1">
            Conoce nuestras instalaciones
          </h2>
        </div>

        <div class="flex items-center justify-between sm:justify-end gap-3">
          <div v-if="galleryPreview.length > 1" class="hidden sm:flex items-center gap-1.5">
            <button
              type="button"
              @click="scrollGallery(-1)"
              class="inline-flex h-9 w-9 items-center justify-center rounded-full border border-slate-300 bg-white text-slate-700 hover:bg-sky-600 hover:border-sky-600 hover:text-white transition-colors shadow-2xs"
              aria-label="Imagen anterior de galería"
            >
              <i class="fa-solid fa-chevron-left text-xs"></i>
            </button>
            <button
              type="button"
              @click="scrollGallery(1)"
              class="inline-flex h-9 w-9 items-center justify-center rounded-full border border-slate-300 bg-white text-slate-700 hover:bg-sky-600 hover:border-sky-600 hover:text-white transition-colors shadow-2xs"
              aria-label="Imagen siguiente de galería"
            >
              <i class="fa-solid fa-chevron-right text-xs"></i>
            </button>
          </div>
          <span class="sm:hidden text-xs text-slate-400 inline-flex items-center gap-1">
            <i class="fa-solid fa-arrows-left-right text-[10px]"></i>
            <span>Desliza para ver más</span>
          </span>
          <router-link
            to="/gallery"
            class="inline-flex items-center gap-2 text-sm font-semibold text-sky-600 hover:text-sky-700 whitespace-nowrap"
          >
            <span>Ver completa</span>
            <i class="fa-solid fa-arrow-right text-xs"></i>
          </router-link>
        </div>
      </div>

      <div
        ref="galleryCarouselRef"
        class="flex gap-4 sm:gap-5 overflow-x-auto snap-x snap-mandatory scroll-smooth pb-3 -mx-4 px-4 sm:mx-0 sm:px-0"
      >
        <router-link
          v-for="img in galleryPreview"
          :key="img.id"
          to="/gallery"
          class="group shrink-0 snap-start w-[80vw] max-w-[300px] sm:w-[320px] lg:w-[360px] relative aspect-[4/3] overflow-hidden rounded-2xl bg-slate-100 border border-slate-200 shadow-sm"
        >
          <img
            :src="getImageUrl(img.url)"
            :alt="img.title || 'Galería'"
            class="h-full w-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
          <div class="absolute inset-x-0 bottom-0 bg-gradient-to-t from-slate-900/75 to-transparent p-4">
            <p class="text-sm font-semibold text-white truncate">
              {{ img.title || "Instalaciones" }}
            </p>
          </div>
        </router-link>
      </div>
    </section>
  </div>
</template>
