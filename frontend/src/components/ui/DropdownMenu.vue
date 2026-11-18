<script setup lang="ts">
import { cva } from 'class-variance-authority'
import { cn } from '@/utils/cn'
import { ref, nextTick } from 'vue'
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
    menuTitle?: string | [string, string]
    variant?: 'default' | 'chip' | 'field' | 'columns'
}

const buttonVariants = cva('flex items-center gap-3 cursor-pointer', {
    variants: {
        variant: {
            default: '',
            chip: 'gap-2 rounded-md bg-surface-raised px-2 py-1.5 text-base hover:bg-surface-raised-hover',
            field: `
                w-full gap-2 rounded-md bg-surface-raised px-2 py-1.5 text-base hover:bg-surface-raised-hover
                transition-[background] duration-100 ease-in-out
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
const menu = ref<HTMLDivElement | null>(null)

async function toggleDropdown() {
    const metrics = {
        spaceAboveMenu: 0,
        spaceBelowMenu: 0,
        spaceRightMenu: 0,
        spaceLeftMenu: 0
    }

    if (isOpen.value) {
        isOpen.value = false
        return
    }

    isOpen.value = !isOpen.value
    opensUpward.value = false
    opensRight.value = true

    await nextTick()

    if (!menu.value) return

    const rectMenu = menu.value.getBoundingClientRect()
    metrics.spaceAboveMenu = rectMenu.top
    metrics.spaceBelowMenu = window.innerHeight - rectMenu.bottom
    metrics.spaceLeftMenu = rectMenu.left
    metrics.spaceRightMenu = window.innerWidth - rectMenu.right

    opensUpward.value = metrics.spaceBelowMenu <= window.innerHeight * 0.05
    opensRight.value = metrics.spaceRightMenu >= window.innerWidth * 0.03
}
</script>

<template>
    <div class="relative inline-block">
        <button
            :aria-label="props.iconOnly ? props.text : undefined"
            :aria-expanded="isOpen"
            :disabled="props.disabled"
            :class="cn(
                buttonVariants({ variant: props.variant === 'columns' ? 'field' : props.variant }),
                props.class,
                isOpen && props.openClass
            )"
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
                class="min-w-0 truncate"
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
            v-if="isOpen"
            class="fixed inset-0 z-40"
            aria-hidden="true"
            @click="isOpen = false"
        ></div>

        <div
            v-if="isOpen"
            ref="menu"
            class="
                absolute z-50 min-w-full max-w-[calc(100vw-2rem)] max-h-80
                overflow-y-auto p-1 text-base text-foreground-primary
                bg-surface-raised border border-border-raised rounded-lg shadow-lg shadow-black/25
                [&_li]:rounded-md [&_li]:px-2 [&_li]:py-1.5 [&_li]:wrap-break-word
                [&_li:hover]:bg-surface-raised-hover
                [&_li:focus-within]:bg-surface-raised-hover
            "
            :class="{
                'top-full mt-1': !opensUpward,
                'bottom-full mb-1': opensUpward,
                'left-0': opensRight,
                'right-0': !opensRight,
                'w-max': props.variant !== 'columns',
                'w-96': props.variant === 'columns',
            }"
            @click="props.hideOnClick ? isOpen = false : undefined"
        >
            <div v-if="props.variant === 'columns'" class="grid grid-flow-col auto-cols-fr gap-2">
                <div class="min-w-0">
                    <h3 v-if="props.menuTitle" class="px-2 pb-1 text-sm text-foreground-muted">
                        {{ props.menuTitle[0] }}
                    </h3>
                    <ul class="flex flex-col gap-1 list-none">
                        <slot name="first" />
                    </ul>
                </div>
                <div v-if="$slots.second" class="min-w-0">
                    <h3 v-if="props.menuTitle" class="px-2 pb-1 text-sm text-foreground-muted">
                        {{ props.menuTitle[1] }}
                    </h3>
                    <ul class="flex flex-col gap-1 list-none">
                        <slot name="second" />
                    </ul>
                </div>
            </div>

            <template v-else>
                <h3 v-if="props.menuTitle" class="px-2 pb-1 text-sm text-foreground-muted">
                    {{ props.menuTitle }}
                </h3>
                <ul class="flex flex-col gap-1 list-none">
                    <slot />
                </ul>
            </template>
        </div>
    </div>
</template>

<style scoped>
ul, ul * {
    cursor: pointer;
}
</style>
