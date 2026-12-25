import axios from "axios";
import { getApiUrl } from "./runtimeConfig";

const api = axios.create({
    headers: {
        "Content-Type": "application/json",
        Accept: "application/json"
    },
    timeout: 45000
});

api.interceptors.request.use(async config => {
    config.baseURL = await getApiUrl();

    const token = sessionStorage.getItem("access_token");

    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
});

export default api;
