<script setup>
import { ref, computed, watch, onMounted } from "vue";
import { fetchRooms } from "@/services/roomService";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const rooms = ref([]);
const isLoading = ref(true);
const errorMessage = ref("");
const searchQuery = ref("");
const selectedType = ref("");
const PAGE_SIZE = 6;
const visibleCount = ref(PAGE_SIZE);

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

const statusBadgeClass = (status) => {
  switch (status) {
    case "disponible":
      return "bg-emerald-100 text-emerald-700 border-emerald-200";
    case "ocupada":
      return "bg-amber-100 text-amber-700 border-amber-200";
    case "mantenimiento":
      return "bg-rose-100 text-rose-700 border-rose-200";
    default:
      return "bg-slate-100 text-slate-700 border-slate-200";
  }
};

const roomTypes = computed(() => {
  const unique = new Set(rooms.value.map((r) => r.type).filter(Boolean));
  return Array.from(unique);
});

const filteredRooms = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  return rooms.value.filter((room) => {
    const matchesType = !selectedType.value || room.type === selectedType.value;
    const matchesQuery =
      !q ||
      room.room_number?.toLowerCase().includes(q) ||
      room.type?.toLowerCase().includes(q) ||
      room.description?.toLowerCase().includes(q) ||
      (Array.isArray(room.amenities) &&
        room.amenities.some((a) => a.toLowerCase().includes(q)));
    return matchesType && matchesQuery;
  });
});

const visibleRooms = computed(() => filteredRooms.value.slice(0, visibleCount.value));
const hasMoreRooms = computed(() => visibleCount.value < filteredRooms.value.length);
const remainingRooms = computed(() => filteredRooms.value.length - visibleCount.value);

const loadMoreRooms = () => {
  visibleCount.value += PAGE_SIZE;
};

watch([searchQuery, selectedType], () => {
  visibleCount.value = PAGE_SIZE;
});

const loadRooms = async () => {
  isLoading.value = true;
  errorMessage.value = "";
  try {
    rooms.value = await fetchRooms();
  } catch (error) {
    console.error("Error al cargar habitaciones:", error);
    errorMessage.value =
      error.response?.data?.detail ||
      "No se pudieron cargar las habitaciones. Verifica que el backend esté activo.";
  } finally {
    isLoading.value = false;
  }
};

onMounted(loadRooms);
</script>

