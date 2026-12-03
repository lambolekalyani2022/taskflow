import axios from 'axios';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api';
const PUBLIC_PATHS = ['/auth/login/', '/auth/register/', '/auth/token/refresh/'];

const api = axios.create({ baseURL: BASE_URL });

// attach the access token to every request except public ones
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('access');
    if (token && !PUBLIC_PATHS.includes(config.url)) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// if a request fails with 401, try to refresh the token once, then retry
api.interceptors.response.use(
    (response) => response,
    async (error) => {
        const original = error.config;
        const refresh = localStorage.getItem('refresh');
        const isPublic = PUBLIC_PATHS.includes(original?.url);

        if (error.response?.status === 401 && !original._retry && !isPublic && refresh) {
            original._retry = true;
            try {
                // plain axios (not `api`) so this call skips our interceptors
                const response = await axios.post(`${BASE_URL}/auth/token/refresh/`, { refresh });
                localStorage.setItem('access', response.data.access);
                original.headers.Authorization = `Bearer ${response.data.access}`;
                return api(original);
            } catch {
                localStorage.clear();
                window.location.href = '/login';
            }
        }
        return Promise.reject(error);
    }
);

export default api;