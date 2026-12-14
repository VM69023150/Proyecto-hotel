<script setup>
import { ref, computed, watch, onMounted } from "vue";
import Swal from "sweetalert2";
import { fetchRooms } from "@/services/roomService";
import {
  fetchReservations,
  createReservation,
  updateReservation,
  deleteReservation,
} from "@/services/reservationService";

const reservations = ref([]);
const rooms = ref([]);
const isLoading = ref(false);
const isSaving = ref(false);
const searchQuery = ref("");
const statusFilter = ref("");
const pageSize = ref(5);
const currentPage = ref(1);

const isModalOpen = ref(false);
const isEditing = ref(false);
const currentId = ref(null);

const statuses = [
  { value: "pendiente", label: "Pendiente", badge: "bg-amber-100 text-amber-700 border-amber-200" },
  { value: "confirmada", label: "Confirmada", badge: "bg-emerald-100 text-emerald-700 border-emerald-200" },
  { value: "completada", label: "Completada", badge: "bg-sky-100 text-sky-700 border-sky-200" },
  { value: "cancelada", label: "Cancelada", badge: "bg-rose-100 text-rose-700 border-rose-200" },
];

const getStatusBadge = (status) => {
  return (
    statuses.find((s) => s.value === status)?.badge ||
    "bg-slate-100 text-slate-700 border-slate-200"
  );
};

const formatCurrency = (value) => {
  return new Intl.NumberFormat("es-CO", {
    style: "currency",
    currency: "COP",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));
};

const todayStr = () => new Date().toISOString().slice(0, 10);
const tomorrowStr = () => {
  const d = new Date();
  d.setDate(d.getDate() + 1);
  return d.toISOString().slice(0, 10);
};

const defaultForm = () => ({
  room_id: rooms.value[0]?.id || "",
  guest_name: "",
  guest_email: "",
  guest_phone: "",
  check_in: todayStr(),
  check_out: tomorrowStr(),
  guests_count: 1,
  status: "pendiente",
  notes: "",
});

const form = ref(defaultForm());

const estimatedTotal = computed(() => {
  const room = rooms.value.find((r) => Number(r.id) === Number(form.value.room_id));
  if (!room || !form.value.check_in || !form.value.check_out) return 0;
  const start = new Date(form.value.check_in);
  const end = new Date(form.value.check_out);
  const nights = Math.round((end - start) / (1000 * 60 * 60 * 24));
  if (nights <= 0) return 0;
  return Number(room.price_per_night) * nights;
});

const filteredReservations = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  return reservations.value.filter((res) => {
    const matchesStatus = !statusFilter.value || res.status === statusFilter.value;
    const matchesQuery =
      !q ||
      (res.guest_name || "").toLowerCase().includes(q) ||
      (res.guest_email || "").toLowerCase().includes(q) ||
      (res.room_number || "").toLowerCase().includes(q) ||
      (res.room_type || "").toLowerCase().includes(q);
    return matchesStatus && matchesQuery;
  });
});

const totalPages = computed(() =>
  Math.max(1, Math.ceil(filteredReservations.value.length / pageSize.value))
);

const paginatedReservations = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  return filteredReservations.value.slice(start, start + pageSize.value);
});

const rangeStart = computed(() => {
  if (filteredReservations.value.length === 0) return 0;
  return (currentPage.value - 1) * pageSize.value + 1;
});

const rangeEnd = computed(() =>
  Math.min(currentPage.value * pageSize.value, filteredReservations.value.length)
);

const goToPage = (page) => {
  currentPage.value = Math.min(Math.max(1, page), totalPages.value);
};

watch([searchQuery, statusFilter, pageSize], () => {
  currentPage.value = 1;
});

