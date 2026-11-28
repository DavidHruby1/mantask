<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { tasksStore } from '@/stores/tasks'
import { useTeamsStore } from '@/stores/teams'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'
import DropdownMenu from '@/components/ui/DropdownMenu.vue'
import Switch from '@/components/ui/Switch.vue'
import MarkdownField from '@/components/ui/MarkdownField.vue'
import { X, Flag, ChartNoAxesColumn, BicepsFlexed, Layers, User, CalendarDays, ChevronRight } from '@lucide/vue'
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

/*
TODO: Markdown description editor (spec: PRD.md, section "Markdown Fields")

Installed:
- @github/markdown-toolbar-element: toolbar (registered in main.ts);
- markdown-it + markdown-it-task-lists: render Markdown to HTML (view mode)
- dompurify: sanitize rendered HTML
- @tailwindcss/typography: `prose` styles for rendered Markdown (enabled in global.css)
Vite config already treats `markdown-toolbar` and `md-*` as custom elements.

Steps:
1. [X] Frame + toolbar: MarkdownField.vue (bordered wrapper, toolbar on top, textarea below), use it here
2. [ ] Keydown handler: Enter list continuation, Tab / Shift+Tab, Ctrl+Enter, Esc, Ctrl + B / Ctrl + I
3. [ ] Expand animation: button in toolbar, modal to 80vh and +10vw
4. [ ] View mode: markdown-it + DOMPurify + prose (later, with Task detail)
*/

</script>

<template>
    <div
        class="fixed inset-0 z-50 grid justify-items-center items-start backdrop-blur-xs bg-black/40 shadow-lg"
        @click.self="$emit('close-add-task-modal')"
    >
        <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="add-task-title"
            class="w-[50vw] bg-surface-modal mt-32 border border-border-subtle shadow-xl rounded-lg"
        >
            <form
                class="flex h-full flex-col"
                @submit.prevent="onCreateTask"
            >
                <header class="flex items-center gap-1.5 px-3 pt-3 pb-2 text-base text-foreground-primary">
                    <span
                        class="
                            rounded-md border border-border-default px-2 py-1.5
                            font-medium leading-none [text-box:trim-both_cap_alphabetic]
                        "
                    >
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
                        class="text-accent-foreground leading-none [text-box:trim-both_cap_alphabetic]"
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

                <div class="px-3">
                    <Input
                        v-model="form.title"
                        variant="transparent"
                        class="border-b-0 text-3xl"
                        placeholder="Task title"
                        aria-label="Task title"
                        :error="formErrors.title"
                        @update:model-value="formErrors.title = ''"
                    />
                </div>

                <div class="min-h-0 px-3 pt-2 pb-5">
                    <MarkdownField
                        v-model="form.description"
                        @update:model-value="formErrors.description = ''"
                        :description-error="formErrors.description"
                    />
                </div>

                <div
                    role="group"
                    aria-label="Task properties"
                    class="px-3 pb-3"
                >
                    <div class="grid grid-cols-[auto_1fr_1fr] items-center gap-2">
                        <Switch
                            v-model="form.shouldReview"
                            title="Should review"
                            aria-label="Should review"
                            @update:model-value="onShouldReviewChange"
                        />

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
                            open-class="bg-surface-raised-hover"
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
                                    <span
                                        class="block truncate"
                                        :title="member.username"
                                    >
                                        {{ member.username }}
                                    </span>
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
                                    <span
                                        class="block truncate"
                                        :title="member.username"
                                    >
                                        {{ member.username }}
                                    </span>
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
                            open-class="bg-surface-raised-hover"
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

                        <p
                            v-if="formErrors.reviewer"
                            class="col-start-2 text-sm text-red-700"
                        >
                            {{ formErrors.reviewer }}
                        </p>
                        <p
                            v-if="formErrors.dueDate || formErrors.reviewDate"
                            class="col-start-3 text-sm text-red-700"
                        >
                            {{ formErrors.dueDate || formErrors.reviewDate }}
                        </p>
                    </div>

                    <div class="mt-2 flex items-center gap-2">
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

                        <!-- Layers (placeholder, not implemented yet) -->
                        <DropdownMenu
                            text="Layers"
                            :icon="Layers"
                            :icon-size="ICON_SIZE"
                            :icon-stroke-width="ICON_STROKE"
                            :icon-color="mutedColor"
                            :icon-only="true"
                            class="h-9"
                            :hide-chevron="true"
                            variant="chip"
                            open-class="bg-surface-raised-hover"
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
