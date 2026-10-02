<script setup lang="ts">
import type { HTMLAttributes } from 'vue'
import { cva } from 'class-variance-authority'
import { cn } from '@/utils/cn'

interface ButtonProps {
    variant?: 'glass' | 'ghost' | 'transparent'
    size?: 'sm' | 'md' | 'lg'
    class?: HTMLAttributes['class']
    type?: 'button' | 'submit' | 'reset'
    disabled?: boolean
}

const props = withDefaults(defineProps<ButtonProps>(), {
    type: 'button',
    disabled: false,
})

const buttonVariants = cva(
    `inline-flex items-center justify-center
    rounded-lg font-medium
    transition-all duration-150
    disabled:pointer-events-none disabled:opacity-50`,
    {
        variants: {
            variant: {
                glass: 'btn-glass rounded-full [--btn-shadow:0_4px_18px_2px_rgba(0,0,0,0.08)] hover:[--btn-shadow:0_8px_28px_rgba(0,0,0,0.06)] focus-visible:ring-foreground-primary',
                ghost: `btn-ghost cursor-pointer rounded-full gap-3 border border-white/10 bg-white/5 text-foreground-muted shadow-none focus-visible:ring-foreground-primary
                    hover:border-white/20 hover:bg-white/10 hover:text-foreground-primary`,
                transparent: `cursor-pointer rounded-lg bg-transparent text-inherit shadow-none
                    hover:bg-surface-highlight hover:text-foreground-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-current/30`,
            },
            size: {
                sm: 'w-full h-8 px-3 text-sm',
                md: 'w-full h-10 px-4 text-base',
                lg: 'w-full h-12 px-6 text-lg',
            },
        },
        defaultVariants: {
            variant: 'glass',
            size: 'md',
        },
    },
)
</script>

<template>
    <button
        :class="
            cn(
                buttonVariants({
                    variant: props.variant,
                    size: props.size,
                }),
                props.class,
            )
        "
        :type="props.type"
        :disabled="props.disabled"
    >
        <slot />
    </button>
</template>

<style scoped>
/* Glass button (primary variant) */
.btn-glass {
    position: relative;
    z-index: 1;
    gap: 10px;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-top-color: rgba(255, 255, 255, 0.2);
    background:
        radial-gradient(circle at 22% 38%, rgba(255, 255, 255, 0.06) 0%, transparent 40%),
        radial-gradient(circle at 70% 62%, rgba(255, 255, 255, 0.04) 0%, transparent 45%),
        linear-gradient(160deg, rgba(30, 40, 58, 0.9) 0%, rgba(12, 16, 24, 0.95) 100%);
    -webkit-backdrop-filter: blur(24px) saturate(160%);
    backdrop-filter: blur(24px) saturate(160%);
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.15),
        inset 0 -5px 12px rgba(0, 0, 0, 0.4),
        var(--btn-shadow);
    color: rgba(255, 255, 255, 0.72);
    text-shadow: 0 1px 3px rgba(0, 0, 0, 0.5);
    cursor: pointer;
    overflow: hidden;
    isolation: isolate;
    transition:
        backdrop-filter 0.4s ease,
        -webkit-backdrop-filter 0.4s ease,
        box-shadow 0.4s ease,
        border-color 0.4s ease,
        color 0.3s ease,
        transform 0.15s ease,
        background 0.4s ease;
}

.btn-glass::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: inherit;
    pointer-events: none;
    background: linear-gradient(
        120deg,
        transparent 0%,
        rgba(255, 255, 255, 0.05) 22%,
        transparent 46%
    );
    opacity: 0.6;
    mix-blend-mode: screen;
}

/* Subtle radial pulse glow behind */
.btn-glass::after {
    content: '';
    position: absolute;
    inset: -2px;
    border-radius: inherit;
    background: radial-gradient(circle at 50% 50%, rgba(148, 163, 184, 0.15) 0%, transparent 70%);
    opacity: 0;
    filter: blur(8px);
    transition: opacity 0.45s ease;
    z-index: -1;
    pointer-events: none;
}

.btn-glass:hover {
    color: rgba(255, 255, 255, 0.9);
    border-color: rgba(255, 255, 255, 0.28);
    -webkit-backdrop-filter: blur(32px) saturate(200%);
    backdrop-filter: blur(32px) saturate(200%);
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.22),
        inset 0 -5px 12px rgba(0, 0, 0, 0.3),
        var(--btn-shadow),
        0 0 0 1px rgba(255, 255, 255, 0.08);
}

.btn-glass:hover::after {
    opacity: 1;
}

.btn-glass:active {
    transform: scale(0.98);
    color: rgba(255, 255, 255, 0.78);
    border-color: rgba(255, 255, 255, 0.15);
    border-top-color: rgba(200, 220, 255, 0.25);
    background:
        radial-gradient(circle at 22% 38%, rgba(255, 255, 255, 0.1) 0%, transparent 40%),
        radial-gradient(circle at 70% 62%, rgba(200, 220, 255, 0.06) 0%, transparent 45%),
        linear-gradient(160deg, rgba(30, 40, 58, 0.96) 0%, rgba(12, 16, 24, 0.98) 100%);
    -webkit-backdrop-filter: blur(18px) saturate(140%);
    backdrop-filter: blur(18px) saturate(140%);
    box-shadow:
        inset 0 2px 10px rgba(0, 0, 0, 0.5),
        inset 0 -3px 8px rgba(0, 0, 0, 0.4),
        0 2px 6px rgba(0, 0, 0, 0.15);
    transition: 50ms ease;
}

.btn-glass:active::before {
    background: linear-gradient(
        120deg,
        transparent 0%,
        rgba(200, 220, 255, 0.08) 22%,
        transparent 46%
    );
    opacity: 0.85;
}

.btn-glass:active::after {
    opacity: 0.4;
    background: radial-gradient(circle at 50% 50%, rgba(200, 220, 255, 0.12) 0%, transparent 70%);
}

.btn-glass:focus-visible {
    outline: none;
    color: rgba(255, 255, 255, 0.95);
    border-color: rgba(200, 220, 255, 0.28);
    -webkit-backdrop-filter: blur(30px) saturate(190%);
    backdrop-filter: blur(30px) saturate(190%);
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.16),
        inset 0 -5px 12px rgba(0, 0, 0, 0.28),
        0 8px 28px rgba(0, 0, 0, 0.32),
        0 0 0 1px rgba(255, 255, 255, 0.06),
        0 0 0 3px rgba(148, 163, 184, 0.22),
        0 0 24px rgba(148, 163, 184, 0.18);
}

.btn-glass:focus-visible::after {
    opacity: 1;
    background: radial-gradient(circle at 50% 50%, rgba(200, 220, 255, 0.16) 0%, transparent 72%);
}

.btn-ghost {
    background: rgba(255, 255, 255, 0.03);
    color: rgba(255, 255, 255, 0.58);
    -webkit-backdrop-filter: blur(18px) saturate(140%);
    backdrop-filter: blur(18px) saturate(140%);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.03);
    transition:
        background 0.25s ease,
        border-color 0.25s ease,
        color 0.25s ease,
        box-shadow 0.25s ease;
}

.btn-ghost:hover {
    background: rgba(255, 255, 255, 0.06);
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.05),
        0 0 0 1px rgba(255, 255, 255, 0.02);
}

.btn-ghost:active {
    transform: scale(0.99);
}

.btn-ghost:focus-visible {
    outline: none;
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.05),
        0 0 0 1px rgba(255, 255, 255, 0.06),
        0 0 0 3px rgba(148, 163, 184, 0.14);
}
</style>
