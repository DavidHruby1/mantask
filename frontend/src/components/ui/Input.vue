<script lang="ts">
import { cva, type VariantProps } from 'class-variance-authority'

export const inputVariants = cva(
    [
        'w-full outline-none placeholder:text-foreground-placeholder',
        'disabled:pointer-events-none disabled:opacity-50',
        'transition-[border-color,background] duration-100 ease-in-out',
    ],
    {
        variants: {
            variant: {
                filled: [
                    'rounded-lg border border-border-default bg-surface-field',
                    'font-normal text-foreground-secondary',
                    'focus-visible:border-border-focus focus-visible:bg-surface-field-focus',
                    'focus-visible:placeholder:text-foreground-placeholder-focus',
                ],
                // Title-like input. Ignores `size`, its typography is fixed.
                transparent: [
                    'border-b-3 border-transparent px-0 py-1',
                    'text-3xl font-semibold text-foreground-primary',
                    'focus-visible:border-border-underline',
                ],
            },
            // Size classes depend on the variant, so they live in `compoundVariants` below.
            size: {
                sm: null,
                md: null,
                lg: null,
            },
        },
        compoundVariants: [
            { variant: 'filled', size: 'sm', class: 'px-2.5 py-2 text-sm' },
            { variant: 'filled', size: 'md', class: 'px-3 py-2.5 text-base' },
            { variant: 'filled', size: 'lg', class: 'px-4 py-3 text-lg' },
        ],
        defaultVariants: {
            variant: 'filled',
            size: 'md',
        },
    },
)

export type InputVariants = VariantProps<typeof inputVariants>
</script>

<script setup lang="ts">
import { ref, useTemplateRef, type HTMLAttributes } from 'vue'
import { Eye, EyeOff } from '@lucide/vue'
import { cn } from '@/utils/cn'

interface InputProps {
    variant?: InputVariants['variant']
    size?: InputVariants['size']
    class?: HTMLAttributes['class']
    type?: 'text' | 'number' | 'email' | 'password'
    placeholder?: string
    disabled?: boolean
    required?: boolean
    error?: string
}

defineOptions({ inheritAttrs: false })

const inputEl = useTemplateRef<HTMLInputElement>("input-el")
defineExpose({focus: () => inputEl.value?.focus()})

const props = withDefaults(defineProps<InputProps>(), {
    type: 'text',
    disabled: false,
    required: false,
})

const inputModel = defineModel<string>()

const inputType = ref(props.type)
const isPasswordVisible = ref(false)

function togglePasswordVisibility(): void {
    isPasswordVisible.value = !isPasswordVisible.value
    inputType.value = isPasswordVisible.value ? 'text' : 'password'
}
</script>

<template>
    <div class="relative w-full">
        <input
            ref="input-el"
            v-model="inputModel"
            v-bind="$attrs"
            :type="inputType"
            :class="
                cn(
                    inputVariants({ variant: props.variant, size: props.size }),
                    // State, not a variant: room for the password toggle button.
                    props.type === 'password' && 'pr-10',
                    props.class,
                )
            "
            :placeholder="props.placeholder"
            :disabled="props.disabled"
            :required="props.required"
            :aria-invalid="Boolean(props.error)"
        />
        <button
            v-if="props.type === 'password'"
            :aria-label="isPasswordVisible ? 'Hide password' : 'Show password'"
            type='button'
            class="absolute right-4 top-1/2 -translate-y-1/2 cursor-pointer"
            @pointerdown.prevent
            @click="togglePasswordVisibility"
        >
            <Eye
                v-if="isPasswordVisible"
                :size="20"
                :stroke-width="1.25"
                color="rgba(255,255,255,0.58)"
                class="shrink-0"
                aria-hidden="true"
            />
            <EyeOff
                v-else
                :size="20"
                :stroke-width="1.25"
                color="rgba(255,255,255,0.58)"
                class="shrink-0"
                aria-hidden="true"
            />
        </button>
        <p v-if="props.error" class="w-full text-sm text-red-700">
            {{ props.error }}
        </p>
    </div>
</template>

<style scoped>
input:-webkit-autofill,
input:-webkit-autofill:hover,
input:-webkit-autofill:focus {
    -webkit-text-fill-color: var(--color-foreground-secondary);
    caret-color: var(--color-foreground-secondary);
    box-shadow: 0 0 0 1000px var(--color-surface-field) inset;
    transition: background-color 9999s ease-out;
}
</style>
