<script setup>
    import { ref, onMounted, watch } from 'vue';
    import { useRoute, useRouter } from 'vue-router';
    import { getUserProfile, logout } from '../services/authService';
    import { useSiteConfig } from '../composables/useSiteConfig';

    const route = useRoute();
    const router = useRouter();
    const { logoUrl, hotelName, handleLogoError, loadSiteConfig } = useSiteConfig();

    const user = ref(null);
    const errorMessage = ref("");
    const isLoading = ref(false);
    const sidebarCollapsed = ref(false);
    const mobileSidebarOpen = ref(false);
    const userMenuOpen = ref(false);

    const menuItems = [
        {
            label: "Dashboard",
            path: "/admin/dashboard",
            icon: "fa-solid fa-gauge-high"
        },
        {
            label: "Galeria",
            path: "/admin/gallery",
            icon: "fa-solid fa-images"
        },
        {
            label: "Reservas",
            path: "/admin/reservations",
            icon: "fa-solid fa-calendar-check"
        },
        {
            label: "Habitaciones",
            path: "/admin/rooms",
            icon: "fa-solid fa-door-open"
        },
        {
            label: "Usuarios",
            path: "/admin/users",
            icon: "fa-solid fa-users"
        },
        {
            label: "Configuracion",
            path: "/admin/config",
            icon: "fa-solid fa-gear"
        }
    ];

    const toggleSidebar = () => {
        if (window.innerWidth < 768) {
            mobileSidebarOpen.value = !mobileSidebarOpen.value;
        } else {
            sidebarCollapsed.value = !sidebarCollapsed.value;
        }
    };

    watch(() => route.fullPath, () => {
        mobileSidebarOpen.value = false;
        userMenuOpen.value = false;
    });

    const loadProfile = async () => {
        isLoading.value = true;
        try {
            const profile = await getUserProfile();
            if (profile?.role !== "Admin"){
                router.push("/");
                return;
            }
            user.value = profile;
        } catch (error) {
            errorMessage.value = "Sesion expirada o invalida";
            console.error("Error de autenticacion: ", error);
            logout();
            router.push("/login")
        }  finally{
            isLoading.value = false
        }
    };

    const handleLogout = ()=>{
        userMenuOpen.value = false;
        logout();
        router.push("/login");
    }

    onMounted(()=>{
        loadProfile();
        loadSiteConfig();
    });
