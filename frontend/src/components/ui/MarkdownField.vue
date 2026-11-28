<script setup lang="ts">
import { useId } from 'vue'
import { Heading, Bold, Italic, Link, Code, List, ListChecks, Maximize2 } from '@lucide/vue'
import type { FormErrors } from '@/interfaces'

type Props = {
    descriptionError: FormErrors
}

const props = defineProps<Props>()
const content = defineModel<string>({ default: '' })

const fieldId = `markdown-field-${useId()}`

const ICON_SIZE = 16
const ICON_STROKE = 1.75
const EXPAND_STROKE = 1.5

const toolButtonClass = `
    inline-flex size-7 shrink-0 cursor-pointer items-center justify-center rounded-md
    text-foreground-muted transition-colors duration-100
    hover:bg-surface-highlight hover:text-foreground-primary
    active:bg-surface-raised-hover
`
</script>

<template>
    <div
        class="
            rounded-lg border border-border-default transition-colors duration-100
            focus-within:border-border-focus
        "
    >
        <markdown-toolbar
            :for="fieldId"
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
            :id="fieldId"
            rows="3"
            placeholder="Add description..."
            aria-label="Description"
            class="
                block field-sizing-content min-h-[calc(3lh+1rem)] max-h-[calc(7lh+1rem)] w-full
                px-3 py-2 resize-none overflow-y-auto bg-transparent text-base text-foreground-primary
                outline-none placeholder:text-foreground-placeholder
            "
        ></textarea>
    </div>

    <p
        v-if="props.descriptionError"
        class="mt-1 text-sm text-red-700"
    >
        {{ props.descriptionError.description }}
    </p>
</template>
