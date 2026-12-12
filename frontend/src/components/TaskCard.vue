<script setup lang="ts">
import { CalendarClock } from '@lucide/vue'
import type { TaskRead } from '@/interfaces'

type Props = {
    task: TaskRead
}

defineProps<Props>()
</script>

<template>
    <div class="flex flex-col overflow-hidden rounded-lg border border-border-subtle bg-surface-raised text-foreground-primary shadow-xl transition-colors hover:bg-surface-modal">
        <div class="flex flex-col gap-1 px-3 pt-2.5 pb-3">
            <h3 class="text-lg font-semibold leading-tight text-foreground-secondary wrap-anywhere">
                {{ task.title }}
            </h3>

            <!-- Maybe v-for with many layers -->
            <div class="flex flex-row flex-wrap gap-2 text-sm text-blue">
                <span>{{ task.layer }}</span>
            </div>

            <div class="flex items-center gap-2 text-sm">
                <span class="rounded-full bg-surface-highlight px-2 py-0.5 text-xs font-semibold">
                    {{ task.priority }}
                </span>
                <span class="font-medium">{{ task.effort }}</span>
            </div>

            <div class="mt-2 flex items-center gap-2 text-xs">
                <CalendarClock
                    :size="16"
                    :stroke-width="1.25"
                    color="var(--color-foreground-primary)"
                    class="shrink-0"
                />
                <span>{{ task.due_date }}</span>
                <span class="border-l border-border-default pl-2">{{ task.review_date }}</span>
            </div>
        </div>

        <footer class="flex items-center justify-between gap-2 border-t border-border-subtle bg-surface-canvas/25 px-3 py-2 text-sm text-foreground-secondary">
            FOOTER
            <!-- Avatar -->
            <!-- Username -->
            <!-- Attachments -->
            <!-- Comments -->
        </footer>
    </div>
</template>
