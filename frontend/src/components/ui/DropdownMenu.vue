<script lang="ts">
import { cva, type VariantProps } from 'class-variance-authority'

export const dropdownMenuVariants = cva('flex cursor-pointer items-center', {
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

export type DropdownMenuVariants = VariantProps<typeof dropdownMenuVariants>
</script>

<script setup lang="ts">
import { nextTick, ref, useTemplateRef, type HTMLAttributes } from 'vue'
import { ChevronDown } from '@lucide/vue'
import { cn } from '@/utils/cn'

interface DropdownMenuProps {
    variant?: DropdownMenuVariants['variant']
    hideOnClick?: boolean
    hideChevron?: boolean
    disabled?: boolean
    class?: HTMLAttributes['class']
    openClass?: HTMLAttributes['class']
    menuTitle?: string
}

const props = withDefaults(defineProps<DropdownMenuProps>(), {
    hideOnClick: true,
    hideChevron: false,
    disabled: false,
})

defineSlots<{
    // Trigger content: icon, label, ... For icon-only triggers add a `sr-only` label.
    trigger(): unknown
    // Menu items, expected to be `<li>` elements.
    default(): unknown
}>()

// 17.5 rem because I have max-h-70 on menu div
const rem = parseFloat(getComputedStyle(document.documentElement).fontSize)
const MENU_MAX_HEIGHT = 17.5 * rem
const MENU_MAX_WIDTH = 16 * rem

const isOpen = ref(false)
const opensDownward = ref(true)
const opensRight = ref(true)
const trigger = useTemplateRef<HTMLButtonElement>('trigger')
const menu = useTemplateRef<HTMLDivElement>('menu')

function getItems(): HTMLLIElement[] {
    return Array.from(menu.value?.querySelectorAll('li') ?? [])
}

// Focuses the item at `index` (wraps around). If the item contains its own control
// (button, input, ...), focus goes to that control so it keeps its native behavior.
function focusItem(index: number): void {
    const items = getItems()
    if (items.length === 0) return

    const item = items[(index + items.length) % items.length]!
    const control = item.querySelector<HTMLElement>('button, input, select, textarea, a[href]')

    if (control) {
        control.focus()
    } else {
        item.tabIndex = -1
        item.focus()
    }
}

async function open(focus?: 'first' | 'last'): Promise<void> {
    if (!trigger.value) return

    const rect = trigger.value.getBoundingClientRect()
    opensDownward.value = window.innerHeight - rect.bottom > MENU_MAX_HEIGHT
    opensRight.value = window.innerWidth - rect.right > MENU_MAX_WIDTH
    isOpen.value = true

    if (!focus) return
    await nextTick()
    focusItem(focus === 'first' ? 0 : -1)
}

function close(): void {
    // Focus inside the menu would be lost when the menu unmounts, so hand it back to the trigger.
    const hadFocus = menu.value?.contains(document.activeElement) ?? false
    isOpen.value = false
    if (hadFocus) trigger.value?.focus()
}

function onTriggerClick(event: MouseEvent): void {
    if (isOpen.value) {
        close()
        return
    }

    // `detail === 0` means the click came from the keyboard (Enter / Space), not the mouse.
    open(event.detail === 0 ? 'first' : undefined)
}

function onMenuClick(): void {
    if (props.hideOnClick) close()
}

function onKeydown(event: KeyboardEvent): void {
    const target = event.target as HTMLElement

    if (!isOpen.value) {
        if (target === trigger.value && (event.key === 'ArrowDown' || event.key === 'ArrowUp')) {
            event.preventDefault()
            open(event.key === 'ArrowDown' ? 'first' : 'last')
        }
        return
    }

    if (event.key === 'Escape') {
        // Don't let a surrounding modal close as well.
        event.stopPropagation()
        trigger.value?.focus()
        close()
        return
    }

    if (event.key === 'Tab') {
        // Let the browser move focus to the next element, just close the menu behind it.
        isOpen.value = false
        return
    }

    // Form fields inside items (e.g. a date input) use arrows and Enter themselves.
    if (target.matches('input, select, textarea')) return

    const items = getItems()
    const current = items.findIndex((item) => item.contains(document.activeElement))

    switch (event.key) {
        case 'ArrowDown':
            event.preventDefault()
            focusItem(current + 1)
            break
        case 'ArrowUp':
            event.preventDefault()
            focusItem(current === -1 ? -1 : current - 1)
            break
        case 'Home':
            event.preventDefault()
            focusItem(0)
            break
        case 'End':
            event.preventDefault()
            focusItem(-1)
            break
        case 'Enter':
        case ' ':
            // Plain `<li>` items have no native activation, so trigger their click handler.
            if (target instanceof HTMLLIElement) {
                event.preventDefault()
                target.click()
            }
            break
    }
}
</script>

<template>
    <div class="relative inline-block" @keydown="onKeydown">
        <button
            ref="trigger"
            type="button"
            aria-haspopup="true"
            :aria-expanded="isOpen"
            :disabled="props.disabled"
            :class="
                cn(
                    dropdownMenuVariants({ variant: props.variant }),
                    props.class,
                    // Caller's open-state classes go last so they win over `class` while open.
                    isOpen && props.openClass,
                )
            "
            @click="onTriggerClick"
        >
            <slot name="trigger" />

            <ChevronDown
                v-if="!props.hideChevron"
                :size="24"
                :stroke-width="1.5"
                class="ml-auto shrink-0"
                :class="{ 'rotate-180': isOpen }"
                aria-hidden="true"
            />
        </button>

        <div
            v-if="isOpen"
            class="fixed inset-0 z-40"
            aria-hidden="true"
            @click="close"
        ></div>

        <div
            v-if="isOpen"
            ref="menu"
            class="
                absolute z-50 w-max min-w-full max-w-[calc(100vw-2rem)] max-h-70 overflow-y-auto p-1
                rounded-lg border border-border-default bg-surface-raised shadow-lg shadow-black/25
                text-base text-foreground-primary
                [&_li]:rounded-md [&_li]:px-2 [&_li]:py-1.5 [&_li]:wrap-break-word [&_li]:outline-none
                [&_li:hover]:bg-surface-raised-hover [&_li:focus-within]:bg-surface-raised-hover
            "
            :class="[
                opensDownward ? 'top-full mt-1' : 'bottom-full mb-1',
                opensRight ? 'left-0' : 'right-0',
            ]"
            @click="onMenuClick"
        >
            <h3 v-if="props.menuTitle" class="px-2 pb-1 text-sm text-foreground-muted">
                {{ props.menuTitle }}
            </h3>
            <ul class="flex flex-col gap-1 list-none">
                <slot />
            </ul>
        </div>
    </div>
</template>

<style scoped>
ul, ul * {
    cursor: pointer;
}
</style>
