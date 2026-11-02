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
            class="relative h-5 w-9 shrink-0 rounded-full transition-colors duration-100"
            :class="checked ? 'bg-green' : 'bg-surface-highlight'"
        >
            <span
                class="absolute top-0.5 left-0.5 size-4 rounded-full bg-foreground-primary transition-transform duration-100"
                :class="{ 'translate-x-4': checked }"
            />
        </span>
        <span v-if="props.label">{{ props.label }}</span>
    </button>
</template>