</script>
<template>
    <!--Contenedor-->
    <div class="min-h-screen flex bg-slate-100 overflow-x-hidden">
        <!--Overlay movil-->
        <div
            v-if="mobileSidebarOpen"
            @click="mobileSidebarOpen = false"
            class="fixed inset-0 z-30 bg-slate-900/60 md:hidden"
        ></div>

        <!--sidebar (drawer en movil, fija colapsable en desktop)-->
        <aside 
            class="fixed inset-y-0 left-0 z-40 bg-slate-900 text-slate-200 flex flex-col shrink-0 transition-all duration-300 w-64 md:static md:translate-x-0"
            :class="[
                mobileSidebarOpen ? 'translate-x-0' : '-translate-x-full',
                sidebarCollapsed ? 'md:w-[72px]' : 'md:w-60'
            ]"
        >
            <!--Header del sidebar-->
            <div class="h-16 flex items-center justify-between md:justify-center px-4 border-b border-slate-800">
                <div
                    class="flex items-center gap-2.5 text-base font-bold tracking-wide text-white truncate"
                    :class="sidebarCollapsed ? 'md:hidden' : ''"
                >
                    <img :src="logoUrl" :alt="hotelName" @error="handleLogoError" class="h-9 w-9 object-contain rounded-full shrink-0" />
                    <span class="truncate">{{ hotelName }} <span class="text-sky-400">Admin</span></span>
                </div>
                <i
                    class="fa-solid fa-hotel text-xl text-sky-400 hidden"
                    :class="sidebarCollapsed ? 'md:inline-block' : ''"
                ></i>
                <button
                    type="button"
                    @click="mobileSidebarOpen = false"
                    class="md:hidden rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white"
                    aria-label="Cerrar menú"
                >
                    <i class="fa-solid fa-xmark text-lg"></i>
                </button>
            </div>
            <!--Navegacion-->
            <nav class="flex-1 py-3 space-y-1 px-2 overflow-y-auto">
                <RouterLink
                    v-for="item in menuItems"
                    :key="item.path"
                    :to="item.path"
                    @click="mobileSidebarOpen = false"
                    active-class="bg-sky-600 text-white shadow-sm"
                    class="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-slate-300 hover:bg-slate-800 hover:text-white transition-colors"
                    :class="sidebarCollapsed ? 'md:justify-center' : '' "
                    :title="sidebarCollapsed ? item.label : '' "
                >
                    <i :class="item.icon" class="w-5 text-center text-base shrink-0"></i>
                    <span class="truncate" :class="sidebarCollapsed ? 'md:hidden' : ''">{{ item.label }}</span>
                </RouterLink>
            </nav>
            <!--ir al sitio publico-->
            <div class="p-2 border-t border-slate-800">
                <router-link
                    to="/"
                    @click="mobileSidebarOpen = false"
                    class="flex items-center gap-3 rounded-lg px-3 py-2.5 text-xs font-medium text-slate-400 hover:bg-slate-800 hover:text-white transition-colors"
                    :class="sidebarCollapsed ? 'md:justify-center' : ''"
                    title="Ver sitio público"
                >
                    <i class="fa-solid fa-arrow-up-right-from-square w-5 text-center shrink-0"></i>
                    <span :class="sidebarCollapsed ? 'md:hidden' : ''">Ver sitio público</span>
                </router-link>
            </div>
        </aside>
        <!--area principal-->
        <div class="flex-1 flex flex-col min-w-0">
            <!--Navegacion superior-->
            <header class="h-16 bg-white border-slate-200 shadow-xs px-4 flex items-center justify-between">
                <button
                    type="button"
                    @click="toggleSidebar"
                    class="inline-flex items-center justify-center rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 hover:text-slate-900 focus:outline-none transition-colors"
                    aria-label="Alternar menú lateral"
                >
                    <i class="fa-solid fa-bars"></i>
                </button>
                <!--Dropdown de usuario-->
                <div class="relative">
                    <button
                        type="button"
                        @click="userMenuOpen = !userMenuOpen"
                        class="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100 focus:outline-none transition-colors"
                    >
                        <i class="fa-solid fa-circle-user text-lg text-sky-600"></i>
                            <span class="hidden sm:inline capitalize font-semibold text-sky-700">
                                {{ user?.role }}:
                            </span>
                            <span class="max-w-[160px] sm:max-w-xs truncate">
                                {{ user?.email }}
                            </span>
                        <i
                            class="fa-solid fa-chevron-down text-xs text-slate-400 transition-transform duration-200"
                            :class="{ 'rotate-180': userMenuOpen }"
                        ></i>
                    </button>
                    <!--Overlay invisible para cerrar el menu al hacer click afuera-->
                    <div
                        v-if="userMenuOpen"
                        @click="userMenuOpen = false"
                        class="fixed inset-0 z-20"
                    ></div>
                    <!--Menu desplegable-->
                    <div
                        v-if="userMenuOpen"
                        class="absolute right-0 mt-2 w-60 rounded-xl bg-white shadow-lg border border-slate-100 py-2 z-30"
                    >
                        <div class="px-4 py-2 border-b border-slate-100">
                            <p class="text-sm font-semibold text-slate-800 truncate">
                                {{ user?.names }} {{ user?.surname }}
                            </p>
                            <p class="text-xs text-slate-500 truncate">{{ user?.email }}</p>
                        </div>
                        <div class="px-3 pt-2">
                            <button
                                type="button"
                                @click="handleLogout"
                                class="w-full flex items-center justify-center gap-2 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-xs font-semibold text-red-600 hover:bg-red-600 hover:text-white transition-colors"
                            >
                                <i class="fa-solid fa-right-from-bracket"></i>
                                <span>Cerrar sesión</span>
                            </button>
                        </div>
                    </div>
                </div>
            </header>
            <!--Contenido-->
            <main>
                <RouterView />
            </main>
        </div>
    </div>
</template>