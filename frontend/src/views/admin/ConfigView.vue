<script setup>
import { ref, computed, onMounted } from 'vue';
import Swal from 'sweetalert2';
import { fetchConfig, saveConfig, uploadLogo } from '../../services/configService';
import defaultLogo from "../../assets/img/logo.png";
import { useSiteConfig } from "../../composables/useSiteConfig";

const { setSiteConfig } = useSiteConfig();

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const isLoading = ref(false);
const isSaving = ref(false);
const isUploadLogo = ref(false);
const fileInput = ref(null);

const form = ref({
    hotel_name: "ADSO Hotel",
    nit: "",
    address: "",
    phone: "",
    email: "",
    logo_url: "/static/images/logo.png",
    google_maps_embed: "",
    facebook_url: "",
    instagram_url: "",
    check_in_time: "15:00",
    check_out_time: "11:00",
    social_networks: [],
    menu: []
});

const logoPreviewUrl = computed(()=> {
    if (!form.value.logo_url) return defaultLogo;
    if (form.value.logo_url.startsWith("http")) return form.value.logo_url;
    return `${backendUrl}${form.value.logo_url}`; 
});

const handleImageError = (e) => {
    e.target.src = defaultLogo;
};

const loadingConfig = async () => {
    isLoading.value = true;
    try {
        const data = await fetchConfig();
        setSiteConfig(data);
        form.value = {
            hotel_name: data.hotel_name || "ADSO Hotel",
            nit: data.nit || "",
            address: data.address || "",
            phone: data.phone || "",
            email: data.email || "",
            logo_url: data.logo_url || "/static/images/logo.png",
            google_maps_embed: data.google_maps_embed || "",
            facebook_url: data.facebook_url || "",
            instagram_url: data.instagram_url || "",
            check_in_time: data.check_in_time || "15:00",
            check_out_time: data.check_out_time || "11:00",
            social_networks: Array.isArray(data.social_networks) ? data.social_networks : [],
            menu: Array.isArray(data.menu) ? data.menu :  []
        }
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al cargar",
            text: error.response?.data?.detail || "No se pudo obtener la configuracion del sitio.",
            confirmButtonColor: "#0284c7"
        });
    } finally {
        isLoading.value = false;
    }
};

const triggerFileSelect = () => {
    fileInput.value?.click();
};

const handleLogoChange = async (event)=> {
    const file = event.target.files?.[0];
    if (!file) return;
    const allowedTypes = ["image/jpeg", "image/png", "image/webp"];
    if (!allowedTypes.includes(file.type)){
        Swal.fire({
            icon: "warning",
            title: "Formato no valido",
            text: "Selecciona una imagen con un formato valido (JPG, PNG, WEBP)",
            confirmButtonColor: "#0284c7"
        });
        event.target.value = "";
        return;
    }

    isUploadLogo.value = true;
    try {
        const formData = new FormData();
        formData.append("file", file);

        const updated = await uploadLogo(formData);
        form.value.logo_url = updated.logo_url;
        setSiteConfig(updated);

        Swal.fire({
            icon:"success",
            title:"Logo Actualizado",
            text: "La imagen del logo se subio y guardo correctamente",
            timer: 1800,
            showConfirmButton: false
        })
    } catch (error) {
        Swal.fire({
            icon: "error",
            title: "Error al subir el logo",
            text: error.response?.data?.detail || "No se pudo subir la imagen.",
            confirmButtonColor: "#0284c7"
        });
    } finally{
        isUploadLogo.value = false;
        event.target.value = "";
    }
};

const addSocialNetwork = () => {
    form.value.social_networks.push({name:"", url:"", icon: "fa-brands fa-whatsapp"});
};

const removeSocialNetwork = (index)=>{
    form.value.social_networks.splice(index, 1);
};

const addMenuItem = () => {
    form.value.menu.push({title:"", path:"/"});
};

const removeMenuItem = (index) => {
    form.value.menu.splice(index, 1);
}

const handleSubmit = async () => {
    isSaving.value = true;
    try {
        const updated = await saveConfig(form.value);
        form.value= {...form.value, ...updated};
        setSiteConfig(updated);

        Swal.fire({
            icon: 'success',
            title: 'Configuracion guardada',
            text: "Los campos del sitio se han actualizado correctamente.",
            confirmButtonColor:'#2084c7'
        });
    } catch (error) {
        Swal.fire({
            icon: 'error',
            title: 'Error al guardar los cambios',
            text: error.response?.data?.detail || "Verifica los campos e intenta nuevamente",
            confirmButtonColor:'#2084c7'
        });
    } finally{
        isSaving.value = false
    }
};

