import apiClient from "@/api/apiClient";

export const fetchReservations = async (params = {}) => {
    const response = await apiClient.get("/reservations/", { params });
    return response.data;
};

export const createReservation = async (data) => {
    const response = await apiClient.post("/reservations/", data);
    return response.data;
};

export const updateReservation = async (reservationId, data) => {
    const response = await apiClient.put(`/reservations/${reservationId}`, data);
    return response.data;
};

export const deleteReservation = async (reservationId) => {
    const response = await apiClient.delete(`/reservations/${reservationId}`);
    return response.data;
};

export const bookRoom = async (data) => {
    const response = await apiClient.post("/reservations/book", data);
    return response.data;
};

export const fetchMyReservations = async () => {
    const response = await apiClient.get("/reservations/me");
    return response.data;
};

export const cancelMyReservation = async (reservationId) => {
    const response = await apiClient.post(`/reservations/me/${reservationId}/cancel`);
    return response.data;
};
