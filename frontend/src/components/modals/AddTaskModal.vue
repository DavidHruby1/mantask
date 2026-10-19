<script setup lang="ts">
import { ref, computed } from 'vue'
import { tasksStore } from '@/stores/tasks'
import { useTeamsStore } from '@/stores/teams'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import { X } from '@lucide/vue'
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

const statusOptions: Array<{ value: AllowedStatus; label: string }> = [
    { value: TaskStatus.BACKLOG, label: 'Backlog' },
    { value: TaskStatus.TODO, label: 'To do' },
    { value: TaskStatus.IN_PROGRESS, label: 'In progress' },
] as const

function getStatusLabel(status: AllowedStatus): string {
    return statusOptions.find((option) => option.value === status)?.label ?? status
}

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
                        class="px-0"
                    />

                    <div>
                        <!-- Priority -->
                        <DropdownMenu

                        />

                        <!-- Status -->
                        <DropdownMenu

                        />

                        <!-- Effort -->
                        <DropdownMenu

                        />
                    </div>

                    <!-- Layers -->
                    <div>

                    </div>

                    <div>
                        <!-- Assignee | Reviewer -->
                        <DropdownMenu

                        />

                        <!-- Due date | Review date -->
                        <DropdownMenu

                        />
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
