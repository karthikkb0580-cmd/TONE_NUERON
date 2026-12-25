import {
    LayoutDashboard,
    GraduationCap,
    Blocks,
    Settings
} from "lucide-react";

export const dashboardNavigation = [
    {
        label: "Overview",
        path: "/dashboard",
        icon: LayoutDashboard,
        end: true
    },
    {
        label: "ToneCoach",
        path: "/dashboard/coach",
        icon: GraduationCap,
        end: false
    },
    {
        label: "Meetings and Plugins",
        path: "/dashboard/integrations",
        icon: Blocks,
        end: false
    },
    {
        label: "Settings",
        path: "/dashboard/settings",
        icon: Settings,
        end: false
    }
] as const;

export const dashboardConfig = {
    mascot: "/nemu-original/nemu.png",
    model: "/nemu-original/nemu.glb",
    themeKey: "tone-neuron-theme",
    transitionDuration: 0.45,
    identityEndpoint: "/api/v1/auth/me"
};
