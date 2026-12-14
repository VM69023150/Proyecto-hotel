<script setup>
import {ref, onMounted, computed, watch} from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { getUserProfile, logout } from '../services/authService';
import { useSiteConfig } from '../composables/useSiteConfig';

const route = useRoute();
const router = useRouter();
const { siteConfig: site, logoUrl, handleLogoError, loadSiteConfig } = useSiteConfig();

const isLoading = ref(true);
const mobileMenuOpen = ref(false);
const userMenuOpen = ref(false);
const currentUser = ref(null);

const displayUserName = computed(() => {
    if (!currentUser.value) return '';
    const fullName = `${currentUser.value.names || ''} ${currentUser.value.surname || ''}`.trim();
    return fullName || currentUser.value.email;
});

const loadCurrentUser = async () => {
    const token = localStorage.getItem('token');
    if (!token) {
        currentUser.value = null;
        return;
    }
    try {
        currentUser.value = await getUserProfile();
    } catch {
        logout();
        currentUser.value = null;
    }
};

const handleLogout = () => {
    logout();
    currentUser.value = null;
    userMenuOpen.value = false;
    mobileMenuOpen.value = false;
    if (route.path === '/my-reservations') {
        router.push('/');
    }
};

const base = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000';

//Menu de respaldo alineado a mis rutas del router en caso de que site.menu no venga definido
const menuItems = computed(() => {
    if(site.value?.menu?.length){
        return site.value.menu;
    }
    return [
        {title: 'inicio', path: '/'},
        {title: 'Habitaciones', path:'/rooms'},
        {title: 'Galeria', path:'/gallery'}
    ];
});

const isNavActive = (path) => {
    if (!path) return false;
    if (path === '/') return route.path === '/';
    return route.path === path || route.path.startsWith(`${path}/`);
};

