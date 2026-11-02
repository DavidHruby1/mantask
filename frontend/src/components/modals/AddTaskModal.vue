<script setup lang="ts">
import { ref, computed } from 'vue'
import { tasksStore } from '@/stores/tasks'
import { useTeamsStore } from '@/stores/teams'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import DropdownMenu from '@/components/ui/DropdownMenu.vue'
import { X, Flag, ChartNoAxesColumn, BicepsFlexed } from '@lucide/vue'
import { TaskStatus, TaskPriority, TaskEffort } from '@/interfaces'
import type { AllowedStatus, TaskCreate } from '@/interfaces'

type Props = {
    addTaskStatus: AllowedStatus | null
    teamId: number
}
const props = defineProps<Props>()

const emit = defineEmits<{
    (e: 'close-add-task-modal'): void
}>()

const taskStore = tasksStore()
const teamsStore = useTeamsStore()

type FormState = {
    title: string
    status: AllowedStatus
    priority: TaskPriority | null
    effort: TaskEffort | null
    layers: string[]
    assigneeId: number | null
    reviewerId: number | null
    dueDate: string | null
    reviewDate: string | null
    description: string
}

const form = ref<FormState>(createInitialForm())
const isSubmitting = ref<boolean>(false)

const selectedTeam = computed(() => {
    return teamsStore.currentUserTeams.find((team) => team.id === props.teamId)!.name
})

const mutedColor = 'var(--color-foreground-muted)'

const statusOptions: Array<{ value: AllowedStatus; label: string; color: string }> = [
    { value: TaskStatus.BACKLOG, label: 'Backlog', color: mutedColor },
    { value: TaskStatus.TODO, label: 'To do', color: 'var(--color-priority-low)' },
    { value: TaskStatus.IN_PROGRESS, label: 'In progress', color: 'var(--color-priority-medium)' },
]

const priorityOptions: Array<{ value: TaskPriority | null; label: string; color: string }> = [
    { value: null, label: 'No priority', color: mutedColor },
    { value: TaskPriority.LOW, label: 'Low', color: 'var(--color-priority-low)' },
    { value: TaskPriority.MEDIUM, label: 'Medium', color: 'var(--color-priority-medium)' },
    { value: TaskPriority.HIGH, label: 'High', color: 'var(--color-priority-high)' },
    { value: TaskPriority.URGENT, label: 'Urgent', color: 'var(--color-priority-urgent)' },
]

const effortOptions: Array<{ value: TaskEffort | null; label: string; color: string }> = [
    { value: null, label: 'No effort', color: mutedColor },
    { value: TaskEffort.XS, label: 'XS', color: 'var(--color-effort-xs)' },
    { value: TaskEffort.S, label: 'S', color: 'var(--color-priority-low)' },
    { value: TaskEffort.M, label: 'M', color: 'var(--color-priority-medium)' },
    { value: TaskEffort.L, label: 'L', color: 'var(--color-priority-high)' },
    { value: TaskEffort.XL, label: 'XL', color: 'var(--color-priority-urgent)' },
]

const selectedPriority = computed(() => {
    return priorityOptions.find((option) => option.value === form.value.priority)!
})

const selectedEffort = computed(() => {
    return effortOptions.find((option) => option.value === form.value.effort)!
})

const selectedStatus = computed(() => {
    return statusOptions.find((option) => option.value === form.value.status)!
})

async function onCreateTask() {
    // function to validate form

    if (isSubmitting.value) return

    isSubmitting.value = true
    const payload: TaskCreate = {
        team_id: props.teamId,
        title: form.value.title.trim(),
        status: form.value.status,
        priority: form.value.priority,
        effort: form.value.effort,
        should_review: false,
    }

    emit('close-add-task-modal')
    const createdTask = await taskStore.createTask(payload)
    isSubmitting.value = false

    if (!createdTask) {
        console.error('Unable to create task. Please try again.')
        return
    }
}

function createInitialForm(): FormState {
    return {
        title: '',
        status: props.addTaskStatus ?? TaskStatus.BACKLOG,
        priority: null,
        effort: null,
        layers: [],
        assigneeId: null,
        reviewerId: null,
        dueDate: null,
        reviewDate: null,
        description: '',
    }
}

function resetForm() {
    form.value = createInitialForm()
    isSubmitting.value = false
}

/**
TODO:
- [ ] Continue making the form -> create the first section
    -> Make all the DropdownMenus
    -> Make it functional and stylish, have colors and labels inside the dropdowns
- [ ] Make form validation function
- [ ] Download markdown editor library and create description section
    -> Make it right away with expand animation
- [ ] Create backend endpoint to get member_id, because I wanna send assignee and reviewer directly with their member ids
- [ ] Remove should_review entirely - decide if review or not based on if reviewer empty or not
    -> Also will need to change rules in services I think
  */
