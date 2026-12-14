<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import Swal from 'sweetalert2';
import {fetchRooms, createRoom, updateRoom, deleteRoom, uploadRoomsImages} from "../../services/roomService";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";
const rooms = ref([]);
const isLoading = ref(false);
const isSaving = ref(false);
const isUploading = ref(false);

//filtros
const searchQuery = ref("");
const statusFilter = ref("");
const PAGE_SIZE = 6;
const visibleCount = ref(PAGE_SIZE);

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

const roomTypes = ["Estandar","Doble","Suite","Suite Presidencial","Familiar","Cabaña"];
const roomStatuses = [
    {value: "disponible", label: "Disponible", badge: "bg-emerald-100 text-emerald-700 border-emerald-200"},
    {value: "ocupada", label: "Ocupada", badge: "bg-amber-100 text-amber-700 border-amber-200"},
    {value: "mantenimiento", label: "Mantenimiento", badge: "bg-rose-100 text-rose-700 border-rose-200"},
];

const getStatusBadge = (status) => {
    return (
        roomStatuses.find((s)=> s.value === status)?.badge ||
        "bg-slate-100 text-slate-700 border-slate-200"
    )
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

const visibleRooms = computed(() => filteredRooms.value.slice(0, visibleCount.value));
const hasMoreRooms = computed(() => visibleCount.value < filteredRooms.value.length);
const remainingRooms = computed(() => filteredRooms.value.length - visibleCount.value);

const loadMoreRooms = () => {
    visibleCount.value += PAGE_SIZE;
};

watch([searchQuery, statusFilter], () => {
    visibleCount.value = PAGE_SIZE;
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
            confirmButtonColor: "#024c7"
        });
        return;
    }
    if (Number(form.value.price_per_night) <= 0){
        Swal.fire({
            icon:"warning",
            title: "Campos incompletos",
            text: "Ingrese un prico mayor a cero(0).",
            confirmButtonColor: "#024c7"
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
            await Swal.fire({
                icon: "success",
                title: "Habitacion Actualizada",
                text: `La habitacion #${payload.room_number} se actualizo correctamente`,
                timer: 1600,
                showConfirmButton: false
            });
        } else {
            await createRoom(payload);
            await Swal.fire({
                icon: "success",
                title: "Habitacion creada",
                text: `La habitacion #${payload.room_number} ha sido creada correctamente`,
                timer: 1600,
                showConfirmButton:false
            });
        }
        isModalOpen.value = false;
        await loadRooms();
    } catch (error) {
        Swal.fire({
            icon:"error",
            title:"No se pudo guardar la informacion",
            text: error.response?.data?.detail || "Ocurrio un error al guardar la habitacion",
            confirmButtonColor: "#024c7"
        });
    } finally {
        isSaving.value = false;
    };
};

const handleDeleteRoom = async (room) => {
    const result = await Swal.fire({
        icon: "warning",
        title: `Eliminar Habitacion #${room.room_number}?`,
        text: "Esta seguro que desea eliminar la habitacion, esta accion no se puede deshacer",
        showCancelButton: true,
        cancelButtonColor: "#64748b",
        cancelButtonText: "Cancelar",
        confirmButtonText: "Si, eliminar",
        confirmButtonColor: "dc2626"
    });
    if (!result.isConfirmed) return;

    try {
        await deleteRoom(room.id);
        rooms.value = rooms.value.filter((r)=>r.id !== room.id);
        Swal.fire({
            icon:"success",
            title: "Eliminada",
            text: "La habitacion fue eliminada correctamente",
            timer: 1500,
            showConfirmButton: false
        });
    } catch (error) {
        Swal.fire({
            icon:"error",
            title:"Error al eliminar",
            text: error.response?.data?.detail || "No se pudo eliminar la habitacion",
            confirmButtonColor: "#024c7"
        });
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
                    placeholder="Buscar por numero, tipo o descripcion"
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
        <!--Tabla de habitaciones-->
        <div v-else class="overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm">
            <div class="overflow-x-auto">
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
                            v-for="room in visibleRooms"
                            :key="room.id"
                            class="hover:bh-slate-50/80 transition-colors"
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
                                    class="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize"
                                    :class="getStatusBadge(room.status)"
                                >
                                    {{ room.status }}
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
            <!--Pie de tabla y boton Cargar mas-->
            <div class="flex flex-col sm:flex-row items-center justify-between gap-3 border-t border-slate-100 bg-slate-50/60 px-4 py-3.5">
                <p class="text-xs font-medium text-slate-500">
                    Mostrando <span class="font-semibold text-slate-700">{{ visibleRooms.length }}</span> de <span class="font-semibold text-slate-700">{{ filteredRooms.length }}</span> habitaciones
                </p>
                <button
                    v-if="hasMoreRooms"
                    type="button"
                    @click="loadMoreRooms"
                    class="inline-flex items-center justify-center gap-2 rounded-xl border border-sky-200 bg-sky-50 px-4 py-2 text-xs font-semibold text-sky-700 hover:bg-sky-600 hover:text-white transition-colors"
                >
                    <i class="fa-solid fa-chevron-down text-[10px]"></i>
                    <span>Cargar más ({{ remainingRooms }} {{ remainingRooms === 1 ? "restante" : "restantes" }})</span>
                </button>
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
                                class="inline-flex items-center gap-1.5 rounded-full bg-sky-50 border border-sky-200 px-3 py-1 text-xs font-medium text-sky-700"
                            >
                                <i class="fa-solid fa-check text-[10px]"></i>
                                <span>{{ item }}</span>
                            </span>
                        </div>
                        <p v-else class="text-xs text-slate-400">
                            No hay amenidades registradas para esta habitación.
                        </p>
                    </div>

                    <!--Pie del modal-->
                    <div class="flex items-center justify-end gap-3 border-t border-slate-100 pt-4">
                        <button
                            type="button"
                            @click="closeDetailModal"
                            class="rounded-lg bg-sky-600 px-5 py-2 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
                        >
                            Cerrar
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>