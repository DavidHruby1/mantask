<script setup lang="ts">
import { computed } from 'vue'
import { CalendarClock, CalendarSearch } from '@lucide/vue'
import { useTeamsStore } from '@/stores/teams'
import { TaskEffort, TaskPriority, fullName } from '@/interfaces'
import type { TaskRead } from '@/interfaces'

type Props = {
    task: TaskRead
}

const props = defineProps<Props>()
const teamsStore = useTeamsStore()

// Same labels and colors as the priority picker in AddTaskModal
const priorityOptions: Record<TaskPriority, { label: string; color: string }> = {
    [TaskPriority.LOW]: { label: 'Low', color: 'var(--color-blue)' },
    [TaskPriority.MEDIUM]: { label: 'Medium', color: 'var(--color-yellow)' },
    [TaskPriority.HIGH]: { label: 'High', color: 'var(--color-orange)' },
    [TaskPriority.URGENT]: { label: 'Urgent', color: 'var(--color-red)' },
}

// Same colors as the effort picker in AddTaskModal
const effortColors: Record<TaskEffort, string> = {
    [TaskEffort.XS]: 'var(--color-green)',
    [TaskEffort.S]: 'var(--color-blue)',
    [TaskEffort.M]: 'var(--color-yellow)',
    [TaskEffort.L]: 'var(--color-orange)',
    [TaskEffort.XL]: 'var(--color-red)',
}

const assigneeName = computed(() => {
    const members = teamsStore.membersByTeam[props.task.team_id] ?? []
    const assignee = members.find((member) => member.member_id === props.task.assignee_member_id)
    return assignee ? fullName(assignee) : undefined
})

// 'YYYY-MM-DD' -> 'D. M. YYYY'
function formatDate(date: string): string {
    const [year, month, day] = date.slice(0, 10).split('-')
    return `${Number(day)}. ${Number(month)}. ${year}`
}
</script>

<template>
    <div class="flex flex-col overflow-hidden rounded-lg border border-border-subtle bg-surface-raised text-foreground-primary shadow-xl transition-colors hover:bg-surface-modal">
        <div class="flex flex-col gap-1 px-3 pt-2 pb-1.5">
            <h3 class="line-clamp-2 text-lg font-semibold leading-tight tracking-tight wrap-anywhere">
                {{ task.title }}
            </h3>

            <!-- Hardcoded preview, replace with v-for over task layers -->
            <div class="flex flex-row flex-wrap gap-2 text-xs font-medium text-blue">
                <span>#mantask</span>
                <span>#backend</span>
            </div>

            <div v-if="task.priority || task.effort" class="flex items-center gap-2 text-xs">
                <span
                    v-if="task.priority"
                    class="rounded-full px-2 py-0.5 font-semibold text-foreground-on-light"
                    :style="{ backgroundColor: priorityOptions[task.priority].color }"
                >
                    {{ priorityOptions[task.priority].label }}
                </span>
                <span
                    v-if="task.effort"
                    class="text-sm font-semibold"
                    :style="{ color: effortColors[task.effort] }"
                >
                    {{ TaskEffort[task.effort] }}
                </span>
            </div>

            <p v-if="task.description" class="mt-1 line-clamp-1 text-sm text-foreground-muted wrap-anywhere">
                {{ task.description }}
            </p>

            <div
                v-if="task.due_date || task.review_date"
                class="mt-1 flex items-center gap-2 text-sm font-medium tabular-nums"
            >
                <span v-if="task.due_date" class="flex items-center gap-1.5">
                    <CalendarClock :size="16" :stroke-width="1.25" class="shrink-0" />
                    {{ formatDate(task.due_date) }}
                </span>
                <span
                    v-if="task.review_date"
                    class="flex items-center gap-1.5"
                    :class="task.due_date ? 'border-l border-border-default pl-2' : ''"
                >
                    <CalendarSearch :size="16" :stroke-width="1.25" class="shrink-0" />
                    {{ formatDate(task.review_date) }}
                </span>
            </div>
        </div>

        <footer class="flex items-center gap-2 border-t border-border-subtle bg-surface-canvas/25 px-3 py-1.5 text-sm font-medium">
            <!-- Avatar placeholder -->
            <span class="size-6 shrink-0 rounded-full bg-surface-highlight"></span>
            <span class="truncate" :class="assigneeName ? '' : 'text-foreground-muted'">
                {{ assigneeName ?? 'Unassigned' }}
            </span>
        </footer>
    </div>
</template>
