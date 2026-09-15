<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import {
    ArrowDown,
    ArrowUp,
    Bold,
    CalendarDays,
    CalendarCheck,
    ChartNoAxesColumnIncreasing,
    ChevronDown,
    ChevronRight,
    CircleAlert,
    CircleCheck,
    CircleDashed,
    Code,
    Eye,
    FileText,
    Heading,
    Italic,
    Layers,
    Link,
    List,
    ListChecks,
    ListTodo,
    Loader,
    Maximize2,
    Minus,
    Minimize2,
    Paperclip,
    Plus,
    UserRound,
    Users,
    X,
} from '@lucide/vue'
import Button from '@/components/ui/Button.vue'
import DropdownMenu from '@/components/ui/DropdownMenu.vue'
import { TaskEffort, TaskPriority, TaskStatus } from '@/interfaces'
import type { AllowedStatus } from '@/interfaces'
import { useAuthStore } from '@/stores/auth'
import { useTeamsStore } from '@/stores/teams'

const props = defineProps<{
    addTaskStatus: AllowedStatus | null
    teamId: number
}>()
const emit = defineEmits<{
    (e: 'close-add-task-modal'): void
}>()

const teamsStore = useTeamsStore()
const authStore = useAuthStore()
const teamName = computed(
    () => teamsStore.currentUserTeams.find((team) => team.id === props.teamId)?.name ?? '',
)
const dialog = ref<HTMLDialogElement | null>(null)
const form = ref<HTMLFormElement | null>(null)
const titleInput = ref<HTMLInputElement | null>(null)
const descriptionInput = ref<HTMLTextAreaElement | null>(null)
const attachmentInput = ref<HTMLInputElement | null>(null)
const title = ref('')
const description = ref('')
const status = ref<TaskStatus>(props.addTaskStatus ?? TaskStatus.BACKLOG)
const assignee = ref<string | null>(null)
const reviewer = ref<string | null>(null)
const dueDate = ref('')
const reviewDate = ref('')
const priority = ref<TaskPriority | null>(null)
const effort = ref<TaskEffort | null>(null)
const selectedLayers = ref<string[]>([])
const attachments = ref<File[]>([])
const editorTab = ref<'write' | 'preview'>('write')
const editorExpanded = ref(false)
const prototypeNotice = ref(false)

const statusOptions = [
    { value: TaskStatus.BACKLOG, label: 'Backlog', icon: CircleDashed, color: 'text-text-muted' },
    { value: TaskStatus.TODO, label: 'Todo', icon: ListTodo, color: 'text-blue-400' },
    { value: TaskStatus.IN_PROGRESS, label: 'In progress', icon: Loader, color: 'text-amber-400' },
    { value: TaskStatus.REVIEW, label: 'Review', icon: Eye, color: 'text-violet-400' },
    { value: TaskStatus.DONE, label: 'Done', icon: CircleCheck, color: 'text-emerald-400' },
]
const currentStatus = computed(() => statusOptions.find((option) => option.value === status.value)!)
const priorityOptions = [
    { value: null, label: 'No priority', icon: Minus, color: 'text-text-muted' },
    { value: TaskPriority.URGENT, label: 'Urgent', icon: CircleAlert, color: 'text-red-400' },
    { value: TaskPriority.HIGH, label: 'High', icon: ArrowUp, color: 'text-orange-400' },
    { value: TaskPriority.MEDIUM, label: 'Medium', icon: Minus, color: 'text-amber-400' },
    { value: TaskPriority.LOW, label: 'Low', icon: ArrowDown, color: 'text-emerald-400' },
]
const currentPriority = computed(
    () => priorityOptions.find((option) => option.value === priority.value)!,
)
const effortOptions = [
    { value: null, label: 'Not estimated' },
    { value: TaskEffort.XS, label: 'XS', points: 1 },
    { value: TaskEffort.S, label: 'S', points: 2 },
    { value: TaskEffort.M, label: 'M', points: 3 },
    { value: TaskEffort.L, label: 'L', points: 5 },
    { value: TaskEffort.XL, label: 'XL', points: 8 },
]
const currentEffort = computed(() => effortOptions.find((option) => option.value === effort.value)!)

