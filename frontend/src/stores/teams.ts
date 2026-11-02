import { ref } from 'vue'
import { defineStore } from 'pinia'
import type { TeamMemberRead, TeamRead } from '@/interfaces'

import { teamsApi } from '@/api/teams'
import { SELECTED_TEAM_ID } from '@/utils/storage'

export const useTeamsStore = defineStore('teams', () => {
    const currentUserTeams = ref<TeamRead[]>([])
    const selectedTeamId = ref<number | null>(null)
    const membersByTeam = ref<Record<number, TeamMemberRead[]>>({})
    let activeRequestController: AbortController | null = null

    function selectTeam(teamId: number | null): void {
        selectedTeamId.value = teamId

        if (teamId === null) return

        try {
            localStorage.setItem(
                SELECTED_TEAM_ID,
                String(teamId),
            )
        } catch (error) {
            console.warn('Could not save selected team:', error)
        }
    }

    async function getCurrentUserTeams(): Promise<TeamRead[] | undefined> {
        activeRequestController?.abort()
        const controller = new AbortController()
        activeRequestController = controller

        try {
            const teams = await teamsApi.getCurrentUsersTeams(controller.signal)
            if (controller.signal.aborted) return

            currentUserTeams.value = teams
            return teams
        } catch (error) {
            if (controller.signal.aborted) return

            console.error(
                'Failed to load current user teams:',
                error instanceof Error ? error.message : 'Unknown error',
            )
            return
        } finally {
            if (activeRequestController === controller) {
                activeRequestController = null
            }
        }
    }

    async function loadMembers(teamId: number): Promise<void> {
        if (membersByTeam.value[teamId]) {
            return
        }

        try {
            membersByTeam.value[teamId] = await teamsApi.getTeamMembers(teamId)
        } catch (error) {
            console.error(
                'Failed to load team members:',
                error instanceof Error ? error.message : 'Unknown error',
            )
        }
    }

    function initializeSelectedTeam(): void {
        let storedTeamId: number | null = null
        try {
            const storedValue = localStorage.getItem(SELECTED_TEAM_ID)
            if (storedValue !== null) {
                storedTeamId = Number(storedValue)
            }
        } catch (error) {
            console.warn('Could not restore selected team:', error)
        }

        const activeTeams = currentUserTeams.value.filter((team) => team.is_active)
        const storedTeam = activeTeams.find((team) => team.id === storedTeamId)
        const privateTeam = activeTeams.find((team) => team.type === 'private')

        selectTeam(storedTeam?.id ?? privateTeam?.id ?? null)
    }

    function reset(): void {
        activeRequestController?.abort()
        activeRequestController = null
        currentUserTeams.value = []
        selectedTeamId.value = null
        membersByTeam.value = {}
    }

    return {
        currentUserTeams,
        selectedTeamId,
        membersByTeam,
        getCurrentUserTeams,
        loadMembers,
        initializeSelectedTeam,
        selectTeam,
        reset,
    }
})
