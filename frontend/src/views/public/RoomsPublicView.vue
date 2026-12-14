<script setup>
import { ref, computed, watch, onMounted } from "vue";
import { fetchRooms } from "@/services/roomService";
import { getAmenityIcon } from "@/utils/amenityIcons";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const rooms = ref([]);
const isLoading = ref(true);
const errorMessage = ref("");
const searchQuery = ref("");
const selectedType = ref("");
const pageSize = ref(5);
const currentPage = ref(1);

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

const totalPages = computed(() =>
  Math.max(1, Math.ceil(filteredRooms.value.length / pageSize.value))
);

const paginatedRooms = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  return filteredRooms.value.slice(start, start + pageSize.value);
});

const rangeStart = computed(() => {
  if (filteredRooms.value.length === 0) return 0;
  return (currentPage.value - 1) * pageSize.value + 1;
});

const rangeEnd = computed(() =>
  Math.min(currentPage.value * pageSize.value, filteredRooms.value.length)
);

const goToPage = (page) => {
  const safe = Math.min(Math.max(1, page), totalPages.value);
  currentPage.value = safe;
  window.scrollTo({ top: 0, behavior: "smooth" });
};

watch([searchQuery, selectedType, pageSize], () => {
  currentPage.value = 1;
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
  <section class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10">
    <!-- Encabezado y filtros -->
    <div class="mb-6 flex flex-col lg:flex-row lg:items-end lg:justify-between gap-4">
      <div>
        <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
          Alojamiento
        </span>
        <h1 class="text-3xl font-bold text-slate-900 mt-1">
          Nuestras Habitaciones
        </h1>
        <p class="text-sm text-slate-500 mt-1">
          Compara tarifas, capacidad y comodidades para elegir tu estadía ideal.
        </p>
      </div>

      <!-- Barra de filtros + selector de página -->
      <div class="flex flex-col sm:flex-row flex-wrap gap-3 w-full lg:w-auto">
        <div class="relative sm:w-64">
          <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Buscar habitación..."
            class="w-full rounded-lg border border-slate-300 bg-white pl-10 pr-4 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
          />
        </div>
        <select
          v-model="selectedType"
          class="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-700 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 sm:w-44"
        >
          <option value="">Todos los tipos</option>
          <option v-for="type in roomTypes" :key="type" :value="type">
            {{ type }}
          </option>
        </select>
        <div class="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700">
          <span class="text-xs font-medium text-slate-500 whitespace-nowrap">Mostrar:</span>
          <select
            v-model.number="pageSize"
            aria-label="Habitaciones por página"
            class="bg-transparent text-sm font-semibold text-slate-800 focus:outline-none cursor-pointer"
          >
            <option :value="5">5 por página</option>
            <option :value="10">10 por página</option>
          </select>
        </div>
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

    <!-- Listado + paginación -->
    <div v-else>
      <!-- Resumen superior -->
      <div class="mb-5 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
        <p>
          Mostrando <strong class="text-slate-700">{{ rangeStart }}–{{ rangeEnd }}</strong> de
          <strong class="text-slate-700">{{ filteredRooms.length }}</strong> habitaciones
        </p>
        <p>
          Página <strong class="text-slate-700">{{ currentPage }}</strong> de
          <strong class="text-slate-700">{{ totalPages }}</strong>
        </p>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <article
          v-for="room in paginatedRooms"
          :key="room.id"
          class="group flex flex-col overflow-hidden rounded-2xl bg-white border border-slate-200 shadow-sm hover:shadow-xl hover:border-sky-200 transition-all duration-200"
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
              class="absolute top-3 left-3 inline-flex items-center rounded-full bg-slate-900/85 backdrop-blur-xs px-3 py-1 text-xs font-semibold text-white"
            >
              Hab. #{{ room.room_number }} · {{ room.type }}
            </span>

            <span
              class="absolute top-3 right-3 inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold shadow-xs"
              :class="statusConfig(room.status).badge"
            >
              <span class="h-1.5 w-1.5 rounded-full" :class="statusConfig(room.status).dot"></span>
              <span>{{ statusConfig(room.status).label }}</span>
            </span>
          </div>

          <!-- Contenido -->
          <div class="flex flex-1 flex-col p-4 sm:p-5">
            <!-- Título + Capacidad -->
            <div class="flex items-start justify-between gap-2 mb-2">
              <h2 class="text-lg font-bold text-slate-900 leading-snug">
                {{ room.type }} <span class="text-slate-400 font-semibold">#{{ room.room_number }}</span>
              </h2>
              <span class="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700 shrink-0">
                <i class="fa-solid fa-user-group text-sky-600"></i>
                <span>{{ room.capacity }} {{ room.capacity === 1 ? "persona" : "personas" }}</span>
              </span>
            </div>

            <p class="text-sm text-slate-600 line-clamp-2 mb-4">
              {{ room.description || "Habitación confortable equipada para tu descanso." }}
            </p>

            <!-- 4 amenidades clave con íconos -->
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
              <span
                v-if="room.amenities.length > 4"
                class="inline-flex items-center rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-600"
              >
                +{{ room.amenities.length - 4 }} más
              </span>
            </div>

            <!-- Precio destacado + Botones -->
            <div class="mt-auto pt-4 border-t border-slate-100 space-y-3.5">
              <div class="flex items-baseline justify-between">
                <div>
                  <span class="text-xs uppercase tracking-wide text-slate-400 font-semibold block">
                    Tarifa por noche
                  </span>
                  <p class="text-2xl font-extrabold text-slate-900 tracking-tight">
                    {{ formatCurrency(room.price_per_night) }}
                  </p>
                </div>
                <span class="text-xs font-medium text-emerald-700 bg-emerald-50 border border-emerald-100 rounded-md px-2 py-0.5">
                  Impuestos incl.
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
                  class="inline-flex items-center justify-center gap-1.5 rounded-xl px-2.5 sm:px-3 py-2 text-xs sm:text-sm font-semibold shadow-sm transition-colors whitespace-nowrap"
                  :class="
                    room.status === 'disponible'
                      ? 'bg-sky-600 text-white hover:bg-sky-700'
                      : 'bg-slate-200 text-slate-500 hover:bg-slate-300'
                  "
                >
                  <i class="fa-solid fa-calendar-check text-xs"></i>
                  <span>Reservar ahora</span>
                </router-link>
              </div>
            </div>
          </div>
        </article>
      </div>

      <!-- Barra de paginación inferior -->
      <div
        class="mt-8 rounded-2xl bg-white border border-slate-200 px-4 sm:px-6 py-4 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-4"
      >
        <div class="flex items-center gap-3 text-sm text-slate-600">
          <span>
            Mostrando <strong class="text-slate-900">{{ rangeStart }}–{{ rangeEnd }}</strong> de
            <strong class="text-slate-900">{{ filteredRooms.length }}</strong>
          </span>
          <span class="text-slate-300">|</span>
          <label class="inline-flex items-center gap-2 text-xs text-slate-500">
            <span>Por página:</span>
            <select
              v-model.number="pageSize"
              class="rounded-md border border-slate-300 bg-slate-50 px-2 py-1 text-xs font-semibold text-slate-800 focus:border-sky-500 focus:outline-none"
            >
              <option :value="5">5</option>
              <option :value="10">10</option>
            </select>
          </label>
        </div>

        <nav class="flex items-center gap-1.5" aria-label="Paginación de habitaciones">
          <button
            type="button"
            @click="goToPage(currentPage - 1)"
            :disabled="currentPage === 1"
            class="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-45 disabled:cursor-not-allowed transition-colors"
          >
            <i class="fa-solid fa-chevron-left text-xs"></i>
            <span>Anterior</span>
          </button>

          <button
            v-for="page in totalPages"
            :key="page"
            type="button"
            @click="goToPage(page)"
            class="hidden sm:inline-flex items-center justify-center h-9 min-w-9 rounded-lg px-3 text-sm font-semibold transition-colors"
            :class="
              page === currentPage
                ? 'bg-sky-600 text-white shadow-sm'
                : 'border border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
            "
          >
            {{ page }}
          </button>

          <span class="sm:hidden px-2.5 text-xs font-semibold text-slate-600">
            {{ currentPage }} / {{ totalPages }}
          </span>

          <button
            type="button"
            @click="goToPage(currentPage + 1)"
            :disabled="currentPage === totalPages"
            class="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-45 disabled:cursor-not-allowed transition-colors"
          >
            <span>Siguiente</span>
            <i class="fa-solid fa-chevron-right text-xs"></i>
          </button>
        </nav>
      </div>
    </div>
  </section>
</template>
