<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { tasksStore } from '@/stores/tasks'
import { useTeamsStore } from '@/stores/teams'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import DropdownMenu from '@/components/ui/DropdownMenu.vue'
import Switch from '@/components/ui/Switch.vue'
import { X, Flag, ChartNoAxesColumn, BicepsFlexed, Layers, Plus, User, CalendarDays } from '@lucide/vue'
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
    shouldReview: boolean
    description: string
}

const form = ref<FormState>(createInitialForm())
const isSubmitting = ref<boolean>(false)

const selectedTeam = computed(() => {
    return teamsStore.currentUserTeams.find((team) => team.id === props.teamId)!.name
})

const mutedColor = 'var(--color-foreground-muted)'
const ICON_SIZE = 20
const ICON_STROKE = 2

const statusOptions: Array<{ value: AllowedStatus; label: string; color: string }> = [
    { value: TaskStatus.BACKLOG, label: 'Backlog', color: mutedColor },
    { value: TaskStatus.TODO, label: 'To do', color: 'var(--color-blue)' },
    { value: TaskStatus.IN_PROGRESS, label: 'In progress', color: 'var(--color-yellow)' },
]

const priorityOptions: Array<{ value: TaskPriority | null; label: string; color: string }> = [
    { value: null, label: 'No priority', color: mutedColor },
    { value: TaskPriority.LOW, label: 'Low', color: 'var(--color-blue)' },
    { value: TaskPriority.MEDIUM, label: 'Medium', color: 'var(--color-yellow)' },
    { value: TaskPriority.HIGH, label: 'High', color: 'var(--color-orange)' },
    { value: TaskPriority.URGENT, label: 'Urgent', color: 'var(--color-red)' },
]

const effortOptions: Array<{ value: TaskEffort | null; label: string; color: string }> = [
    { value: null, label: 'No effort', color: mutedColor },
    { value: TaskEffort.XS, label: 'XS', color: 'var(--color-green)' },
    { value: TaskEffort.S, label: 'S', color: 'var(--color-blue)' },
    { value: TaskEffort.M, label: 'M', color: 'var(--color-yellow)' },
    { value: TaskEffort.L, label: 'L', color: 'var(--color-orange)' },
    { value: TaskEffort.XL, label: 'XL', color: 'var(--color-red)' },
]

// Backend rejects past dates, so the native pickers start at today (local YYYY-MM-DD)
const today = new Date().toLocaleDateString('sv-SE')

const selectedPriority = computed(() => {
    return priorityOptions.find((option) => option.value === form.value.priority)!
})

const selectedEffort = computed(() => {
    return effortOptions.find((option) => option.value === form.value.effort)!
})

const selectedStatus = computed(() => {
    return statusOptions.find((option) => option.value === form.value.status)!
})

const members = computed(() => {
    return teamsStore.membersByTeam[props.teamId] ?? []
})

const peopleText = computed(() => {
    const assignee = members.value.find((member) => member.member_id === form.value.assigneeId)
    const reviewer = members.value.find((member) => member.member_id === form.value.reviewerId)
    const assigneeText = assignee?.username ?? 'Assignee'

    if (!form.value.shouldReview) {
        return assigneeText
    }

    return `${assigneeText} | ${reviewer?.username ?? 'Reviewer'}`
})

const dateText = computed(() => {
    const dueDateText = form.value.dueDate || 'Due date'

    if (!form.value.shouldReview) {
        return dueDateText
    }

    return `${dueDateText} | ${form.value.reviewDate || 'Review date'}`
})

