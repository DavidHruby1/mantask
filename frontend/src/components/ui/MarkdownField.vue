<script setup lang="ts">
import { computed, useTemplateRef } from 'vue'
import {
    Heading,
    Bold,
    Italic,
    Link,
    Code,
    List,
    ListChecks,
    Maximize2,
    Minimize2,
} from '@lucide/vue'
import { argv0 } from 'process';

type Props = {
    descriptionError?: string
}

const props = defineProps<Props>()
const content = defineModel<string>({ default: '' })
const expanded = defineModel<boolean>('expanded', { default: false })
const emit = defineEmits<{
    (e: 'submit'): void
}>()

const ICON_SIZE = 16
const ICON_STROKE = 1.75
const EXPAND_STROKE = 1.5

const toolButtonClass = `
    inline-flex size-7 shrink-0 cursor-pointer items-center justify-center rounded-md
    text-foreground-muted transition-colors duration-100
    hover:bg-surface-highlight hover:text-foreground-primary
    active:bg-surface-raised-hover
`

const descriptionLines = computed(() => content.value.split('\n'))
const editor = useTemplateRef('editor')

function toggleExpanded(): void {
    expanded.value = !expanded.value
    editor.value?.focus()
}

function wrapText(format: 'bold' | 'italic', start: number, end: number, target: HTMLTextAreaElement) {
    const value = target.value
    let from = start
    let to = end

    if (from === to) {
        while (from > 0 && !/\s/.test(value[from - 1]!)) from--
        while (to < value.length && !/\s/.test(value[to]!)) to++
    }

    const text = value.substring(from, to)
    if (format === 'bold') {
        if (text === '') {
            return
        } else if (/^\*\*.+\*\*$/.test(text)) {
            target.setRangeText(text.slice(2, -2), from, to, 'select')
        } else {
            target.setRangeText(`**${text}**`, from, to, 'select')
        }
    } else if (format === 'italic') {
        if (text === '') {
            return
        } else if (/^\*\*\*.+\*\*\*$/.test(text)) {
            target.setRangeText(text.slice(1, -1), from, to, 'select')
        } else if (/^\*\*.+\*\*$/.test(text)) {
            target.setRangeText(`*${text}*`, from, to, 'select')
        } else if (/^\*.+\*$/.test(text)) {
            target.setRangeText(text.slice(1, -1), from, to, 'select')
        } else {
            target.setRangeText(`*${text}*`, from, to, 'select')
        }
    }
}

function onEditorKeydown(event: KeyboardEvent): void {
    const target = event.currentTarget as HTMLTextAreaElement | null
    if (!target) {
        return
    }

    const start = target.selectionStart
    const end = target.selectionEnd

    if (event.key === 'Escape') {
        if (expanded.value) {
            return
        }
        event.stopPropagation()
        target.blur()
    } else if (event.ctrlKey && (event.key === 'b' || event.key === 'B')) {
        event.preventDefault()
        wrapText('bold', start, end, target)
    } else if (event.ctrlKey && (event.key === 'i' || event.key === 'I')) {
        event.preventDefault()
        wrapText('italic', start, end, target)
    } else if (event.ctrlKey && event.key === 'Enter') {
        emit('submit')
    } else if (event.shiftKey && event.key === 'Enter') {
        handleShiftEnter(event, start, end)
    } else if (event.key === 'Enter') {
        handleEnter(event, start, end)
    } else if (event.shiftKey && event.key === 'Tab') {
        handleShiftTab(event, start, end)
    } else if (event.key === 'Tab') {
        handleTab(event, start, end)
    }

    content.value = target.value
}

function handleEnter(event: KeyboardEvent, start: number, end: number): void {
    const target = event.currentTarget as HTMLTextAreaElement | null
    if (!target) {
        return
    }

    const value = target.value

    let newLineCount = 0
    for (let i = 0; i < start; i++) {
        if (value[i] === '\n') {
            newLineCount++
        }
    }

    const line = descriptionLines.value[newLineCount]
    if (!line) {
        return
    }

    const checkbox = /^\s*[*+-]\s\[[ xX]\]\s/.test(line) ? '[ ] ' : ''
    const indent = line.match(/^[ \t]*/)![0]
    const lineStart = value.slice(0, start).lastIndexOf('\n') + 1

    if (/^[ \t]*([*+-]\s+(\[[ xX]\]\s*)?)?$/.test(line)) {
        event.preventDefault()
        target.setRangeText('', lineStart, lineStart + line.length, 'start')
    } else if (/^[ \t]*[*+-]./.test(line) && start - lineStart <= indent.length + 1) {
        event.preventDefault()

        let spaces = 0
        while (value[end + spaces] === ' ' || value[end + spaces] === '\t') {
            spaces++
        }

        target.setRangeText(`\n${indent}`, start, end + spaces, 'end')
    } else if (/^[ \t]*[*+-]\s/.test(line)) {
        event.preventDefault()

        const bulletPoint = line.trimStart()[0]
        target.setRangeText(`\n${indent}${bulletPoint} ${checkbox}`, start, end, 'end')
    }
}

