<script setup>
import { ref, computed, onMounted } from "vue";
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
      <button
        type="button"
        @click="openCreateModal"
        class="inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
      >
        <i class="fa-solid fa-plus"></i>
        <span>Nueva Reserva</span>
      </button>
    </div>

    <!-- Filtros -->
    <div class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 shadow-sm flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Buscar por huésped, correo o habitación..."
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

    <!-- Tabla -->
    <div v-else class="overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm">
      <div class="overflow-x-auto">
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
              v-for="res in filteredReservations"
              :key="res.id"
              class="hover:bg-slate-50/80 transition-colors"
            >
              <td class="py-3 px-4">
                <p class="font-semibold text-slate-800">{{ res.guest_name }}</p>
                <p class="text-xs text-slate-500">{{ res.guest_email }}</p>
                <p v-if="res.guest_phone" class="text-xs text-slate-400">{{ res.guest_phone }}</p>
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
