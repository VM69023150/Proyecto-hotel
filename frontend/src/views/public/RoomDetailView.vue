<script setup>
import { ref, computed, nextTick, onMounted, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import Swal from "sweetalert2";
import { fetchRoombyId } from "@/services/roomService";
import { fetchConfig } from "@/services/configService";
import { bookRoom } from "@/services/reservationService";
import { getUserProfile } from "@/services/authService";
import { getAmenityIcon } from "@/utils/amenityIcons";

const route = useRoute();
const router = useRouter();
const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const room = ref(null);
const siteConfig = ref({});
const selectedImage = ref("");
const isLoading = ref(true);
const errorMessage = ref("");

const currentUser = ref(null);
const isBooking = ref(false);
const bookingSectionRef = ref(null);

const formatDateInput = (dateObj) => dateObj.toISOString().slice(0, 10);
const todayStr = () => formatDateInput(new Date());
const tomorrowStr = () => {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  return formatDateInput(d);
};

const bookingForm = ref({
  check_in: todayStr(),
  check_out: tomorrowStr(),
  guests_count: 1,
  guest_phone: "",
  notes: "",
});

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

const nightsCount = computed(() => {
  if (!bookingForm.value.check_in || !bookingForm.value.check_out) return 0;
  const start = new Date(`${bookingForm.value.check_in}T00:00:00`);
  const end = new Date(`${bookingForm.value.check_out}T00:00:00`);
  const diff = Math.round((end - start) / (1000 * 60 * 60 * 24));
  return diff > 0 ? diff : 0;
});

const estimatedTotal = computed(() => {
  if (!room.value || nightsCount.value <= 0) return 0;
  return Number(room.value.price_per_night) * nightsCount.value;
});

const whatsappContactUrl = computed(() => {
  if (!room.value) return "";
  const message = encodeURIComponent(
    `Hola, deseo consultar sobre la Habitación #${room.value.room_number} (${room.value.type}).`
  );

  // 1. Buscar si WhatsApp está en social_networks
  const socials = Array.isArray(siteConfig.value?.social_networks)
    ? siteConfig.value.social_networks
    : [];
  const waItem = socials.find(
    (s) =>
      String(s?.name || "").toLowerCase().includes("whatsapp") ||
      String(s?.icon || "").toLowerCase().includes("whatsapp") ||
      String(s?.url || "").toLowerCase().includes("wa.me") ||
      String(s?.url || "").toLowerCase().includes("whatsapp")
  );
  if (waItem?.url) {
    const raw = waItem.url.trim();
    const normalized = /^https?:\/\//i.test(raw) ? raw : `https://${raw}`;
    const sep = normalized.includes("?") ? "&" : "?";
    return `${normalized}${sep}text=${message}`;
  }

  // 2. Usar el teléfono del hotel si no es el placeholder por defecto
  const digits = String(siteConfig.value?.phone || "").replace(/\D/g, "");
  if (digits.length >= 10 && !digits.endsWith("0000000")) {
    const withCountry = digits.startsWith("57") ? digits : `57${digits}`;
    return `https://wa.me/${withCountry}?text=${message}`;
  }
  return "";
});

const scrollToBooking = async () => {
  await nextTick();
  bookingSectionRef.value?.scrollIntoView({ behavior: "smooth", block: "start" });
};

const handleContactClick = () => {
  if (whatsappContactUrl.value) {
    window.open(whatsappContactUrl.value, "_blank", "noopener,noreferrer");
    return;
  }
  const footer = document.getElementById("contacto-footer");
  if (footer) {
    footer.scrollIntoView({ behavior: "smooth", block: "start" });
  }
};

const loadCurrentUser = async () => {
  const token = localStorage.getItem("token");
  if (!token) {
    currentUser.value = null;
    return;
  }
  try {
    currentUser.value = await getUserProfile();
  } catch {
    currentUser.value = null;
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
    if (bookingForm.value.guests_count > data.capacity) {
      bookingForm.value.guests_count = data.capacity;
    }
  } catch (error) {
    console.error("Error al cargar detalle de habitación:", error);
    errorMessage.value =
      error.response?.data?.detail || "No se pudo cargar la información de esta habitación.";
  } finally {
    isLoading.value = false;
  }
};

const handleBookRoom = async () => {
  if (!currentUser.value) {
    router.push({ path: "/login", query: { redirect: `${route.path}#reservar` } });
    return;
  }

  if (nightsCount.value <= 0) {
    Swal.fire({
      icon: "warning",
      title: "Fechas inválidas",
      text: "La fecha de salida debe ser posterior a la fecha de entrada.",
      confirmButtonColor: "#0284c7",
    });
    return;
  }

  isBooking.value = true;
  try {
    const created = await bookRoom({
      room_id: room.value.id,
      guest_phone: bookingForm.value.guest_phone.trim(),
      check_in: bookingForm.value.check_in,
      check_out: bookingForm.value.check_out,
      guests_count: Number(bookingForm.value.guests_count),
      notes: bookingForm.value.notes.trim(),
    });

    const result = await Swal.fire({
      icon: "success",
      title: "¡Reserva registrada!",
      html: `
        <p class="text-sm text-slate-600">Tu reserva <strong>#${created.id}</strong> para la <strong>Habitación #${room.value.room_number} (${room.value.type})</strong> fue creada.</p>
        <p class="text-sm text-slate-600 mt-2">Del <strong>${created.check_in}</strong> al <strong>${created.check_out}</strong> · Total: <strong>${formatCurrency(created.total_price)}</strong></p>
      `,
      showCancelButton: true,
      confirmButtonText: "Ver mis reservas",
      cancelButtonText: "Seguir explorando",
      confirmButtonColor: "#0284c7",
      cancelButtonColor: "#64748b",
    });

    bookingForm.value.notes = "";
    if (result.isConfirmed) {
      router.push("/my-reservations");
    }
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "No se pudo completar la reserva",
      text: error.response?.data?.detail || "Ocurrió un error al registrar tu reserva.",
      confirmButtonColor: "#0284c7",
    });
  } finally {
    isBooking.value = false;
  }
};