function handleShiftEnter(event: KeyboardEvent, start: number, end: number): void {
    const target = event.currentTarget as HTMLTextAreaElement | null
    if (!target) {
        return
    }

    const value = target.value
    const lineStart = value.slice(0, start).lastIndexOf('\n') + 1
    let lineEnd = value.indexOf('\n', start)
    if (lineEnd === -1) {
        lineEnd = value.length
    }
    const line = value.slice(lineStart, lineEnd)

    if (line === '') {
        return
    }

    event.preventDefault()

    const indent = line.match(/^[ \t]*/)![0]
    const bullet = line.match(/^[ \t]*([*+-]\s+(\[[ xX]\]\s+)?)/)

    if (bullet) {
        const marker = ' '.repeat(bullet[1]!.length)
        target.setRangeText(`\n${indent}${marker}`, start, end, 'end')
    } else {
        target.setRangeText(`\n${indent}`, start, end, 'end')
    }
}

function handleTab(event: KeyboardEvent, start: number, end: number): void {
    event.preventDefault()

    const target = event.currentTarget as HTMLTextAreaElement | null
    if (!target) {
        return
    }
    if (start !== end) {
        return
    }

    const value = target.value
    const newStart = value.slice(0, start).lastIndexOf('\n') + 1

    target.setRangeText('\t', newStart, newStart)
    target.setSelectionRange(start + 1, start + 1)
}

function handleShiftTab(event: KeyboardEvent, start: number, end: number): void {
    event.preventDefault()

    const target = event.currentTarget as HTMLTextAreaElement | null
    if (!target) {
        return
    }
    if (start !== end) {
        return
    }

    const value = target.value
    const newStart = value.slice(0, start).lastIndexOf('\n') + 1

    if (value[newStart] === '\t') {
        target.setRangeText('', newStart, newStart + 1)
    } else {
        let spaces = 0
        while (spaces < 4 && value[newStart + spaces] === ' ') {
            spaces++
        }
        target.setRangeText('', newStart, newStart + spaces)
    }
}
</script>

<template>
    <div
        class="
            flex min-h-0 flex-1 flex-col rounded-lg border border-border-default transition-colors duration-100
            focus-within:border-border-focus
        "
    >
        <markdown-toolbar
            for="markdown-field"
            class="flex items-center justify-between gap-2 px-2 pt-2"
            data-no-focus
        >
            <div class="flex flex-wrap items-center gap-0.5">
                <md-header
                    :class="toolButtonClass"
                    aria-label="Heading"
                    title="Heading"
                >
                    <Heading
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        aria-hidden="true"
                    />
                </md-header>
                <md-bold
                    :class="toolButtonClass"
                    aria-label="Bold"
                    title="Bold"
                >
                    <Bold
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        aria-hidden="true"
                    />
                </md-bold>
                <md-italic
                    :class="toolButtonClass"
                    aria-label="Italic"
                    title="Italic"
                >
                    <Italic
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        aria-hidden="true"
                    />
                </md-italic>

                <span
                    class="mx-1 h-4 w-px bg-border-default"
                    aria-hidden="true"
                ></span>

                <md-link
                    :class="toolButtonClass"
                    aria-label="Link"
                    title="Link"
                >
                    <Link
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        aria-hidden="true"
                    />
                </md-link>
                <md-code
                    :class="toolButtonClass"
                    aria-label="Code"
                    title="Code"
                >
                    <Code
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        aria-hidden="true"
                    />
                </md-code>

                <span
                    class="mx-1 h-4 w-px bg-border-default"
                    aria-hidden="true"
                ></span>

                <md-unordered-list
                    :class="toolButtonClass"
                    aria-label="Bulleted list"
                    title="Bulleted list"
                >
                    <List
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        aria-hidden="true"
                    />
                </md-unordered-list>
                <md-task-list
                    :class="toolButtonClass"
                    aria-label="Task list"
                    title="Task list"
                >
                    <ListChecks
                        :size="ICON_SIZE"
                        :stroke-width="ICON_STROKE"
                        aria-hidden="true"
                    />
                </md-task-list>
            </div>

            <button
                type="button"
                tabindex="-1"
                data-md-button
                :class="toolButtonClass"
                :aria-label="expanded ? 'Collapse editor' : 'Expand editor'"
                :aria-pressed="expanded"
                :title="expanded ? 'Collapse editor' : 'Expand editor'"
                @click="toggleExpanded"
            >
                <component
                    :is="expanded ? Minimize2 : Maximize2"
                    :size="ICON_SIZE"
                    :stroke-width="EXPAND_STROKE"
                    aria-hidden="true"
                />
            </button>
        </markdown-toolbar>

        <textarea
            ref="editor"
            v-model="content"
            id="markdown-field"
            rows="3"
            placeholder="Add description..."
            aria-label="Description"
            class="
                block field-sizing-content w-full min-h-[calc(3lh+1rem)] flex-1 px-3 py-2 resize-none overflow-y-auto
                bg-transparent text-base text-foreground-primary outline-none placeholder:text-foreground-placeholder
            "
            :class="{ 'max-h-[calc(7lh+1rem)]': !expanded }"
            @keydown="onEditorKeydown"
        ></textarea>
    </div>

    <p
        v-if="props.descriptionError"
        class="mt-1 text-sm text-red-700"
    >
        {{ props.descriptionError }}
    </p>
</template>
