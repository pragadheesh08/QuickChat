import React, { createContext, useContext, useMemo, useSyncExternalStore } from "react";
import { AuthManager } from "../services/AuthManager";

const AuthContext = createContext<AuthManager | null>(null);

interface AuthProviderProps {
    children: React.ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
    // Create only one instance
    const authManager = useMemo(() => new AuthManager(), []);

    return (
        <AuthContext.Provider value={authManager}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuthManager(): AuthManager {
    const auth = useContext(AuthContext);

    if (!auth) {
        throw new Error("useAuth must be used within an AuthProvider");
    }

    return auth;
}

export function useAuth() {
    const authManager = useAuthManager();

    const state = useSyncExternalStore(
        authManager.subscribe,
        authManager.getSnapshot
    );

    return {
        authManager,
        ...state,
    };
}