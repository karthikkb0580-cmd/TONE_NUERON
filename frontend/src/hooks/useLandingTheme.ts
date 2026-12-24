import { useEffect, useState } from "react"
import type { ThemeMode } from "../config/landingTheme"

const storageKey = "tone-neuron-theme"

function getInitialTheme(): ThemeMode {
    try {
        const saved = localStorage.getItem(storageKey)

        if (saved === "light" || saved === "dark") {
            return saved
        }
    } catch {
        return "light"
    }

    return "light"
}

export function useLandingTheme() {
    const [theme, setTheme] = useState<ThemeMode>(getInitialTheme)

    useEffect(() => {
        try {
            localStorage.setItem(storageKey, theme)
        } catch {
            return
        }
    }, [theme])

    const toggleTheme = () => {
        setTheme(current =>
            current === "light" ? "dark" : "light"
        )
    }

    return {
        theme,
        setTheme,
        toggleTheme,
        isDark: theme === "dark"
    }
}
