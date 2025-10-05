import axios from "axios";

const baseURL = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

export const apiClient = axios.create({
  baseURL,
  timeout: 10_000,
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response) {
      console.error("Ошибка API", error.response.status, error.response.data);
    } else {
      console.error("Сетевая ошибка", error.message);
    }
    return Promise.reject(error);
  }
);
