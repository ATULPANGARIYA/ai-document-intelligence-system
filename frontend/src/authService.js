import { supabase } from "./supabaseClient";

// Create or restore anonymous user session
export async function initializeAuth() {
    try {
        // Check whether a session already exists
        const { data: sessionData, error: sessionError } =
            await supabase.auth.getSession();

        if (sessionError) {
            throw sessionError;
        }

        // Reuse existing session
        if (sessionData.session) {
            console.log("Existing user session restored.");
            return sessionData.session;
        }

        // Create a new anonymous session
        const { data, error } =
            await supabase.auth.signInAnonymously();

        if (error) {
            throw error;
        }

        console.log("Anonymous user authenticated successfully.");

        return data.session;

    } catch (error) {
        console.error("Authentication failed:", error.message);
        throw error;
    }
}

// Get current user's access token
export async function getAccessToken() {
    const { data, error } = await supabase.auth.getSession();

    if (error || !data.session) {
        throw new Error("User is not authenticated.");
    }

    return data.session.access_token;
}