onMounted(()=>{
    loadingConfig();
});
</script>
<template>
    <div class="p-4 sm:p-6">
        <!--Encabezado-->
        <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
             <div>
                <h2 class="text-2xl font-bold text-slate-800">Configuración del Sitio</h2>
                <p class="text-sm text-slate-500 mt-1">
                    Administra la identidad visual, datos de contacto, horarios y navegación pública del hotel.
                </p>
            </div>
        </div>
        <!--Loader-->
        <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
            <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
            <p class="text-sm font-medium">Cargando configuración...</p>
        </div>
        <!--form-->
        <form v-else @submit.prevent="handleSubmit" class="space-y-6">
            <!--Fila Superior: logo + info de config-->
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <!--Logo-->
                <div class="rounded-2xl bg-white border-slate-100 p-6 shadow-sm flex flex-col items-center justify-between text-center">
                    <div class="w-full">
                        <h3 class="text-base font-bold text-slate-800 mb-1">Logo del Hotel</h3>
                        <p class="text-xs text-slate-500 mb-4">JPG, PNG o WEBP (Máx. 5 MB)</p>
                        <div class="relative mx-auto flex h-40 w-40 items-center justify-center rounded-2xl border-2 border-slate-200 border-dashed bg-slate-50 p-3 overflow-hidden">
                            <img 
                                :src="logoPreviewUrl" 
                                @error="handleImageError"
                                alt="Logo del hotel"
                                class="max-h-full max-w-full object-contain"
                            />
                            <div
                                v-if="isUploadLogo"
                                class="absolute inset-0 bg-white/80 flex flex-col items-center justify-center text-sky-600"
                            >
                                <i class="fa-solid fa-circle-notch fa-spin text-2xl mb-1"></i>
                                <span class="text-xs font-semibold">Subiendo...</span>
                            </div>
                        </div>
                        <p class="mt-3 text-[11px] text-slate-400 break-all">
                            {{ form.logo_url }}
                        </p>
                    </div>
                    <div class="w-full mt-5">
                        <input 
                            type="file"
                            ref="fileInput"
                            accept="image/jpeg, image/png, image/webp"
                            class="hidden"
                            @change="handleLogoChange"
                        />
                        <button 
                            type="button"
                            @click="triggerFileSelect"
                            :disabled="isUploadLogo"
                            class="w-full inline-flex items-center justify-center gap-2 rounded-lg border border-sky-200 bg-sky-50 px-4 py-2.5 text-sm font-semibold text-sky-700 hover:bg-sky-600 hover:text-white disabled:opacity-60 transition-colors"
                        >
                            <i class="fa-solid fa-camera"></i>
                            <span>{{ isUploadLogo ? "Subiendo imagen..." : "Cambiar Logo" }}</span>
                        </button>
                    </div>
                </div>
                <!--Info config-->
                <div class="lg:col-span-2 rounded-2xl bg-white border-slate-100 p-6 shadow-sm space-y-4">
                    <h3 class="text-base font-bold text-slate-800 border-b border-slate-100 pb-3">Informacion general y contacto</h3>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            Nombre del Hotel *
                        </label>
                        <input 
                            v-model="form.hotel_name"
                            type="text"
                            required
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            NIT / Identificacion Fiscal
                        </label>
                        <input 
                            v-model="form.nit"
                            type="text"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            Telefono
                        </label>
                        <input 
                            v-model="form.phone"
                            type="text"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            Correo Electronico
                        </label>
                        <input 
                            v-model="form.email"
                            type="email"
                            required
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            Direccion Fisica
                        </label>
                        <input 
                            v-model="form.address"
                            type="text"
                            required
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            Hora Check-In
                        </label>
                        <input 
                            v-model="form.check_in_time"
                            type="time"
                            required
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            Hora Check-Out
                        </label>
                        <input 
                            v-model="form.check_out_time"
                            type="time"
                            required
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                </div>
            </div>
            <!--Redes Sociales + Google Maps-->
            <div class="rounded-b-2xl bg-white border border-slate-100 p-6 shadow-sm space-y-4">
                <h3 class="text-base font-bold text-slate-800 border-b border-slate-100 pb-3">Ubicacion y redes oficiales</h3>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            URL Facebook
                        </label>
                        <input 
                            v-model="form.facebook_url"
                            type="text"
                            placeholder="http://facebook.com/tu-hotel"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 gap-1.5 sm:gap-4 sm:items-center">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            URL Instagram
                        </label>
                        <input 
                            v-model="form.instagram_url"
                            type="text"
                            placeholder="http://instagram.com/tu-hotel"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>
                    <div class="sm:col-span-2">
                        <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                            Codigo / URL Google Maps Embeb
                        </label>
                        <textarea
                            v-model="form.google_maps_embed"
                            rows="2"
                            placeholder="http://www.google.com/maps/embed?pb=..."
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        >
                        </textarea>
                    </div>
                </div>
            </div>
            <!--Menu del Home + Redes Sociales adicionales-->
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div class="rounded-b-2xl bg-white border border-slate-100 p-6 shadow-sm space-y-4">
                    <div class="flex items-center justify-between border-b border-slate-100 pb-3">
                        <h3 class="text-base font-bold text-slate-800">Menu de navegacion</h3>
                        <button
                            type="button"
                            @click="addMenuItem"
                            class="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-sky-600 hover:text-white transition-colors"
                        >
                            <i class="fa-solid fa-plus"></i>
                            <span>Agregar Item</span>
                        </button>
                    </div>
                    <div v-if="form.menu.length === 0" class="text-xs text-slate-400 text-center py-4">
                        No hay elementos configurados en el menu.
                    </div>
                    <div
                        v-for="(item, index) in form.menu" :key="index"
                        class="flex items-center gap-2"
                    >
                        <input
                            v-model="item.title"
                            type="text"
                            placeholder="Titulo (ej. Inicio)"
                            required
                            class="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none"
                        />
                        <input
                            v-model="item.path"
                            type="text"
                            placeholder="Ruta (ej. /rooms)"
                            required
                            class="w-36 rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none"
                        />
                        <button
                            type="button"
                            @click="removeMenuItem(index)"
                            title="eliminar"
                            class="rounded-lg p-2 text-red-500 hover:bg-red-50 transition-colors"
                        >
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                    </div>
                </div>
                <!--redes sociales adicionales-->
                <div class="rounded-b-2xl bg-white border border-slate-100 p-6 shadow-sm space-y-4">
                    <div class="flex items-center justify-between border-b border-slate-100 pb-3">
                        <h3 class="text-base font-bold text-slate-800 border-b border-slate-100 pb-3">Redes Sociales (JSONB)</h3>
                        <button
                            type="button"
                            @click="addSocialNetwork"
                            class="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-sky-600 hover:text-white transition-colors"
                        >
                            <i class="fa-solid fa-plus"></i>
                            <span>Agregar red</span>
                        </button>
                    </div>
                    <div v-if="form.social_networks.length === 0" class="text-xs text-slate-400 text-center py-4">
                        No hay redes adicionales agregadas.
                    </div>
                    <div
                        v-for="(sn, index) in form.social_networks"
                        :key="index"
                        class="grid grid-cols-12 gap-2 items-center"
                    >
                        <input
                            v-model="sn.name"
                            type="text"
                            placeholder="Nombre"
                            required
                            class="col-span-3 rounded-lg border border-slate-300 px-2.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none"
                        />
                        <input
                            v-model="sn.url"
                            type="url"
                            placeholder="https://..."
                            required
                            class="col-span-5 rounded-lg border border-slate-300 px-2.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none"
                        />
                        <input
                            v-model="sn.icon"
                            type="text"
                            placeholder="fa-brands fa-whatsapp"
                            required
                            class="col-span-3 rounded-lg border border-slate-300 px-2.5 py-2 text-xs text-slate-800 focus:border-sky-500 focus:outline-none"
                        />
                        <button
                            type="button"
                            @click="removeSocialNetwork(index)"
                            class="col-span-1 flex justify-center rounded-lg p-2 text-red-500 hover:bg-red-50 transition-colors"
                            title="Eliminar"
                        >
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                    </div>
                </div>
            </div>
            <!--Boton de guardar-->
            <div class="flex justify-end">
                <button
                    type="submit"
                    :disabled="isSaving"
                    class="inline-flex items-center gap-2 rounded-xl bg-sky-600 px-6 py-3 text-sm font-semibold text-white shadow-md hover:bg-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 disabled:opacity-60 transition-colors"
                >
                    <i v-if="isSaving" class="fa-solid fa-circle-notch fa-spin"></i>
                    <i v-else class="fa-solid fa-floppy-disk"></i>
                    <span>{{ isSaving ? "Guardando cambios..." : "Guardar Configuración" }}</span>
                </button>
            </div>
        </form>
    </div>
</template>