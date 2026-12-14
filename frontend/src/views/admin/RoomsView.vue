<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import Swal from 'sweetalert2';
import {fetchRooms, createRoom, updateRoom, deleteRoom, uploadRoomsImages} from "../../services/roomService";
import { getAmenityIcon } from "../../utils/amenityIcons";

const Toast = Swal.mixin({
    toast: true,
    position: "top-end",
    showConfirmButton: false,
    timer: 2400,
    timerProgressBar: true,
});

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";
const rooms = ref([]);
const isLoading = ref(false);
const isSaving = ref(false);
const isUploading = ref(false);

//filtros y paginacion
const searchQuery = ref("");
const statusFilter = ref("");
const pageSize = ref(5);
const currentPage = ref(1);
const isUpdatingStatus = ref(false);

//Modal y formulario
const isModalOpen = ref(false);
const isEditing = ref(false);
const currentRoomId = ref(null);
const newAmenity = ref("");
const fileInput = ref(null);

//Modal de detalles
const isDetailModalOpen = ref(false);
const selectedRoom = ref(null);
const selectedDetailImage = ref("");

const defaultForm = ()=> ({
    room_number:"",
    type: "Estandar",
    description: "",
    price_per_night: "",
    capacity: 2,
    amenities: [],
    status: "disponible",
    images: []
});

const form = ref(defaultForm());

const roomTypes = ["Estándar","Estandar","Doble","Doble Twin","Suite","Suite Ejecutiva","Suite Presidencial","Familiar","Cabaña"];
const roomStatuses = [
    {value: "disponible", label: "Disponible", badge: "bg-emerald-100 text-emerald-800 border-emerald-200", dot: "bg-emerald-500"},
    {value: "ocupada", label: "Ocupada", badge: "bg-amber-100 text-amber-800 border-amber-200", dot: "bg-amber-500"},
    {value: "mantenimiento", label: "Mantenimiento", badge: "bg-rose-100 text-rose-800 border-rose-200", dot: "bg-rose-500"},
];

const getStatusBadge = (status) => {
    return (
        roomStatuses.find((s)=> s.value === status)?.badge ||
        "bg-slate-100 text-slate-700 border-slate-200"
    )
};

const getStatusDot = (status) => {
    return (
        roomStatuses.find((s) => s.value === status)?.dot ||
        "bg-slate-400"
    );
};

const getImageUrl = (path) => {
    if(!path) return "";
    if(path.startsWith("http")) return path;
    return `${backendUrl}${path}`;
};

const formatCurrency = (value) => {
    return new Intl.NumberFormat("es-CO", {
        style: "currency",
        currency: "COP",
        maximumFractionDigits: 0,
    }).format(Number(value || 0));
};

