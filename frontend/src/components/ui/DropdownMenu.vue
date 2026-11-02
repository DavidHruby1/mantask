<script setup lang="ts">
import { cva } from 'class-variance-authority'
import { cn } from '@/utils/cn'
import { ref } from 'vue'
import { ChevronDown } from '@lucide/vue'
import type { HTMLAttributes, Component } from 'vue'

interface DropdownMenuProps {
    text: string
    hideOnClick?: boolean
    textColor?: string
    iconOnly?: boolean
    hideChevron?: boolean
    icon?: Component
    iconSize?: number
    iconColor?: string
    iconStrokeWidth?: number
    disabled?: boolean
    class?: HTMLAttributes['class']
    openClass?: HTMLAttributes['class']
    variant?: 'default' | 'icon' | 'field'
}

const buttonVariants = cva('flex items-center gap-3 cursor-pointer', {
    variants: {
        variant: {
            default: '',
            icon: 'gap-2 rounded-md bg-surface-raised px-2 py-1.5 text-base hover:bg-surface-highlight',
            field: `
                w-full gap-2 rounded-t-md rounded-b-none bg-surface-raised px-2 pb-1.5 pt-[calc(--spacing(1.5)+3px)] text-base
                border-b-3 border-transparent hover:bg-surface-highlight
                transition-[border-color,background] duration-100 ease-in-out
            `,
        },
    },
    defaultVariants: {
        variant: 'default',
    },
})

const props = withDefaults(defineProps<DropdownMenuProps>(), {
    variant: 'default',
    iconOnly: false,
    hideChevron: false,
    hideOnClick: true,
    iconSize: 24,
    iconColor: 'currentColor',
    iconStrokeWidth: 1.5,
    disabled: false,
})

const isOpen = ref<boolean>(false)
const opensUpward = ref<boolean>(false)
const opensRight = ref<boolean>(false)
const trigger = ref<HTMLButtonElement | null>(null)

function toggleDropdown() {
    if (!isOpen.value && trigger.value) {
        const rect = trigger.value.getBoundingClientRect()
        const spaceAbove = rect.top
        const spaceBelow = window.innerHeight - rect.bottom

        const spaceLeft = rect.left
        const spaceRight = window.innerWidth - rect.right

        opensUpward.value = spaceAbove > spaceBelow
        opensRight.value = spaceRight > spaceLeft
    }
    isOpen.value = !isOpen.value
}
</script>

<template>
    <div class="relative inline-block">
        <button
            :aria-label="props.iconOnly ? props.text : undefined"
            :aria-expanded="isOpen"
            :disabled="props.disabled"
            :class="cn(
                buttonVariants({ variant: props.variant }),
                props.class,
                isOpen && props.openClass
            )"
            ref="trigger"
            type="button"
            @click="toggleDropdown"
        >
            <component
                v-if="props.icon"
                :is="props.icon"
                :size="props.iconSize"
                :color="props.iconColor"
                :stroke-width="props.iconStrokeWidth"
                class="shrink-0"
                aria-hidden="true"
            />

            <span
                v-if="!props.iconOnly"
                class="min-w-0 overflow-hidden whitespace-nowrap"
                :style="{ color: props.textColor }"
            >
                {{ props.text }}
            </span>

            <ChevronDown
                v-if="!props.hideChevron"
                :size="props.iconSize"
                :color="props.iconColor && props.iconColor"
                :stroke-width="props.iconStrokeWidth"
                class="ml-auto shrink-0"
                :class="{ 'rotate-180': isOpen }"
                aria-hidden="true"
            />
        </button>

        <div
            id="dropdown-overlay"
            v-if="isOpen && props.hideOnClick"
            class="fixed inset-0 z-40"
            aria-hidden="true"
            @click="isOpen = false"
        >

        </div>

        <ul
            v-if="isOpen"
            class="
                absolute z-50 w-max min-w-full max-w-[calc(100vw-2rem)] max-h-80
                flex flex-col gap-1 overflow-y-auto p-1 text-base text-foreground-primary
                bg-surface-raised border border-border-raised rounded-lg shadow-lg shadow-black/25 list-none
                [&>li]:rounded-md [&>li]:px-2 [&>li]:py-1.5 [&>li]:wrap-break-word
                [&>li]:transition-colors [&>li:hover]:bg-surface-highlight
                [&>li:focus-within]:bg-surface-highlight
            "
            :class="{
                'top-full mt-1': !opensUpward,
                'bottom-full mb-1': opensUpward,
                'left-0': opensRight,
                'right-0': !opensRight,
            }"
            @click="props.hideOnClick ? isOpen = false : undefined"
        >
            <slot />
        </ul>
    </div>
</template>

<style scoped>
ul, ul * {
    cursor: pointer;
}
</style>