onMounted(async () => {
  const [, , cfgRes] = await Promise.allSettled([
    loadRoom(route.params.room_id),
    loadCurrentUser(),
    fetchConfig(),
  ]);
  if (cfgRes.status === "fulfilled" && cfgRes.value) {
    siteConfig.value = cfgRes.value;
  }
  if (route.hash === "#reservar") {
    scrollToBooking();
  }
});

watch(
  () => route.params.room_id,
  async (newId) => {
    if (newId) {
      await loadRoom(newId);
      if (route.hash === "#reservar") {
        scrollToBooking();
      }
    }
  }
);
</script>

<template>
  <section class="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-10">
    <!-- Navegación superior -->
    <div class="mb-6 flex items-center justify-between gap-4">
      <router-link
        to="/rooms"
        class="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:text-sky-600 hover:border-sky-200 transition-colors shadow-2xs"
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

    <div v-else-if="room" class="space-y-8">
      <!-- Tarjeta principal: Galería + Resumen e Info -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 sm:gap-8 rounded-2xl bg-white border border-slate-200 p-4 sm:p-8 shadow-sm">
        <!-- Galería de imágenes -->
        <div class="lg:col-span-7 space-y-3">
          <div class="relative aspect-[16/10] w-full overflow-hidden rounded-xl bg-slate-100 border border-slate-200">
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

          <!-- Descripción completa bajo la galería en desktop -->
          <div class="pt-4 border-t border-slate-100">
            <h2 class="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
              Descripción de la habitación
            </h2>
            <p class="text-sm sm:text-base text-slate-600 leading-relaxed">
              {{ room.description || "Habitación equipada con todas las comodidades para una estancia placentera." }}
            </p>
          </div>
        </div>

        <!-- Columna lateral de información + acciones -->
        <div class="lg:col-span-5 flex flex-col">
          <div class="flex items-center justify-between gap-2 mb-3">
            <span class="inline-flex items-center rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
              Habitación #{{ room.room_number }}
            </span>
            <span
              class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold"
              :class="statusConfig(room.status).badge"
            >
              <span class="h-1.5 w-1.5 rounded-full" :class="statusConfig(room.status).dot"></span>
              <span>{{ statusConfig(room.status).label }}</span>
            </span>
          </div>

          <h1 class="text-2xl sm:text-3xl font-bold text-slate-900">
            {{ room.type }}
          </h1>

          <!-- Resumen destacado de tarifa y capacidad -->
          <div class="mt-4 rounded-xl bg-slate-50 border border-slate-200 p-4 flex items-center justify-between gap-3">
            <div>
              <span class="text-xs font-semibold uppercase tracking-wide text-slate-500 block">
                Tarifa por noche
              </span>
              <div class="flex items-baseline gap-1.5 mt-0.5">
                <span class="text-3xl font-extrabold text-sky-600 tracking-tight">
                  {{ formatCurrency(room.price_per_night) }}
                </span>
                <span class="text-xs text-slate-500">/ noche</span>
              </div>
            </div>
            <div class="text-right">
              <span class="inline-flex items-center gap-1.5 rounded-lg bg-white border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700">
                <i class="fa-solid fa-user-group text-sky-600"></i>
                <span>{{ room.capacity }} {{ room.capacity === 1 ? "persona" : "personas" }}</span>
              </span>
            </div>
          </div>

          <!-- Lista completa de amenidades con íconos -->
          <div
            v-if="room.amenities && room.amenities.length > 0"
            class="mt-6 border-t border-slate-100 pt-5"
          >
            <h2 class="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
              Amenidades incluidas
            </h2>
            <div class="flex flex-wrap gap-2">
              <span
                v-for="(amenity, idx) in room.amenities"
                :key="idx"
                class="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-3 py-1.5 text-xs font-medium text-sky-800"
              >
                <i :class="getAmenityIcon(amenity)" class="text-[11px] text-sky-600"></i>
                <span>{{ amenity }}</span>
              </span>
            </div>
          </div>

          <!-- Botones de acción directa -->
          <div class="mt-auto pt-6 space-y-2.5">
            <button
              type="button"
              @click="scrollToBooking"
              :disabled="room.status !== 'disponible'"
              class="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-5 py-3 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 disabled:bg-slate-300 disabled:cursor-not-allowed transition-colors"
            >
              <i class="fa-solid fa-calendar-check"></i>
              <span>{{ room.status === "disponible" ? "Reservar esta habitación" : "No disponible por ahora" }}</span>
            </button>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              <button
                type="button"
                @click="handleContactClick"
                class="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 hover:border-sky-300 hover:text-sky-700 transition-colors"
              >
                <i
                  :class="whatsappContactUrl ? 'fa-brands fa-whatsapp text-emerald-600' : 'fa-solid fa-headset text-sky-600'"
                ></i>
                <span>Consultar / Contactar</span>
              </button>

              <router-link
                to="/rooms"
                class="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-100 transition-colors"
              >
                <i class="fa-solid fa-arrow-left text-xs"></i>
                <span>Volver a habitaciones</span>
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Sección de reserva -->
      <div
        id="reservar"
        ref="bookingSectionRef"
        class="scroll-mt-24 rounded-2xl bg-white border border-slate-200 p-6 sm:p-8 shadow-sm"
      >
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 pb-5 border-b border-slate-100">
          <div>
            <h2 class="text-xl font-bold text-slate-900">
              Reservar Habitación #{{ room.room_number }} · {{ room.type }}
            </h2>
            <p class="text-sm text-slate-500 mt-0.5">
              Selecciona tus fechas de estadía para confirmar tu reserva.
            </p>
          </div>
          <div
            v-if="currentUser"
            class="inline-flex items-center gap-2 rounded-full bg-emerald-50 border border-emerald-200 px-3.5 py-1 text-xs font-semibold text-emerald-700"
          >
            <span class="h-2 w-2 rounded-full bg-emerald-500"></span>
            <span>Reservando como {{ currentUser.email }}</span>
          </div>
        </div>

        <div
          v-if="room.status !== 'disponible'"
          class="mt-5 rounded-xl bg-amber-50 border border-amber-200 p-4 text-sm text-amber-800 flex items-center gap-3"
        >
          <i class="fa-solid fa-circle-info text-amber-600"></i>
          <span>Esta habitación se encuentra actualmente en estado <strong>{{ room.status }}</strong> y no admite nuevas reservas.</span>
        </div>

        <form v-else @submit.prevent="handleBookRoom" class="mt-6 grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          <div class="lg:col-span-8 space-y-4">
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                  Fecha de entrada *
                </label>
                <input
                  v-model="bookingForm.check_in"
                  type="date"
                  :min="todayStr()"
                  required
                  class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
              </div>

              <div>
                <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                  Fecha de salida *
                </label>
                <input
                  v-model="bookingForm.check_out"
                  type="date"
                  :min="bookingForm.check_in || todayStr()"
                  required
                  class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
              </div>

              <div>
                <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                  Huéspedes (máx. {{ room.capacity }}) *
                </label>
                <input
                  v-model.number="bookingForm.guests_count"
                  type="number"
                  min="1"
                  :max="room.capacity"
                  required
                  class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                  Teléfono de contacto
                </label>
                <input
                  v-model="bookingForm.guest_phone"
                  type="tel"
                  placeholder="Ej. 300 123 4567"
                  class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
              </div>
              <div>
                <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                  Notas o solicitudes especiales
                </label>
                <input
                  v-model="bookingForm.notes"
                  type="text"
                  placeholder="Ej. Hora estimada de llegada, cama extra..."
                  class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
              </div>
            </div>
          </div>

          <!-- Resumen y botón -->
          <div class="lg:col-span-4 rounded-xl bg-slate-50 border border-slate-200 p-5 space-y-4">
            <h3 class="text-sm font-bold uppercase tracking-wide text-slate-700">
              Resumen de estadía
            </h3>

            <div class="space-y-2 text-sm text-slate-600">
              <div class="flex justify-between">
                <span>Tarifa por noche</span>
                <span class="font-medium text-slate-800">{{ formatCurrency(room.price_per_night) }}</span>
              </div>
              <div class="flex justify-between">
                <span>Noches</span>
                <span class="font-medium text-slate-800">{{ nightsCount }}</span>
              </div>
              <div class="border-t border-slate-200 pt-2.5 flex justify-between items-baseline">
                <span class="font-bold text-slate-900">Total estimado</span>
                <span class="text-xl font-bold text-sky-600">{{ formatCurrency(estimatedTotal) }}</span>
              </div>
            </div>

            <button
              v-if="currentUser"
              type="submit"
              :disabled="isBooking || nightsCount <= 0"
              class="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-3 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 disabled:opacity-60 disabled:cursor-not-allowed transition-colors"
            >
              <i v-if="isBooking" class="fa-solid fa-circle-notch fa-spin"></i>
              <i v-else class="fa-solid fa-calendar-check"></i>
              <span>{{ isBooking ? "Procesando reserva..." : "Confirmar reserva" }}</span>
            </button>

            <div v-else class="space-y-2.5">
              <button
                type="submit"
                class="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-3 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
              >
                <i class="fa-solid fa-right-to-bracket"></i>
                <span>Inicia sesión para reservar</span>
              </button>
              <p class="text-center text-xs text-slate-500">
                ¿No tienes cuenta?
                <router-link to="/register" class="font-semibold text-sky-600 hover:underline">
                  Regístrate aquí
                </router-link>
              </p>
            </div>
          </div>
        </form>
      </div>
    </div>
  </section>
</template>
