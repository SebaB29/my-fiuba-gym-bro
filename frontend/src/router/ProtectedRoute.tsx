import { Outlet, Navigate, useLocation } from "react-router-dom"
import { useAuth } from "../auth/AuthProvider"

export default function ProtectedRoute() {
    const auth = useAuth()
    const location = useLocation()

    if (!auth.isAuthenticated) return <Navigate to="/login" />

    // Nothing else is usable until the user has given the app its basic data.
    if (auth.user?.onboardingComplete === false && location.pathname !== "/onboarding") {
        return <Navigate to="/onboarding" />
    }

    return <Outlet />
}
