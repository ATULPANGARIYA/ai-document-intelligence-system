import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';
import App from './App.jsx';
import { initializeAuth } from './authService';

async function startApplication() {
    try {
        // Authenticate user before loading the application
        await initializeAuth();

        createRoot(document.getElementById('root')).render(
            <StrictMode>
                <App />
            </StrictMode>
        );

    } catch (error) {
        console.error('Application initialization failed:', error);

        createRoot(document.getElementById('root')).render(
            <div style={{ padding: '30px', textAlign: 'center' }}>
                <h2>Unable to connect to DocuMind</h2>
                <p>Authentication failed. Please refresh the page.</p>
            </div>
        );
    }
}

startApplication();