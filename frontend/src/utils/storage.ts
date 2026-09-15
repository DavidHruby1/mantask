export const SIDEBAR_COLLAPSED_STORAGE_KEY = 'sidebar-collapsed'
export const SORT_STORAGE_KEY = 'sort-key'
export const SORT_ASCENDING_STORAGE_KEY = 'sort-ascending'

export function selectedTeamStorageKey(userId: number): string {
    return `selected-team-id-${userId}`
}
