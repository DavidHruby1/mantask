import type { FormErrors, TaskFormValues } from '@/interfaces'

const PASSWORD_REGEX = /^[A-Za-z0-9_!@#$%^&*()[\]{};<>?/\\|~."+',`=:-]+$/
const NAME_REGEX = /^[\p{L}\p{N}\-_:,. ]+$/u
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

const TASK_TITLE_MAX = 255
const TASK_DESCRIPTION_MAX = 32000

// Validates username and stores its current error in the supplied error object.
export function validateUsername(value: string, errors: FormErrors): boolean {
    const username = value.trim()

    if (username === '') errors.username = 'Username is required'
    else if (/\s/.test(username)) errors.username = 'There can be no whitespace in username'
    else if (username.length < 3) errors.username = 'Username is too short'
    else if (username.length > 50) errors.username = 'Username is too long'
    else errors.username = ''

    return errors.username === ''
}

// Validates email and stores its current error in the supplied error object.
export function validateEmail(value: string, errors: FormErrors): boolean {
    const email = value.trim()

    if (email === '') errors.email = 'Email is required'
    else if (!EMAIL_REGEX.test(email)) errors.email = 'Email is invalid'
    else errors.email = ''

    return errors.email === ''
}

// Validates password and stores its current error in the supplied error object.
export function validatePassword(value: string, errors: FormErrors): boolean {
    if (value.length < 8) errors.password = 'Password is too short'
    else if (value.length > 128) errors.password = 'Password is too long'
    else if (/\s/.test(value)) errors.password = 'There can be no whitespace in password'
    else if (!PASSWORD_REGEX.test(value)) errors.password = 'Password contains invalid characters'
    else errors.password = ''

    return errors.password === ''
}

// Validates an organization or team name and stores its current error.
export function validateOrganizationOrTeamName(
    value: string,
    field: 'organization' | 'team',
    errors: FormErrors
): boolean {
    const name = value.trim()
    const label = field === 'organization' ? 'Organization name' : 'Team name'

    if (name === '') errors[field] = `${label} is required`
    else if (name.length > 100) errors[field] = `${label} is too long`
    else if (!NAME_REGEX.test(name)) errors[field] = `${label} contains invalid characters`
    else errors[field] = ''

    return errors[field] === ''
}

// Validates the bootstrap secret and stores its current error in the error object.
export function validateBootstrapSecret(value: string, errors: FormErrors): boolean {
    if (value.length < 32) errors.bootstrapSecret = 'Bootstrap secret is too short'
    else if (value.length > 256) errors.bootstrapSecret = 'Bootstrap secret is too long'
    else errors.bootstrapSecret = ''

    return errors.bootstrapSecret === ''
}

// Local today as YYYY-MM-DD; the sv-SE locale formats dates in ISO order,
// so the result matches native date input values and compares as a string.
export function todayIsoDate(): string {
    return new Date().toLocaleDateString('sv-SE')
}

// Validates the task title and stores its current error in the error object.
export function validateTaskTitle(value: string, errors: FormErrors): boolean {
    const title = value.trim()

    if (title === '') errors.title = 'Title is required'
    else if (title.length > TASK_TITLE_MAX) errors.title = 'Title is too long'
    else errors.title = ''

    return errors.title === ''
}

// Validates the task description length and stores its current error.
export function validateTaskDescription(value: string, errors: FormErrors): boolean {
    errors.description = value.trim().length > TASK_DESCRIPTION_MAX ? 'Description is too long' : ''

    return errors.description === ''
}

// Validates an optional task date; empty values mean no date.
export function validateTaskDate(
    value: string | null,
    field: 'dueDate' | 'reviewDate',
    errors: FormErrors
): boolean {
    const label = field === 'dueDate' ? 'Due date' : 'Review date'

    if (value && value < todayIsoDate()) errors[field] = `${label} cannot be in the past`
    else errors[field] = ''

    return errors[field] === ''
}

// Validates that a reviewed task has a reviewer.
export function validateTaskReviewer(
    shouldReview: boolean,
    reviewerId: number | null,
    errors: FormErrors
): boolean {
    errors.reviewer = shouldReview && reviewerId === null ? 'Reviewer is required' : ''

    return errors.reviewer === ''
}

// Validates the whole task form and fills every field error at once.
export function validateTaskForm(form: TaskFormValues, errors: FormErrors): boolean {
    const results = [
        validateTaskTitle(form.title, errors),
        validateTaskDescription(form.description, errors),
        validateTaskDate(form.dueDate, 'dueDate', errors),
        validateTaskDate(form.shouldReview ? form.reviewDate : null, 'reviewDate', errors),
        validateTaskReviewer(form.shouldReview, form.reviewerId, errors),
    ]

    return results.every(Boolean)
}
