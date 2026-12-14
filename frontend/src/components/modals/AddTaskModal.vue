<script setup lang="ts">
import { ref, computed, watch, nextTick, onMounted, onUnmounted, useTemplateRef } from 'vue'
import { tasksStore } from '@/stores/tasks'
import { useTeamsStore } from '@/stores/teams'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import DropdownMenu from '@/components/ui/DropdownMenu.vue'
import Switch from '@/components/ui/Switch.vue'
import MarkdownField from '@/components/ui/MarkdownField.vue'
import {
    X, Flag, ChartNoAxesColumn, BicepsFlexed, Layers, User, UserCheck, CalendarDays, CalendarCheck, ChevronRight,
} from '@lucide/vue'
import { TaskStatus, TaskPriority, TaskEffort, fullName } from '@/interfaces'
import type { AllowedStatus, TaskCreate } from '@/interfaces'
import {
    reviewDateError,
    taskDateError,
    taskDescriptionError,
    taskReviewerError,
    taskTitleError,
    todayIsoDate,
} from '@/utils/validation'
import { useFormErrors } from '@/composables/useFormErrors'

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
const formError = ref<string>('')
const titleInput = useTemplateRef("title-input")
const isDescriptionExpanded = ref<boolean>(false)
const dialog = useTemplateRef<HTMLElement>('dialog')
const isResizing = ref<boolean>(false)
let resizeAnimation: Animation | null = null

// Review fields are checked only when review is on, matching what the payload sends
const { errors: formErrors, validateAll, clearError } = useFormErrors({
    title: () => taskTitleError(form.value.title),
    description: () => taskDescriptionError(form.value.description),
    dueDate: () => taskDateError(form.value.dueDate, 'Due date'),
    reviewDate: () => form.value.shouldReview ? reviewDateError(form.value.reviewDate, form.value.dueDate) : '',
    reviewer: () => taskReviewerError(form.value.shouldReview, form.value.reviewerId),
})

const selectedTeam = computed(() => {
    return teamsStore.currentUserTeams.find((team) => team.id === props.teamId)!.name
})

const mutedColor = 'var(--color-foreground-muted)'
const primaryColor = 'var(--color-foreground-primary)'
const ICON_SIZE = 16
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

const assigneeName = computed(() => {
    const assignee = members.value.find((member) => member.member_id === form.value.assigneeId)
    return assignee ? fullName(assignee) : undefined
})

const reviewerName = computed(() => {
    const reviewer = members.value.find((member) => member.member_id === form.value.reviewerId)
    return reviewer ? fullName(reviewer) : undefined
})


const propertyErrors = computed(() => {
    const { reviewer, dueDate, reviewDate } = formErrors.value
    return [reviewer, dueDate, reviewDate].filter(Boolean).join(' · ')
})

