import { API_BASE_URL } from '../config/api';

// Asks the server whether the user still has to complete onboarding.
// If the server cannot be reached we assume it is complete, so a network
// hiccup does not lock the user out of the app.
export async function fetchOnboardingComplete(userId: number): Promise<boolean> {
    try {
        const response = await fetch(`${API_BASE_URL}/user-profile/${userId}/onboarding-status`);
        if (!response.ok) return true;
        const status = await response.json();
        return Boolean(status.complete);
    } catch {
        return true;
    }
}

// Where to send a signed-in user: the onboarding screen until it is complete.
export function homeRouteFor(onboardingComplete: boolean | undefined): string {
    return onboardingComplete === false ? '/onboarding' : '/home';
}