// Local design fixtures only; this prototype does not persist form data or upload files.
const layerOptions = [
    { name: 'Frontend', color: 'text-violet-400' },
    { name: 'Backend', color: 'text-emerald-400' },
    { name: 'UX', color: 'text-orange-400' },
    { name: 'Accessibility', color: 'text-lime-400' },
    { name: 'Web', color: 'text-blue-400' },
    { name: 'Mobile', color: 'text-pink-400' },
]
const activeLayers = computed(() =>
    layerOptions.filter((layer) => selectedLayers.value.includes(layer.name)),
)
const formattingTools = [
    { label: 'Heading', icon: Heading, before: '### ', after: '', placeholder: 'Heading' },
    { label: 'Bold', icon: Bold, before: '**', after: '**', placeholder: 'bold text' },
    { label: 'Italic', icon: Italic, before: '_', after: '_', placeholder: 'italic text' },
    { label: 'Link', icon: Link, before: '[', after: '](https://)', placeholder: 'link text' },
    { label: 'Code', icon: Code, before: '`', after: '`', placeholder: 'code' },
    { label: 'Bullet list', icon: List, before: '- ', after: '', placeholder: 'List item' },
    { label: 'Checklist', icon: ListChecks, before: '- [ ] ', after: '', placeholder: 'To do' },
]

function selectLayer(name: string, event: MouseEvent) {
    if (event.ctrlKey) {
        event.stopPropagation()
        selectedLayers.value = selectedLayers.value.includes(name)
            ? selectedLayers.value.filter((layer) => layer !== name)
            : [...selectedLayers.value, name]
    } else {
        selectedLayers.value = [name]
    }
}

async function formatDescription(tool: (typeof formattingTools)[number]) {
    const start = descriptionInput.value?.selectionStart ?? description.value.length
    const end = descriptionInput.value?.selectionEnd ?? start
    const selected = description.value.slice(start, end) || tool.placeholder
    description.value =
        description.value.slice(0, start) +
        tool.before +
        selected +
        tool.after +
        description.value.slice(end)
    await nextTick()
    descriptionInput.value?.focus()
    descriptionInput.value?.setSelectionRange(
        start + tool.before.length,
        start + tool.before.length + selected.length,
    )
}

function addAttachments(event: Event) {
    const input = event.target as HTMLInputElement
    attachments.value.push(...Array.from(input.files ?? []))
    input.value = ''
}

async function previewSubmission() {
    if (!title.value.trim()) {
        editorExpanded.value = false
        await nextTick()
        titleInput.value?.focus()
        return
    }
    prototypeNotice.value = true
}

onMounted(() => dialog.value?.showModal())
</script>

