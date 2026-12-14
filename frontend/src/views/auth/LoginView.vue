<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router"
import { login, getUserProfile } from "../../services/authService";
import PasswordInput from "../../components/form/PasswordInput.vue"; 
import { useSiteConfig } from "../../composables/useSiteConfig";

const { logoUrl, hotelName, handleLogoError, loadSiteConfig } = useSiteConfig();

onMounted(() => {
    loadSiteConfig();
});


const route = useRoute();
const router = useRouter();


const username = ref("");
const password = ref("");
const errorMessage = ref("");
const isLoading = ref(false);


const errors = ref({
    username : "",
    password : ""
});


const validate = () => {
    errors.value = {username: "", password: ""};
    if (!username.value) errors.value.username = "Correo requerido";
    if (!password.value) errors.value.password = "Contraseña requerida";

    return !errors.value.username && !errors.value.password;
}


const handleLogin = async () => {
    if(!validate()) return;
    isLoading.value = true;
    errorMessage.value = "";
    try{
        await login({
            username: username.value.trim(),
            password: password.value.trim()
        });
        const user = await getUserProfile();

        const redirectPath = typeof route.query.redirect === "string" && route.query.redirect.startsWith("/")
            ? route.query.redirect
            : null;

        if (redirectPath) {
            router.push(redirectPath);
        } else if (user?.role === "Admin") {
            router.push("/admin");
        } else {
            router.push("/");
        }
    } catch (error) {
        errorMessage.value = 
        error.response?.data?.detail || 
        error.response?.data?.message ||
        error.message ||
        "Error en la conexion con el servidor"
    } finally {
        isLoading.value = false;
    }
    return;
};
</script>


<template>
    <div class="bg-white rounded-2xl shadow-xl border border-slate-100 p-6 sm:p-8">
        <!--aquí va el logo-->
        <div class="flex justify-center mb-5">
            <img :src="logoUrl" :alt="hotelName" @error="handleLogoError" class="h-24 w-auto object-contain rounded-lg" />
        </div>
        <h2 class="text-2xl font-bold text-center text-slate-800 mb-1">
            Ingresa a tu cuenta
        </h2>
        <p class="text-sm text-center text-slate-500 mb-6">
            Bienvenido de nuevo, introduce tus credenciales
        </p>
        <form @submit.prevent="handleLogin" class="space-y-4">
            <!--email-->
            <div>
                <label class="block text-sm font-semibold text-slate-700">
                    Email
                </label>
                <input 
                    v-model="username"
                    type="email"
                    placeholder="Ingresa tu Email"
                    :disabled="isLoading"
                    class="w-full rounded-lg border px-3.5 py-2.5 text-sm text-slate-800 placeholder-slate-400 trasition-colors focus:outline-none focus:ting-2 disabled:bg-slate-100"
                    :class="
                        errors.username
                        ? 'border-red-500 focus:border-red-500 focus:ring-red-200'
                        : 'border-slate-300 focus:border-sky-500 focus:ring-sky-200'
                    "
                />
                <p v-if="errors.username" class="mt-1.5 text-xs text-red-600 flex items-center gap-1">
                    <i class="fa-solid fa-circle-exclamation"></i>
                    <span>{{ errors.username }}</span>
                </p>
            </div>
            <!--Contraseña-->
            <div>
                <div class="flex items-center justify-between mb-1.5">
                    <label class="block text-sm font-semibold text-slate-700">
                        Contraseña
                    </label>
                    <router-link
                        to="/forgot-password"
                        class="text-xs font-medium text-sky-600 hover:text-sky-700 hover:underline"
                    >
                        ¿Olvidaste tu contraseña?
                    </router-link>
                </div>
                <PasswordInput 
                    v-model="password"
                    placeholder="••••••••"
                    :error="errors.password"
                    :disable="isLoading"
                />
            </div>
            <!--Alerta de error-->
            <div
                v-if="errorMessage"
                class="flex items-center justify-between gap-2 rounded-lg bg-red-50 border border-red-200 px-3.5 py-2.5 text-xs text-red-700"
                role="alert"
            >
                <div class="flex items-center gap-2">
                    <i class="fa-solid fa-triangle-exclamation text-red-500"></i>
                    <span>{{ errorMessage }}</span>
                </div>
                <button
                type="button"
                @click="errorMessage = ''"
                class="text-red-400 hover:text-red-600"
                aria-label="Cerrar alerta"
                >
                    <i class="fa-solid fa-xmark"></i>
                </button>
            </div>
            <!--Botón submit-->
                  <button
                    type="submit"
                    :disabled="isLoading"
                    class="w-full flex items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 disabled:opacity-60 disabled:cursor-not-allowed transition-colors"
                >
                    <i v-if="isLoading" class="fa-solid fa-circle-notch fa-spin"></i>
                    <span>{{ isLoading ? "Ingresando..." : "Ingresar" }}</span>
                </button>
        </form>
        <p class="mt-6 text-center text-sm text-slate-600">
            ¿Aún no tienes cuenta?
            <router-link
                to="/register"
                class="font-semibold text-sky-600 hover:text-sky-700 hover:underline"
            >
                Registrarme
            </router-link>
        </p>
    </div>
</template>