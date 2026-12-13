<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import {
    bootstrapSecretError,
    emailError,
    nameError,
    passwordError,
    personNameError,
} from '@/utils/validation'
import { useFormErrors } from '@/composables/useFormErrors'

import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue'

import type { BootstrapSetup } from '@/interfaces'

const authStore = useAuthStore()
const router = useRouter()
const firstName = ref<string>('')
const lastName = ref<string>('')
const email = ref<string>('')
const password = ref<string>('')
const organization = ref<string>('')
const team = ref<string>('')
const bootstrapSecret = ref<string>('')
const isSubmitting = ref(false)
const { errors, validateField, validateAll, clearError } = useFormErrors({
    firstName: () => personNameError(firstName.value, 'First name'),
    lastName: () => personNameError(lastName.value, 'Last name'),
    email: () => emailError(email.value),
    password: () => passwordError(password.value),
    organization: () => nameError(organization.value, 'Organization name'),
    team: () => nameError(team.value, 'Team name'),
    bootstrapSecret: () => bootstrapSecretError(bootstrapSecret.value),
})

async function handleBootstrapSubmit() {
    if (isSubmitting.value || !validateAll()) return

    isSubmitting.value = true

    try {
        const payload: BootstrapSetup = {
            first_name: firstName.value.trim(),
            last_name: lastName.value.trim(),
            email: email.value.trim(),
            password: password.value,
            organization_name: organization.value.trim(),
            team_name: team.value.trim(),
            bootstrap_secret: bootstrapSecret.value,
        }

        const bootstrapSucceeded = await authStore.bootstrap(payload)

        if (bootstrapSucceeded) {
            await router.push({ name: 'app' })
        }
    } finally {
        isSubmitting.value = false
    }
}
</script>

<template>
    <div class="relative flex min-h-screen items-center justify-center overflow-hidden px-4">
        <div class="bootstrap-light-aura"></div>
        <div class="bootstrap-light-source"></div>

        <form
            class="relative z-10 box-content flex w-[calc(100%_-_5rem)] min-w-[15rem] max-w-[23.75rem] flex-col items-center gap-3 rounded-[1.5rem] border border-border-default bg-surface-panel p-10 [&>button]:mt-2"
            :aria-busy="isSubmitting"
            @submit.prevent="handleBootstrapSubmit"
        >
            <h3
                class="mb-0 font-sans text-2xl font-semibold tracking-normal text-foreground-primary antialiased"
            >
                Set up Mantask
            </h3>

            <p
                class="mb-5 text-center font-sans text-sm leading-5 font-normal tracking-normal text-foreground-muted antialiased"
            >
                Claim this Mantask instance and become owner.
            </p>

            <Input
                v-model="firstName"
                id="first-name"
                aria-label="First name"
                type="text"
                placeholder="First name"
                :error="errors.firstName"
                @blur="
                    firstName.trim() === '' ? clearError('firstName') : validateField('firstName')
                "
            />
            <Input
                v-model="lastName"
                id="last-name"
                aria-label="Last name"
                type="text"
                placeholder="Last name"
                :error="errors.lastName"
                @blur="lastName.trim() === '' ? clearError('lastName') : validateField('lastName')"
            />
            <Input
                v-model="email"
                id="email"
                aria-label="Email address"
                type="email"
                placeholder="Email address"
                :error="errors.email"
                @blur="email.trim() === '' ? clearError('email') : validateField('email')"
            />
            <Input
                v-model="password"
                id="password"
                aria-label="Password"
                type="password"
                placeholder="Password"
                :error="errors.password"
                @blur="password === '' ? clearError('password') : validateField('password')"
            />
            <Input
                v-model="organization"
                id="organization-name"
                aria-label="Organization name"
                type="text"
                placeholder="Organization name"
                :error="errors.organization"
                @blur="
                    organization.trim() === ''
                        ? clearError('organization')
                        : validateField('organization')
                "
            />
            <Input
                v-model="team"
                id="team-name"
                aria-label="Team name"
                type="text"
                placeholder="Team name"
                :error="errors.team"
                @blur="team.trim() === '' ? clearError('team') : validateField('team')"
            />
            <Input
                v-model="bootstrapSecret"
                id="bootstrap-secret"
                aria-label="Bootstrap secret"
                type="password"
                placeholder="Bootstrap secret"
                :error="errors.bootstrapSecret"
                @blur="
                    bootstrapSecret === ''
                        ? clearError('bootstrapSecret')
                        : validateField('bootstrapSecret')
                "
            />

            <Button type="submit" variant="glass" size="lg" :disabled="isSubmitting">
                {{ isSubmitting ? 'Creating owner account...' : 'Create owner account' }}
            </Button>
        </form>
    </div>
</template>

<style scoped>
.bootstrap-light-aura {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: min(125vw, 920px);
    height: min(125vw, 920px);
    background: radial-gradient(
        circle at 50% 50%,
        rgba(45, 59, 78, 0.64) 0%,
        rgba(38, 50, 67, 0.3) 42%,
        rgba(38, 50, 67, 0.14) 70%,
        transparent 86%
    );
    filter: blur(46px);
    pointer-events: none;
    animation: auraFadeIn 1.2s ease-out forwards;
}

.bootstrap-light-source {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 320px;
    height: 320px;
    background: radial-gradient(
        circle at 50% 50%,
        rgba(62, 82, 109, 0.92) 0%,
        rgba(45, 59, 78, 0.56) 38%,
        transparent 74%
    );
    filter: blur(30px);
    pointer-events: none;
    animation: sourceFadeIn 0.9s ease-out forwards;
}

@keyframes auraFadeIn {
    0% {
        opacity: 0;
        transform: translate(-50%, -50%) scale(0.3);
    }
    100% {
        opacity: 1;
        transform: translate(-50%, -50%) scale(1);
    }
}

@keyframes sourceFadeIn {
    0% {
        opacity: 0;
        transform: translate(-50%, -50%) scale(0);
    }
    100% {
        opacity: 1;
        transform: translate(-50%, -50%) scale(1);
    }
}
</style>
