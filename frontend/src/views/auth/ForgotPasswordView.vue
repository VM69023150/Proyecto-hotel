<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import Swal from 'sweetalert2';
import { forgotPassword } from '../../services/authService';
import { useSiteConfig } from "../../composables/useSiteConfig";

const { logoUrl, hotelName, handleLogoError, loadSiteConfig } = useSiteConfig();

onMounted(() => {
    loadSiteConfig();
});


const router = useRouter();
const email = ref("");
const isLoading = ref(false);
const errorMessage = ref(false);

const handleForgotPassword = async ()=> {
    if (!email.value.trim()){
        errorMessage.value = "Por favor ingresa tu correo electronico.";
        return;
    }
    isLoading.value = true;
    errorMessage.value = "";

    try {
        await forgotPassword(email.value.trim());
        await Swal.fire({
            icon:"info",
            title: "Solicitud enviada",
            text: "Si el correo esta registrado en nuestro sistema, recibiras instrucciones para reestablecer la contraseña",
            confirmButtonColor: "#0284c7"
        });
    } catch (error) {
        errorMessage.value = 
        error.response?.data?.detail ||
        error.response?.data?.message ||
        "No se pudo procesar la solicitud en este momento.";
    } finally {
        isLoading.value = false;
    }
};
</script>
<template>
    <div class="bg-white rounded-2xl shadow-xl border border-slate-100 p-6 sm:p-8">
        <div class="flex justify-center mb-4">
        <img :src="logoUrl" :alt="hotelName" @error="handleLogoError" class="h-20 w-auto object-contain rounded-lg" />
        </div>


        <div class="text-center mb-6">
        <div class="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-sky-100 text-sky-600">
            <i class="fa-solid fa-key text-lg"></i>
        </div>
        <h2 class="text-2xl font-bold text-slate-800">
            ¿Olvidaste tu contraseña?
        </h2>
        <p class="mt-1.5 text-sm text-slate-500">
            Ingresa tu correo electrónico registrado y te enviaremos los pasos para recuperarla.
        </p>
        </div>


        <form @submit.prevent="handleForgotPassword" class="space-y-4">
            <div>
                <label class="block text-sm font-semibold text-slate-700 mb-1.5">
                    Correo electrónico
                </label>
                <input
                    v-model="email"
                    type="email"
                    placeholder="ejemplo@correo.com"
                    :disable="isLoading"
                    required
                    class="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-800 placeholder-slate-400 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
                />
            </div>
            <div
                v-if="errorMessage"
                class="rounded-lg bg-red-50 border border-red-200 px-3.5 py-2.5 text-xs text-red-700 text-center"
                role="alert"
            >
                <i class="fa-solid fa-triangle-exclamation mr-1.5"></i>
                <span>{{ errorMessage }}</span>
            </div>
            <button
                type="submit"
                :disable="isLoading || !email"
                class="w-full flex items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 disabled:opacity-60 disabled:cursor-not-allowed transition-colors"
            >
                <i v-if="isLoading" class="fa-solid fa-circle-notch fa-spin"></i>
                <span>{{ isLoading ? "Enviando..." : "Enviar instrucciones" }}</span>
            </button>
        
        </form>


        <div class="mt-6 text-center">
        <router-link
            to="/login"
            class="inline-flex items-center gap-1.5 text-sm font-semibold text-sky-600 hover:text-sky-700 hover:underline"
        >
            <i class="fa-solid fa-chevron-left text-xs"></i>
            <span>Volver al inicio de sesión</span>
        </router-link>
        </div>
    </div>
</template>