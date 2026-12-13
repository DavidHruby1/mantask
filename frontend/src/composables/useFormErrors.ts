import { ref } from 'vue'

// Rules return messages; this stores them. Field names come from the rules object.
export function useFormErrors<Field extends string>(rules: Record<Field, () => string>) {
    const errors = ref<Partial<Record<Field, string>>>({})

    function validateField(field: Field): boolean {
        const message = rules[field]()
        errors.value = { ...errors.value, [field]: message }
        return message === ''
    }

    // Runs every rule, even after a failure, so all errors show at once.
    function validateAll(): boolean {
        const fields = Object.keys(rules) as Field[]
        return fields.map(validateField).every(Boolean)
    }

    function clearError(field: Field): void {
        errors.value = { ...errors.value, [field]: '' }
    }

    function clearAll(): void {
        errors.value = {}
    }

    return { errors, validateField, validateAll, clearError, clearAll }
}