const filteredRooms = computed(()=>{
    return rooms.value.filter((room)=>{
        const matchesStatus = !statusFilter.value || room.status === statusFilter.value;
        const query = searchQuery.value.toLowerCase().trim();
        const matchesQuery = 
            !query ||
            room.room_number.toLowerCase().includes(query) ||
            room.type.toLowerCase().includes(query) ||
            (room.description && room.description.toLowerCase().includes(query));
        return matchesStatus && matchesQuery;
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
    currentPage.value = Math.min(Math.max(1, page), totalPages.value);
};

watch([searchQuery, statusFilter, pageSize], () => {
    currentPage.value = 1;
});

const loadRooms = async () => {
    isLoading.value = true;
    try {
        rooms.value = await fetchRooms();
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al cargar",
            text: error.response?.data?.detail || "No se pudieron obtener las habitaciones",
            confirmButtonColor: "#0284c7"
        });
    } finally {
        isLoading.value = false;
    };
}

const openCreateModal = ()=>{
    isEditing.value = false;
    currentRoomId.value = null;
    form.value = defaultForm();
    newAmenity.value = "";
    isModalOpen.value = true;
};

const openEditModal = (room) => {
    isEditing.value = true;
    currentRoomId.value = room.id;
    form.value = {
        room_number: room.room_number,
        type: room.type,
        description: room.description || "",
        price_per_night: room.price_per_night,
        capacity: room.capacity,
        amenities: Array.isArray(room.amenities) ? [...room.amenities] : [],
        status: room.status,
        images: Array.isArray(room.images) ? [...room.images] : []
    };
    newAmenity.value = "";
    isModalOpen.value = true;
};

const closeModal = () => {
    if(isSaving.value || isUploading.value) return;
    isModalOpen.value = false
};

const openDetailModal = (room) => {
    selectedRoom.value = room;
    selectedDetailImage.value = Array.isArray(room.images) && room.images.length > 0 ? room.images[0] : "";
    isDetailModalOpen.value = true;
};

const closeDetailModal = () => {
    isDetailModalOpen.value = false;
    selectedRoom.value = null;
    selectedDetailImage.value = "";
};

const editFromDetailModal = () => {
    if (!selectedRoom.value) return;
    const roomToEdit = selectedRoom.value;
    closeDetailModal();
    openEditModal(roomToEdit);
};

const handleQuickStatusChange = async (room, newStatus) => {
    if (!room || room.status === newStatus || isUpdatingStatus.value) return;
    isUpdatingStatus.value = true;
    try {
        const updated = await updateRoom(room.id, { status: newStatus });
        const idx = rooms.value.findIndex((r) => r.id === room.id);
        if (idx !== -1) {
            rooms.value[idx] = { ...rooms.value[idx], ...updated, status: newStatus };
        }
        if (selectedRoom.value && selectedRoom.value.id === room.id) {
            selectedRoom.value = { ...selectedRoom.value, ...updated, status: newStatus };
        }
        const label = roomStatuses.find((s) => s.value === newStatus)?.label || newStatus;
        Toast.fire({
            icon: "success",
            title: `Habitación #${room.room_number} cambiada a ${label}`,
        });
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al cambiar estado",
            text: error.response?.data?.detail || "No se pudo actualizar el estado de la habitación.",
            confirmButtonColor: "#0284c7",
        });
    } finally {
        isUpdatingStatus.value = false;
    }
};

const deleteFromDetailModal = async () => {
    if (!selectedRoom.value) return;
    const roomToDelete = selectedRoom.value;
    const deleted = await handleDeleteRoom(roomToDelete);
    if (deleted) {
        closeDetailModal();
    }
};

const addAmenity = () => {
    const val = newAmenity.value.trim();
    if (!val) return;

    if (!Array.isArray(form.value.amenities)){
        form.value.amenities = [];
    }
    
    if (!form?.value?.amenities?.includes(val)){
        form.value.amenities.push(val);
    }
    newAmenity.value = "";
};

const removeAmenity = (index) => {
    if (Array.isArray(form.value.amenities)){
        form.value.amenities.splice(index, 1);
    };
};

const triggerImageUpload = () => {
    fileInput.value?.click();
};

const handleImageSelected = async (event) => {
    const files = Array.from(event.target.files || []);
    if (files.length === 0) return;

    isUploading.value = true;
    try {
        const uploadedUrls = await uploadRoomsImages(files);
        form.value.images.push(...uploadedUrls);
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al subir imagenes",
            text: error.response?.data?.detail || "Selecciona una imagen con un formato valido (JPG, PNG, WEBP, MAX. 5 MB)"
        });
    } finally {
        isUploading.value = false;
        event.target.value = "";
    }
};

const removeRoomImages = (index) => {
    form.value.images.splice(index, 1);
};

const handleSaveRoom = async () => {
    if (!form.value.room_number.trim()){
        Swal.fire({
            icon:"warning",
            title: "Campos incompletos",
            text: "Ingrese un numero de habitacion valido.",
            confirmButtonColor: "#0284c7"
        });
        return;
    }
    if (Number(form.value.price_per_night) <= 0){
        Swal.fire({
            icon:"warning",
            title: "Campos incompletos",
            text: "Ingrese un precio mayor a cero (0).",
            confirmButtonColor: "#0284c7"
        });
        return;
    }
    isSaving.value = true;
    const payload = {
        room_number: form.value.room_number.trim(),
        type: form.value.type,
        description: form.value.description.trim(),
        price_per_night: Number(form.value.price_per_night),
        capacity: Number(form.value.capacity),
        amenities: form.value.amenities,
        status: form.value.status,
        images: form.value.images
    }

    try {
        if(isEditing.value){
            await updateRoom(currentRoomId.value, payload);
            Toast.fire({
                icon: "success",
                title: `Habitación #${payload.room_number} actualizada correctamente`,
            });
        } else {
            await createRoom(payload);
            Toast.fire({
                icon: "success",
                title: `Habitación #${payload.room_number} creada correctamente`,
            });
        }
        isModalOpen.value = false;
        await loadRooms();
    } catch (error) {
        Swal.fire({
            icon:"error",
            title:"No se pudo guardar la informacion",
            text: error.response?.data?.detail || "Ocurrio un error al guardar la habitacion",
            confirmButtonColor: "#0284c7"
        });
    } finally {
        isSaving.value = false;
    };
};