onMounted(() => {
    teamsStore.loadMembers(props.teamId)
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
        assignee_member_id: form.value.assigneeId,
        reviewer_member_id: form.value.shouldReview ? form.value.reviewerId : null,
        due_date: form.value.dueDate || null,
        review_date: form.value.shouldReview ? form.value.reviewDate || null : null,
        should_review: form.value.shouldReview,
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
        shouldReview: false,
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
- [x] Create backend endpoint to get member_id, because I wanna send assignee and reviewer directly with their member ids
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
                            :icon-size="ICON_SIZE"
                            :icon-stroke-width="ICON_STROKE"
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
                                    :size="ICON_SIZE"
                                    :stroke-width="ICON_STROKE"
                                    :color="option.color"
                                    aria-hidden="true"
                                />
                                <span :style="{ color: option.color }">{{ option.label }}</span>
                            </li>
                        </DropdownMenu>

                        <DropdownMenu
                            :text="selectedStatus.label"
                            :icon="ChartNoAxesColumn"
                            :icon-size="ICON_SIZE"
                            :icon-stroke-width="ICON_STROKE"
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
                                    :size="ICON_SIZE"
                                    :stroke-width="ICON_STROKE"
                                    :color="option.color"
                                    aria-hidden="true"
                                />
                                <span :style="{ color: option.color }">{{ option.label }}</span>
                            </li>
                        </DropdownMenu>

                        <DropdownMenu
                            :text="selectedEffort.label"
                            :icon="BicepsFlexed"
                            :icon-size="ICON_SIZE"
                            :icon-stroke-width="ICON_STROKE"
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
                                    :size="ICON_SIZE"
                                    :stroke-width="ICON_STROKE"
                                    :color="option.color"
                                    aria-hidden="true"
                                />
                                <span :style="{ color: option.color }">{{ option.label }}</span>
                            </li>
                        </DropdownMenu>
                    </div>

                    <!-- Layers (placeholder, not implemented yet) -->
                    <div class="mt-3 flex items-center gap-2">
                        <button
                            type="button"
                            class="flex items-center gap-2 rounded-md bg-surface-raised px-2 py-1.5 text-base hover:bg-surface-raised-hover cursor-pointer"
                        >
                            <Layers
                                :size="ICON_SIZE"
                                :stroke-width="ICON_STROKE"
                                :color="mutedColor"
                                class="shrink-0"
                                aria-hidden="true"
                            />
                            <span :style="{ color: mutedColor }">Layers</span>
                        </button>
                        <button
                            type="button"
                            aria-label="Add layer"
                            class="rounded-md p-1.5 hover:bg-surface-raised-hover cursor-pointer"
                        >
                            <Plus
                                :size="ICON_SIZE"
                                :stroke-width="ICON_STROKE"
                                color="var(--color-foreground-primary)"
                                aria-hidden="true"
                            />
                        </button>
                    </div>

                    <Switch v-model="form.shouldReview" label="Should review" class="mt-3" />

                    <div class="mt-3 grid grid-cols-2 gap-2">
                        <DropdownMenu
                            :text="peopleText"
                            :title="peopleText"
                            :menu-title="['Assignee', 'Reviewer']"
                            :icon="User"
                            :icon-size="ICON_SIZE"
                            :icon-stroke-width="ICON_STROKE"
                            :text-color="mutedColor"
                            :icon-color="mutedColor"
                            :hide-on-click="false"
                            variant="columns"
                            open-class="bg-surface-highlight border-border-underline"
                        >
                            <template #first>
                                <li
                                    :class="form.assigneeId === null ? 'bg-surface-highlight' : ''"
                                    @click="form.assigneeId = null"
                                >
                                    Unassigned
                                </li>
                                <li
                                    v-for="member in members"
                                    :key="member.member_id"
                                    :class="member.member_id === form.assigneeId ? 'bg-surface-highlight' : ''"
                                    @click="form.assigneeId = member.member_id"
                                >
                                    <span class="block truncate" :title="member.username">{{ member.username }}</span>
                                </li>
                            </template>

                            <template v-if="form.shouldReview" #second>
                                <li
                                    :class="form.reviewerId === null ? 'bg-surface-highlight' : ''"
                                    @click="form.reviewerId = null"
                                >
                                    No reviewer
                                </li>
                                <li
                                    v-for="member in members"
                                    :key="member.member_id"
                                    :class="member.member_id === form.reviewerId ? 'bg-surface-highlight' : ''"
                                    @click="form.reviewerId = member.member_id"
                                >
                                    <span class="block truncate" :title="member.username">{{ member.username }}</span>
                                </li>
                            </template>
                        </DropdownMenu>

                        <DropdownMenu
                            :text="dateText"
                            :title="dateText"
                            :menu-title="['Due date', 'Review date']"
                            :icon="CalendarDays"
                            :icon-size="ICON_SIZE"
                            :icon-stroke-width="ICON_STROKE"
                            :text-color="mutedColor"
                            :icon-color="mutedColor"
                            :hide-on-click="false"
                            variant="columns"
                            open-class="bg-surface-highlight border-border-underline"
                        >
                            <!-- Native pickers for now, custom date picker comes later -->
                            <template #first>
                                <li>
                                    <input
                                        v-model="form.dueDate"
                                        type="date"
                                        :min="today"
                                        aria-label="Due date"
                                        class="w-full bg-transparent text-foreground-primary scheme-dark outline-none"
                                    />
                                </li>
                            </template>

                            <template v-if="form.shouldReview" #second>
                                <li>
                                    <input
                                        v-model="form.reviewDate"
                                        type="date"
                                        :min="today"
                                        aria-label="Review date"
                                        class="w-full bg-transparent text-foreground-primary scheme-dark outline-none"
                                    />
                                </li>
                            </template>
                        </DropdownMenu>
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
