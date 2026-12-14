<script setup>
import { ref, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import { fetchRoombyId } from "@/services/roomService";

const route = useRoute();
const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const room = ref(null);
const selectedImage = ref("");
const isLoading = ref(true);
const errorMessage = ref("");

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

const loadRoom = async (roomId) => {
  isLoading.value = true;
  errorMessage.value = "";
  try {
    const data = await fetchRoombyId(roomId);
    room.value = data;
    selectedImage.value =
      Array.isArray(data.images) && data.images.length > 0 ? data.images[0] : "";
  } catch (error) {
    console.error("Error al cargar detalle de habitación:", error);
    errorMessage.value =
      error.response?.data?.detail || "No se pudo cargar la información de esta habitación.";
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => loadRoom(route.params.room_id));

watch(
  () => route.params.room_id,
  (newId) => {
    if (newId) loadRoom(newId);
  }
);
</script>

<template>
  <section class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <div class="mb-6">
      <router-link
        to="/rooms"
        class="inline-flex items-center gap-2 text-sm font-medium text-slate-600 hover:text-sky-600 transition-colors"
      >
        <i class="fa-solid fa-arrow-left text-xs"></i>
        <span>Volver a habitaciones</span>
      </router-link>
    </div>

    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
      <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
      <p class="text-sm font-medium">Cargando habitación...</p>
    </div>

    <div
      v-else-if="errorMessage"
      class="rounded-2xl bg-red-50 border border-red-200 p-8 text-center text-red-700"
    >
      <i class="fa-solid fa-triangle-exclamation text-2xl mb-2"></i>
      <p class="font-medium">{{ errorMessage }}</p>
    </div>

    <div
      v-else-if="room"
      class="grid grid-cols-1 lg:grid-cols-12 gap-8 rounded-2xl bg-white border border-slate-200 p-6 sm:p-8 shadow-sm"
    >
      <!-- Galería de imágenes -->
      <div class="lg:col-span-7 space-y-3">
        <div class="aspect-[16/10] w-full overflow-hidden rounded-xl bg-slate-100 border border-slate-200">
          <img
            v-if="selectedImage"
            :src="getImageUrl(selectedImage)"
            :alt="`Habitación ${room.room_number}`"
            class="h-full w-full object-cover"
          />
          <div
            v-else
            class="h-full w-full flex items-center justify-center text-slate-400 text-4xl"
          >
            <i class="fa-solid fa-bed"></i>
          </div>
        </div>

        <div
          v-if="room.images && room.images.length > 1"
          class="grid grid-cols-4 gap-3"
        >
          <button
            v-for="(img, idx) in room.images"
            :key="idx"
            type="button"
            @click="selectedImage = img"
            class="aspect-[16/10] overflow-hidden rounded-lg border-2 transition-all"
            :class="
              selectedImage === img
                ? 'border-sky-600 ring-2 ring-sky-200'
                : 'border-slate-200 opacity-75 hover:opacity-100'
            "
          >
            <img
              :src="getImageUrl(img)"
              :alt="`Miniatura ${idx + 1}`"
              class="h-full w-full object-cover"
            />
          </button>
        </div>
      </div>

      <!-- Información -->
      <div class="lg:col-span-5 flex flex-col">
        <div class="flex items-center justify-between gap-2 mb-3">
          <span class="inline-flex items-center rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
            Habitación #{{ room.room_number }}
          </span>
          <span
            class="inline-flex items-center rounded-full border px-3 py-1 text-xs font-semibold capitalize"
            :class="statusBadgeClass(room.status)"
          >
            {{ room.status }}
          </span>
        </div>

        <h1 class="text-2xl sm:text-3xl font-bold text-slate-900">
          {{ room.type }}
        </h1>

        <div class="mt-4 flex items-baseline gap-2">
          <span class="text-3xl font-bold text-sky-600">
            {{ formatCurrency(room.price_per_night) }}
          </span>
          <span class="text-sm text-slate-500">/ noche</span>
        </div>

        <div class="mt-4 flex items-center gap-2 text-sm text-slate-600">
          <i class="fa-solid fa-user-group text-sky-600"></i>
          <span>
            Capacidad máxima: <strong>{{ room.capacity }} {{ room.capacity === 1 ? "persona" : "personas" }}</strong>
          </span>
        </div>

        <div class="mt-6 border-t border-slate-100 pt-5">
          <h2 class="text-sm font-bold uppercase tracking-wide text-slate-700 mb-2">
            Descripción
          </h2>
          <p class="text-sm text-slate-600 leading-relaxed">
            {{ room.description || "Habitación equipada con todas las comodidades para una estancia placentera." }}
          </p>
        </div>

        <div
          v-if="room.amenities && room.amenities.length > 0"
          class="mt-6 border-t border-slate-100 pt-5"
        >
          <h2 class="text-sm font-bold uppercase tracking-wide text-slate-700 mb-3">
            Amenidades incluidas
          </h2>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="(amenity, idx) in room.amenities"
              :key="idx"
              class="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-3 py-1 text-xs font-medium text-sky-700"
            >
              <i class="fa-solid fa-check text-[10px]"></i>
              <span>{{ amenity }}</span>
            </span>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>
