import { api } from '@/api/client'

import type { TeamMemberRead, TeamRead } from '@/interfaces'

export const teamsApi = {
    async getCurrentUsersTeams(signal?: AbortSignal): Promise<TeamRead[]> {
        const response = await api.get<TeamRead[]>('/api/teams', { signal })
        return response.data
    },

    async getTeamMembers(teamId: number, signal?: AbortSignal): Promise<TeamMemberRead[]> {
        const response = await api.get<TeamMemberRead[]>(`/api/teams/${teamId}/members`, { signal })
        return response.data
    },
}
