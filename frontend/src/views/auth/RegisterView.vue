<script setup>
import {ref, computed, onMounted} from 'vue';
import { useRouter } from 'vue-router';
import Swal from 'sweetalert2';
import { register } from '../../services/authService.js';
import PasswordImput from '../../components/form/PasswordInput.vue';
import { useSiteConfig } from "../../composables/useSiteConfig";

const { logoUrl, hotelName, handleLogoError, loadSiteConfig } = useSiteConfig();

onMounted(() => {
    loadSiteConfig();
});


const router = useRouter();
const isLoading = ref(false);
const errorMessage = ref("");

const form = ref({
    names: "",
    surname: "",
    document_type: "CC",
    document_number: "",
    email: "",
    password: ""
});

const confirmPassword = ref ("");

const passwordsMatch = computed(()=>{
    if(!form.value.password || !confirmPassword.value) return true;
    return form.value.password === confirmPassword.value;
});

const isFormInvalid = computed(()=>{
    return (
        !form.value.names.trim() || 
        !form.value.surname.trim() || 
        !form.value.document_type.trim() || 
        !form.value.document_number.trim() || 
        !form.value.email.trim() || 
        !form.value.password.trim() || 
        !confirmPassword.value ||
        !passwordsMatch.value
    );
});

const handleRegister = async ()=>{
    if(!passwordsMatch.value){
        errorMessage.value = "Las contraseñas mo coinciden";
        return;
    }
    isLoading.value = true;
    errorMessage.value = "";
    
    try {
        await register({
            ...form.value,
            names: form.value.names.trim(),
            surname: form.value.surname.trim(),
            document_number: form.value.document_number.trim(),
            email: form.value.email.trim(),
        });

        await Swal.fire({
           icon: "success",
           title: "¡Cuenta creada!",
           text: "Tu registro se completo correctamente. Ahora puedes iniciar sesion.",
           confirmButtonColor: "#0284c7"
        });
        router.push("/login");
    } catch (error) {
        errorMessage.value = 
        error.response?.data?.detail ||
        error.response?.data?.message ||
        error.message ||
        "Error de conexion";
    } finally {
        isLoading.value = false
    }
};
</script>

<template>
    <div class="bg-white rounded-2xl shadow-xl border border-slate-100 p-6 sm:p-8">
        <div class="flex justify-center mb-4">
            <img :src="logoUrl" :alt="hotelName" @error="handleLogoError" class="h-20 w-auto object-contain rounded-lg"/>
        </div>
        <h2 class="text-2x1 text-center font-bold text-sky-600 mb-1">
            Crear cuenta
        </h2>
        <p class="text-sm text-center text-slate-500 mb-6">
            Registrate como huesped para gestionar tus reservas.
        </p>
        <form @submit.prevent="handleRegister" class="space-y-4">
            <!-- Nombres y Apellidps -->
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                    <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                        Nombres
                    </label>
                    <input
                        v-model="form.names"
                        type="text"
                        placeholder="Juan"
                        :disabled="isLoading"
                        required
                        class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
                    />
                </div>
                <div>
                    <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                        Apellidos
                    </label>
                    <input
                        v-model="form.surname"
                        type="text"
                        placeholder="Pérez"
                        :disabled="isLoading"
                        required
                        class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
                    />
                </div>
            </div>
            <!-- Tipo y Numero de documento -->
            <div class="grid grid-cols-1 sm:grid-cols-12 gap-3">
                <div class="sm:col-span-5">
                    <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                        Tipo Doc.
                    </label>
                    <select
                        v-model="form.document_type"
                        :disabled="isLoading"
                        required
                        class="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
                    >
                        <option value="CC">Cédula de Ciudadanía</option>
                        <option value="CE">Cédula de Extranjería</option>
                        <option value="PAS">Pasaporte</option>
                        <option value="TI">Tarjeta de Identidad</option>
                        <option value="RC">Registro Civil</option>
                    </select>
                </div>
                <div class="sm:col-span-7">
                    <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                        Número de Documento
                    </label>
                    <input
                        v-model="form.document_number"
                        type="text"
                        placeholder="12345678"
                        :disabled="isLoading"
                        required
                        class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
                    />
                </div>
            </div>
            <!--Correo-->
            <div>
                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                    Correo Electrónico
                </label>
                <input
                    v-model="form.email"
                    type="email"
                    placeholder="juan.perez@correo.com"
                    :disabled="isLoading"
                    required
                    class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200 disabled:bg-slate-100"
                />
            </div>
            <!--Contraseña-->
            <div>
                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                    Contraseña
                </label>
                <PasswordImput v-model="form.password" :disable="isLoading" required />
            </div>
            <div>
                <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
                    Confirmar Contraseña
                </label>
                <PasswordImput
                    v-model="confirmPassword"
                    :disable="isLoading"
                    :error="!passwordsMatch ? 'Las contraseñas no coinciden.' : ''"
                    required
                />
            </div>
            <!--Error del backend-->
            <div
                v-if="errorMessage"
                class="rounded-lg bg-red-50 border border-red-200 px-3.5 py-2.5 text-xs text-red-700 text-center"
                role="alert"
            >
                <i class="fa-solid fa-triangle-exclamation mr-1.5"></i>
                <span>{{ errorMessage }}</span>
            </div>
            <!--Boton-->
            <button
                type="submit"
                :disabled="isLoading || isFormInvalid"
                class="w-full flex items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 disabled:opacity-60 disabled:cursor-not-allowed transition-colors"
            >
                <i v-if="isLoading" class="fa-solid fa-circle-notch fa-spin"></i>
                <span>{{ isLoading ? "Creando cuenta..." : "Crear mi cuenta" }}</span>
            </button>
            <!--Tiene cuenta creada?-->
            <hr class="my-4 border-slate-200" />
            <p class="text-center text-sm text-slate-600">
                    ¿Ya tienes una cuenta activa?
                <router-link
                    to="/login"
                    class="font-semibold text-sky-600 hover:text-sky-700 hover:underline"
                >
                    Inicia sesión aquí
                </router-link>
            </p>
        </form>
    </div>
</template>