<template>
    <dialog
        ref="dialog"
        aria-labelledby="add-task-title"
        class="task-dialog fixed inset-0 m-0 h-dvh max-h-none w-screen max-w-none items-center justify-center bg-transparent p-3 text-text-primary open:flex sm:p-6"
        @cancel.prevent="emit('close-add-task-modal')"
        @click.self="emit('close-add-task-modal')"
    >
        <form
            ref="form"
            novalidate
            class="task-form flex max-h-full w-full max-w-3xl flex-col overflow-y-auto rounded-lg border border-border-modal bg-surface-modal text-sm shadow-2xl shadow-black/40"
            :class="editorExpanded ? 'h-[min(780px,90dvh)]' : ''"
            @submit.prevent="previewSubmission"
            @keydown.ctrl.enter.prevent="form?.requestSubmit()"
            @keydown.meta.enter.prevent="form?.requestSubmit()"
        >
            <div v-show="!editorExpanded" class="px-4 pt-3 sm:px-5">
                <header class="flex flex-wrap items-center justify-between gap-2">
                    <div
                        tabindex="-1"
                        autofocus
                        class="flex min-w-0 items-center gap-2 text-text-muted outline-none"
                    >
                        <Users :size="17" :stroke-width="1.5" class="shrink-0" aria-hidden="true" />
                        <span class="max-w-32 truncate sm:max-w-64" :title="teamName">{{
                            teamName
                        }}</span>
                        <ChevronRight
                            :size="14"
                            class="shrink-0 text-text-subtle"
                            aria-hidden="true"
                        />
                        <h2
                            id="add-task-title"
                            class="whitespace-nowrap font-medium text-text-secondary"
                        >
                            New task
                        </h2>
                    </div>
                    <DropdownMenu
                        :text="currentStatus.label"
                        :icon="currentStatus.icon"
                        :icon-size="17"
                        :class="['status-trigger', currentStatus.color]"
                        open-class="bg-surface-highlight"
                        aria-label="Task status"
                    >
                        <li
                            v-for="option in statusOptions"
                            :key="option.value"
                            :class="{ 'bg-surface-highlight': status === option.value }"
                        >
                            <button
                                type="button"
                                class="menu-option min-w-40"
                                :class="option.color"
                                :aria-pressed="status === option.value"
                                @click="status = option.value"
                            >
                                <component
                                    :is="option.icon"
                                    :size="17"
                                    :stroke-width="1.5"
                                    aria-hidden="true"
                                />
                                {{ option.label }}
                            </button>
                        </li>
                    </DropdownMenu>
                </header>

                <input
                    id="task-title"
                    ref="titleInput"
                    v-model="title"
                    aria-label="Task title"
                    name="title"
                    type="text"
                    placeholder="Add title..."
                    required
                    maxlength="255"
                    autocomplete="off"
                    class="mt-5 mb-5 w-full rounded-none border-0 border-b border-transparent bg-transparent px-0 py-2 text-3xl font-semibold tracking-tight text-text-primary outline-none transition-colors placeholder:text-text-placeholder focus:border-border-focus focus:placeholder:text-text-placeholder-focus sm:mt-6 sm:mb-6"
                />

                <div class="grid grid-cols-1 gap-x-8 gap-y-2 sm:grid-cols-2">
                    <div class="property-row">
                        <span class="property-label"
                            ><UserRound :size="17" :stroke-width="1.5" />Assignee</span
                        >
                        <DropdownMenu
                            :text="assignee ?? 'Unassigned'"
                            :icon-size="15"
                            class="property-trigger"
                            :class="{ 'text-text-primary': assignee }"
                            open-class="bg-surface-highlight"
                            aria-label="Assignee"
                        >
                            <li>
                                <button
                                    type="button"
                                    class="menu-option min-w-40"
                                    @click="assignee = null"
                                >
                                    <UserRound :size="16" />Unassigned
                                </button>
                            </li>
                            <li v-if="authStore.currentUser">
                                <button
                                    type="button"
                                    class="menu-option"
                                    @click="assignee = authStore.currentUser.username"
                                >
                                    <span class="person-avatar">{{
                                        authStore.currentUser.username.slice(0, 1).toUpperCase()
                                    }}</span
                                    >{{ authStore.currentUser.username }}
                                </button>
                            </li>
                        </DropdownMenu>
                    </div>
                    <div class="property-row">
                        <span class="property-label"
                            ><UserRound :size="17" :stroke-width="1.5" />Reviewer</span
                        >
                        <DropdownMenu
                            :text="reviewer ?? 'Choose person'"
                            :icon-size="15"
                            class="property-trigger"
                            :class="{ 'text-text-primary': reviewer }"
                            open-class="bg-surface-highlight"
                            aria-label="Reviewer"
                        >
                            <li>
                                <button
                                    type="button"
                                    class="menu-option min-w-40"
                                    @click="reviewer = null"
                                >
                                    <UserRound :size="16" />No reviewer
                                </button>
                            </li>
                            <li v-if="authStore.currentUser">
                                <button
                                    type="button"
                                    class="menu-option"
                                    @click="reviewer = authStore.currentUser.username"
                                >
                                    <span class="person-avatar">{{
                                        authStore.currentUser.username.slice(0, 1).toUpperCase()
                                    }}</span
                                    >{{ authStore.currentUser.username }}
                                </button>
                            </li>
                        </DropdownMenu>
                    </div>
                    <div class="property-row">
                        <label for="task-due-date" class="property-label"
                            ><CalendarDays :size="17" :stroke-width="1.5" />Due date</label
                        >
                        <div class="date-field">
                            <span v-if="!dueDate" class="pointer-events-none absolute left-2"
                                >Set date</span
                            >
                            <input
                                id="task-due-date"
                                v-model="dueDate"
                                type="date"
                                class="date-input"
                                :class="{ 'date-empty': !dueDate }"
                            />
                            <ChevronDown
                                :size="15"
                                class="pointer-events-none absolute right-2"
                                aria-hidden="true"
                            />
                        </div>
                    </div>
                    <div class="property-row">
                        <label for="task-review-date" class="property-label"
                            ><CalendarCheck :size="17" :stroke-width="1.5" />Review date</label
                        >
                        <div class="date-field">
                            <span v-if="!reviewDate" class="pointer-events-none absolute left-2"
                                >Set date</span
                            >
                            <input
                                id="task-review-date"
                                v-model="reviewDate"
                                type="date"
                                class="date-input"
                                :class="{ 'date-empty': !reviewDate }"
                            />
                            <ChevronDown
                                :size="15"
                                class="pointer-events-none absolute right-2"
                                aria-hidden="true"
                            />
                        </div>
                    </div>
                    <div class="property-row">
                        <span class="property-label"
                            ><ChartNoAxesColumnIncreasing
                                :size="17"
                                :stroke-width="1.5"
                            />Priority</span
                        >
                        <DropdownMenu
                            :text="currentPriority.label"
                            :icon="priority ? currentPriority.icon : undefined"
                            :icon-size="15"
                            :class="['property-trigger', currentPriority.color]"
                            open-class="bg-surface-highlight"
                            aria-label="Priority"
                        >
                            <li
                                v-for="option in priorityOptions"
                                :key="option.label"
                                :class="{ 'bg-surface-highlight': priority === option.value }"
                            >
                                <button
                                    type="button"
                                    class="menu-option min-w-40"
                                    :class="option.color"
                                    :aria-pressed="priority === option.value"
                                    @click="priority = option.value"
                                >
                                    <component :is="option.icon" :size="17" :stroke-width="1.5" />{{
                                        option.label
                                    }}
                                </button>
                            </li>
                        </DropdownMenu>
                    </div>
                    <div class="property-row">
                        <span class="property-label"
                            ><ChartNoAxesColumnIncreasing
                                :size="17"
                                :stroke-width="1.5"
                            />Effort</span
                        >
                        <DropdownMenu
                            :text="currentEffort.label"
                            :icon-size="15"
                            class="property-trigger"
                            :class="{ 'text-text-primary': effort }"
                            open-class="bg-surface-highlight"
                            aria-label="Effort"
                        >
                            <li
                                v-for="option in effortOptions"
                                :key="option.label"
                                :class="{ 'bg-surface-highlight': effort === option.value }"
                            >
                                <button
                                    type="button"
                                    class="menu-option min-w-40 justify-between"
                                    :aria-pressed="effort === option.value"
                                    @click="effort = option.value"
                                >
                                    <span>{{ option.label }}</span
                                    ><span v-if="option.points" class="text-xs text-text-muted"
                                        >{{ option.points }}
                                        {{ option.points === 1 ? 'point' : 'points' }}</span
                                    >
                                </button>
                            </li>
                        </DropdownMenu>
                    </div>
                </div>

                <div
                    class="mt-4 mb-6 grid grid-cols-[108px_minmax(0,1fr)] items-start gap-1 sm:mt-5"
                >
                    <span class="property-label pt-2"
                        ><Layers :size="17" :stroke-width="1.5" />Layers</span
                    >
                    <div class="flex min-h-9 flex-wrap items-center gap-1.5">
                        <span
                            v-for="layer in activeLayers"
                            :key="layer.name"
                            class="inline-flex items-center gap-2 rounded-full border border-border-default bg-surface-subtle py-1 pl-2.5 pr-1.5 text-xs text-text-secondary"
                        >
                            <span class="size-1.5 rounded-full bg-current" :class="layer.color" />
                            {{ layer.name }}
                            <button
                                type="button"
                                class="rounded-full p-0.5 text-text-muted hover:bg-surface-highlight hover:text-text-primary"
                                :aria-label="`Remove ${layer.name} layer`"
                                @click="
                                    selectedLayers = selectedLayers.filter(
                                        (name) => name !== layer.name,
                                    )
                                "
                            >
                                <X :size="12" />
                            </button>
                        </span>
                        <DropdownMenu
                            text="Add layer"
                            :icon="Plus"
                            :icon-size="15"
                            hide-chevron
                            class="property-trigger gap-1.5"
                            open-class="bg-surface-highlight"
                            aria-label="Add layer"
                        >
                            <li class="layer-hint text-xs text-text-muted">
                                Hold <kbd>Ctrl</kbd> to select multiple
                            </li>
                            <li
                                v-for="layer in layerOptions"
                                :key="layer.name"
                                :class="{
                                    'bg-surface-highlight': selectedLayers.includes(layer.name),
                                }"
                            >
                                <button
                                    type="button"
                                    class="menu-option min-w-44"
                                    :aria-pressed="selectedLayers.includes(layer.name)"
                                    @click="selectLayer(layer.name, $event)"
                                >
                                    <span
                                        class="size-2 rounded-full bg-current"
                                        :class="layer.color"
                                    />{{ layer.name }}
                                </button>
                            </li>
                        </DropdownMenu>
                    </div>
                </div>
            </div>

            <section
                class="flex min-h-0 flex-col px-4 pb-4 sm:px-5"
                :class="{ 'flex-1 pt-4': editorExpanded }"
                aria-label="Task description"
            >
                <label
                    v-show="!editorExpanded"
                    for="task-description"
                    class="mb-2.5 text-text-muted"
                    >Description</label
                >
                <div
                    class="flex min-h-0 flex-col rounded-lg border border-border-default bg-surface-raised transition-colors focus-within:border-border-focus"
                    :class="{ 'flex-1': editorExpanded }"
                >
                    <div class="flex flex-wrap items-center justify-between gap-2 p-2">
                        <div
                            class="flex items-center gap-0.5 rounded-md bg-surface-subtle p-0.5"
                            aria-label="Editor mode"
                        >
                            <button
                                type="button"
                                class="editor-tab"
                                :class="{
                                    'bg-surface-highlight text-text-primary shadow-sm':
                                        editorTab === 'write',
                                }"
                                :aria-pressed="editorTab === 'write'"
                                @click="editorTab = 'write'"
                            >
                                Write
                            </button>
                            <button
                                type="button"
                                class="editor-tab"
                                :class="{
                                    'bg-surface-highlight text-text-primary shadow-sm':
                                        editorTab === 'preview',
                                }"
                                :aria-pressed="editorTab === 'preview'"
                                @click="editorTab = 'preview'"
                            >
                                Preview
                            </button>
                        </div>
                        <div
                            class="flex items-center gap-0.5"
                            role="group"
                            aria-label="Description formatting"
                        >
                            <button
                                v-for="tool in formattingTools"
                                :key="tool.label"
                                type="button"
                                class="toolbar-button"
                                :title="tool.label"
                                :aria-label="tool.label"
                                :disabled="editorTab === 'preview'"
                                @click="formatDescription(tool)"
                            >
                                <component :is="tool.icon" :size="16" :stroke-width="1.75" />
                            </button>
                            <span class="mx-1 h-4 w-px bg-border-default" />
                            <button
                                type="button"
                                class="toolbar-button"
                                :title="editorExpanded ? 'Collapse editor' : 'Expand editor'"
                                :aria-label="editorExpanded ? 'Collapse editor' : 'Expand editor'"
                                :aria-expanded="editorExpanded"
                                @click="editorExpanded = !editorExpanded"
                            >
                                <component
                                    :is="editorExpanded ? Minimize2 : Maximize2"
                                    :size="16"
                                    :stroke-width="1.5"
                                />
                            </button>
                        </div>
                    </div>
                    <textarea
                        v-show="editorTab === 'write'"
                        id="task-description"
                        ref="descriptionInput"
                        v-model="description"
                        aria-label="Task description"
                        placeholder="Add a description..."
                        class="min-h-44 w-full flex-1 resize-none bg-transparent px-3 pt-3 pb-4 leading-6 text-text-secondary outline-none placeholder:text-text-placeholder sm:min-h-48"
                    />
                    <div
                        v-if="editorTab === 'preview'"
                        class="min-h-44 flex-1 overflow-y-auto px-3 pt-3 pb-4 sm:min-h-48"
                    >
                        <p
                            class="whitespace-pre-wrap leading-6 text-text-secondary"
                            :class="{ 'text-text-placeholder': !description }"
                        >
                            {{ description || 'Nothing to preview yet.' }}
                        </p>
                        <p class="mt-4 text-xs text-text-subtle">
                            Plain-text preview in this design prototype.
                        </p>
                    </div>
                </div>
            </section>

            <div
                v-if="attachments.length"
                class="flex flex-wrap gap-2 px-4 pb-3 sm:px-5"
                aria-label="Selected attachments"
            >
                <span
                    v-for="(file, index) in attachments"
                    :key="index"
                    class="inline-flex max-w-full items-center gap-2 rounded-md border border-border-default bg-surface-subtle px-2 py-1.5 text-xs text-text-secondary"
                >
                    <FileText :size="14" class="shrink-0 text-text-muted" />
                    <span class="max-w-44 truncate" :title="file.name">{{ file.name }}</span>
                    <span class="shrink-0 text-text-subtle"
                        >{{ Math.max(1, Math.round(file.size / 1024)) }} KB</span
                    >
                    <button
                        type="button"
                        class="text-text-muted hover:text-text-primary"
                        :aria-label="`Remove ${file.name}`"
                        @click="attachments.splice(index, 1)"
                    >
                        <X :size="13" />
                    </button>
                </span>
            </div>

            <p
                v-if="prototypeNotice"
                role="status"
                class="px-4 pb-3 text-xs text-amber-400 sm:px-5"
            >
                Design preview only. Nothing was saved or uploaded.
            </p>

            <footer
                class="mt-auto flex shrink-0 flex-wrap items-center justify-between gap-3 border-t border-border-modal bg-surface-subtle px-3 py-3 sm:px-4"
            >
                <input
                    ref="attachmentInput"
                    type="file"
                    multiple
                    class="hidden"
                    aria-label="Choose attachments"
                    @change="addAttachments"
                />
                <button
                    type="button"
                    class="flex items-center gap-2 rounded-md px-1 py-2 text-text-muted transition-colors hover:text-text-primary"
                    @click="attachmentInput?.click()"
                >
                    <Paperclip :size="19" :stroke-width="1.5" />
                    <span>{{
                        attachments.length
                            ? `${attachments.length} ${attachments.length === 1 ? 'Attachment' : 'Attachments'}`
                            : 'Attachments'
                    }}</span>
                </button>
                <div class="ml-auto flex items-center gap-3">
                    <span
                        class="mr-1 hidden items-center gap-1 text-xs text-text-subtle sm:inline-flex"
                        aria-label="Control Enter to create"
                        ><kbd>Ctrl</kbd><kbd>Enter</kbd></span
                    >
                    <button
                        type="button"
                        class="rounded-lg px-2 py-2 text-text-secondary transition-colors hover:bg-surface-highlight hover:text-text-primary"
                        @click="emit('close-add-task-modal')"
                    >
                        Cancel
                    </button>
                    <Button
                        type="submit"
                        variant="glass"
                        size="md"
                        class="w-auto rounded-lg px-5 text-sm"
                        >Add task</Button
                    >
                </div>
            </footer>
        </form>
    </dialog>