<template>
  <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <!-- Encabezado -->
    <div class="mb-8 flex flex-col md:flex-row md:items-end md:justify-between gap-4">
      <div>
        <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
          Alojamiento
        </span>
        <h1 class="text-3xl font-bold text-slate-900 mt-1">
          Nuestras Habitaciones
        </h1>
        <p class="text-sm text-slate-500 mt-1">
          Encuentra el espacio ideal para tu estadía con todas las comodidades.
        </p>
      </div>

      <!-- Filtros -->
      <div class="flex flex-col sm:flex-row gap-3 w-full md:w-auto">
        <div class="relative sm:w-64">
          <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Buscar habitación o amenidad..."
            class="w-full rounded-lg border border-slate-300 bg-white pl-10 pr-4 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
          />
        </div>
        <select
          v-model="selectedType"
          class="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-700 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 sm:w-48"
        >
          <option value="">Todos los tipos</option>
          <option v-for="type in roomTypes" :key="type" :value="type">
            {{ type }}
          </option>
        </select>
      </div>
    </div>

    <!-- Cargando -->
    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
      <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
      <p class="text-sm font-medium">Cargando habitaciones...</p>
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
        @click="loadRooms"
        class="mt-4 inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 transition-colors"
      >
        <i class="fa-solid fa-rotate-right"></i>
        <span>Reintentar</span>
      </button>
    </div>

    <!-- Vacío -->
    <div
      v-else-if="filteredRooms.length === 0"
      class="rounded-2xl bg-white border border-slate-200 p-12 text-center shadow-sm"
    >
      <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
        <i class="fa-solid fa-door-closed"></i>
      </div>
      <h3 class="text-lg font-semibold text-slate-800">No se encontraron habitaciones</h3>
      <p class="text-sm text-slate-500 mt-1">
        Prueba ajustando los filtros de búsqueda.
      </p>
    </div>

    <!-- Grid de habitaciones -->
    <div v-else>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        <article
          v-for="room in visibleRooms"
          :key="room.id"
          class="group flex flex-col overflow-hidden rounded-2xl bg-white border border-slate-200 shadow-sm hover:shadow-lg transition-shadow"
        >
        <!-- Imagen -->
        <div class="relative aspect-[16/10] bg-slate-100 overflow-hidden">
          <img
            v-if="room.images && room.images.length > 0"
            :src="getImageUrl(room.images[0])"
            :alt="`Habitación ${room.room_number} - ${room.type}`"
            class="h-full w-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
          <div
            v-else
            class="h-full w-full flex items-center justify-center text-slate-400 text-3xl"
          >
            <i class="fa-solid fa-bed"></i>
          </div>

          <span
            class="absolute top-3 left-3 inline-flex items-center rounded-full bg-slate-900/80 backdrop-blur-xs px-3 py-1 text-xs font-semibold text-white"
          >
            #{{ room.room_number }} · {{ room.type }}
          </span>
          <span
            class="absolute top-3 right-3 inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
            :class="statusBadgeClass(room.status)"
          >
            {{ room.status }}
          </span>
        </div>

        <!-- Contenido -->
        <div class="flex flex-1 flex-col p-5">
          <div class="flex items-center justify-between gap-2 mb-2">
            <h2 class="text-lg font-bold text-slate-900">
              {{ room.type }} {{ room.room_number }}
            </h2>
            <span class="text-xs text-slate-500 inline-flex items-center gap-1 shrink-0">
              <i class="fa-solid fa-user-group text-sky-600"></i>
              {{ room.capacity }} {{ room.capacity === 1 ? "persona" : "personas" }}
            </span>
          </div>

          <p class="text-sm text-slate-600 line-clamp-2 mb-4">
            {{ room.description || "Habitación confortable equipada para tu descanso." }}
          </p>

          <!-- Amenidades -->
          <div
            v-if="room.amenities && room.amenities.length > 0"
            class="flex flex-wrap gap-1.5 mb-5"
          >
            <span
              v-for="(amenity, idx) in room.amenities.slice(0, 4)"
              :key="idx"
              class="rounded-full bg-sky-50 border border-sky-100 px-2.5 py-0.5 text-xs font-medium text-sky-700"
            >
              {{ amenity }}
            </span>
            <span
              v-if="room.amenities.length > 4"
              class="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-600"
            >
              +{{ room.amenities.length - 4 }}
            </span>
          </div>

          <!-- Precio + CTA -->
          <div class="mt-auto pt-4 border-t border-slate-100 flex items-center justify-between gap-3">
            <div>
              <p class="text-lg font-bold text-slate-900">
                {{ formatCurrency(room.price_per_night) }}
              </p>
              <span class="text-xs text-slate-400">por noche</span>
            </div>

            <router-link
              :to="`/rooms/${room.id}`"
              class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 transition-colors"
            >
              <span>Ver detalle</span>
              <i class="fa-solid fa-arrow-right text-xs"></i>
            </router-link>
          </div>
        </div>
      </article>
      </div>

      <!-- Contador y botón Cargar más -->
      <div class="mt-8 flex flex-col items-center gap-3">
        <p class="text-xs font-medium text-slate-500">
          Mostrando <span class="font-semibold text-slate-700">{{ visibleRooms.length }}</span> de <span class="font-semibold text-slate-700">{{ filteredRooms.length }}</span> habitaciones
        </p>
        <button
          v-if="hasMoreRooms"
          type="button"
          @click="loadMoreRooms"
          class="inline-flex items-center justify-center gap-2 rounded-xl border border-sky-200 bg-sky-50 px-5 py-2.5 text-sm font-semibold text-sky-700 hover:bg-sky-600 hover:text-white transition-colors"
        >
          <i class="fa-solid fa-chevron-down text-xs"></i>
          <span>Cargar más ({{ remainingRooms }} {{ remainingRooms === 1 ? "restante" : "restantes" }})</span>
        </button>
      </div>
    </div>
  </section>
</template>
