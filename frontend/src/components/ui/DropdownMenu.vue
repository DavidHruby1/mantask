<script lang="ts">
import { cva, type VariantProps } from 'class-variance-authority'

export const dropdownTriggerVariants = cva('flex cursor-pointer items-center', {
    variants: {
        variant: {
            plain: 'gap-3',
            chip: [
                'gap-2 rounded-md bg-surface-raised px-2 py-1.5 text-base',
                'hover:bg-surface-raised-hover transition-[background] duration-100 ease-in-out',
            ],
        },
    },
    defaultVariants: {
        variant: 'plain',
    },
})

export const dropdownPanelVariants = cva(
    [
        'absolute z-50 min-w-full max-w-[calc(100vw-2rem)] max-h-70 overflow-y-auto p-1',
        'rounded-lg border border-border-default bg-surface-raised shadow-lg shadow-black/25',
        'text-base text-foreground-primary',
        '[&_li]:rounded-md [&_li]:px-2 [&_li]:py-1.5 [&_li]:wrap-break-word',
        '[&_li:hover]:bg-surface-raised-hover [&_li:focus-within]:bg-surface-raised-hover',
    ],
    {
        variants: {
            layout: {
                list: 'w-max',
                columns: 'w-96',
            },
        },
        defaultVariants: {
            layout: 'list',
        },
    },
)

export type DropdownTriggerVariants = VariantProps<typeof dropdownTriggerVariants>
export type DropdownPanelVariants = VariantProps<typeof dropdownPanelVariants>
</script>

<script setup lang="ts">
import { cn } from '@/utils/cn'
import { ref } from 'vue'
import { ChevronDown } from '@lucide/vue'
import type { HTMLAttributes, Component } from 'vue'

interface DropdownMenuProps {
    text: string
    variant?: DropdownTriggerVariants['variant']
    layout?: DropdownPanelVariants['layout']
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
}

const props = withDefaults(defineProps<DropdownMenuProps>(), {
    iconOnly: false,
    hideChevron: false,
    hideOnClick: true,
    iconSize: 24,
    iconColor: 'currentColor',
    iconStrokeWidth: 1.5,
    disabled: false,
})

// 17.5 rem because I have max-h-70 on menu div
const rem = parseFloat(getComputedStyle(document.documentElement).fontSize)
const MENU_MAX_HEIGHT = 17.5 * rem
const MENU_MAX_WIDTH = props.layout === 'columns' ? 24 * rem : 16 * rem

const isOpen = ref<boolean>(false)
const opensDownward = ref<boolean>(true)
const opensRight = ref<boolean>(true)
const trigger = ref<HTMLButtonElement | null>(null)

function toggleDropdown() {
    if (isOpen.value) {
        isOpen.value = false
        return
    }

    if (!trigger.value) return

    const rect = trigger.value.getBoundingClientRect()
    const spaceBelow = window.innerHeight - rect.bottom
    const spaceRight = window.innerWidth - rect.right

    if (spaceBelow <= MENU_MAX_HEIGHT) opensDownward.value = false
    if (spaceRight <= MENU_MAX_WIDTH) opensRight.value = false

    isOpen.value = !isOpen.value
}
</script>

<template>
    <div class="relative inline-block">
        <button
            ref="trigger"
            :aria-label="props.iconOnly ? props.text : undefined"
            :aria-expanded="isOpen"
            :disabled="props.disabled"
            :class="cn(
                dropdownTriggerVariants({ variant: props.variant }),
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
            :class="cn(
                dropdownPanelVariants({ layout: props.layout }),
                opensDownward ? 'top-full mt-1' : 'bottom-full mb-1',
                opensRight ? 'left-0' : 'right-0',
            )"
            @click="props.hideOnClick ? isOpen = false : undefined"
        >
            <div v-if="props.layout === 'columns'" class="grid grid-flow-col auto-cols-fr gap-2">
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