</template>

<style scoped>
@reference "../../global.css";

.task-dialog::backdrop {
    @apply bg-black/40 backdrop-blur-xs;
}

.task-form {
    scrollbar-width: thin;
    scrollbar-color: var(--color-border-focus) transparent;
}

.property-row {
    @apply grid min-w-0 grid-cols-[108px_minmax(0,1fr)] items-center gap-1;
}

.property-label {
    @apply flex items-center gap-2.5 text-text-muted;
}

:deep(.property-trigger) {
    @apply min-h-9 w-full min-w-0 gap-2 rounded-md px-2 py-1.5 text-left text-sm transition-colors hover:bg-surface-highlight;
}

.property-row > :deep(.relative) {
    @apply min-w-0 text-text-muted;
}

:deep(.status-trigger) {
    @apply min-h-9 gap-2 rounded-md px-2.5 py-1.5 text-sm transition-colors hover:bg-surface-highlight;
}

.menu-option {
    @apply flex w-full items-center gap-2.5 text-left text-sm;
}

.person-avatar {
    @apply flex size-5 items-center justify-center rounded-full bg-sidebar-highlight text-xs text-text-primary;
}

.date-field {
    @apply relative flex min-w-0 items-center text-text-muted;
}

.date-input {
    color-scheme: dark;
    @apply min-h-9 w-full min-w-0 rounded-md bg-transparent px-2 py-1.5 text-sm text-text-secondary hover:bg-surface-highlight;
}

.date-empty:not(:focus) {
    color: transparent;
}

.date-field:focus-within > span {
    display: none;
}

.date-input::-webkit-calendar-picker-indicator {
    opacity: 0;
    cursor: pointer;
}

.toolbar-button {
    @apply flex size-7 items-center justify-center rounded-md text-text-muted transition-colors hover:bg-surface-highlight hover:text-text-primary disabled:pointer-events-none disabled:opacity-30;
}

.editor-tab {
    @apply rounded-md px-3 py-1 text-xs transition-colors hover:text-text-primary;
}

.editor-tab[aria-pressed='false'] {
    @apply text-text-muted;
}

kbd {
    @apply rounded border border-border-default px-1 py-0.5 font-mono text-[10px];
}

button {
    cursor: pointer;
}

button:focus-visible,
:deep(button:focus-visible),
.date-input:focus-visible {
    @apply outline-1 outline-offset-2 outline-border-focus;
}

:deep(li.layer-hint) {
    @apply pointer-events-none pb-2;
}
</style>
