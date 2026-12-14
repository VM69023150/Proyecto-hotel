<script setup>
import { ref, computed, onMounted } from "vue";
import Swal from "sweetalert2";
import {
  fetchUsers,
  createUser,
  updateUser,
  deleteUser,
} from "@/services/userService";

const users = ref([]);
const isLoading = ref(false);
const isSaving = ref(false);
const searchQuery = ref("");
const roleFilter = ref("");

const isModalOpen = ref(false);
const isEditing = ref(false);

const defaultForm = () => ({
  id: null,
  names: "",
  surname: "",
  document_type: "CC",
  document_number: "",
  email: "",
  role: "guest",
  disabled: false,
  password: "",
});

const form = ref(defaultForm());
const documentTypes = ["CC", "TI", "CE", "Pasaporte"];

const filteredUsers = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  return users.value.filter((u) => {
    const matchesRole = !roleFilter.value || u.role === roleFilter.value;
    const matchesQuery =
      !q ||
      (u.names || "").toLowerCase().includes(q) ||
      (u.surname || "").toLowerCase().includes(q) ||
      (u.email || "").toLowerCase().includes(q) ||
      (u.document_number || "").toLowerCase().includes(q);
    return matchesRole && matchesQuery;
  });
});

const loadUsers = async () => {
  isLoading.value = true;
  try {
    users.value = await fetchUsers(1, 100);
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Error al cargar",
      text: error.response?.data?.detail || "No se pudieron obtener los usuarios.",
      confirmButtonColor: "#0284c7",
    });
  } finally {
    isLoading.value = false;
  }
};

const openCreateModal = () => {
  isEditing.value = false;
  form.value = defaultForm();
  isModalOpen.value = true;
};

const openEditModal = (user) => {
  isEditing.value = true;
  form.value = {
    id: user.id,
    names: user.names || "",
    surname: user.surname || "",
    document_type: user.document_type || "CC",
    document_number: user.document_number || "",
    email: user.email || "",
    role: user.role || "guest",
    disabled: Boolean(user.disabled),
    password: "",
  };
  isModalOpen.value = true;
};

const closeModal = () => {
  if (isSaving.value) return;
  isModalOpen.value = false;
};

const handleSaveUser = async () => {
  if (!form.value.email.trim()) {
    Swal.fire({
      icon: "warning",
      title: "Campos incompletos",
      text: "El correo electrónico es obligatorio.",
      confirmButtonColor: "#0284c7",
    });
    return;
  }

  if (!isEditing.value && !form.value.password.trim()) {
    Swal.fire({
      icon: "warning",
      title: "Contraseña requerida",
      text: "Ingresa una contraseña para el nuevo usuario.",
      confirmButtonColor: "#0284c7",
    });
    return;
  }

  isSaving.value = true;
  try {
    const payload = {
      names: form.value.names.trim() || null,
      surname: form.value.surname.trim() || null,
      document_type: form.value.document_type || null,
      document_number: form.value.document_number.trim() || null,
      email: form.value.email.trim(),
      role: form.value.role,
      disabled: form.value.disabled,
    };

    if (isEditing.value) {
      payload.id = form.value.id;
      if (form.value.password.trim()) {
        payload.password = form.value.password.trim();
      }
      await updateUser(payload);
      await Swal.fire({
        icon: "success",
        title: "Usuario actualizado",
        timer: 1400,
        showConfirmButton: false,
      });
    } else {
      payload.password = form.value.password.trim();
      await createUser(payload);
      await Swal.fire({
        icon: "success",
        title: "Usuario creado",
        timer: 1400,
        showConfirmButton: false,
      });
    }

    isModalOpen.value = false;
    await loadUsers();
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "No se pudo guardar",
      text: error.response?.data?.detail || "Ocurrió un error al guardar el usuario.",
      confirmButtonColor: "#0284c7",
    });
  } finally {
    isSaving.value = false;
  }
};

