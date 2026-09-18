import { defineStore } from 'pinia'
import { ref } from 'vue'
import type {
    TaskRead,
    TaskCreate,
    TaskUpdate,
    TaskMove
} from '@/interfaces'

import { tasksApi } from '@/api/tasks'
import { useTeamsStore } from '@/stores/teams'

export const tasksStore = defineStore('tasks', () => {
    const teamsStore = useTeamsStore()
    const tasks = ref<TaskRead[]>([]) // All tasks without status separation
    const isLoadingTasks = ref<boolean>(false)
    let activeGetController: AbortController | null = null

    async function getTasks(teamId: number): Promise<TaskRead[] | undefined> {
        activeGetController?.abort()
        const controller = new AbortController()
        const signal = controller.signal
        activeGetController = controller

        if (!signal.aborted) isLoadingTasks.value = true
        try {
            const fetchedTasks: TaskRead[] = await tasksApi.getTasks(teamId, signal)
            if (signal.aborted) return

            tasks.value = fetchedTasks
            return fetchedTasks
        } catch (error) {
            if (signal.aborted) return

            console.error(
                'Fetching tasks failed:',
                error instanceof Error ? error.message : 'Unknown error',
            )
            return
        } finally {
            if (!signal.aborted) {
                isLoadingTasks.value = false
                if (activeGetController === controller) activeGetController = null
            }
        }
    }

    function reset(): void {
        activeGetController?.abort()
        activeGetController = null
        tasks.value = []
        isLoadingTasks.value = false
    }

    async function getTask(id: number): Promise<TaskRead | undefined> {
        try {
            const fetchedTask: TaskRead = await tasksApi.getTaskById(id)
            return fetchedTask
        } catch (error) {
            console.error(
                'Fetching task by id failed:',
                error instanceof Error ? error.message : 'Unknown error',
            )
            return
        }
    }

    async function createTask(
        payload: TaskCreate
    ): Promise<TaskRead | undefined> {
        try {
            const createdTask: TaskRead = await tasksApi.createTask(payload)
            if (teamsStore.selectedTeamId === payload.team_id) {
                tasks.value.push(createdTask)
                await getTasks(teamsStore.selectedTeamId)
            }
            return createdTask
        } catch (error) {
            console.error(
                'Creating task failed:',
                error instanceof Error ? error.message : 'Unknown error',
            )
            return
        }
    }

    async function updateTask(
        id: number, payload: TaskUpdate
    ): Promise<TaskRead | undefined> {
        try {
            const updatedTask: TaskRead = await tasksApi.updateTask(id, payload)

            if (teamsStore.selectedTeamId === updatedTask.team_id) {
                tasks.value = tasks.value.map((task) => {
                    return task.id === id ? updatedTask : task
                })
                await getTasks(teamsStore.selectedTeamId)
            }

            return updatedTask
        } catch (error) {
            console.error(
                'Updating task failed:',
                error instanceof Error ? error.message : 'Unknown error',
            )
            return
        }
    }

    async function deleteTask(id: number, teamId: number): Promise<void> {
        try {
            await tasksApi.deleteTask(id)

            if (teamsStore.selectedTeamId === teamId) {
                tasks.value = tasks.value.filter(task => task.id !== id)
                await getTasks(teamsStore.selectedTeamId)
            }
        } catch (error) {
            console.error(
                'Deleting task failed:',
                error instanceof Error ? error.message : 'Unknown error',
            )
            return
        }
    }

    async function moveTask(
        id: number, payload: TaskMove
    ): Promise<TaskRead | undefined> {
        try {
            const movedTask = await tasksApi.moveTask(id, payload)
            tasks.value = tasks.value.map((task) => {
                return task.id === id ? movedTask : task
            })
            return movedTask
        } catch (error) {
            console.error(
                'Deleting task failed:',
                error instanceof Error ? error.message : 'Unknown error',
            )
            return
        }
    }

    return {
        tasks,
        isLoadingTasks,
        getTasks,
        reset,
        getTask,
        createTask,
        updateTask,
        deleteTask,
        moveTask
    }
})
