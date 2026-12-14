import axios from 'axios';

const base = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000';

const apiClient = axios.create({
    baseURL: base,
    headers:{
        'Content-Type': 'application/json'
    }
})

apiClient.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem("token");
        if (token) {
            config.headers.Authorization = `Bearer ${token}`
        }
        return config;
    },
    (error) => Promise.reject(error)
);

export default apiClient;