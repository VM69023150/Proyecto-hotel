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
