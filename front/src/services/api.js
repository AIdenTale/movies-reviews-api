import axios from "axios";

const API_BASE_URL = "/api/v1";

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("authToken");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  },
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("authToken");
      localStorage.removeItem("user");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  },
);

// Auth API
export const authAPI = {
  register: (userData) => api.post("/user/register", userData),
  login: (credentials) => api.post("/user/auth", credentials),
};

// Movies API
export const moviesAPI = {
  getMovie: (id) => api.get(`/movie/${id}`),
  getRecommendedMovies: (ids) =>
    api.get(`/movie/select/?${ids.map((id) => `ids=${id}`).join("&")}`),
  getSimilarMovies: (id) => api.get(`/movie/similar/${id}`),
  getFavoriteMovies: () => api.get("/movie/favorite"),
  getWatchedMovies: () => api.get("/movie/watched"),
  addMovieActions: (id, actions) =>
    api.post(
      `/movie/${id}?${actions.map((action) => `actions=${action}`).join("&")}`,
    ),
};

// Reviews API
export const reviewsAPI = {
  getReview: (id) => api.get(`/review/${id}`),
  getMovieReviews: (movieId) => api.get(`/review/movie/${movieId}`),
  createReview: (movieId, reviewData) =>
    api.post(`/review/${movieId}`, reviewData),
  rateReview: (id, rate) => api.get(`/review/rate/${id}?rate=${rate}`),
};

// Comments API
export const commentsAPI = {
  getComment: (id) => api.get(`/comment/${id}`),
  getMovieComments: (movieId) => api.get(`/comment/movie/${movieId}`),
  createComment: (movieId, commentData) =>
    api.post(`/comment/${movieId}`, commentData),
  rateComment: (id, rate) => api.get(`/comment/rate/${id}?rate=${rate}`),
};

// Generic API function
export const apiCall = async (apiFunction, ...args) => {
  try {
    const response = await apiFunction(...args);
    return { data: response.data, error: null };
  } catch (error) {
    console.error("API Error:", error);
    return {
      data: null,
      error:
        error.response?.data?.detail || error.message || "Something went wrong",
    };
  }
};

export default api;