const loadData = async () => {
  isLoading.value = true;
  try {
    const [resData, roomsData] = await Promise.all([
      fetchReservations(),
      fetchRooms(),
    ]);
    reservations.value = resData;
    rooms.value = roomsData;
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Error al cargar",
      text: error.response?.data?.detail || "No se pudieron obtener las reservas.",
      confirmButtonColor: "#0284c7",
    });
  } finally {
    isLoading.value = false;
  }
};

const openCreateModal = () => {
  isEditing.value = false;
  currentId.value = null;
  form.value = defaultForm();
  isModalOpen.value = true;
};

const openEditModal = (res) => {
  isEditing.value = true;
  currentId.value = res.id;
  form.value = {
    room_id: res.room_id,
    guest_name: res.guest_name,
    guest_email: res.guest_email,
    guest_phone: res.guest_phone || "",
    check_in: res.check_in,
    check_out: res.check_out,
    guests_count: res.guests_count,
    status: res.status,
    notes: res.notes || "",
  };
  isModalOpen.value = true;
};

const closeModal = () => {
  if (isSaving.value) return;
  isModalOpen.value = false;
};

const handleSave = async () => {
  if (!form.value.room_id) {
    Swal.fire({
      icon: "warning",
      title: "Selecciona una habitación",
      confirmButtonColor: "#0284c7",
    });
    return;
  }
  if (form.value.check_out <= form.value.check_in) {
    Swal.fire({
      icon: "warning",
      title: "Fechas inválidas",
      text: "La fecha de salida debe ser posterior a la fecha de entrada.",
      confirmButtonColor: "#0284c7",
    });
    return;
  }

  isSaving.value = true;
  const payload = {
    room_id: Number(form.value.room_id),
    guest_name: form.value.guest_name.trim(),
    guest_email: form.value.guest_email.trim(),
    guest_phone: form.value.guest_phone.trim(),
    check_in: form.value.check_in,
    check_out: form.value.check_out,
    guests_count: Number(form.value.guests_count),
    status: form.value.status,
    notes: form.value.notes.trim(),
  };

  try {
    if (isEditing.value) {
      await updateReservation(currentId.value, payload);
      await Swal.fire({
        icon: "success",
        title: "Reserva actualizada",
        timer: 1400,
        showConfirmButton: false,
      });
    } else {
      await createReservation(payload);
      await Swal.fire({
        icon: "success",
        title: "Reserva creada",
        timer: 1400,
        showConfirmButton: false,
      });
    }
    isModalOpen.value = false;
    await loadData();
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "No se pudo guardar",
      text: error.response?.data?.detail || "Ocurrió un error al guardar la reserva.",
      confirmButtonColor: "#0284c7",
    });
  } finally {
    isSaving.value = false;
  }
};

const handleDelete = async (res) => {
  const result = await Swal.fire({
    icon: "warning",
    title: `¿Eliminar reserva #${res.id}?`,
    text: `Huésped: ${res.guest_name}. Esta acción no se puede deshacer.`,
    showCancelButton: true,
    cancelButtonText: "Cancelar",
    cancelButtonColor: "#64748b",
    confirmButtonText: "Sí, eliminar",
    confirmButtonColor: "#dc2626",
  });
  if (!result.isConfirmed) return;

  try {
    await deleteReservation(res.id);
    reservations.value = reservations.value.filter((item) => item.id !== res.id);
    Swal.fire({
      icon: "success",
      title: "Eliminada",
      text: "La reserva fue eliminada correctamente.",
      timer: 1400,
      showConfirmButton: false,
    });
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Error al eliminar",
      text: error.response?.data?.detail || "No se pudo eliminar la reserva.",
      confirmButtonColor: "#0284c7",
    });
  }
};

onMounted(loadData);
</script>

