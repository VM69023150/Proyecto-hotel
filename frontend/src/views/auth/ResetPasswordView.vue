<script setup>
import {ref, computed, onMounted} from 'vue';
import { useRoute, useRouter } from 'vue-router';
import Swal from 'sweetalert2';
import { resetPassword } from '../../services/authService';
import PasswordInput from '../../components/form/PasswordInput.vue';
import { useSiteConfig } from "../../composables/useSiteConfig";

const { logoUrl, hotelName, handleLogoError, loadSiteConfig } = useSiteConfig();

const route = useRoute();
const router = useRouter();

const token = ref("");
const newPassword = ref("");
const confirmPassword = ref("");
const isLoading = ref(false);
const errorMessage = ref("");

onMounted(()=>{
    loadSiteConfig();
    token.value = route.query.token || "";
    if (!token.value){
        errorMessage.value = "No se encontro un token de recuperacion valido en el enlace. Solicita uno de nuevo";
    }
});

const passwordsMatch = computed(() => {
    if(!newPassword.value || !confirmPassword.value) return true;
    return newPassword.value === confirmPassword.value;
});

const isFormInvalid = computed(()=>{
    return(
        !token.value ||
        !newPassword.value.trim() ||
        !confirmPassword.value.trim() ||
        !passwordsMatch.value
    );
});

const handleResetPassword = async () =>{
    if (!token.value){
        errorMessage.value = "Token de recuperacion ausente o invalido.";
        return;
    }
    if (!passwordsMatch.value){
        errorMessage.value = "Las contraseñas no coinciden.";
        return;
    }
    isLoading.value = true;
    errorMessage.value = "";

    try {
        const response = await resetPassword(token.value, newPassword.value);
        await Swal.fire({
            icon:"success",
            title:"Contraseña actualizada!",
            text:
                response.message ||
                "Tu contraseña se ha reestablecido correctamente",
            confirmButtonColor: "#0284c7"
        });
        router.push("/login")
    } catch (error) {
        const detail = error.response?.data?.detail;
        if(Array.isArray(detail)){
            errorMessage.value = detail.map((err) => err.msg).join(", ");
        } else {
            errorMessage.value = 
            detail ||
            error.response?.data?.message ||
            "El enlace es invalido o ha expirado. Solicita uno nuevo.";
        }
    } finally {
        isLoading.value = false
    };
};

</script>

<template>
    <div class="bg-white rounded-2xl shadow-xl border border-slate-100 p-6 sm:p-8">
        <!-- Logo -->
        <div class="flex justify-center mb-4">
            <img :src="logoUrl" :alt="hotelName" @error="handleLogoError" class="h-20 w-auto object-contain rounded-lg" />
        </div>


        <div class="text-center mb-6">
            <div class="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-sky-100 text-sky-600">
            <i class="fa-solid fa-lock text-lg"></i>
            </div>
            <h2 class="text-2xl font-bold text-slate-800">
            Restablecer contraseña
            </h2>
            <p class="mt-1.5 text-sm text-slate-500">
            Ingresa y confirma tu nueva contraseña para acceder a tu cuenta.
            </p>
        </div>


        <form @submit.prevent="handleResetPassword" class="space-y-4">
            <!-- Nueva Contraseña -->
            <div>
                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                    Nueva Contraseña
                </label>
                <PasswordInput
                    v-model="newPassword"
                    placeholder="••••••••"
                    :disable="isLoading || !token"
                    required
                />
            </div>


            <!-- Confirmar Nueva Contraseña -->
            <div>
                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                    Confirmar Contraseña
                </label>
                <PasswordInput
                    v-model="confirmPassword"
                    placeholder="••••••••"
                    :disable="isLoading || !token"
                    :error="!passwordsMatch ? 'Las contraseñas no coinciden.' : ''"
                    required
                />
            </div>


            <!-- Alerta de Error -->
            <div
                v-if="errorMessage"
                class="rounded-lg bg-red-50 border border-red-200 px-3.5 py-2.5 text-xs text-red-700 text-center"
                role="alert"
            >
                <i class="fa-solid fa-triangle-exclamation mr-1.5"></i>
                <span>{{ errorMessage }}</span>
            </div>


            <!-- Botón Submit -->
            <button
                type="submit"
                :disable="isLoading || isFormInvalid"
                class="w-full flex items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 disabled:opacity-60 disabled:cursor-not-allowed transition-colors"
            >
                <i v-if="isLoading" class="fa-solid fa-circle-notch fa-spin"></i>
                <span>{{ isLoading ? "Actualizando..." : "Guardar nueva contraseña" }}</span>
            </button>
        </form>


        <div class="mt-6 flex items-center justify-between text-xs font-semibold">
            <router-link
                to="/forgot-password"
                class="text-slate-500 hover:text-sky-600 hover:underline"
            >
                Solicitar nuevo enlace
            </router-link>
            <router-link
                to="/login"
                class="text-sky-600 hover:text-sky-700 hover:underline"
            >
                Volver al login
            </router-link>
        </div>
    </div>
</template>