<script setup lang="ts">
import type { HTMLAttributes } from 'vue'
import { cn } from '@/utils/cn'

interface SwitchProps {
    label?: string
    disabled?: boolean
    class?: HTMLAttributes['class']
}

const props = withDefaults(defineProps<SwitchProps>(), {
    disabled: false,
})

const checked = defineModel<boolean>({ default: false })
</script>

<template>
    <button
        type="button"
        role="switch"
        :aria-checked="checked"
        :disabled="props.disabled"
        :class="cn(
            'flex items-center gap-2 text-base text-foreground-primary cursor-pointer disabled:pointer-events-none disabled:opacity-50',
            props.class
        )"
        @click="checked = !checked"
    >
        <span
            class="relative h-6 w-11 shrink-0 rounded-md shadow-sm shadow-black/30 inset-ring inset-ring-border-default transition-colors duration-100"
            :class="checked ? 'bg-accent-strong' : 'bg-surface-highlight'"
        >
            <span
                class="absolute top-1 left-1 size-4 rounded-sm bg-foreground-primary shadow-sm shadow-black/30 transition-transform duration-100"
                :class="{ 'translate-x-5': checked }"
            />
        </span>
        <span v-if="props.label">{{ props.label }}</span>
    </button>
</template>
