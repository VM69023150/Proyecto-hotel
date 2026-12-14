<script setup>
import { ref, computed, onMounted } from "vue";
import Swal from "sweetalert2";
import {
  fetchGallery,
  uploadGalleryImage,
  deleteGalleryImage,
} from "@/services/galleryService";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const images = ref([]);
const isLoading = ref(false);
const isUploading = ref(false);
const searchQuery = ref("");
const newTitle = ref("");
const selectedFile = ref(null);
const fileInput = ref(null);

const getImageUrl = (path) => {
  if (!path) return "";
  if (path.startsWith("http")) return path;
  return `${backendUrl}${path}`;
};

const filteredImages = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return images.value;
  return images.value.filter(
    (img) =>
      (img.title || "").toLowerCase().includes(q) ||
      (img.uploaded_by || "").toLowerCase().includes(q)
  );
});

const loadGallery = async () => {
  isLoading.value = true;
  try {
    images.value = await fetchGallery();
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Error al cargar",
      text: error.response?.data?.detail || "No se pudo cargar la galería",
      confirmButtonColor: "#0284c7",
    });
  } finally {
    isLoading.value = false;
  }
};

const onFileChange = (event) => {
  const file = event.target.files?.[0] || null;
  selectedFile.value = file;
};

const handleUpload = async () => {
  if (!selectedFile.value) {
    Swal.fire({
      icon: "warning",
      title: "Selecciona una imagen",
      text: "Debes elegir un archivo JPG, PNG o WEBP antes de subir.",
      confirmButtonColor: "#0284c7",
    });
    return;
  }

  isUploading.value = true;
  try {
    const created = await uploadGalleryImage(selectedFile.value, newTitle.value.trim());
    images.value.unshift(created);
    newTitle.value = "";
    selectedFile.value = null;
    if (fileInput.value) fileInput.value.value = "";

    Swal.fire({
      icon: "success",
      title: "Imagen subida",
      text: "La fotografía se agregó a la galería correctamente.",
      timer: 1500,
      showConfirmButton: false,
    });
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Error al subir",
      text:
        error.response?.data?.detail ||
        "No se pudo subir la imagen (JPG, PNG o WEBP, máx. 5 MB).",
      confirmButtonColor: "#0284c7",
    });
  } finally {
    isUploading.value = false;
  }
};

const handleDelete = async (img) => {
  const result = await Swal.fire({
    icon: "warning",
    title: "¿Eliminar esta imagen?",
    text: img.title || "Esta acción no se puede deshacer.",
    showCancelButton: true,
    cancelButtonText: "Cancelar",
    cancelButtonColor: "#64748b",
    confirmButtonText: "Sí, eliminar",
    confirmButtonColor: "#dc2626",
  });
  if (!result.isConfirmed) return;

  try {
    await deleteGalleryImage(img.id);
    images.value = images.value.filter((item) => item.id !== img.id);
    Swal.fire({
      icon: "success",
      title: "Eliminada",
      text: "La imagen fue eliminada de la galería.",
      timer: 1400,
      showConfirmButton: false,
    });
  } catch (error) {
    Swal.fire({
      icon: "error",
      title: "Error al eliminar",
      text: error.response?.data?.detail || "No se pudo eliminar la imagen.",
      confirmButtonColor: "#0284c7",
    });
  }
};

onMounted(loadGallery);
</script>

<template>
  <div class="p-4 sm:p-6">
    <!-- Encabezado -->
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-slate-800">Gestión de Galería</h2>
      <p class="text-sm text-slate-500 mt-1">
        Administra las fotografías públicas de las instalaciones del hotel.
      </p>
    </div>

    <!-- Formulario de subida -->
    <form
      @submit.prevent="handleUpload"
      class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 sm:p-5 shadow-sm grid grid-cols-1 md:grid-cols-12 gap-3 items-end"
    >
      <div class="md:col-span-5">
        <label class="block text-xs font-bold uppercase tracking-wide text-slate-600 mb-1">
          Título de la imagen
        </label>
        <input
          v-model="newTitle"
          type="text"
          placeholder="Ej. Piscina al atardecer"
          class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
        />
      </div>

      <div class="md:col-span-5">
        <label class="block text-xs font-bold uppercase tracking-wide text-slate-600 mb-1">
          Archivo (JPG, PNG, WEBP)
        </label>
        <input
          ref="fileInput"
          type="file"
          accept="image/jpeg,image/png,image/webp"
          @change="onFileChange"
          class="w-full rounded-lg border border-slate-300 bg-slate-50 px-3 py-1.5 text-sm text-slate-700 file:mr-3 file:rounded-md file:border-0 file:bg-sky-50 file:px-3 file:py-1 file:text-xs file:font-semibold file:text-sky-700 hover:file:bg-sky-100"
        />
      </div>

      <div class="md:col-span-2">
        <button
          type="submit"
          :disabled="isUploading"
          class="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 disabled:opacity-60 transition-colors"
        >
          <i v-if="isUploading" class="fa-solid fa-circle-notch fa-spin"></i>
          <i v-else class="fa-solid fa-cloud-arrow-up"></i>
          <span>{{ isUploading ? "Subiendo..." : "Subir" }}</span>
        </button>
      </div>
    </form>

    <!-- Buscador -->
    <div class="mb-6 rounded-2xl bg-white border border-slate-100 p-4 shadow-sm flex items-center justify-between gap-3">
      <div class="relative flex-1">
        <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-sm"></i>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Buscar por título o usuario..."
          class="w-full rounded-lg border border-slate-300 pl-10 pr-4 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
        />
      </div>
      <span class="text-xs font-semibold text-slate-500 whitespace-nowrap">
        {{ filteredImages.length }} {{ filteredImages.length === 1 ? "imagen" : "imágenes" }}
      </span>
    </div>

    <!-- Loader -->
    <div v-if="isLoading" class="flex flex-col items-center justify-center py-20 text-slate-500">
      <i class="fa-solid fa-circle-notch fa-spin text-3xl text-sky-600 mb-3"></i>
      <p class="text-sm font-medium">Cargando galería...</p>
    </div>

    <!-- Vacío -->
    <div
      v-else-if="filteredImages.length === 0"
      class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm"
    >
      <div class="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-slate-400 text-2xl">
        <i class="fa-solid fa-images"></i>
      </div>
      <h3 class="text-base font-semibold text-slate-800">No hay imágenes para mostrar</h3>
      <p class="text-sm text-slate-500 mt-1">Sube una nueva imagen usando el formulario superior.</p>
    </div>

    <!-- Grid -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
      <div
        v-for="img in filteredImages"
        :key="img.id"
        class="group overflow-hidden rounded-2xl bg-white border border-slate-100 shadow-sm hover:shadow-md transition-shadow flex flex-col"
      >
        <div class="relative aspect-[4/3] bg-slate-100 overflow-hidden">
          <img
            :src="getImageUrl(img.url)"
            :alt="img.title || 'Imagen galería'"
            class="h-full w-full object-cover"
          />
          <button
            type="button"
            @click="handleDelete(img)"
            class="absolute top-2.5 right-2.5 inline-flex h-8 w-8 items-center justify-center rounded-lg bg-red-600/90 text-white hover:bg-red-700 shadow transition-colors"
            title="Eliminar imagen"
          >
            <i class="fa-solid fa-trash-can text-xs"></i>
          </button>
        </div>
        <div class="p-3.5">
          <p class="text-sm font-semibold text-slate-800 truncate">
            {{ img.title || "Sin título" }}
          </p>
          <p class="text-xs text-slate-400 mt-0.5 truncate">
            Subida por: {{ img.uploaded_by }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>
