<script setup lang="ts">
import { Heading, Bold, Italic, Link, Code, List, ListChecks, Maximize2, AlignHorizontalJustifyEnd, Dice5 } from '@lucide/vue'

type Props = {
    descriptionError?: string
}

const props = defineProps<Props>()
const content = defineModel<string>({ default: '' })

const ICON_SIZE = 16
const ICON_STROKE = 1.75
const EXPAND_STROKE = 1.5

const toolButtonClass = `
    inline-flex size-7 shrink-0 cursor-pointer items-center justify-center rounded-md
    text-foreground-muted transition-colors duration-100
    hover:bg-surface-highlight hover:text-foreground-primary
    active:bg-surface-raised-hover
`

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
        if (text === "") {
            return
        } else if (/^\*\*.+\*\*$/.test(text)) {
            target.setRangeText(text.slice(2, -2), from, to, 'select')
        } else {
            target.setRangeText(`**${text}**`, from, to, 'select')
        }
    } else if (format === 'italic') {
        if (text === "") {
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

    if (!target) return

    const start = target.selectionStart
    const end = target.selectionEnd

    if (event.key === "Escape") {
        target.blur()
    } else if (event.ctrlKey && event.key === "b") {
        event.preventDefault()
        wrapText('bold', start, end, target)
    } else if (event.ctrlKey && event.key === "i") {
        event.preventDefault()
        wrapText('italic', start, end, target)
    } else if (event.ctrlKey && event.key === "Enter") {
        // emit to parent to confirm onCreateTask
    } else if (event.shiftKey && event.key === "Enter") {
        // always new line without lsit continuation
    } else if (event.key === "Enter") {
        // new line or list continuation
    } else if (event.shiftKey && event.key === "Tab") {

    } else if (event.key === "Tab") {

    }
}


</script>

<template>
    <div
        class="
            rounded-lg border border-border-default transition-colors duration-100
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

            <!-- Expand: not wired yet (step 3). -->
            <button
                type="button"
                tabindex="-1"
                data-md-button
                :class="toolButtonClass"
                aria-label="Expand editor"
                title="Expand editor"
            >
                <Maximize2
                    :size="ICON_SIZE"
                    :stroke-width="EXPAND_STROKE"
                    aria-hidden="true"
                />
            </button>
        </markdown-toolbar>

        <textarea
            v-model="content"
            id="markdown-field"
            rows="3"
            placeholder="Add description..."
            aria-label="Description"
            class="
                block field-sizing-content min-h-[calc(3lh+1rem)] max-h-[calc(7lh+1rem)] w-full
                px-3 py-2 resize-none overflow-y-auto bg-transparent text-base text-foreground-primary
                outline-none placeholder:text-foreground-placeholder
            "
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
