<script setup>
import {ref, computed} from 'vue'

const props = defineProps({
    modelValue: {
        type: String,
        default: '',
    },
    placeholder: {
        type: String,
        default: '••••••••'
    },
    error: {
        type: String,
        default: ''
    },
    disable: {
        type: Boolean,
        default: false
    },
    required: {
        type: Boolean,
        default: false
    }
});

const emit = defineEmits(['update:modelValue']);
const visible = ref(false);
const inputType = computed(()=>(visible.value ? 'text' : 'password'));
const icon = computed(()=>(visible.value ? 'fa-solid fa-eye-slash' : 'fa-solid fa-eye'));
const toggle =()=>{
    if (!props.disable){
        visible.value = !visible.value;
    }
};
const model = computed({
    get: ()=> props.modelValue,
    set: (V)=> emit('update:modelValue', V),
})
</script>

<template>
    <div class="relative flex items-center">
        <input 
            :type="inputType"
            :placeholder="placeholder"
            :disable="disable"
            :required="required"
            v-model="model"
            class="w-full rounded-lg border px-3.5 py-2.5 text-sm text-slate-800 placeholder-slate-400 transition-colors focus:outline-none focus:ring-2 disabled:bg-slate-100 disabled:cursor-not-allowed"
            :class="
            error
                ?'border-red-500 focus:border-red-500 focus:ring-red-200'
                :'border-slate-300 focus:border-sky-200 focus:ring-sky-200'
            "
        />
        <button 
            type="button"
            @click="toggle"
            :disable="disable"
            tabindex="-1"
            class="absolute right-0 inset-y-0 px-3.5 flex items-center text-slate-400 hover:text-slate-600 focus:outline-none disabled: opacity-50"
            aria-label="Mostrar u ocultar contraseña"
        >
            <i :class="icon"></i>
        </button>
    </div>
    <p v-if="error" class="mt-1.5 text-xs text-red-600 flex items-center gap-1">
        <i class="fa-solid fa-circle-exclamation"></i>
        <span>{{ error }}</span>
    </p>
</template>