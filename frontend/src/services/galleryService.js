import apiClient from "@/api/apiClient";

export const fetchGallery = async () => {
    const response = await apiClient.get("/gallery/");
    return response.data;
};

export const uploadGalleryImage = async (file, title = "") => {
    const formData = new FormData();
    formData.append("file", file);
    if (title) {
        formData.append("title", title);
    }
    const response = await apiClient.post("/gallery/", formData, {
        headers: {
            "Content-Type": undefined,
        },
    });
    return response.data;
};

export const deleteGalleryImage = async (imageId) => {
    const response = await apiClient.delete(`/gallery/${imageId}`);
    return response.data;
};