const normalizeExternalUrl = (url = '') => {
    const trimmed = String(url).trim();
    if (!trimmed) return '';
    if (/^https?:\/\//i.test(trimmed)) return trimmed;
    return `https://${trimmed}`;
};

const resolveSocialIcon = (icon) => {
    if(!icon) return 'fa-solid fa-globe';
    if(icon.startsWith('fa-')) return icon;
    const map = {
        'bi-facebook': 'fa-brands fa-facebook-f',
        'bi-instagram': 'fa-brands fa-instagram',
        'bi-whatsapp': 'fa-brands fa-whatsapp',
        'bi-twitter': 'fa-brands fa-x-twitter',
        'bi-youtube': 'fa-brands fa-youtube',
    };
    return map[icon] || 'fa-solid fa-globe';
};

const socialLinks = computed(() => {
    const items = [];
    const seen = new Set();

    const addItem = (name, rawUrl, icon) => {
        const url = normalizeExternalUrl(rawUrl);
        if (!url || seen.has(url.toLowerCase())) return;
        seen.add(url.toLowerCase());
        items.push({ name: name || 'Red social', url, icon: resolveSocialIcon(icon) });
    };

    if (Array.isArray(site.value?.social_networks)) {
        for (const social of site.value.social_networks) {
            if (social?.url) {
                addItem(social.name, social.url, social.icon);
            }
        }
    }
    if (site.value?.facebook_url) {
        addItem('Facebook', site.value.facebook_url, 'fa-brands fa-facebook-f');
    }
    if (site.value?.instagram_url) {
        addItem('Instagram', site.value.instagram_url, 'fa-brands fa-instagram');
    }
    return items;
});

onMounted(async () => {
    try {
        await loadSiteConfig(true);
    } finally{
        isLoading.value = false;
    }
    await loadCurrentUser();
});

watch(() => route.fullPath, () => {
    userMenuOpen.value = false;
    loadCurrentUser();
});
</script>

<template>
  <div class="flex flex-col min-h-screen bg-slate-50 text-slate-800">
    <!-- NAVBAR -->
    <header class="sticky top-0 z-50 bg-slate-900 text-white shadow-md">
      <nav class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <!-- Brand / Logo -->
          <router-link
            to="/"
            class="flex items-center gap-3 text-white hover:opacity-90 transition-opacity"
            @click="mobileMenuOpen = false"
          >
            <img
              :src="logoUrl"
              :alt="site.hotel_name || 'Logo'"
              @error="handleLogoError"
              class="h-10 w-10 object-contain rounded"
            />
            <span class="font-bold text-lg tracking-wide">
              {{ site.hotel_name || 'Cargando...' }}
            </span>
          </router-link>


          <!-- Enlaces Desktop -->
          <div class="hidden md:flex items-center gap-6">
            <router-link
              v-for="item in menuItems"
              :key="item.path"
              :to="item.path"
              class="text-sm font-medium transition-colors py-1 border-b-2"
              :class="
                isNavActive(item.path)
                  ? 'text-white font-semibold border-sky-400'
                  : 'text-slate-300 border-transparent hover:text-white hover:border-slate-600'
              "
            >
              {{ item.title }}
            </router-link>


            <!-- Usuario autenticado o botón Ingresar (Desktop) -->
            <div v-if="currentUser" class="relative ml-2">
              <button
                type="button"
                @click="userMenuOpen = !userMenuOpen"
                class="inline-flex items-center gap-2.5 px-3.5 py-1.5 text-sm font-medium text-white bg-sky-600/20 border border-sky-500/40 rounded-lg hover:bg-sky-600/35 transition-colors"
              >
                <span class="h-2 w-2 rounded-full bg-emerald-400"></span>
                <i class="fa-solid fa-circle-user text-sky-300"></i>
                <span class="max-w-[160px] truncate">{{ displayUserName }}</span>
                <i
                  class="fa-solid fa-chevron-down text-[10px] text-slate-300 transition-transform duration-200"
                  :class="{ 'rotate-180': userMenuOpen }"
                ></i>
              </button>

              <div
                v-if="userMenuOpen"
                @click="userMenuOpen = false"
                class="fixed inset-0 z-20"
              ></div>

              <div
                v-if="userMenuOpen"
                class="absolute right-0 mt-2 w-60 rounded-xl bg-white text-slate-800 shadow-xl border border-slate-100 py-2 z-30"
              >
                <div class="px-4 py-2.5 border-b border-slate-100">
                  <p class="text-sm font-semibold text-slate-800 truncate">{{ displayUserName }}</p>
                  <p class="text-xs text-slate-500 truncate">{{ currentUser.email }}</p>
                </div>

                <div class="py-1">
                  <router-link
                    to="/my-reservations"
                    @click="userMenuOpen = false"
                    class="flex items-center gap-2.5 px-4 py-2 text-sm text-slate-700 hover:bg-slate-50 hover:text-sky-600 transition-colors"
                  >
                    <i class="fa-solid fa-calendar-check w-4 text-center text-sky-600"></i>
                    <span>Mis reservas</span>
                  </router-link>

                  <router-link
                    v-if="currentUser.role === 'Admin'"
                    to="/admin"
                    @click="userMenuOpen = false"
                    class="flex items-center gap-2.5 px-4 py-2 text-sm text-slate-700 hover:bg-slate-50 hover:text-sky-600 transition-colors"
                  >
                    <i class="fa-solid fa-gauge-high w-4 text-center text-sky-600"></i>
                    <span>Panel Admin</span>
                  </router-link>
                </div>

                <div class="px-3 pt-2 border-t border-slate-100">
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

            <router-link
              v-else
              to="/login"
              class="ml-2 inline-flex items-center gap-2 px-4 py-1.5 text-sm font-medium text-white border border-slate-500 rounded-lg hover:bg-sky-600 hover:border-sky-600 transition-colors"
            >
              <i class="fa-solid fa-right-to-bracket text-xs"></i>
              <span>Ingresar</span>
            </router-link>
          </div>


          <!-- Botón Menú Móvil -->
          <div class="md:hidden">
            <button
              type="button"
              @click="mobileMenuOpen = !mobileMenuOpen"
              class="inline-flex items-center justify-center p-2 rounded-md text-slate-300 hover:text-white hover:bg-slate-800 focus:outline-none"
              aria-label="Abrir menú principal"
            >
              <i :class="mobileMenuOpen ? 'fa-solid fa-xmark text-xl' : 'fa-solid fa-bars text-xl'"></i>
            </button>
          </div>
        </div>


        <!-- Menú Desplegable Móvil -->
        <div v-show="mobileMenuOpen" class="md:hidden pb-4 pt-2 border-t border-slate-800 space-y-1">
          <router-link
            v-for="item in menuItems"
            :key="item.path"
            :to="item.path"
            @click="mobileMenuOpen = false"
            class="block px-3 py-2 rounded-md text-base font-medium transition-colors"
            :class="
              isNavActive(item.path)
                ? 'bg-slate-800 text-white font-semibold border-l-2 border-sky-400'
                : 'text-slate-300 hover:text-white hover:bg-slate-800'
            "
          >
            {{ item.title }}
          </router-link>


          <div class="pt-2 px-3 space-y-2 border-t border-slate-800">
            <template v-if="currentUser">
              <div class="flex items-center gap-2.5 px-2 py-1 text-sm text-slate-200">
                <span class="h-2 w-2 rounded-full bg-emerald-400 shrink-0"></span>
                <span class="font-semibold truncate">{{ displayUserName }}</span>
              </div>
              <router-link
                to="/my-reservations"
                @click="mobileMenuOpen = false"
                class="flex items-center justify-center gap-2 w-full px-4 py-2 text-sm font-medium text-white bg-slate-800 rounded-lg hover:bg-slate-700 transition-colors"
              >
                <i class="fa-solid fa-calendar-check"></i>
                <span>Mis reservas</span>
              </router-link>
              <router-link
                v-if="currentUser.role === 'Admin'"
                to="/admin"
                @click="mobileMenuOpen = false"
                class="flex items-center justify-center gap-2 w-full px-4 py-2 text-sm font-medium text-white bg-sky-600 rounded-lg hover:bg-sky-500 transition-colors"
              >
                <i class="fa-solid fa-gauge-high"></i>
                <span>Panel Admin</span>
              </router-link>
              <button
                type="button"
                @click="handleLogout"
                class="flex items-center justify-center gap-2 w-full px-4 py-2 text-sm font-medium text-red-200 bg-red-600/20 border border-red-500/40 rounded-lg hover:bg-red-600 hover:text-white transition-colors"
              >
                <i class="fa-solid fa-right-from-bracket"></i>
                <span>Cerrar sesión</span>
              </button>
            </template>
            <router-link
              v-else
              to="/login"
              @click="mobileMenuOpen = false"
              class="flex items-center justify-center gap-2 w-full px-4 py-2 text-sm font-medium text-white bg-sky-600 rounded-lg hover:bg-sky-500 transition-colors"
            >
              <i class="fa-solid fa-right-to-bracket"></i>
              <span>Ingresar</span>
            </router-link>
          </div>
        </div>
      </nav>
    </header>


    <!-- CONTENIDO DINÁMICO -->
    <main class="grow">
      <router-view />
    </main>


    <!-- FOOTER -->
    <footer id="contacto-footer" class="bg-slate-900 text-slate-300 pt-12 pb-6 mt-12">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="grid grid-cols-1 md:grid-cols-12 gap-8">
          <!-- Columna 1: Información del Hotel -->
          <div class="md:col-span-4">
            <h5 class="font-bold text-lg mb-3 text-sky-400">
              {{ site.hotel_name || 'Hotel' }}
            </h5>
            <p v-if="site.nit" class="text-xs text-slate-400 mb-2">
              NIT: {{ site.nit }}
            </p>
            <p class="text-sm text-slate-400 leading-relaxed">
              Disfruta de la mejor experiencia en Puerto Asís, conectando con la naturaleza y el confort.
            </p>


            <!-- Redes Sociales -->
            <div v-if="socialLinks.length" class="flex flex-wrap items-center gap-3 mt-4">
              <a
                v-for="social in socialLinks"
                :key="social.url"
                :href="social.url"
                target="_blank"
                rel="noopener noreferrer"
                :title="social.name"
                :aria-label="social.name"
                class="w-9 h-9 rounded-full bg-slate-800 flex items-center justify-center text-slate-200 hover:bg-sky-600 hover:text-white transition-colors"
              >
                <i :class="social.icon"></i>
              </a>
            </div>
          </div>


          <!-- Columna 2: Contacto -->
          <div class="md:col-span-3">
            <h5 class="font-bold text-base text-white mb-3">Contacto</h5>
            <ul class="space-y-2.5 text-sm text-slate-400">
              <li v-if="site.address" class="flex items-start gap-2.5">
                <i class="fa-solid fa-location-dot text-sky-400 mt-1"></i>
                <span>{{ site.address }}</span>
              </li>
              <li v-if="site.phone" class="flex items-center gap-2.5">
                <i class="fa-solid fa-phone text-sky-400"></i>
                <span>{{ site.phone }}</span>
              </li>
              <li v-if="site.email" class="flex items-center gap-2.5">
                <i class="fa-solid fa-envelope text-sky-400"></i>
                <span class="break-all">{{ site.email }}</span>
              </li>
              <li v-if="site.check_in_time || site.check_out_time" class="pt-2 text-xs text-slate-400 border-t border-slate-800">
                <i class="fa-regular fa-clock text-sky-400 mr-1"></i>
                Check-in: {{ site.check_in_time || '--:--' }} | Check-out: {{ site.check_out_time || '--:--' }}
              </li>
            </ul>
          </div>


          <!-- Columna 3: Ubicación -->
          <div class="md:col-span-5">
            <h5 class="font-bold text-base text-white mb-3">Ubicación</h5>
            <div class="rounded-lg overflow-hidden shadow-md bg-slate-800 h-48">
              <iframe
                v-if="site.google_maps_embed"
                :src="site.google_maps_embed"
                class="w-full h-full border-0"
                allowfullscreen=""
                loading="lazy"
                referrerpolicy="no-referrer-when-downgrade"
              ></iframe>
              <div
                v-else
                class="w-full h-full flex flex-col items-center justify-center text-slate-400 text-sm gap-2"
              >
                <i class="fa-solid fa-map-location-dot text-2xl text-slate-500"></i>
                <span>Mapa no disponible</span>
              </div>
            </div>
          </div>
        </div>


        <hr class="my-6 border-slate-800" />


        <p class="text-center text-xs text-slate-500">
          © {{ new Date().getFullYear() }} {{ site.hotel_name || 'Todos los derechos reservados' }}. Todos los derechos reservados.
        </p>
      </div>
    </footer>
  </div>
</template>