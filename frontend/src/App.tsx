import { lazy, Suspense } from "react";
import ProtectedRoute from "./components/auth/ProtectedRoute";
import {
    BrowserRouter,
    Routes,
    Route
} from "react-router-dom";
import { Toaster } from "sonner";
import LandingPage from "./pages/LandingPage";
import AuthRedirect from "./pages/auth/AuthRedirect";
import VerifyEmailPage from "./pages/auth/VerifyEmailPage";
import ForgotPasswordPage from "./pages/auth/ForgotPasswordPage";
import ResetPasswordPage from "./pages/auth/ResetPasswordPage";

const DashboardLayout = lazy(
    () => import("./components/dashboard/DashboardLayout")
);

const Overview = lazy(
    () => import("./pages/dashboard/Overview")
);

const ToneCoach = lazy(
    () => import("./pages/dashboard/ToneCoach")
);

const Integrations = lazy(
    () => import("./pages/dashboard/Integrations")
);

const Settings = lazy(
    () => import("./pages/dashboard/Settings")
);

function LoadingWorkspace() {
    return (
        <main
            className="min-h-screen grid place-items-center bg-[#131314] text-white"
            role="status"
        >
            Opening NEMU...
        </main>
    );
}

export default function App() {
    return (
        <BrowserRouter>
            <Toaster position="top-right" theme="dark" />

            <Suspense fallback={<LoadingWorkspace />}>
                <Routes>
                    <Route
                        path="/"
                        element={<LandingPage />}
                    />

                    <Route
                        path="/login"
                        element={<AuthRedirect mode="signin" />}
                    />

                    <Route
                        path="/register"
                        element={<AuthRedirect mode="signup" />}
                    />

                    <Route
                        path="/verify-email"
                        element={<VerifyEmailPage />}
                    />

                    <Route
                        path="/forgot-password"
                        element={<ForgotPasswordPage />}
                    />

                    <Route
                        path="/reset-password"
                        element={<ResetPasswordPage />}
                    />

                    <Route
                        path="/dashboard"
                        element={
                            <ProtectedRoute>
                                <DashboardLayout />
                            </ProtectedRoute>
                        }
                    >
                        <Route index element={<Overview />} />

                        <Route
                            path="coach"
                            element={<ToneCoach />}
                        />

                        <Route
                            path="integrations"
                            element={<Integrations />}
                        />

                        <Route
                            path="settings"
                            element={<Settings />}
                        />
                    </Route>
                </Routes>
            </Suspense>
        </BrowserRouter>
    );
}
