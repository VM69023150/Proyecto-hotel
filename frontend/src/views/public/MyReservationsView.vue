<script setup>
import { ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import Swal from "sweetalert2";
import {
  fetchMyReservations,
  cancelMyReservation,
} from "@/services/reservationService";

const router = useRouter();
const reservations = ref([]);
const isLoading = ref(true);
const errorMessage = ref("");

const formatCurrency = (value) => {
  return new Intl.NumberFormat("es-CO", {
    style: "currency",
    currency: "COP",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));
};

const statusBadgeClass = (status) => {
  switch (status) {
    case "confirmada":
      return "bg-emerald-100 text-emerald-700 border-emerald-200";
    case "pendiente":
      return "bg-amber-100 text-amber-700 border-amber-200";
    case "completada":
      return "bg-sky-100 text-sky-700 border-sky-200";
    case "cancelada":
      return "bg-rose-100 text-rose-700 border-rose-200";
    default:
      return "bg-slate-100 text-slate-700 border-slate-200";
  }
};

const loadReservations = async () => {
  if (!localStorage.getItem("token")) {
    router.push({ path: "/login", query: { redirect: "/my-reservations" } });
    return;
  }

  isLoading.value = true;
  errorMessage.value = "";
  try {
    reservations.value = await fetchMyReservations();
  } catch (error) {
    if (error.response?.status === 401) {
      router.push({ path: "/login", query: { redirect: "/my-reservations" } });
      return;
    }
    errorMessage.value =
      error.response?.data?.detail || "No se pudieron cargar tus reservas.";
  } finally {
    isLoading.value = false;
  }
};

const handleCancel = async (reservation) => {
  const result = await Swal.fire({
    icon: "warning",
    title: `¿Cancelar reserva #${reservation.id}?`,
    text: `Habitación #${reservation.room_number} (${reservation.check_in} a ${reservation.check_out})`,
    showCancelButton: true,
    confirmButtonText: "Sí, cancelar",
    cancelButtonText: "Volver",
    confirmButtonColor: "#dc2626",
    cancelButtonColor: "#64748b",
  });
  if (!result.isConfirmed) return;

  try {
    const updated = await cancelMyReservation(reservation.id);
    const idx = reservations.value.findIndex((r) => r.id === reservation.id);
    if (idx !== -1) reservations.value[idx] = updated;
    Swal.fire({
      icon: "success",
      title: "Reserva cancelada",
      timer: 1400,
      showConfirmButton: false,
    });
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "No se pudo cancelar",
      text: error.response?.data?.detail || "Ocurrió un error al cancelar la reserva.",
      confirmButtonColor: "#0284c7",
    });
  }
};

onMounted(loadReservations);
</script>

<template>
  <section class="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
    <div class="mb-8 flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4">
      <div>
        <span class="text-xs font-semibold uppercase tracking-wider text-sky-600">
          Mi cuenta
        </span>
        <h1 class="text-3xl font-bold text-slate-900 mt-1">Mis Reservas</h1>
        <p class="text-sm text-slate-500 mt-1">
          Consulta el estado de tus reservas activas e historial de estadías.
        </p>
      </div>
      <router-link
        to="/rooms"
        class="inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
      >
        <i class="fa-solid fa-bed"></i>
        <span>Reservar otra habitación</span>
      </router-link>
    </div>

    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
      <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
      <p class="text-sm font-medium">Cargando tus reservas...</p>
    </div>

    <div
      v-else-if="errorMessage"
      class="rounded-2xl bg-red-50 border border-red-200 p-8 text-center text-red-700"
    >
      <p class="font-medium">{{ errorMessage }}</p>
    </div>

    <div
      v-else-if="reservations.length === 0"
      class="rounded-2xl bg-white border border-slate-200 p-12 text-center shadow-sm"
    >
      <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
        <i class="fa-solid fa-calendar-days"></i>
      </div>
      <h3 class="text-lg font-semibold text-slate-800">Aún no tienes reservas</h3>
      <p class="text-sm text-slate-500 mt-1">
        Explora nuestras habitaciones disponibles y reserva tu próxima estadía.
      </p>
      <router-link
        to="/rooms"
        class="mt-5 inline-flex items-center gap-2 rounded-lg bg-sky-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-sky-700 transition-colors"
      >
        <span>Explorar habitaciones</span>
        <i class="fa-solid fa-arrow-right text-xs"></i>
      </router-link>
    </div>

    <div v-else class="space-y-4">
      <article
        v-for="res in reservations"
        :key="res.id"
        class="rounded-2xl bg-white border border-slate-200 p-5 sm:p-6 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4"
      >
        <div class="space-y-1.5">
          <div class="flex flex-wrap items-center gap-2.5">
            <span class="text-xs font-bold uppercase tracking-wide text-slate-400">
              Reserva #{{ res.id }}
            </span>
            <span
              class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
              :class="statusBadgeClass(res.status)"
            >
              {{ res.status }}
            </span>
          </div>

          <h2 class="text-lg font-bold text-slate-900">
            Habitación #{{ res.room_number || res.room_id }} · {{ res.room_type || "Habitación" }}
          </h2>

          <div class="flex flex-wrap items-center gap-x-5 gap-y-1 text-sm text-slate-600">
            <span>
              <i class="fa-regular fa-calendar text-sky-600 mr-1.5"></i>
              {{ res.check_in }} → {{ res.check_out }}
            </span>
            <span>
              <i class="fa-solid fa-user-group text-sky-600 mr-1.5"></i>
              {{ res.guests_count }} {{ res.guests_count === 1 ? "huésped" : "huéspedes" }}
            </span>
          </div>

          <p v-if="res.notes" class="text-xs text-slate-500 pt-1">
            Nota: {{ res.notes }}
          </p>
        </div>

        <div class="flex sm:flex-col items-center sm:items-end justify-between gap-3 border-t sm:border-t-0 pt-3 sm:pt-0 border-slate-100 shrink-0">
          <div class="text-left sm:text-right">
            <p class="text-xs text-slate-400">Total</p>
            <p class="text-xl font-bold text-slate-900">{{ formatCurrency(res.total_price) }}</p>
          </div>

          <div class="flex items-center gap-2">
            <router-link
              :to="`/rooms/${res.room_id}`"
              class="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100 transition-colors"
            >
              Ver habitación
            </router-link>
            <button
              v-if="res.status === 'pendiente' || res.status === 'confirmada'"
              type="button"
              @click="handleCancel(res)"
              class="rounded-lg border border-red-200 bg-red-50 px-3 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-600 hover:text-white transition-colors"
            >
              Cancelar
            </button>
          </div>
        </div>
      </article>
    </div>
  </section>
</template>
