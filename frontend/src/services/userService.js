import apiClient from "@/api/apiClient";

export const fetchUsers = async (page = 1, limit = 100) => {
    const response = await apiClient.get("/users/", {
        params: { page, limit },
    });
    return response.data;
};

export const createUser = async (userData) => {
    const response = await apiClient.post("/users/", userData);
    return response.data;
};

export const updateUser = async (userData) => {
    const response = await apiClient.put("/users/", userData);
    return response.data;
};

export const deleteUser = async (userId) => {
    const response = await apiClient.delete(`/users/${userId}`);
    return response.data;
};