<template>
  <div class="p-4 sm:p-6">
    <!-- Encabezado -->
    <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <h2 class="text-2xl font-bold text-slate-800">Gestión de Reservas</h2>
        <p class="text-sm text-slate-500 mt-1">
          Administra las reservas de huéspedes, fechas de estancia y estados.
        </p>
      </div>
      <div class="flex items-center gap-2">
        <button
          type="button"
          @click="loadData"
          :disabled="isLoading"
          class="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 shadow-sm hover:bg-slate-50 disabled:opacity-60 transition-colors"
          title="Recargar reservas"
        >
          <i class="fa-solid fa-rotate-right" :class="{ 'fa-spin': isLoading }"></i>
          <span>Actualizar</span>
        </button>
        <button
          type="button"
          @click="openCreateModal"
          class="inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
        >
          <i class="fa-solid fa-plus"></i>
          <span>Nueva Reserva</span>
        </button>
      </div>
    </div>

    <!-- Filtros -->
    <div class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 shadow-sm flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Buscar huésped o habitación..."
          class="w-full rounded-lg border border-slate-300 pl-10 pr-4 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
        />
      </div>
      <select
        v-model="statusFilter"
        class="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-700 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 sm:w-52"
      >
        <option value="">Todos los estados</option>
        <option v-for="st in statuses" :key="st.value" :value="st.value">
          {{ st.label }}
        </option>
      </select>
    </div>

    <!-- Loader -->
    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
      <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
      <p class="text-sm font-medium">Cargando reservas...</p>
    </div>

    <!-- Vacío -->
    <div
      v-else-if="filteredReservations.length === 0"
      class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm"
    >
      <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
        <i class="fa-solid fa-calendar-xmark"></i>
      </div>
      <h3 class="text-base font-semibold text-slate-800">No hay reservas para mostrar</h3>
      <p class="text-sm text-slate-500 mt-1">Crea una nueva reserva o ajusta los filtros.</p>
    </div>

    <!-- Listado responsive: tarjetas en móvil + tabla en escritorio -->
    <div v-else class="overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm">
      <!-- Tarjetas Móvil -->
      <div class="md:hidden divide-y divide-slate-100">
        <div
          v-for="res in paginatedReservations"
          :key="`mob-${res.id}`"
          class="p-4 space-y-2.5"
        >
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0">
              <p class="font-bold text-slate-800 truncate">{{ res.guest_name }}</p>
              <p class="text-xs text-slate-500 truncate">{{ res.guest_email }}</p>
            </div>
            <span
              class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize shrink-0"
              :class="getStatusBadge(res.status)"
            >
              {{ res.status }}
            </span>
          </div>

          <div class="grid grid-cols-2 gap-2 rounded-xl bg-slate-50 p-2.5 text-xs">
            <div>
              <span class="text-slate-400 block">Habitación</span>
              <span class="font-semibold text-slate-800">#{{ res.room_number || res.room_id }} · {{ res.room_type || "Hab." }}</span>
            </div>
            <div class="text-right">
              <span class="text-slate-400 block">Total</span>
              <span class="font-bold text-sky-700">{{ formatCurrency(res.total_price) }}</span>
            </div>
            <div class="col-span-2 flex items-center justify-between pt-1 border-t border-slate-200/70 text-slate-600">
              <span><i class="fa-regular fa-calendar text-sky-600 mr-1"></i>{{ res.check_in }} → {{ res.check_out }}</span>
              <span>{{ res.guests_count }} {{ res.guests_count === 1 ? "pers." : "pers." }}</span>
            </div>
          </div>

          <p v-if="res.notes" class="text-xs text-sky-700 line-clamp-2">
            Nota: {{ res.notes }}
          </p>

          <div class="flex items-center justify-end gap-2 pt-1">
            <button
              type="button"
              @click="openEditModal(res)"
              class="inline-flex items-center gap-1.5 rounded-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-600 hover:text-white transition-colors"
            >
              <i class="fa-solid fa-pen-to-square"></i>
              <span>Editar</span>
            </button>
            <button
              type="button"
              @click="handleDelete(res)"
              class="inline-flex items-center gap-1.5 rounded-lg border border-red-200 bg-red-50 px-3 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-600 hover:text-white transition-colors"
            >
              <i class="fa-solid fa-trash-can"></i>
              <span>Eliminar</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Tabla Escritorio -->
      <div class="hidden md:block overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead class="bg-slate-50 text-xs uppercase text-slate-500 border-b border-slate-100">
            <tr>
              <th class="py-3.5 px-4">Huésped</th>
              <th class="py-3.5 px-4">Habitación</th>
              <th class="py-3.5 px-4">Fechas</th>
              <th class="py-3.5 px-4">Total</th>
              <th class="py-3.5 px-4">Estado</th>
              <th class="py-3.5 px-4 text-right">Acciones</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-sm">
            <tr
              v-for="res in paginatedReservations"
              :key="res.id"
              class="hover:bg-slate-50/80 transition-colors"
            >
              <td class="py-3 px-4">
                <p class="font-semibold text-slate-800">{{ res.guest_name }}</p>
                <p class="text-xs text-slate-500">{{ res.guest_email }}</p>
                <p v-if="res.guest_phone" class="text-xs text-slate-400">{{ res.guest_phone }}</p>
                <p v-if="res.notes" class="text-xs text-sky-700 mt-1 line-clamp-2 max-w-xs">Nota: {{ res.notes }}</p>
              </td>
              <td class="py-3 px-4">
                <p class="font-semibold text-slate-800">
                  #{{ res.room_number || res.room_id }}
                </p>
                <p class="text-xs text-slate-500">
                  {{ res.room_type || "Habitación" }} · {{ res.guests_count }} {{ res.guests_count === 1 ? "huésped" : "huéspedes" }}
                </p>
              </td>
              <td class="py-3 px-4 text-slate-600 whitespace-nowrap">
                <p class="text-xs font-medium text-slate-700">Entrada: {{ res.check_in }}</p>
                <p class="text-xs text-slate-500">Salida: {{ res.check_out }}</p>
              </td>
              <td class="py-3 px-4 font-semibold text-slate-800 whitespace-nowrap">
                {{ formatCurrency(res.total_price) }}
              </td>
              <td class="py-3 px-4">
                <span
                  class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
                  :class="getStatusBadge(res.status)"
                >
                  {{ res.status }}
                </span>
              </td>
              <td class="py-3 px-4 text-right space-x-2 whitespace-nowrap">
                <button
                  type="button"
                  @click="openEditModal(res)"
                  class="inline-flex items-center justify-center rounded-lg border border-sky-200 bg-sky-50 text-sky-600 hover:text-white hover:bg-sky-600 transition-colors p-2"
                  title="Editar reserva"
                >
                  <i class="fa-solid fa-pen-to-square"></i>
                </button>
                <button
                  type="button"
                  @click="handleDelete(res)"
                  class="inline-flex items-center justify-center rounded-lg border border-red-200 bg-red-50 p-2 text-red-600 hover:bg-red-600 hover:text-white transition-colors"
                  title="Eliminar reserva"
                >
                  <i class="fa-solid fa-trash-can"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Paginación -->
      <div class="flex flex-col sm:flex-row items-center justify-between gap-3 border-t border-slate-100 bg-slate-50/60 px-4 py-3">
        <div class="flex items-center gap-2.5 text-xs text-slate-500">
          <span>
            <strong class="text-slate-700">{{ rangeStart }}–{{ rangeEnd }}</strong> de <strong class="text-slate-700">{{ filteredReservations.length }}</strong>
          </span>
          <span class="text-slate-300">|</span>
          <select
            v-model.number="pageSize"
            aria-label="Reservas por página"
            class="rounded-md border border-slate-300 bg-white px-2 py-1 text-xs font-semibold text-slate-700 focus:border-sky-500 focus:outline-none"
          >
            <option :value="5">5 / pág.</option>
            <option :value="10">10 / pág.</option>
          </select>
        </div>

        <div class="flex items-center gap-1.5">
          <button
            type="button"
            @click="goToPage(currentPage - 1)"
            :disabled="currentPage === 1"
            class="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-45 disabled:cursor-not-allowed transition-colors"
          >
            <i class="fa-solid fa-chevron-left text-[10px]"></i>
            <span>Anterior</span>
          </button>
          <span class="px-2 text-xs font-semibold text-slate-600">
            {{ currentPage }} / {{ totalPages }}
          </span>
          <button
            type="button"
            @click="goToPage(currentPage + 1)"
            :disabled="currentPage === totalPages"
            class="inline-flex items-center gap-1 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-45 disabled:cursor-not-allowed transition-colors"
          >
            <span>Siguiente</span>
            <i class="fa-solid fa-chevron-right text-[10px]"></i>
          </button>
        </div>
      </div>
    </div>

    <!-- Modal Crear / Editar -->
    <div
      v-if="isModalOpen"
      class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 overflow-y-auto"
    >
      <div class="w-full max-w-xl rounded-2xl bg-white shadow-2xl border border-slate-100 overflow-hidden my-8">
        <div class="flex items-center justify-between border-b border-slate-100 px-6 py-4 bg-slate-50">
          <h3 class="font-bold text-slate-800">
            {{ isEditing ? `Editar Reserva #${currentId}` : "Registrar Nueva Reserva" }}
          </h3>
          <button
            type="button"
            @click="closeModal"
            class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 transition-colors"
          >
            <i class="fa-solid fa-xmark text-lg"></i>
          </button>
        </div>

        <form @submit.prevent="handleSave" class="p-6 space-y-4">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Habitación *
              </label>
              <select
                v-model="form.room_id"
                required
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              >
                <option v-for="r in rooms" :key="r.id" :value="r.id">
                  #{{ r.room_number }} - {{ r.type }} ({{ formatCurrency(r.price_per_night) }}/noche)
                </option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Estado *
              </label>
              <select
                v-model="form.status"
                required
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              >
                <option v-for="st in statuses" :key="st.value" :value="st.value">
                  {{ st.label }}
                </option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Nombre del huésped *
              </label>
              <input
                v-model="form.guest_name"
                type="text"
                required
                placeholder="Ej. Juan Pérez"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Correo del huésped *
              </label>
              <input
                v-model="form.guest_email"
                type="email"
                required
                placeholder="huesped@correo.com"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Teléfono
              </label>
              <input
                v-model="form.guest_phone"
                type="text"
                placeholder="3001234567"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Entrada *
              </label>
              <input
                v-model="form.check_in"
                type="date"
                required
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Salida *
              </label>
              <input
                v-model="form.check_out"
                type="date"
                required
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Huéspedes *
              </label>
              <input
                v-model="form.guests_count"
                type="number"
                min="1"
                max="20"
                required
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
            <div class="rounded-lg bg-sky-50 border border-sky-100 px-4 py-2.5">
              <p class="text-xs text-sky-700 font-medium">Total estimado</p>
              <p class="text-lg font-bold text-sky-900">{{ formatCurrency(estimatedTotal) }}</p>
            </div>
          </div>

          <div>
            <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
              Notas
            </label>
            <textarea
              v-model="form.notes"
              rows="2"
              placeholder="Solicitudes especiales o comentarios..."
              class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
            ></textarea>
          </div>

          <div class="flex items-center justify-end gap-3 border-t border-slate-100 pt-4">
            <button
              type="button"
              @click="closeModal"
              class="rounded-lg border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-600 hover:bg-slate-100 transition-colors"
            >
              Cancelar
            </button>
            <button
              type="submit"
              :disabled="isSaving"
              class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-5 py-2 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 disabled:opacity-60"
            >
              <i v-if="isSaving" class="fa-solid fa-circle-notch fa-spin"></i>
              <span>{{ isSaving ? "Guardando..." : isEditing ? "Actualizar" : "Crear reserva" }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
