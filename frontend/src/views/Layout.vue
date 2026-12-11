<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterView } from 'vue-router'
import { storeToRefs } from 'pinia'
import { useTeamsStore } from '@/stores/teams'
import { useAuthStore } from '@/stores/auth'
import Sidebar from '@/components/Sidebar.vue'
import AddTaskModal from '@/components/modals/AddTaskModal.vue'
import type { AllowedStatus } from '@/interfaces'
import { SIDEBAR_COLLAPSED_STORAGE_KEY } from '@/utils/storage'

const authStore = useAuthStore()
const teamsStore = useTeamsStore()
const { selectedTeamId } = storeToRefs(teamsStore)

// Matches the expanded width clamp(10rem, 16vw, 16rem): 10rem / 0.16 = 62.5rem.
const sidebarBreakpoint = window.matchMedia('(min-width: 62.5rem)')
const canExpandSidebar = ref<boolean>(sidebarBreakpoint.matches)
const isUserCollapsed = ref<boolean>(false)
const addTaskStatus = ref<AllowedStatus | null>(null)
const addTaskTeamId = ref<number | null>(null)
const teamSelectorDisabled = ref<boolean>(true)

const isAddTaskModalOpen = computed(() => addTaskTeamId.value !== null)
const isSidebarCollapsed = computed<boolean>(() => !canExpandSidebar.value || isUserCollapsed.value)

try {
    isUserCollapsed.value = localStorage.getItem(SIDEBAR_COLLAPSED_STORAGE_KEY) === 'true'
} catch (error) {
    console.warn('Could not restore sidebar state:', error)
}

function onAddTask(status: AllowedStatus | null): void {
    if (selectedTeamId.value === null) return

    addTaskStatus.value = status
    addTaskTeamId.value = selectedTeamId.value
}

function onCloseAddTaskModal(): void {
    addTaskStatus.value = null
    addTaskTeamId.value = null
}

watch(selectedTeamId, () => {
    onCloseAddTaskModal()
})

function updateSidebarState(event: MediaQueryListEvent) {
    canExpandSidebar.value = event.matches
}

function toggleSidebar() {
    if (canExpandSidebar.value) {
        isUserCollapsed.value = !isUserCollapsed.value
        try {
            localStorage.setItem(SIDEBAR_COLLAPSED_STORAGE_KEY, String(isUserCollapsed.value))
        } catch (error) {
            console.warn('Could not save sidebar state:', error)
        }
    }
}

onMounted(async () => {
    sidebarBreakpoint.addEventListener('change', updateSidebarState)

    const [user, teams] = await Promise.all([
        authStore.getCurrentUser(),
        teamsStore.getCurrentUserTeams()
    ])

    if (user && teams) {
        teamsStore.initializeSelectedTeam()
        teamSelectorDisabled.value = false
    }
})

onBeforeUnmount(() => {
    sidebarBreakpoint.removeEventListener('change', updateSidebarState)
})
</script>

<template>
    <div class="flex w-full h-dvh gap-1 p-3">
        <Sidebar
            :collapsed="isSidebarCollapsed"
            :canExpand="canExpandSidebar"
            :teamSelectorDisabled="teamSelectorDisabled"
            :class="isSidebarCollapsed ? 'w-12' : 'w-[clamp(10rem,16vw,16rem)]'"
            class="shrink-0 transition-[width] duration-200"
            @toggle-sidebar="toggleSidebar"
            @add-task="onAddTask"
        />

        <main class="flex-1 min-w-0">
            <RouterView @add-task="onAddTask" />
        </main>

        <AddTaskModal
            v-if="isAddTaskModalOpen"
            :addTaskStatus="addTaskStatus"
            :teamId="addTaskTeamId!"
            @close-add-task-modal="onCloseAddTaskModal"
        />
    </div>
</template>

<style scoped>
</style>
