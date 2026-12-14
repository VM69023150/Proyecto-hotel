<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { fetchRooms } from "@/services/roomService";
import { fetchReservations } from "@/services/reservationService";
import { fetchUsers } from "@/services/userService";
import { fetchGallery } from "@/services/galleryService";
import { fetchConfig } from "@/services/configService";

const router = useRouter();

const isLoading = ref(true);
const rooms = ref([]);
const reservations = ref([]);
const users = ref([]);
const gallery = ref([]);
const siteConfig = ref({});

const formatCurrency = (value) => {
  return new Intl.NumberFormat("es-CO", {
    style: "currency",
    currency: "COP",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));
};

const todayFormatted = computed(() =>
  new Intl.DateTimeFormat("es-CO", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(new Date())
);

// Métricas de habitaciones
const totalRooms = computed(() => rooms.value.length);
const availableRooms = computed(
  () => rooms.value.filter((r) => r.status === "disponible").length
);
const occupiedRooms = computed(
  () => rooms.value.filter((r) => r.status === "ocupada").length
);
const maintenanceRooms = computed(
  () => rooms.value.filter((r) => r.status === "mantenimiento").length
);
const availabilityPercent = computed(() =>
  totalRooms.value ? Math.round((availableRooms.value / totalRooms.value) * 100) : 0
);

const roomStatusBars = computed(() => {
  const total = totalRooms.value || 1;
  return [
    {
      label: "Disponibles",
      count: availableRooms.value,
      pct: Math.round((availableRooms.value / total) * 100),
      barClass: "bg-emerald-500",
      dotClass: "bg-emerald-500",
      textClass: "text-emerald-700",
    },
    {
      label: "Ocupadas",
      count: occupiedRooms.value,
      pct: Math.round((occupiedRooms.value / total) * 100),
      barClass: "bg-amber-500",
      dotClass: "bg-amber-500",
      textClass: "text-amber-700",
    },
    {
      label: "Mantenimiento",
      count: maintenanceRooms.value,
      pct: Math.round((maintenanceRooms.value / total) * 100),
      barClass: "bg-rose-500",
      dotClass: "bg-rose-500",
      textClass: "text-rose-700",
    },
  ];
});

// Métricas de reservas e ingresos
const totalReservations = computed(() => reservations.value.length);
const pendingReservations = computed(
  () => reservations.value.filter((r) => r.status === "pendiente").length
);
const confirmedReservations = computed(
  () => reservations.value.filter((r) => r.status === "confirmada").length
);
const completedReservations = computed(
  () => reservations.value.filter((r) => r.status === "completada").length
);
const cancelledReservations = computed(
  () => reservations.value.filter((r) => r.status === "cancelada").length
);

const confirmedRevenue = computed(() =>
  reservations.value
    .filter((r) => r.status === "confirmada" || r.status === "completada")
    .reduce((sum, r) => sum + Number(r.total_price || 0), 0)
);

const pendingRevenue = computed(() =>
  reservations.value
    .filter((r) => r.status === "pendiente")
    .reduce((sum, r) => sum + Number(r.total_price || 0), 0)
);

const recentReservations = computed(() => reservations.value.slice(0, 5));

// Usuarios
const totalUsers = computed(() => users.value.length);
const adminUsersCount = computed(
  () => users.value.filter((u) => u.role === "Admin").length
);
const guestUsersCount = computed(() => totalUsers.value - adminUsersCount.value);

const reservationBadge = (status) => {
  switch (status) {
    case "confirmada":
      return "bg-emerald-100 text-emerald-800 border-emerald-200";
    case "pendiente":
      return "bg-amber-100 text-amber-800 border-amber-200";
    case "completada":
      return "bg-sky-100 text-sky-800 border-sky-200";
    case "cancelada":
      return "bg-rose-100 text-rose-800 border-rose-200";
    default:
      return "bg-slate-100 text-slate-700 border-slate-200";
  }
};

const quickModules = computed(() => [
  {
    title: "Habitaciones",
    subtitle: `${availableRooms.value} de ${totalRooms.value} disponibles`,
    icon: "fa-solid fa-door-open",
    route: "/admin/rooms",
    iconBox: "bg-amber-100 text-amber-600 group-hover:bg-amber-600 group-hover:text-white",
  },
  {
    title: "Reservas",
    subtitle: `${pendingReservations.value} pendientes · ${confirmedReservations.value} confirmadas`,
    icon: "fa-solid fa-calendar-check",
    route: "/admin/reservations",
    iconBox: "bg-emerald-100 text-emerald-600 group-hover:bg-emerald-600 group-hover:text-white",
  },
  {
    title: "Galería",
    subtitle: `${gallery.value.length} fotografías activas`,
    icon: "fa-solid fa-images",
    route: "/admin/gallery",
    iconBox: "bg-sky-100 text-sky-600 group-hover:bg-sky-600 group-hover:text-white",
  },
  {
    title: "Usuarios",
    subtitle: `${guestUsersCount.value} huéspedes · ${adminUsersCount.value} admin`,
    icon: "fa-solid fa-users",
    route: "/admin/users",
    iconBox: "bg-slate-100 text-slate-700 group-hover:bg-slate-800 group-hover:text-white",
  },
  {
    title: "Configuración",
    subtitle: "Logo, mapa, contacto y redes",
    icon: "fa-solid fa-gear",
    route: "/admin/config",
    iconBox: "bg-sky-50 text-sky-700 group-hover:bg-sky-600 group-hover:text-white",
  },
]);

const loadDashboardData = async () => {
  isLoading.value = true;
  try {
    const [roomsRes, resRes, usersRes, galleryRes, cfgRes] = await Promise.allSettled([
      fetchRooms(),
      fetchReservations(),
      fetchUsers(1, 100),
      fetchGallery(),
      fetchConfig(),
    ]);

    if (roomsRes.status === "fulfilled" && Array.isArray(roomsRes.value)) {
      rooms.value = roomsRes.value;
    }
    if (resRes.status === "fulfilled" && Array.isArray(resRes.value)) {
      reservations.value = resRes.value;
    }
    if (usersRes.status === "fulfilled" && Array.isArray(usersRes.value)) {
      users.value = usersRes.value;
    }
    if (galleryRes.status === "fulfilled" && Array.isArray(galleryRes.value)) {
      gallery.value = galleryRes.value;
    }
    if (cfgRes.status === "fulfilled" && cfgRes.value) {
      siteConfig.value = cfgRes.value;
    }
  } finally {
    isLoading.value = false;
  }
};

onMounted(loadDashboardData);
</script>

<template>
  <div class="p-4 sm:p-6 space-y-6">
    <!-- Encabezado -->
    <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <p class="text-xs font-semibold uppercase tracking-wider text-sky-600 capitalize">
          {{ todayFormatted }}
        </p>
        <h2 class="text-2xl sm:text-3xl font-bold text-slate-800 mt-0.5">
          Panel General · {{ siteConfig.hotel_name || "ADSO Hotel" }}
        </h2>
        <p class="text-sm text-slate-500 mt-1">
          Resumen en tiempo real de habitaciones, reservas, ingresos y operación del hotel.
        </p>
      </div>

      <div class="flex flex-wrap items-center gap-2.5">
        <button
          type="button"
          @click="loadDashboardData"
          :disabled="isLoading"
          class="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-2xs hover:bg-slate-50 disabled:opacity-60 transition-colors"
        >
          <i class="fa-solid fa-rotate-right text-xs" :class="{ 'fa-spin': isLoading }"></i>
          <span>Actualizar</span>
        </button>
        <button
          type="button"
          @click="router.push('/admin/reservations')"
          class="inline-flex items-center gap-2 rounded-xl bg-sky-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
        >
          <i class="fa-solid fa-calendar-check text-xs"></i>
          <span>Gestionar reservas</span>
        </button>
      </div>
    </div>

    <!-- KPIs principales -->
    <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
      <!-- KPI 1: Habitaciones -->
      <div
        @click="router.push('/admin/rooms')"
        class="cursor-pointer rounded-2xl bg-white border border-slate-100 p-5 shadow-sm hover:shadow-md hover:border-sky-200 transition-all"
      >
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold uppercase tracking-wide text-slate-500">
            Habitaciones
          </span>
          <span class="flex h-10 w-10 items-center justify-center rounded-xl bg-amber-100 text-amber-600">
            <i class="fa-solid fa-door-open"></i>
          </span>
        </div>
        <div class="mt-3 flex items-baseline gap-2">
          <p class="text-3xl font-extrabold text-slate-900">{{ availableRooms }}</p>
          <span class="text-sm font-medium text-slate-400">/ {{ totalRooms }} disponibles</span>
        </div>
        <div class="mt-3 h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
          <div
            class="h-full rounded-full bg-emerald-500 transition-all duration-500"
            :style="{ width: `${availabilityPercent}%` }"
          ></div>
        </div>
        <p class="mt-2 text-xs text-slate-500">
          {{ availabilityPercent }}% de disponibilidad inmediata
        </p>
      </div>

      <!-- KPI 2: Reservas -->
      <div
        @click="router.push('/admin/reservations')"
        class="cursor-pointer rounded-2xl bg-white border border-slate-100 p-5 shadow-sm hover:shadow-md hover:border-sky-200 transition-all"
      >
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold uppercase tracking-wide text-slate-500">
            Reservas
          </span>
          <span class="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-100 text-emerald-600">
            <i class="fa-solid fa-calendar-check"></i>
          </span>
        </div>
        <div class="mt-3 flex items-baseline gap-2">
          <p class="text-3xl font-extrabold text-slate-900">{{ totalReservations }}</p>
          <span class="text-sm font-medium text-slate-400">registradas</span>
        </div>
        <div class="mt-3 flex flex-wrap items-center gap-2 text-xs">
          <span class="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 font-semibold text-amber-700">
            <span class="h-1.5 w-1.5 rounded-full bg-amber-500"></span>
            {{ pendingReservations }} pendientes
          </span>
          <span class="inline-flex items-center gap-1 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 font-semibold text-emerald-700">
            <span class="h-1.5 w-1.5 rounded-full bg-emerald-500"></span>
            {{ confirmedReservations }} confirmadas
          </span>
        </div>
      </div>

      <!-- KPI 3: Ingresos confirmados -->
      <div
        @click="router.push('/admin/reservations')"
        class="cursor-pointer rounded-2xl bg-white border border-slate-100 p-5 shadow-sm hover:shadow-md hover:border-sky-200 transition-all"
      >
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold uppercase tracking-wide text-slate-500">
            Ingresos confirmados
          </span>
          <span class="flex h-10 w-10 items-center justify-center rounded-xl bg-sky-100 text-sky-600">
            <i class="fa-solid fa-sack-dollar"></i>
          </span>
        </div>
        <p class="mt-3 text-2xl sm:text-3xl font-extrabold text-slate-900 truncate">
          {{ formatCurrency(confirmedRevenue) }}
        </p>
        <p class="mt-2.5 text-xs text-slate-500">
          Por confirmar:
          <strong class="text-amber-700">{{ formatCurrency(pendingRevenue) }}</strong>
        </p>
      </div>

      <!-- KPI 4: Usuarios y galería -->
      <div
        @click="router.push('/admin/users')"
        class="cursor-pointer rounded-2xl bg-white border border-slate-100 p-5 shadow-sm hover:shadow-md hover:border-sky-200 transition-all"
      >
        <div class="flex items-center justify-between">
          <span class="text-xs font-bold uppercase tracking-wide text-slate-500">
            Usuarios registrados
          </span>
          <span class="flex h-10 w-10 items-center justify-center rounded-xl bg-slate-100 text-slate-700">
            <i class="fa-solid fa-users"></i>
          </span>
        </div>
        <div class="mt-3 flex items-baseline gap-2">
          <p class="text-3xl font-extrabold text-slate-900">{{ totalUsers }}</p>
          <span class="text-sm font-medium text-slate-400">cuentas</span>
        </div>
        <p class="mt-2.5 text-xs text-slate-500">
          {{ guestUsersCount }} huéspedes · {{ adminUsersCount }} admin · {{ gallery.length }} fotos
        </p>
      </div>
    </div>

    <!-- Sección operativa principal: Últimas reservas + Estado del hotel -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <!-- Últimas reservas -->
      <div class="lg:col-span-7 rounded-2xl bg-white border border-slate-100 shadow-sm overflow-hidden flex flex-col">
        <div class="px-5 py-4 border-b border-slate-100 flex items-center justify-between gap-3">
          <div>
            <h3 class="text-base font-bold text-slate-800">Últimas reservas</h3>
            <p class="text-xs text-slate-500">Actividad más reciente de huéspedes</p>
          </div>
          <router-link
            to="/admin/reservations"
            class="inline-flex items-center gap-1.5 text-xs font-semibold text-sky-600 hover:text-sky-700"
          >
            <span>Ver todas</span>
            <i class="fa-solid fa-arrow-right text-[10px]"></i>
          </router-link>
        </div>

        <div v-if="isLoading" class="flex items-center justify-center py-12 text-slate-400">
          <i class="fa-solid fa-circle-notch fa-spin text-2xl text-sky-600"></i>
        </div>

        <div
          v-else-if="recentReservations.length === 0"
          class="p-8 text-center text-sm text-slate-500"
        >
          No hay reservas registradas todavía.
        </div>

        <div v-else class="divide-y divide-slate-100">
          <div
            v-for="res in recentReservations"
            :key="res.id"
            @click="router.push('/admin/reservations')"
            class="px-5 py-3.5 hover:bg-slate-50/80 cursor-pointer transition-colors flex flex-col sm:flex-row sm:items-center justify-between gap-2"
          >
            <div class="min-w-0">
              <div class="flex items-center gap-2">
                <p class="text-sm font-semibold text-slate-800 truncate">
                  {{ res.guest_name }}
                </p>
                <span class="text-xs font-semibold text-slate-400">
                  Hab. #{{ res.room_number || res.room_id }}
                </span>
              </div>
              <p class="text-xs text-slate-500 mt-0.5">
                <i class="fa-regular fa-calendar text-sky-600 mr-1"></i>
                {{ res.check_in }} → {{ res.check_out }} · {{ res.guests_count }} pers.
              </p>
            </div>

            <div class="flex items-center justify-between sm:justify-end gap-3 shrink-0">
              <span class="text-sm font-bold text-slate-800">
                {{ formatCurrency(res.total_price) }}
              </span>
              <span
                class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-semibold capitalize"
                :class="reservationBadge(res.status)"
              >
                {{ res.status }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Estado de inventario y resumen de reservas -->
      <div class="lg:col-span-5 space-y-6">
        <!-- Estado de habitaciones -->
        <div class="rounded-2xl bg-white border border-slate-100 p-5 shadow-sm">
          <div class="flex items-center justify-between mb-4">
            <div>
              <h3 class="text-base font-bold text-slate-800">Estado de habitaciones</h3>
              <p class="text-xs text-slate-500">Distribución actual del inventario</p>
            </div>
            <router-link
              to="/admin/rooms"
              class="text-xs font-semibold text-sky-600 hover:text-sky-700"
            >
              Administrar
            </router-link>
          </div>

          <div class="space-y-3.5">
            <div v-for="item in roomStatusBars" :key="item.label">
              <div class="flex items-center justify-between text-xs mb-1">
                <span class="inline-flex items-center gap-2 font-semibold text-slate-700">
                  <span class="h-2 w-2 rounded-full" :class="item.dotClass"></span>
                  <span>{{ item.label }}</span>
                </span>
                <span class="font-bold" :class="item.textClass">
                  {{ item.count }} ({{ item.pct }}%)
                </span>
              </div>
              <div class="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                <div
                  class="h-full rounded-full transition-all duration-500"
                  :class="item.barClass"
                  :style="{ width: `${item.pct}%` }"
                ></div>
              </div>
            </div>
          </div>
        </div>

        <!-- Desglose de estados de reserva -->
        <div class="rounded-2xl bg-white border border-slate-100 p-5 shadow-sm">
          <h3 class="text-base font-bold text-slate-800 mb-3">Resumen de reservas</h3>
          <div class="grid grid-cols-2 gap-2.5 text-xs">
            <div class="rounded-xl bg-amber-50 border border-amber-100 p-3">
              <p class="text-amber-700 font-medium">Pendientes</p>
              <p class="text-xl font-extrabold text-amber-800 mt-0.5">{{ pendingReservations }}</p>
            </div>
            <div class="rounded-xl bg-emerald-50 border border-emerald-100 p-3">
              <p class="text-emerald-700 font-medium">Confirmadas</p>
              <p class="text-xl font-extrabold text-emerald-800 mt-0.5">{{ confirmedReservations }}</p>
            </div>
            <div class="rounded-xl bg-sky-50 border border-sky-100 p-3">
              <p class="text-sky-700 font-medium">Completadas</p>
              <p class="text-xl font-extrabold text-sky-800 mt-0.5">{{ completedReservations }}</p>
            </div>
            <div class="rounded-xl bg-rose-50 border border-rose-100 p-3">
              <p class="text-rose-700 font-medium">Canceladas</p>
              <p class="text-xl font-extrabold text-rose-800 mt-0.5">{{ cancelledReservations }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Accesos rápidos a módulos -->
    <div>
      <h3 class="text-sm font-bold uppercase tracking-wider text-slate-500 mb-3">
        Accesos rápidos
      </h3>
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
        <button
          v-for="mod in quickModules"
          :key="mod.route"
          type="button"
          @click="router.push(mod.route)"
          class="group text-left rounded-2xl bg-white border border-slate-100 p-4 shadow-sm hover:shadow-md hover:border-sky-200 hover:-translate-y-0.5 transition-all flex items-center gap-3.5"
        >
          <div
            class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl text-lg transition-colors duration-200"
            :class="mod.iconBox"
          >
            <i :class="mod.icon"></i>
          </div>
          <div class="min-w-0">
            <p class="text-sm font-bold text-slate-800 group-hover:text-sky-600 transition-colors truncate">
              {{ mod.title }}
            </p>
            <p class="text-xs text-slate-500 truncate mt-0.5">
              {{ mod.subtitle }}
            </p>
          </div>
        </button>
      </div>
    </div>
  </div>
</template>
