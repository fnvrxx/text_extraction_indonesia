/**
 * API Service for communicating with backend
 */
import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const uploadFile = async (file) => {
    const formData = new FormData();
    formData.append('file', file);

    const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });

    return response.data;
};

export const processJob = async (jobId, options = {}) => {
    const response = await api.post(`/process/${jobId}`, options);
    return response.data;
};

export const getJobStatus = async (jobId) => {
    const response = await api.get(`/status/${jobId}`);
    return response.data;
};

export const downloadResult = (jobId) => {
    window.open(`${API_BASE_URL}/download/${jobId}`, '_blank');
};

export const deleteJob = async (jobId) => {
    const response = await api.delete(`/job/${jobId}`);
    return response.data;
};

export const getPreview = async (jobId) => {
    const response = await api.get(`/preview/${jobId}`);
    return response.data;
};

export default api;
