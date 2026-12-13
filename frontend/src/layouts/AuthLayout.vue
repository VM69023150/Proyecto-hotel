<script setup>
//No se necestia lógica en esta sección por ahora
</script>


<template>
    <div class="relative min-h-screen flex flex-col justify-center items-center bg-linear-to-br from-slate-100 via-slate-50 to-sky-100 px-4 py-8">
        <!-- Decoración radial de fondo -->
        <div class="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_20%_30%,rgba(14,165,233,0.12), transparent_45%)]">
        </div>


        <!--Botón para volver al inicio público-->
        <div class="relative z-10 w-full max-w-md flex justify-start">
            <RouterLink
                to="/"
                class="inline-flex items-center gap-2 text-sm font-medium text-slate-600 hover:text-sky-600 transition-colors"
            >
                <i class="fa-solid fa-arrow-left text-xs"></i>
                <span>Volver al inicio</span>
            </RouterLink>
        </div>


        <!--Contenedor principal-->
        <div class="relative z-10 w-full max-w-md">
            <RouterView />
        </div>
    </div>
</template>