const handleDeleteUser = async (user) => {
  const result = await Swal.fire({
    icon: "warning",
    title: `¿Eliminar usuario ${user.email}?`,
    text: "Esta acción no se puede deshacer.",
    showCancelButton: true,
    cancelButtonText: "Cancelar",
    cancelButtonColor: "#64748b",
    confirmButtonText: "Sí, eliminar",
    confirmButtonColor: "#dc2626",
  });
  if (!result.isConfirmed) return;

  try {
    await deleteUser(user.id);
    users.value = users.value.filter((u) => u.id !== user.id);
    Swal.fire({
      icon: "success",
      title: "Eliminado",
      text: "El usuario fue eliminado correctamente.",
      timer: 1400,
      showConfirmButton: false,
    });
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Error al eliminar",
      text: error.response?.data?.detail || "No se pudo eliminar el usuario.",
      confirmButtonColor: "#0284c7",
    });
  }
};

onMounted(loadUsers);
</script>

<template>
  <div class="p-4 sm:p-6">
    <!-- Encabezado -->
    <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <h2 class="text-2xl font-bold text-slate-800">Gestión de Usuarios</h2>
        <p class="text-sm text-slate-500 mt-1">
          Administra los administradores y huéspedes registrados en el sistema.
        </p>
      </div>
      <button
        type="button"
        @click="openCreateModal"
        class="inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
      >
        <i class="fa-solid fa-user-plus"></i>
        <span>Nuevo Usuario</span>
      </button>
    </div>

    <!-- Filtros -->
    <div class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 shadow-sm flex flex-col sm:flex-row gap-3">
      <div class="relative flex-1">
        <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Buscar nombre o correo..."
          class="w-full rounded-lg border border-slate-300 pl-10 pr-4 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
        />
      </div>
      <select
        v-model="roleFilter"
        class="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-700 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 sm:w-48"
      >
        <option value="">Todos los roles</option>
        <option value="Admin">Admin</option>
        <option value="guest">Huésped (guest)</option>
      </select>
    </div>

    <!-- Loader -->
    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
      <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
      <p class="text-sm font-medium">Cargando usuarios...</p>
    </div>

    <!-- Vacío -->
    <div
      v-else-if="filteredUsers.length === 0"
      class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm"
    >
      <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
        <i class="fa-solid fa-users"></i>
      </div>
      <h3 class="text-base font-semibold text-slate-800">No hay usuarios para mostrar</h3>
      <p class="text-sm text-slate-500 mt-1">Crea un nuevo usuario o ajusta los filtros.</p>
    </div>

    <!-- Listado responsive: tarjetas móvil + tabla escritorio -->
    <div v-else class="overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm">
      <!-- Tarjetas Móvil -->
      <div class="md:hidden divide-y divide-slate-100">
        <div
          v-for="user in filteredUsers"
          :key="`mob-${user.id}`"
          class="p-4 space-y-2.5"
        >
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0">
              <p class="font-bold text-slate-800 truncate">
                {{ `${user.names || ""} ${user.surname || ""}`.trim() || "Sin nombre" }}
              </p>
              <p class="text-xs text-slate-500 truncate">{{ user.email }}</p>
            </div>
            <span
              class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold shrink-0"
              :class="
                user.role === 'Admin'
                  ? 'bg-sky-50 text-sky-700 border-sky-200'
                  : 'bg-slate-100 text-slate-700 border-slate-200'
              "
            >
              {{ user.role }}
            </span>
          </div>

          <div class="flex items-center justify-between text-xs text-slate-600">
            <span>
              {{ user.document_number ? `${user.document_type || "Doc"} ${user.document_number}` : "Sin documento" }}
            </span>
            <span
              class="inline-flex items-center rounded-full border px-2 py-0.5 text-[11px] font-semibold"
              :class="
                user.disabled
                  ? 'bg-rose-100 text-rose-700 border-rose-200'
                  : 'bg-emerald-100 text-emerald-700 border-emerald-200'
              "
            >
              {{ user.disabled ? "Inactivo" : "Activo" }}
            </span>
          </div>

          <div class="flex items-center justify-end gap-2 pt-1">
            <button
              type="button"
              @click="openEditModal(user)"
              class="inline-flex items-center gap-1.5 rounded-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-600 hover:text-white transition-colors"
            >
              <i class="fa-solid fa-pen-to-square"></i>
              <span>Editar</span>
            </button>
            <button
              type="button"
              @click="handleDeleteUser(user)"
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
              <th class="py-3.5 px-4">Usuario</th>
              <th class="py-3.5 px-4">Documento</th>
              <th class="py-3.5 px-4">Rol</th>
              <th class="py-3.5 px-4">Estado</th>
              <th class="py-3.5 px-4 text-right">Acciones</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 text-sm">
            <tr
              v-for="user in filteredUsers"
              :key="user.id"
              class="hover:bg-slate-50/80 transition-colors"
            >
              <td class="py-3 px-4">
                <p class="font-semibold text-slate-800">
                  {{ `${user.names || ""} ${user.surname || ""}`.trim() || "Sin nombre" }}
                </p>
                <p class="text-xs text-slate-500">{{ user.email }}</p>
              </td>
              <td class="py-3 px-4 text-slate-600">
                <span v-if="user.document_number">
                  {{ user.document_type || "Doc" }} {{ user.document_number }}
                </span>
                <span v-else class="text-slate-400">—</span>
              </td>
              <td class="py-3 px-4">
                <span
                  class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold"
                  :class="
                    user.role === 'Admin'
                      ? 'bg-sky-50 text-sky-700 border-sky-200'
                      : 'bg-slate-100 text-slate-700 border-slate-200'
                  "
                >
                  {{ user.role }}
                </span>
              </td>
              <td class="py-3 px-4">
                <span
                  class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold"
                  :class="
                    user.disabled
                      ? 'bg-rose-100 text-rose-700 border-rose-200'
                      : 'bg-emerald-100 text-emerald-700 border-emerald-200'
                  "
                >
                  {{ user.disabled ? "Inactivo" : "Activo" }}
                </span>
              </td>
              <td class="py-3 px-4 text-right space-x-2 whitespace-nowrap">
                <button
                  type="button"
                  @click="openEditModal(user)"
                  class="inline-flex items-center justify-center rounded-lg border border-sky-200 bg-sky-50 text-sky-600 hover:text-white hover:bg-sky-600 transition-colors p-2"
                  title="Editar usuario"
                >
                  <i class="fa-solid fa-pen-to-square"></i>
                </button>
                <button
                  type="button"
                  @click="handleDeleteUser(user)"
                  class="inline-flex items-center justify-center rounded-lg border border-red-200 bg-red-50 p-2 text-red-600 hover:bg-red-600 hover:text-white transition-colors"
                  title="Eliminar usuario"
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
            {{ isEditing ? `Editar usuario (${form.email})` : "Registrar Nuevo Usuario" }}
          </h3>
          <button
            type="button"
            @click="closeModal"
            class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 transition-colors"
          >
            <i class="fa-solid fa-xmark text-lg"></i>
          </button>
        </div>

        <form @submit.prevent="handleSaveUser" class="p-6 space-y-4">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Nombres
              </label>
              <input
                v-model="form.names"
                type="text"
                placeholder="Ej. Ana María"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Apellidos
              </label>
              <input
                v-model="form.surname"
                type="text"
                placeholder="Ej. López"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Tipo de documento
              </label>
              <select
                v-model="form.document_type"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              >
                <option v-for="dt in documentTypes" :key="dt" :value="dt">{{ dt }}</option>
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Número de documento
              </label>
              <input
                v-model="form.document_number"
                type="text"
                placeholder="Ej. 1020304050"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Email *
              </label>
              <input
                v-model="form.email"
                type="email"
                required
                placeholder="correo@ejemplo.com"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                Rol *
              </label>
              <select
                v-model="form.role"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              >
                <option value="guest">Huésped (guest)</option>
                <option value="Admin">Administrador (Admin)</option>
              </select>
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center">
            <div>
              <label class="block text-xs font-bold uppercase tracking-wide text-slate-700 mb-1">
                {{ isEditing ? "Nueva contraseña (opcional)" : "Contraseña *" }}
              </label>
              <input
                v-model="form.password"
                type="password"
                :required="!isEditing"
                placeholder="••••••••"
                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              />
            </div>
            <label class="flex items-center gap-2.5 pt-4 text-sm font-medium text-slate-700 cursor-pointer">
              <input
                v-model="form.disabled"
                type="checkbox"
                class="h-4 w-4 rounded border-slate-300 text-sky-600 focus:ring-sky-500"
              />
              <span>Usuario inactivo (deshabilitado)</span>
            </label>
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
              <span>{{ isSaving ? "Guardando..." : isEditing ? "Actualizar" : "Crear usuario" }}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
