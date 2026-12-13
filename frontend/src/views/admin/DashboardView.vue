<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

const modules = [
    {
        title:"Galeria de imagenes",
        description:"Administrar imagenes del hotel",
        icon: "fa-solid fa-images",
        route: "/admin/gallery",
        accentBg: "bg-sky-100 text-sky-600 group-hover: bg-sky-600 group-hover: text-white"
    },
        {
        title:"Reservas",
        description:"Administrar reservas y huespedes",
        icon: "fa-solid fa-calendar-check",
        route: "/admin/reservetions",
        accentBg: "bg-emerald-100 text-emerald-600 group-hover: bg-emerald-600 group-hover: text-white"
    },
        {
        title:"Habitaciones",
        description:"Administrar habitaciones y tarifas",
        icon: "fa-solid fa-door-open",
        route: "/admin/rooms",
        accentBg: "bg-amber-100 text-amber-600 group-hover: bg-amber-600 group-hover: text-white"
    }
];
</script>
<template>
    <div class="p-4 sm:p-6">
        <div class="mb-6">
            <h2 class="text-2xl font-bold text-slate-800">Dashboard</h2>
            <p class="text-sm text-slate-500 mt-1">
                Selecciona un módulo para gestionar la operación de Hotel ADSO.
            </p>    
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div 
                v-for="item in modules"
                :key="item.route"
                @click="router.push(item.route)"
                class="group cursor-pointer rounded-2xl bg-white border border-slate-100 p-6 shadow-sm transition-all duration-200 hover:-translate-y-1.5 hover:shadow-xl hover:border-sky-200 flex flex-col items-center text-center"
            >
                <div
                    class="flex h-16 w-16 items-center justify-center rounded-2xl text-3xl transition-colors duration-200"
                    :class="item.accentBg"
                >
                    <i :class="item.icon"></i>
                </div>
                <h3 class="mt-4 text-lg font-bold text-slate-800 group-hover:text-sky-600 transition-colors">
                    {{ item.title }}
                </h3>
                <p class="mt-1 text-sm text-slate-500">
                    {{ item.description }}
                </p>
            </div>
        </div>
    </div>
</template>