<script setup lang="ts">
import { ref, type HTMLAttributes } from 'vue'
import { cva } from 'class-variance-authority'
import { Eye, EyeOff } from '@lucide/vue'
import { cn } from '@/utils/cn'

interface InputProps {
    variant?: 'default' | 'transparent'
    size?: 'sm' | 'md' | 'lg'
    class?: HTMLAttributes['class']
    type?: 'text' | 'number' | 'email' | 'password'
    placeholder?: string
    disabled?: boolean
    required?: boolean
    error?: string
}

defineOptions({ inheritAttrs: false })

const props = withDefaults(defineProps<InputProps>(), {
    type: 'text',
    disabled: false,
    required: false,
})

const inputModel = defineModel<string>()

const inputVariants = cva(
    `w-full font-normal placeholder:font-normal
    disabled:pointer-events-none disabled:opacity-50
    transition-[border-color,background] duration-100 ease-in-out
    `,
    {
        variants: {
            // `size` must stay before `variant`: later classes win in cn(), so `transparent`
            // can override the horizontal padding coming from the size.
            size: {
                sm: 'px-2.5 py-2 text-sm',
                md: 'px-3 py-2.5 text-base',
                lg: 'px-4 py-3 text-lg',
            },
            variant: {
                // Keyboard focus uses the global `:focus-visible` outline from global.css.
                default: `
                    bg-surface-field text-foreground-secondary
                    border-1 border-border-default rounded-lg
                    placeholder:text-foreground-placeholder
                    focus-visible:bg-surface-field-focus
                    focus-visible:placeholder:text-foreground-placeholder-focus
                `,
                // Underline-only field: grey base line, accent line fills left to right on focus.
                // hover/focus-visible classes are plain defaults, override them via the `class` prop.
                transparent: `
                    px-1 text-foreground-primary outline-none
                    rounded-none border-0 border-b-2 border-border-default
                    placeholder:text-foreground-placeholder
                    hover:bg-white/5
                    bg-linear-to-r from-focus to-focus bg-no-repeat bg-origin-border
                    bg-position-[left_bottom] bg-size-[0%_2px]
                    focus-visible:bg-size-[100%_2px]
                    duration-150
                `,
            },
            hasPasswordToggle: {
                true: 'pr-10',
                false: null,
            },
        },
        defaultVariants: {
            size: 'md',
            variant: 'default',
        },
    },
)

const inputType = ref(props.type)
const isPasswordVisible = ref(false)

const togglePasswordVisibility = () => {
    isPasswordVisible.value = !isPasswordVisible.value
    inputType.value = isPasswordVisible.value ? 'text' : 'password'
}
</script>

<template>
    <span class="relative w-full">
        <input
            v-model="inputModel"
            v-bind="$attrs"
            :type="inputType"
            :class="
                cn(
                    inputVariants({
                        variant: props.variant,
                        size: props.size,
                        hasPasswordToggle: props.type === 'password',
                    }),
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
    </span>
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
