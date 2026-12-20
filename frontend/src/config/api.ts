// Base URL of the backend API. Override at build time with VITE_API_URL
// (see local-running/docker-compose.yml).
export const API_BASE_URL: string = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