async function onCreateTask() {
    if (isSubmitting.value) return
    if (!validateAll()) {
        // Focus mode hides every field except description, show them so the errors are visible
        const hasHiddenError = Object.entries(formErrors.value).some(([field, error]) => error && field !== 'description')
        if (hasHiddenError) isDescriptionExpanded.value = false
        return
    }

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

function onShouldReviewChange(shouldReview: boolean) {
    if (shouldReview) return

    clearError('reviewer')
    clearError('reviewDate')
}

function onDocumentKeydown(event: KeyboardEvent): void {
    if (event.key !== 'Escape') return

    if (isDescriptionExpanded.value) {
        isDescriptionExpanded.value = false
        return
    }

    emit('close-add-task-modal')
}

// Animate the dialog size by measuring it before and after the change.
watch(isDescriptionExpanded, async (expanded) => {
    const element = dialog.value
    if (!element || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

    const from = element.getBoundingClientRect()
    await nextTick()
    resizeAnimation?.cancel()
    const to = element.getBoundingClientRect()

    // When collapsing, the sections are still closed at this point, so add the height they will grow by
    let targetHeight = to.height
    if (!expanded) {
        for (const section of element.querySelectorAll('[data-collapsible]')) {
            targetHeight += section.scrollHeight - section.clientHeight
        }
    }

    const animation = element.animate(
        [
            { width: `${from.width}px`, height: `${from.height}px`, marginTop: `${from.top}px` },
            { width: `${to.width}px`, height: `${targetHeight}px`, marginTop: `${to.top}px` },
        ],
        { duration: 250, easing: 'cubic-bezier(0.4, 0, 0.2, 1)' },
    )
    resizeAnimation = animation
    isResizing.value = true
    animation.finished
        .then(() => { isResizing.value = false })
        .catch(() => {})
})

onMounted(() => {
    teamsStore.loadMembers(props.teamId)
    titleInput.value?.focus()
    document.addEventListener('keydown', onDocumentKeydown)
})

onUnmounted(() => {
    document.removeEventListener('keydown', onDocumentKeydown)
})
</script>

<template>
    <div
        class="fixed inset-0 z-50 grid justify-items-center items-start backdrop-blur-xs bg-black/40 shadow-lg"
        @click.self="$emit('close-add-task-modal')"
    >
        <div
            ref="dialog"
            role="dialog"
            aria-modal="true"
            aria-labelledby="add-task-title"
            class="bg-surface-modal border border-border-subtle shadow-xl rounded-lg"
            :class="isDescriptionExpanded ? 'w-[60vw] h-[90vh] mt-[5vh]' : 'w-[50vw] mt-32'"
        >
            <form
                class="flex h-full flex-col"
                @submit.prevent="onCreateTask"
            >
                <header class="flex items-center gap-1.5 px-3 pt-3 pb-2 text-base text-foreground-primary">
                    <span class="text-foreground-muted leading-none [text-box:trim-both_cap_alphabetic]">
                        {{ selectedTeam }}
                    </span>
                    <ChevronRight
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        :color="mutedColor"
                        class="shrink-0"
                        aria-hidden="true"
                    />
                    <h2
                        id="add-task-title"
                        class="font-medium leading-none [text-box:trim-both_cap_alphabetic]"
                    >
                        New task
                    </h2>
                    <button
                        type="button"
                        aria-label="Close"
                        class="
                            ml-auto flex size-7 cursor-pointer items-center justify-center rounded-md
                            text-foreground-muted transition-colors
                            hover:bg-surface-raised-hover hover:text-foreground-primary
                        "
                        @click="$emit('close-add-task-modal')"
                    >
                        <X
                            :size="20"
                            :stroke-width="ICON_STROKE"
                            aria-hidden="true"
                        />
                    </button>
                </header>

                <div
                    class="
                        grid transition-[grid-template-rows,opacity] duration-250 ease-in-out
                        motion-reduce:transition-none
                    "
                    :class="isDescriptionExpanded ? 'grid-rows-[0fr] opacity-0' : 'grid-rows-[1fr]'"
                    :inert="isDescriptionExpanded"
                >
                    <div
                        data-collapsible
                        class="min-h-0"
                        :class="{ 'overflow-hidden': isDescriptionExpanded || isResizing }"
                    >
                        <div
                            class="px-3"
                        >
                            <Input
                                ref="title-input"
                                v-model="form.title"
                                variant="transparent"
                                class="border-b-0 text-3xl"
                                placeholder="Task title"
                                aria-label="Task title"
                                :error="formErrors.title"
                                @update:model-value="clearError('title')"
                            />
                        </div>
                    </div>
                </div>

                <div class="flex min-h-0 flex-1 flex-col px-3 pt-2 pb-5">
                    <MarkdownField
                        v-model="form.description"
                        v-model:expanded="isDescriptionExpanded"
                        :description-error="formErrors.description"
                        @update:model-value="clearError('description')"
                        @submit="onCreateTask"
                    />
                </div>

                <div
                    class="
                        grid transition-[grid-template-rows,opacity] duration-250 ease-in-out
                        motion-reduce:transition-none
                    "
                    :class="isDescriptionExpanded ? 'grid-rows-[0fr] opacity-0' : 'grid-rows-[1fr]'"
                    :inert="isDescriptionExpanded"
                >
                    <div
                        data-collapsible
                        class="min-h-0"
                        :class="{ 'overflow-hidden': isDescriptionExpanded || isResizing }"
                    >
                        <div
                            role="group"
                            aria-label="Task properties"
                            class="px-3 pb-3"
                        >
                            <div class="flex flex-wrap items-center gap-2">
                                <DropdownMenu
                                    :hide-chevron="true"
                                    variant="chip"
                                    open-class="bg-surface-raised-hover"
                                >
                                    <template #trigger>
                                        <ChartNoAxesColumn
                                            :size="ICON_SIZE"
                                            :stroke-width="ICON_STROKE"
                                            :color="selectedStatus.color"
                                            aria-hidden="true"
                                        />
                                        <span class="min-w-0 truncate" :style="{ color: selectedStatus.color }">
                                            {{ selectedStatus.label }}
                                        </span>
                                    </template>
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
                                    :hide-chevron="true"
                                    variant="chip"
                                    open-class="bg-surface-raised-hover"
                                >
                                    <template #trigger>
                                        <Flag
                                            :size="ICON_SIZE"
                                            :stroke-width="ICON_STROKE"
                                            :color="selectedPriority.color"
                                            aria-hidden="true"
                                        />
                                        <span class="min-w-0 truncate" :style="{ color: selectedPriority.color }">
                                            {{ selectedPriority.label }}
                                        </span>
                                    </template>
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
                                    title="Assignee"
                                    :hide-chevron="true"
                                    variant="chip"
                                    open-class="bg-surface-raised-hover"
                                >
                                    <template #trigger>
                                        <User
                                            :size="ICON_SIZE"
                                            :stroke-width="ICON_STROKE"
                                            :color="assigneeName ? primaryColor : mutedColor"
                                            aria-hidden="true"
                                        />
                                        <span class="min-w-0 truncate" :style="{ color: assigneeName ? primaryColor : mutedColor }">
                                            {{ assigneeName ?? 'Assignee' }}
                                        </span>
                                    </template>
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
                                        {{ fullName(member) }}
                                    </li>
                                </DropdownMenu>

                                <!-- Native picker for now, custom date picker comes later -->
                                <DropdownMenu
                                    title="Due date"
                                    :hide-chevron="true"
                                    :hide-on-click="false"
                                    variant="chip"
                                    open-class="bg-surface-raised-hover"
                                >
                                    <template #trigger>
                                        <CalendarDays
                                            :size="ICON_SIZE"
                                            :stroke-width="ICON_STROKE"
                                            :color="form.dueDate ? primaryColor : mutedColor"
                                            aria-hidden="true"
                                        />
                                        <span class="min-w-0 truncate" :style="{ color: form.dueDate ? primaryColor : mutedColor }">
                                            {{ form.dueDate || 'Due date' }}
                                        </span>
                                    </template>
                                    <li>
                                        <input
                                            v-model="form.dueDate"
                                            type="date"
                                            @change="clearError('dueDate'); clearError('reviewDate')"
                                            :min="todayIsoDate()"
                                            aria-label="Due date"
                                            class="w-full bg-transparent text-foreground-primary scheme-dark outline-none"
                                        />
                                    </li>
                                </DropdownMenu>

                                <DropdownMenu
                                    :hide-chevron="true"
                                    variant="chip"
                                    open-class="bg-surface-raised-hover"
                                >
                                    <template #trigger>
                                        <BicepsFlexed
                                            :size="ICON_SIZE"
                                            :stroke-width="ICON_STROKE"
                                            :color="selectedEffort.color"
                                            aria-hidden="true"
                                        />
                                        <span class="min-w-0 truncate" :style="{ color: selectedEffort.color }">
                                            {{ selectedEffort.label }}
                                        </span>
                                    </template>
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

                                <!-- Layers (placeholder, not implemented yet) -->
                                <DropdownMenu
                                    class="h-9"
                                    :hide-chevron="true"
                                    variant="chip"
                                    open-class="bg-surface-raised-hover"
                                >
                                    <template #trigger>
                                        <Layers
                                            :size="ICON_SIZE"
                                            :stroke-width="ICON_STROKE"
                                            :color="mutedColor"
                                            aria-hidden="true"
                                        />
                                        <span class="sr-only">Layers</span>
                                    </template>
                                    <!--
                                    New layer table needed. Will be applied later, now hardcoded
                                    -->
                                    <li>Layer 1</li>
                                    <li>Layer 2</li>
                                    <li>Layer 3</li>
                                    <li>Layer 4</li>
                                </DropdownMenu>
                            </div>

                            <div class="mt-2 flex flex-wrap items-center gap-2">
                                <Switch
                                    v-model="form.shouldReview"
                                    label="Review"
                                    class="h-9 pr-1"
                                    @update:model-value="onShouldReviewChange"
                                />

                                <template v-if="form.shouldReview">
                                    <DropdownMenu
                                        title="Reviewer"
                                        :hide-chevron="true"
                                        variant="chip"
                                        open-class="bg-surface-raised-hover"
                                    >
                                        <template #trigger>
                                            <UserCheck
                                                :size="ICON_SIZE"
                                                :stroke-width="ICON_STROKE"
                                                :color="reviewerName ? primaryColor : mutedColor"
                                                aria-hidden="true"
                                            />
                                            <span class="min-w-0 truncate" :style="{ color: reviewerName ? primaryColor : mutedColor }">
                                                {{ reviewerName ?? 'Reviewer' }}
                                            </span>
                                        </template>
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
                                            @click="form.reviewerId = member.member_id; clearError('reviewer')"
                                        >
                                            {{ fullName(member) }}
                                        </li>
                                    </DropdownMenu>

                                    <!-- Native picker for now, custom date picker comes later -->
                                    <DropdownMenu
                                        title="Review date"
                                        :hide-chevron="true"
                                        :hide-on-click="false"
                                        variant="chip"
                                        open-class="bg-surface-raised-hover"
                                    >
                                        <template #trigger>
                                            <CalendarCheck
                                                :size="ICON_SIZE"
                                                :stroke-width="ICON_STROKE"
                                                :color="form.reviewDate ? primaryColor : mutedColor"
                                                aria-hidden="true"
                                            />
                                            <span class="min-w-0 truncate" :style="{ color: form.reviewDate ? primaryColor : mutedColor }">
                                                {{ form.reviewDate || 'Review date' }}
                                            </span>
                                        </template>
                                        <li>
                                            <input
                                                v-model="form.reviewDate"
                                                type="date"
                                                @change="clearError('reviewDate')"
                                                :min="todayIsoDate()"
                                                :max="form.dueDate ?? undefined"
                                                aria-label="Review date"
                                                class="w-full bg-transparent text-foreground-primary scheme-dark outline-none"
                                            />
                                        </li>
                                    </DropdownMenu>
                                </template>
                            </div>

                            <p
                                v-if="propertyErrors"
                                class="mt-2 text-sm text-red-700"
                            >
                                {{ propertyErrors }}
                            </p>
                        </div>
                    </div>
                </div>

                <footer class="
                    flex justify-end gap-2 mt-auto text-foreground-primary bg-surface-raised px-3 py-2
                    rounded-b-lg border-t border-border-subtle
                ">
                    <p
                        v-if="formError"
                        class="mr-auto self-center text-sm text-red-700"
                        role="alert"
                    >
                        {{ formError }}
                    </p>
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
