<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter, RouterLink } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores/auth'
import { useTeamsStore } from '@/stores/teams'
import {
    LayoutDashboard,
    Users,
    ChartLine,
    CirclePlus,
    Inbox,
    NotebookPen,
    PanelLeftClose,
    PanelLeftOpen,
    Settings,
    Power,
} from '@lucide/vue'
import DropdownMenu from '@/components/ui/DropdownMenu.vue'
import { fullName } from '@/interfaces'
import type { AllowedStatus } from '@/interfaces'
import type { Component } from 'vue'
import type { RouteLocationRaw } from 'vue-router'

type Props = {
    collapsed: boolean
    canExpand: boolean
    teamSelectorDisabled: boolean
}
const props = defineProps<Props>()

const emit = defineEmits<{
    (e: 'toggle-sidebar'): void
    (e: 'add-task', status: AllowedStatus | null): void
}>()

const authStore = useAuthStore()
const teamsStore = useTeamsStore()
const { currentUser } = storeToRefs(authStore)
const { currentUserTeams, selectedTeamId } = storeToRefs(teamsStore)
const router = useRouter()

const selectedNavItem = ref<number>(1)
// Shown only after the expand width transition ends, hidden immediately on collapse.
const isTeamChevronHidden = ref<boolean>(props.collapsed)

watch(() => props.collapsed, (collapsed) => {
    if (collapsed) isTeamChevronHidden.value = true
})

function onSidebarTransitionEnd(event: TransitionEvent): void {
    if (event.target !== event.currentTarget || event.propertyName !== 'width') return
    if (!props.collapsed) isTeamChevronHidden.value = false
}

const activeTeams = computed(() => {
    return currentUserTeams.value.filter((team) => team.is_active)
})
const selectedTeamName = computed<string>(() => {
    return activeTeams.value.find(
        (team) => team.id === selectedTeamId.value
    )?.name ?? ''
})

const navItems: Array<{ id: number; label: string; icon: Component; to?: RouteLocationRaw }> = [
    { id: 1, label: 'Kanban', icon: LayoutDashboard, to: { name: 'kanban' } },
    { id: 2, label: 'Inbox', icon: Inbox },
    { id: 3, label: 'Scratchpad', icon: NotebookPen },
    { id: 4, label: 'Analytics', icon: ChartLine },
    { id: 5, label: 'Settings', icon: Settings },
] as const

function onSelectTeam(teamId: number): void {
    if (teamId === selectedTeamId.value) return
    teamsStore.selectTeam(teamId)
}

async function logout() {
    if (await authStore.logout()) {
        await router.push({ name: 'login' })
    }
}

</script>

<template>
    <div
        class="flex min-w-0 flex-col bg-sidebar-gradient p-1 rounded-lg"
        @transitionend="onSidebarTransitionEnd"
    >
        <div
            class="flex items-center gap-3 mt-2 mb-4 px-1.5"
        >
            <div
                class="w-7 h-7 shrink-0 rounded-sm bg-foreground-primary"
                aria-hidden="true"
            ></div>
            <div
                class="min-w-0 overflow-hidden whitespace-nowrap transition-opacity duration-200"
                :class="collapsed ? 'opacity-0' : 'opacity-100'"
            >
                <span
                    class="font-medium text-foreground-primary"
                >
                    {{ currentUser ? fullName(currentUser) : '' }}
                </span>
            </div>
        </div>

        <button
            v-if="canExpand"
            type="button"
            class="inline-flex self-start px-2"
            :aria-label="collapsed ? 'Expand sidebar' : 'Collapse sidebar'"
            @click="emit('toggle-sidebar')"
        >
            <component
                :is="collapsed ? PanelLeftOpen : PanelLeftClose"
                :size="20"
                :stroke-width="1.5"
                color="var(--color-foreground-primary)"
                class="shrink-0"
                aria-hidden="true"
            />
        </button>

        <DropdownMenu
            :hide-chevron="isTeamChevronHidden"
            :disabled="props.teamSelectorDisabled"
            class="
                w-full mt-2 rounded-lg py-1.5 px-2 text-foreground-primary
                hover:bg-accent focus-visible:bg-accent
            "
            open-class="bg-accent"
        >
            <template #trigger>
                <Users :size="24" :stroke-width="1.5" class="shrink-0" aria-hidden="true" />
                <span :class="collapsed ? 'sr-only' : 'min-w-0 truncate'">
                    {{ selectedTeamName }}
                </span>
            </template>
            <li
                v-for="team in activeTeams"
                :key="team.id"
                @click="onSelectTeam(team.id)"
            >
                {{ team.name }}
            </li>
            <li v-if="activeTeams.length === 0" class="text-foreground-primary/60">
                No teams yet.
            </li>
        </DropdownMenu>

        <nav class="flex flex-col flex-1 gap-1 mt-32" aria-label="Dashboard navigation">
            <button
                type="button"
                aria-label="Add task"
                class="
                    w-full flex items-center gap-3 rounded-lg py-1.5 px-2 overflow-hidden
                    hover:bg-accent focus-visible:bg-accent active:bg-accent
                "
                @click="emit('add-task', null)"
            >
                <CirclePlus
                    :size="20"
                    :stroke-width="1.5"
                    color="var(--color-foreground-primary)"
                    class="shrink-0"
                />
                <span
                    class="text-foreground-primary whitespace-nowrap transition-opacity duration-200"
                    :class="collapsed ? 'opacity-0' : 'opacity-100'"
                >Add task</span>
            </button>
            <component
                v-for="item in navItems"
                :key="item.id"
                :is="item.to ? RouterLink : 'button'"
                v-bind="item.to
                    ? { to: item.to }
                    : { type: 'button' }"
                :aria-label="item.label"
                class="
                    w-full flex items-center gap-3 rounded-lg py-1.5 px-2 overflow-hidden
                    text-foreground-primary hover:bg-accent focus-visible:bg-accent
                "
                :class="{
                    'bg-accent': selectedNavItem === item.id,
                    'mt-auto': item.id === 5,
                }"
                @click="selectedNavItem = item.id"
            >
                <component
                    :is="item.icon"
                    :size="20"
                    :stroke-width="1.5"
                    class="shrink-0"
                    aria-hidden="true"
                />
                <span
                    class="whitespace-nowrap transition-opacity duration-200"
                    :class="collapsed ? 'opacity-0' : 'opacity-100'"
                >{{ item.label }}</span>
            </component>
            <button
                type="button"
                aria-label="Logout"
                class="
                    w-full flex items-center gap-3 rounded-lg mb-2 py-1.5 px-2 overflow-hidden
                    hover:bg-accent focus-visible:bg-accent
                "
                @click="logout"
            >
                <Power
                    :size="20"
                    :stroke-width="1.5"
                    color="var(--color-foreground-primary)"
                    class="shrink-0"
                />
                <span
                    class="text-foreground-primary whitespace-nowrap transition-opacity duration-200"
                    :class="collapsed ? 'opacity-0' : 'opacity-100'"
                >Logout</span>
            </button>
        </nav>
    </div>
</template>

<style scoped>
button {
    cursor: pointer;
}
</style>