const handleDeleteRoom = async (room) => {
    const result = await Swal.fire({
        icon: "warning",
        title: `¿Eliminar Habitación #${room.room_number}?`,
        text: "Esta seguro que desea eliminar la habitacion, esta accion no se puede deshacer",
        showCancelButton: true,
        cancelButtonColor: "#64748b",
        cancelButtonText: "Cancelar",
        confirmButtonText: "Si, eliminar",
        confirmButtonColor: "#dc2626"
    });
    if (!result.isConfirmed) return false;

    try {
        await deleteRoom(room.id);
        rooms.value = rooms.value.filter((r)=>r.id !== room.id);
        if (currentPage.value > totalPages.value) {
            currentPage.value = totalPages.value;
        }
        Toast.fire({
            icon:"success",
            title: `Habitación #${room.room_number} eliminada`,
        });
        return true;
    } catch (error) {
        Swal.fire({
            icon:"error",
            title:"Error al eliminar",
            text: error.response?.data?.detail || "No se pudo eliminar la habitacion",
            confirmButtonColor: "#0284c7"
        });
        return false;
    }
}

onMounted(()=>{
    loadRooms();
});
</script>
<template>
    <div class="p-4 sm:p-6">
        <!--Encabezado y boton de crear-->
        <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
                <h2 class="text-2xl font-bold text-slate-800">
                    Gestion de habitaciones
                </h2>
                <p class="text-sm text-slate-500 mt-1">
                    Administra el inventario de habitaciones, tarifas por noche, amenidades y fotografias de las habitaciones
                </p>
            </div>
            <button
                type="button"
                @click="openCreateModal"
                class="inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
            >
                <i class="fa-solid fa-plus"></i>
                <span>Nueva Habitacion</span>
            </button>
        </div>
        <!--Barra de filtros-->
        <div class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 shadow-sm flex flex-col sm:flex-row gap-3">
            <div class="relative flex-1">
                <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
                <input 
                    v-model="searchQuery"
                    placeholder="Buscar número o tipo..."
                    class="w-full rounded-lg border border-slate-300 pl-10 pr-5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
            </div>
            <select
                v-model="statusFilter"
                class="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm text-slate-700 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 sm:w-52"
            >
                <option value="">
                    Todos los estados
                </option>
                <option v-for="st in roomStatuses" :key="st.value" :value="st.value">
                    {{ st.label }}
                </option>
            </select>
        </div>
        <!--Loader-->
        <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
            <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
            <p class="text-sm font-medium">Cargando habitaciones...</p>
        </div>
        <!--Estado Vacio-->
        <div
            v-else-if="filteredRooms.length === 0"
            class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm "
        >
            <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
                <i class="fa-solid fa-door-closed"></i>
            </div>
            <h3>No hay habitaciones para mostrar</h3>
            <p>Crea una nueva habitacion o ajusta los filtros de busqueda</p>
        </div>
        <!--Listado de habitaciones (tarjetas movil + tabla escritorio)-->
        <div v-else class="overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm">
            <!--Tarjetas Movil-->
            <div class="md:hidden divide-y divide-slate-100">
                <div
                    v-for="room in paginatedRooms"
                    :key="`mob-${room.id}`"
                    class="p-3.5 space-y-2.5"
                >
                    <div class="flex items-start gap-3">
                        <div class="h-14 w-16 rounded-lg bg-slate-100 border border-slate-200 overflow-hidden shrink-0 flex items-center justify-center">
                            <img
                                v-if="room.images && room.images.length > 0"
                                :src="getImageUrl(room.images[0])"
                                alt="Foto Habitacion"
                                class="h-full w-full object-cover"
                            />
                            <i v-else class="fa-solid fa-bed text-slate-400"></i>
                        </div>
                        <div class="min-w-0 flex-1">
                            <div class="flex items-start justify-between gap-2">
                                <p class="font-bold text-slate-800 text-sm truncate">
                                    #{{ room.room_number }} · {{ room.type }}
                                </p>
                                <span
                                    class="inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[11px] font-semibold capitalize shrink-0"
                                    :class="getStatusBadge(room.status)"
                                >
                                    <span class="h-1.5 w-1.5 rounded-full" :class="getStatusDot(room.status)"></span>
                                    <span>{{ room.status }}</span>
                                </span>
                            </div>
                            <div class="mt-1 flex items-center justify-between text-xs text-slate-600">
                                <span class="font-bold text-sky-700">{{ formatCurrency(room.price_per_night) }}/noche</span>
                                <span><i class="fa-solid fa-user-group text-slate-400 mr-1"></i>{{ room.capacity }} pers.</span>
                            </div>
                        </div>
                    </div>

                    <div class="grid grid-cols-3 gap-2 pt-1">
                        <button
                            type="button"
                            @click="openDetailModal(room)"
                            class="inline-flex items-center justify-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-700 hover:text-white transition-colors"
                        >
                            <i class="fa-solid fa-eye"></i>
                            <span>Ver</span>
                        </button>
                        <button
                            type="button"
                            @click="openEditModal(room)"
                            class="inline-flex items-center justify-center gap-1.5 rounded-lg border border-sky-200 bg-sky-50 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-600 hover:text-white transition-colors"
                        >
                            <i class="fa-solid fa-pen-to-square"></i>
                            <span>Editar</span>
                        </button>
                        <button
                            type="button"
                            @click="handleDeleteRoom(room)"
                            class="inline-flex items-center justify-center gap-1.5 rounded-lg border border-red-200 bg-red-50 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-600 hover:text-white transition-colors"
                        >
                            <i class="fa-solid fa-trash-can"></i>
                            <span>Borrar</span>
                        </button>
                    </div>
                </div>
            </div>

            <!--Tabla Escritorio-->
            <div class="hidden md:block overflow-x-auto">
                <table class="w-full text-left border-collapse">
                    <thead>
                        <tr>
                            <th class="py-3.5 px-4">Habitacion</th>
                            <th class="py-3.5 px-4">Tipo</th>
                            <th class="py-3.5 px-4">Capacidad</th>
                            <th class="py-3.5 px-4">Precio</th>
                            <th class="py-3.5 px-4">Estado</th>
                            <th class="py-3.5 px-4">Acciones</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100 text-sm">
                        <tr
                            v-for="room in paginatedRooms"
                            :key="room.id"
                            class="hover:bg-slate-50/80 transition-colors"
                        >
                            <!--Foto + numero-->
                            <td class="py-3 px-4">
                                <div class="flex items-center gap-3">
                                    <div class="h-12 w-16 rounded-lg bg-slate-100 border border-slate-200 overflow-hidden shrink-0 flex items-center justify-center">
                                        <img
                                            v-if="room.images && room.images.length>0"
                                            :src="getImageUrl(room.images[0])"
                                            alt="Foto Habitacion"
                                            class="h-full w-full object-cover"
                                        />
                                        <i v-else class="fa-solid fa-bed text-slate-400"></i>
                                    </div>
                                    <div>
                                        <span class="font-bold text-slate-800">{{ room.room_number }}</span>
                                        <p class="text-xs text-slate-400 line-clamp-1 max-w-xs">{{ room.description || "Sin descripcion" }}</p>
                                    </div>
                                </div>
                            </td>
                            <!--Tipo-->
                            <td class="py-3 px-4 font-medium text-slate-700">
                                {{ room.type }}
                            </td>
                            <!--capacidad-->
                            <td class="py-3 px-4 text-slate-600">
                                <span>
                                    <i class="fa-solid fa-user-group text-xs text-slate-400"></i>
                                    {{ room.capacity }} {{ room.capacity === 1 ? "persona:" : "personas"}}
                                </span>
                            </td>
                            <!--Precio-->
                            <td class="py-3 px-4">
                                {{ formatCurrency(room.price_per_night) }}
                            </td>
                            <!--Estado-->
                            <td class="py-3 px-4">
                                <span
                                    class="inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
                                    :class="getStatusBadge(room.status)"
                                >
                                    <span class="h-1.5 w-1.5 rounded-full" :class="getStatusDot(room.status)"></span>
                                    <span>{{ room.status }}</span>
                                </span>
                            </td>
                            <!--acciones-->
                            <td class="py-3 px-4 text-right space-x-2 whitespace-nowrap">
                                <button
                                    type="button"
                                    @click="openDetailModal(room)"
                                    class="inline-flex items-center justify-center rounded-lg border border-slate-200 bg-slate-50 text-slate-600 hover:text-white hover:bg-slate-700 transition-colors p-2"
                                    title="Ver detalles"
                                    aria-label="Ver detalles"
                                >
                                    <i class="fa-solid fa-eye"></i>
                                </button>
                                <button
                                    type="button"
                                    @click="openEditModal(room)"
                                    class="inline-flex items-center justify-center rounded-lg border border-sky-200 bg-sky-50 text-sky-600 hover:text-white hover:bg-sky-600 transition-colors p-2"
                                    title="Editar Habitacion"
                                >
                                    <i class="fa-solid fa-pen-to-square"></i>
                                </button>
                                <button
                                    type="button"
                                    @click="handleDeleteRoom(room)"
                                    class="inline-flex items-center justify-center rounded-lg border-red-200 bg-red-50 p-2 text-red-600 hover:bg-red-600 hover:text-white transition-colors"
                                    title="Eliminar habitacion"
                                >
                                    <i class="fa-solid fa-trash-can"></i>
                                </button>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
            <!--Pie de tabla y paginacion-->
            <div class="flex flex-col sm:flex-row items-center justify-between gap-3 border-t border-slate-100 bg-slate-50/60 px-4 py-3.5">
                <div class="flex items-center gap-3 text-xs font-medium text-slate-500">
                    <span>
                        Mostrando <span class="font-semibold text-slate-700">{{ rangeStart }}–{{ rangeEnd }}</span> de <span class="font-semibold text-slate-700">{{ filteredRooms.length }}</span> habitaciones
                    </span>
                    <span class="text-slate-300">|</span>
                    <label class="inline-flex items-center gap-1.5">
                        <span>Por página:</span>
                        <select
                            v-model.number="pageSize"
                            class="rounded-md border border-slate-300 bg-white px-2 py-1 text-xs font-semibold text-slate-700 focus:border-sky-500 focus:outline-none"
                        >
                            <option :value="5">5</option>
                            <option :value="10">10</option>
                        </select>
                    </label>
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
                    <button
                        v-for="page in totalPages"
                        :key="page"
                        type="button"
                        @click="goToPage(page)"
                        class="h-7 min-w-7 rounded-lg px-2 text-xs font-semibold transition-colors"
                        :class="
                            page === currentPage
                                ? 'bg-sky-600 text-white shadow-xs'
                                : 'border border-slate-200 bg-white text-slate-700 hover:bg-slate-100'
                        "
                    >
                        {{ page }}
                    </button>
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
        <!--modal crear/editar habitaciones-->
        <div
            v-if="isModalOpen"
            class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 background-blur-xs p-4 overflow-y-auto"
        >
            <div class="w-full max-w-2xl rounded-2xl bg-white shadow-2xl border border-slate-100 overflow-hidden my-8">
                <!--Header modal-->
                <div class="flex items-center justify-between border-b border-slate-100 px-6 py-4 bg-slate-50">
                    <h3>
                        {{ isEditing ? `Editar Habitacion #${form.room_number}` : "Registrar Nueva habitacion" }}
                    </h3>
                    <button
                        type="button"
                        @click="closeModal"
                        class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 transition-colors"
                    >
                        <i class="fa-solid fa-xmark text-lg"></i>
                    </button>
                </div>
                <!--Formulario de la modal-->
                <form @submit.prevent="handleSaveRoom" class="p-6 space-y-4 max-h-[80vh] overflow-y-auto">
                    <div class="grid grid-cols-1 sm:grid-cols-3 gap-4">
                        <!--Numero habitacion-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Numero *
                            </label>
                            <input
                                v-model="form.room_number"
                                type="text"
                                placeholder="Ef. 101"
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            />
                        </div>
                        <!--Tipo habitacion-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Tipo *
                            </label>
                            <select 
                                v-model="form.type" 
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            >
                                <option v-for="t in roomTypes" :key="t" :value="t">{{ t }}</option>
                            </select>
                        </div>
                        <!--Estado habitacion-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Estado *
                            </label>
                            <select 
                                v-model="form.status"
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            >
                                <option v-for="st in roomStatuses" :key="st.value" :value="st.value">{{ st.label }}</option>
                            </select>
                        </div>
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                        <!--Precio por noche-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Precio por noche (COP) *
                            </label>
                            <input
                                v-model="form.price_per_night"
                                type="number"
                                min="1"
                                step="any"
                                placeholder="150000"
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            />
                        </div>
                        <!--Capacidad-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Capacidad (Huespedes) *
                            </label>
                            <input
                                v-model="form.capacity"
                                type="number"
                                min="1"
                                max="20"
                                step="any"
                                required
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            />
                        </div>
                        <!--Description-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Descripcion *
                            </label>
                            <textarea
                                v-model="form.description"
                                rows="2"
                                placeholder="Detalles de vista, camas tamaño, etc."
                                class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            >
                            </textarea>
                        </div>
                        <!--Amenidades-->
                        <div>
                            <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                                Amenidades 
                            </label>
                            <div class="flex gap-2">
                                <input
                                    @keydown.enter.prevent="addAmenity"
                                    v-model="newAmenity"
                                    type="text"
                                    placeholder="Ej. Wifi, Aire Acondicionado, TV, Jacuzzi..."
                                    class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                                />
                                <button
                                    @click="addAmenity"
                                    type="button"
                                    class="rounded-lg bg-slate-100 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-sky-600 hover:text-white transition-colors"
                                >
                                    Agregar
                                </button>
                            </div>
                            <div v-if="form.amenities.length > 0" class="mt-2.5 flex-wrap gap-2">
                                <span 
                                    v-for="(item, idx) in form.amenities"
                                    :key="idx"
                                    class="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-3 py-1 text-xs font medium text-sky-700"
                                >
                                    <span>{{ item }}</span>
                                    <button
                                        @click="removeAmenity(idx)"
                                        type="button"
                                        class="text-sky-400 hover:text-red-500"
                                    >
                                        <i class="fa-solid fa-xmark"></i>
                                    </button>
                                </span>
                            </div>
                        </div>
                        <!--imagenes habitacion-->
                        <div>
                            <div class="flex items-center justify-between mb-1.5">
                                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide">
                                    Fotografias de la habitacion
                                </label>
                                <button
                                    type="button"
                                    @click="triggerImageUpload"
                                    :disabled="isUploading"
                                    class="inline-flex items-center gap-1.5 rounded-lg border-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs font-semibold text-sky-700 hover:bg-sky-600 hover:text-white disabled:opacity-60 transition-colors"
                                >
                                    <i v-if="isUploading" class="fa-solid fa-circle-notch fa-spin"></i>
                                    <i v-else class="fa-solid fa-cloud-arrow-up"></i>
                                    <span>{{ isUploading ? "Subiendo..." : "Subir Imagenes" }}</span>
                                </button>
                                <input
                                    class="hidden"
                                    type="file"
                                    multiple
                                    accept="image/jpeg, image/png, image/webp"
                                    ref="fileInput"
                                    @change="handleImageSelected"
                                />
                            </div>
                            <div
                                v-if="form.images.length === 0"
                                class="rounded-xl border-2 border-dashed border-slate-200 p-6 text-center text-xs text-slate-400"
                            >
                                No hay imagenes cargadas para esta habitacion
                            </div>
                            <div v-else class="grid grid-cols-3 sm:grid-cols-4 gap-3 mt-2">
                                <div 
                                    v-for="(imgUrl, idx) in form.images"
                                    :key="idx"
                                    class="group relative aspect-video rounded-lg border border-slate-200 overflow-hidden bg-slate-100"
                                >
                                    <img :src="getImageUrl(imgUrl)" alt="Preview" class="h-full w-full object-cover"/>
                                    <button
                                        type="button"
                                        @click="removeRoomImages(idx)"
                                        class="absolute top-1 right-1 flex h-6 w-6 items-center justify-center rounded-full bg-red-600 text-white text-xs opacity-90 hover:opacity-100 shadow"
                                        title="Remover imagen"
                                    >
                                        <i class="fa-solid fa-xmark"></i>
                                    </button>
                                </div>
                            </div>
                        </div>
                        <!--Botones de Accion modal-->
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
                                :disabled="isSaving || isUploading"
                                class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-5 py-2 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 disabled:opacity-60"
                            >
                                <i v-if="isSaving" class="fa-solid fa-circle.notch fa-spin"></i>
                                <span>{{ isSaving ? "Guardando..." : isEditing ? "Actualizar" : "Crear habitacion" }}</span>
                            </button>
                        </div>
                    </div>
                </form>
            </div>
        </div>
        <!--modal ver detalles de habitacion-->
        <div
            v-if="isDetailModalOpen && selectedRoom"
            @click.self="closeDetailModal"
            class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 overflow-y-auto"
        >
            <div class="w-full max-w-2xl rounded-2xl bg-white shadow-2xl border border-slate-100 overflow-hidden my-8">
                <!--Header modal detalles-->
                <div class="flex items-center justify-between border-b border-slate-100 px-6 py-4 bg-slate-50">
                    <div class="flex items-center gap-3">
                        <h3 class="text-base font-bold text-slate-800">
                            Habitación #{{ selectedRoom.room_number }} · {{ selectedRoom.type }}
                        </h3>
                        <span
                            class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
                            :class="getStatusBadge(selectedRoom.status)"
                        >
                            {{ selectedRoom.status }}
                        </span>
                    </div>
                    <button
                        type="button"
                        @click="closeDetailModal"
                        class="rounded-lg p-1.5 text-slate-400 hover:bg-slate-200 transition-colors"
                        aria-label="Cerrar detalles"
                    >
                        <i class="fa-solid fa-xmark text-lg"></i>
                    </button>
                </div>

                <!--Contenido modal detalles-->
                <div class="p-6 space-y-5 max-h-[80vh] overflow-y-auto">
                    <!--Imagenes-->
                    <div>
                        <div class="aspect-video w-full rounded-xl bg-slate-100 border border-slate-200 overflow-hidden flex items-center justify-center">
                            <img
                                v-if="selectedDetailImage"
                                :src="getImageUrl(selectedDetailImage)"
                                :alt="`Foto habitación ${selectedRoom.room_number}`"
                                class="h-full w-full object-cover"
                            />
                            <div v-else class="flex flex-col items-center justify-center text-slate-400 gap-2">
                                <i class="fa-solid fa-bed text-4xl"></i>
                                <span class="text-xs">Sin fotografías registradas</span>
                            </div>
                        </div>
                        <div
                            v-if="selectedRoom.images && selectedRoom.images.length > 1"
                            class="grid grid-cols-4 sm:grid-cols-5 gap-2.5 mt-3"
                        >
                            <button
                                v-for="(imgUrl, idx) in selectedRoom.images"
                                :key="idx"
                                type="button"
                                @click="selectedDetailImage = imgUrl"
                                class="aspect-video rounded-lg border-2 overflow-hidden bg-slate-100 transition-all"
                                :class="
                                    selectedDetailImage === imgUrl
                                        ? 'border-sky-600 ring-2 ring-sky-200'
                                        : 'border-slate-200 opacity-75 hover:opacity-100'
                                "
                            >
                                <img
                                    :src="getImageUrl(imgUrl)"
                                    :alt="`Miniatura ${idx + 1}`"
                                    class="h-full w-full object-cover"
                                />
                            </button>
                        </div>
                    </div>

                    <!--Resumen clave-->
                    <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
                        <div class="rounded-xl bg-slate-50 border border-slate-100 p-3">
                            <p class="text-[11px] font-bold uppercase tracking-wide text-slate-500">Número</p>
                            <p class="text-sm font-bold text-slate-800 mt-1">#{{ selectedRoom.room_number }}</p>
                        </div>
                        <div class="rounded-xl bg-slate-50 border border-slate-100 p-3">
                            <p class="text-[11px] font-bold uppercase tracking-wide text-slate-500">Tipo</p>
                            <p class="text-sm font-bold text-slate-800 mt-1">{{ selectedRoom.type }}</p>
                        </div>
                        <div class="rounded-xl bg-slate-50 border border-slate-100 p-3">
                            <p class="text-[11px] font-bold uppercase tracking-wide text-slate-500">Precio / noche</p>
                            <p class="text-sm font-bold text-sky-700 mt-1">{{ formatCurrency(selectedRoom.price_per_night) }}</p>
                        </div>
                        <div class="rounded-xl bg-slate-50 border border-slate-100 p-3">
                            <p class="text-[11px] font-bold uppercase tracking-wide text-slate-500">Capacidad</p>
                            <p class="text-sm font-bold text-slate-800 mt-1">
                                <i class="fa-solid fa-user-group text-xs text-slate-400 mr-1"></i>
                                {{ selectedRoom.capacity }} {{ selectedRoom.capacity === 1 ? "persona" : "personas" }}
                            </p>
                        </div>
                    </div>

                    <!--Descripcion completa-->
                    <div>
                        <h4 class="text-xs font-bold uppercase tracking-wide text-slate-700 mb-1.5">
                            Descripción completa
                        </h4>
                        <p class="text-sm text-slate-600 leading-relaxed whitespace-pre-line">
                            {{ selectedRoom.description || "Sin descripción registrada." }}
                        </p>
                    </div>

                    <!--Amenidades-->
                    <div>
                        <h4 class="text-xs font-bold uppercase tracking-wide text-slate-700 mb-2">
                            Amenidades
                        </h4>
                        <div
                            v-if="selectedRoom.amenities && selectedRoom.amenities.length > 0"
                            class="flex flex-wrap gap-2"
                        >
                            <span
                                v-for="(item, idx) in selectedRoom.amenities"
                                :key="idx"
                                class="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-3 py-1 text-xs font-medium text-sky-800"
                            >
                                <i :class="getAmenityIcon(item)" class="text-[11px] text-sky-600"></i>
                                <span>{{ item }}</span>
                            </span>
                        </div>
                        <p v-else class="text-xs text-slate-400">
                            No hay amenidades registradas para esta habitación.
                        </p>
                    </div>

                    <!--Cambio rapido de estado-->
                    <div class="rounded-xl bg-slate-50 border border-slate-200 p-4">
                        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                            <div>
                                <h4 class="text-xs font-bold uppercase tracking-wide text-slate-700">
                                    Cambiar estado rápidamente
                                </h4>
                                <p class="text-xs text-slate-500 mt-0.5">
                                    Actualiza la disponibilidad de la habitación al instante.
                                </p>
                            </div>
                            <div class="flex flex-wrap gap-2">
                                <button
                                    v-for="st in roomStatuses"
                                    :key="st.value"
                                    type="button"
                                    :disabled="isUpdatingStatus || selectedRoom.status === st.value"
                                    @click="handleQuickStatusChange(selectedRoom, st.value)"
                                    class="inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-semibold transition-all disabled:cursor-default"
                                    :class="
                                        selectedRoom.status === st.value
                                            ? `${st.badge} ring-2 ring-offset-1 ring-slate-300`
                                            : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-100'
                                    "
                                >
                                    <span class="h-1.5 w-1.5 rounded-full" :class="st.dot"></span>
                                    <span>{{ st.label }}</span>
                                </button>
                            </div>
                        </div>
                    </div>

                    <!--Pie del modal con acciones directas-->
                    <div class="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
                        <button
                            type="button"
                            @click="deleteFromDetailModal"
                            class="inline-flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm font-semibold text-red-600 hover:bg-red-600 hover:text-white transition-colors"
                        >
                            <i class="fa-solid fa-trash-can text-xs"></i>
                            <span>Eliminar</span>
                        </button>

                        <div class="flex items-center gap-2.5">
                            <button
                                type="button"
                                @click="editFromDetailModal"
                                class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
                            >
                                <i class="fa-solid fa-pen-to-square text-xs"></i>
                                <span>Editar habitación</span>
                            </button>
                            <button
                                type="button"
                                @click="closeDetailModal"
                                class="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100 transition-colors"
                            >
                                Cerrar
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>