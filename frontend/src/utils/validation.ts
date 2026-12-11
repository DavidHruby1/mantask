// Each rule returns the error message for a value; an empty string means the value is valid.

const PASSWORD_REGEX = /^[A-Za-z0-9_!@#$%^&*()[\]{};<>?/\\|~."+',`=:-]+$/
const NAME_REGEX = /^[\p{L}\p{N}\-_:,. ]+$/u
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

const TASK_TITLE_MAX = 255
const TASK_DESCRIPTION_MAX = 32000

export function usernameError(value: string): string {
    const username = value.trim()

    if (username === '') return 'Username is required'
    if (/\s/.test(username)) return 'There can be no whitespace in username'
    if (username.length < 3) return 'Username is too short'
    if (username.length > 50) return 'Username is too long'
    return ''
}

export function emailError(value: string): string {
    const email = value.trim()

    if (email === '') return 'Email is required'
    if (!EMAIL_REGEX.test(email)) return 'Email is invalid'
    return ''
}

export function passwordError(value: string): string {
    if (value.length < 8) return 'Password is too short'
    if (value.length > 128) return 'Password is too long'
    if (/\s/.test(value)) return 'There can be no whitespace in password'
    if (!PASSWORD_REGEX.test(value)) return 'Password contains invalid characters'
    return ''
}

// Shared by organization and team names; label is the field name shown in the message.
export function nameError(value: string, label: string): string {
    const name = value.trim()

    if (name === '') return `${label} is required`
    if (name.length > 100) return `${label} is too long`
    if (!NAME_REGEX.test(name)) return `${label} contains invalid characters`
    return ''
}

export function bootstrapSecretError(value: string): string {
    if (value.length < 32) return 'Bootstrap secret is too short'
    if (value.length > 256) return 'Bootstrap secret is too long'
    return ''
}

// Local today as YYYY-MM-DD; the sv-SE locale formats dates in ISO order,
// so the result matches native date input values and compares as a string.
export function todayIsoDate(): string {
    return new Date().toLocaleDateString('sv-SE')
}

export function taskTitleError(value: string): string {
    const title = value.trim()

    if (title === '') return 'Title is required'
    if (title.length > TASK_TITLE_MAX) return 'Title is too long'
    return ''
}

export function taskDescriptionError(value: string): string {
    return value.trim().length > TASK_DESCRIPTION_MAX ? 'Description is too long' : ''
}

// Optional task date; an empty value means no date.
export function taskDateError(value: string | null, label: string): string {
    return value && value < todayIsoDate() ? `${label} cannot be in the past` : ''
}

// Review date must not be in the past nor before the due date; empty values are skipped.
export function reviewDateError(reviewDate: string | null, dueDate: string | null): string {
    const pastError = taskDateError(reviewDate, 'Review date')
    if (pastError) return pastError
    if (reviewDate && dueDate && reviewDate < dueDate)
        return 'Review date cannot be before due date'
    return ''
}

export function taskReviewerError(shouldReview: boolean, reviewerId: number | null): string {
    return shouldReview && reviewerId === null ? 'Reviewer is required' : ''
}