</script>

<template>
    <div
        role="overlay"
        class="fixed inset-0 z-50 grid place-items-center backdrop-blur-xs bg-black/40 shadow-lg"
        @click.self="$emit('close-add-task-modal')"
    >
        <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="add-task-title"
            class="h-140 w-180 bg-surface-modal border border-border-modal shadow-lg rounded-lg"
        >
            <form
                class="flex h-full flex-col"
                @submit.prevent="onCreateTask"
            >
                <header class="flex items-center justify-between text-foreground-primary p-2">
                    <span class="-mt-1 text-md font-semibold">{{ selectedTeam }}</span>
                    <h2 class="-mt-1">&nbsp;> New task</h2>
                    <button type="button" class="ml-auto">
                        <X
                            :size="24"
                            :stroke-width="1.5"
                            color="var(--color-foreground-primary)"
                            class="shrink-0 cursor-pointer"
                            @click="$emit('close-add-task-modal')"
                        />
                    </button>
                </header>

                <section class="px-2" aria-label="Task details">
                    <Input
                        v-model="form.title"
                        variant="transparent"
                        placeholder="Add title"
                    />

                    <div class="mt-3 flex items-center gap-2">
                        <DropdownMenu
                            :text="selectedPriority.label"
                            :icon="Flag"
                            :icon-size="16"
                            :hide-chevron="true"
                            :text-color="selectedPriority.color"
                            :icon-color="selectedPriority.color"
                            variant="icon"
                            open-class="bg-surface-highlight"
                        >
                            <li
                                v-for="option in priorityOptions"
                                :key="option.label"
                                class="flex items-center gap-2"
                                :class="option.value === form.priority ? 'bg-surface-highlight' : ''"
                                @click="form.priority = option.value"
                            >
                                <Flag
                                    :size="16"
                                    :stroke-width="1.5"
                                    :color="option.color"
                                    aria-hidden="true"
                                />
                                <span :style="{ color: option.color }">{{ option.label }}</span>
                            </li>
                        </DropdownMenu>

                        <DropdownMenu
                            :text="selectedStatus.label"
                            :icon="ChartNoAxesColumn"
                            :icon-size="16"
                            :hide-chevron="true"
                            :text-color="selectedStatus.color"
                            :icon-color="selectedStatus.color"
                            variant="icon"
                            open-class="bg-surface-highlight"
                        >
                            <li
                                v-for="option in statusOptions"
                                :key="option.value"
                                class="flex items-center gap-2"
                                :class="option.value === form.status ? 'bg-surface-highlight' : ''"
                                @click="form.status = option.value"
                            >
                                <ChartNoAxesColumn
                                    :size="16"
                                    :stroke-width="1.5"
                                    :color="option.color"
                                    aria-hidden="true"
                                />
                                <span :style="{ color: option.color }">{{ option.label }}</span>
                            </li>
                        </DropdownMenu>

                        <DropdownMenu
                            :text="selectedEffort.label"
                            :icon="BicepsFlexed"
                            :icon-size="16"
                            :hide-chevron="true"
                            :text-color="selectedEffort.color"
                            :icon-color="selectedEffort.color"
                            variant="icon"
                            open-class="bg-surface-highlight"
                        >
                            <li
                                v-for="option in effortOptions"
                                :key="option.label"
                                class="flex items-center gap-2"
                                :class="option.value === form.effort ? 'bg-surface-highlight' : ''"
                                @click="form.effort = option.value"
                            >
                                <BicepsFlexed
                                    :size="16"
                                    :stroke-width="1.5"
                                    :color="option.color"
                                    aria-hidden="true"
                                />
                                <span :style="{ color: option.color }">{{ option.label }}</span>
                            </li>
                        </DropdownMenu>
                    </div>

                    <!-- Layers -->
                    <div>

                    </div>

                    <div>
                        <!-- Assignee | Reviewer -->

                        <!-- Due date | Review date -->
                    </div>
                </section>

                <section aria-label="Description editor">

                </section>

                <footer class="
                    flex justify-end gap-2 mt-auto text-foreground-primary bg-surface-raised p-2
                    rounded-b-lg border-t border-border-modal
                ">
                    <Button
                        type="button"
                        variant="transparent"
                        class="w-auto"
                        @click="resetForm"
                    >
                        Reset
                    </Button>
                    <Button
                        type="submit"
                        variant="glass"
                        class="w-auto rounded-lg"
                        :disabled="isSubmitting"
                    >
                        + Add task
                    </Button>
                </footer>
            </form>
        </div>
    </div>
</template>
