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
import type { AllowedStatus, FormErrors, TaskCreate } from '@/interfaces'
import { todayIsoDate, validateTaskForm } from '@/utils/validation'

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
const formErrors = ref<FormErrors>({})
const formError = ref<string>('')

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
    if (isSubmitting.value || !validateTaskForm(form.value, formErrors.value)) return

    isSubmitting.value = true
    formError.value = ''

    const payload: TaskCreate = {
        team_id: props.teamId,
        title: form.value.title.trim(),
        description: form.value.description.trim() || null,
        status: form.value.status,
        priority: form.value.priority,
        effort: form.value.effort,
        assignee_member_id: form.value.assigneeId,
        reviewer_member_id: form.value.shouldReview ? form.value.reviewerId : null,
        due_date: form.value.dueDate || null,
        review_date: form.value.shouldReview ? form.value.reviewDate || null : null,
        should_review: form.value.shouldReview,
    }

    try {
        const createdTask = await taskStore.createTask(payload)

        if (!createdTask) {
            formError.value = 'Unable to create task. Please try again.'
            return
        }

        emit('close-add-task-modal')
    } finally {
        isSubmitting.value = false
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
    formErrors.value = {}
    formError.value = ''
}

function onShouldReviewChange(shouldReview: boolean) {
    if (shouldReview) return

    formErrors.value.reviewer = ''
    formErrors.value.reviewDate = ''
}

/**
TODO:
- [ ] Download markdown editor library and create description section
    -> Make it right away with expand animation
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
                        :error="formErrors.title"
                        @update:model-value="formErrors.title = ''"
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
                            variant="chip"
                            open-class="bg-surface-raised-hover"
                        >
                            <li
                                v-for="option in priorityOptions"
                                :key="option.label"
                                class="flex items-center gap-2"
                                :class="option.value === form.priority ? 'bg-surface-raised-hover' : ''"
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
                            variant="chip"
                            open-class="bg-surface-raised-hover"
                        >
                            <li
                                v-for="option in statusOptions"
                                :key="option.value"
                                class="flex items-center gap-2"
                                :class="option.value === form.status ? 'bg-surface-raised-hover' : ''"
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
                            variant="chip"
                            open-class="bg-surface-raised-hover"
                        >
                            <li
                                v-for="option in effortOptions"
                                :key="option.label"
                                class="flex items-center gap-2"
                                :class="option.value === form.effort ? 'bg-surface-raised-hover' : ''"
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
                        <div
                            class="flex items-center gap-2 rounded-md bg-surface-raised px-2 py-1.5
                            text-base cursor-default"
                        >
                            <Layers
                                :size="ICON_SIZE"
                                :stroke-width="ICON_STROKE"
                                :color="mutedColor"
                                class="shrink-0"
                                aria-hidden="true"
                            />
                            <span :style="{ color: mutedColor }">Layers</span>
                        </div>
                        <DropdownMenu
                            text="Add layer"
                            variant='chip'
                            class="bg-transparent"
                            :iconOnly="true"
                            :hideChevron="true"
                            :icon="Plus"
                            iconColor="var(--color-foreground-primary)"
                            :iconSize="ICON_SIZE"
                            :iconStrokeWidth="3"
                        >
                            <!--
                            New layer table needed. Will be applied later, now hardcoded
                            -->
                            <li>Layer 1</li>
                            <li>Layer 2</li>
                            <li>Layer 3</li>
                            <li>Layer 4</li>
                        </DropdownMenu>
                    </div>

                    <Switch
                        v-model="form.shouldReview"
                        label="Should review"
                        class="mt-3"
                        @update:model-value="onShouldReviewChange"
                    />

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
                            open-class="bg-surface-raised-hover border-border-underline"
                        >
                            <template #first>
                                <li
                                    :class="form.assigneeId === null ? 'bg-surface-raised-hover' : ''"
                                    @click="form.assigneeId = null"
                                >
                                    Unassigned
                                </li>
                                <li
                                    v-for="member in members"
                                    :key="member.member_id"
                                    :class="member.member_id === form.assigneeId ? 'bg-surface-raised-hover' : ''"
                                    @click="form.assigneeId = member.member_id"
                                >
                                    <span class="block truncate" :title="member.username">{{ member.username }}</span>
                                </li>
                            </template>

                            <template v-if="form.shouldReview" #second>
                                <li
                                    :class="form.reviewerId === null ? 'bg-surface-raised-hover' : ''"
                                    @click="form.reviewerId = null"
                                >
                                    No reviewer
                                </li>
                                <li
                                    v-for="member in members"
                                    :key="member.member_id"
                                    :class="member.member_id === form.reviewerId ? 'bg-surface-raised-hover' : ''"
                                    @click="form.reviewerId = member.member_id; formErrors.reviewer = ''"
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
                            open-class="bg-surface-raised-hover border-border-underline"
                        >
                            <!-- Native pickers for now, custom date picker comes later -->
                            <template #first>
                                <li>
                                    <input
                                        v-model="form.dueDate"
                                        type="date"
                                        @change="formErrors.dueDate = ''"
                                        :min="todayIsoDate()"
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
                                        @change="formErrors.reviewDate = ''"
                                        :min="todayIsoDate()"
                                        aria-label="Review date"
                                        class="w-full bg-transparent text-foreground-primary scheme-dark outline-none"
                                    />
                                </li>
                            </template>
                        </DropdownMenu>

                        <p v-if="formErrors.reviewer" class="text-sm text-red-700">
                            {{ formErrors.reviewer }}
                        </p>
                        <p
                            v-if="formErrors.dueDate || formErrors.reviewDate"
                            class="col-start-2 text-sm text-red-700"
                        >
                            {{ formErrors.dueDate || formErrors.reviewDate }}
                        </p>
                    </div>

                    <p v-if="formErrors.description" class="mt-3 text-sm text-red-700">
                        {{ formErrors.description }}
                    </p>
                </section>

                <section aria-label="Description editor">

                </section>

                <footer class="
                    flex justify-end gap-2 mt-auto text-foreground-primary bg-surface-raised p-2
                    rounded-b-lg border-t border-border-modal
                ">
                    <p v-if="formError" class="mr-auto self-center text-sm text-red-700" role="alert">
                        {{ formError }}
                    </p>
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
