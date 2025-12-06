import React, { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { moviesAPI, reviewsAPI, commentsAPI, apiCall } from "../services/api";
import {
  Star,
  Heart,
  Eye,
  Calendar,
  MapPin,
  Tag,
  MessageCircle,
  FileText,
  ThumbsUp,
  ThumbsDown,
  Send,
  ArrowLeft,
} from "lucide-react";

const MoviePage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user, isAuthenticated } = useAuth();

  const [movie, setMovie] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [comments, setComments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState("overview");

  // Forms state
  const [reviewForm, setReviewForm] = useState({ review_text: "" });
  const [commentForm, setCommentForm] = useState({ text: "" });
  const [submittingReview, setSubmittingReview] = useState(false);
  const [submittingComment, setSubmittingComment] = useState(false);

  // Similar movies
  const [similarMovies, setSimilarMovies] = useState([]);

  useEffect(() => {
    if (id) {
      loadMovieData();
      loadSimilarMovies();
    }
  }, [id]);

  const loadMovieData = async () => {
    setLoading(true);
    setError(null);

    const { data, error } = await apiCall(moviesAPI.getMovie, parseInt(id));

    if (data) {
      setMovie(data);
      // Load reviews and comments from API
      await loadReviewsAndComments(parseInt(id));
    } else {
      setError(error);
    }

    setLoading(false);
  };

  const loadReviewsAndComments = async (movieId) => {
    // Load reviews
    const reviewsResponse = await apiCall(reviewsAPI.getMovieReviews, movieId);
    if (reviewsResponse.data) {
      setReviews(reviewsResponse.data);
    }

    // Load comments
    const commentsResponse = await apiCall(
      commentsAPI.getMovieComments,
      movieId,
    );
    if (commentsResponse.data) {
      setComments(commentsResponse.data);
    }
  };

  const loadSimilarMovies = async () => {
    const { data } = await apiCall(moviesAPI.getSimilarMovies, parseInt(id));
    if (data) {
      setSimilarMovies(data);
    }
  };

  const handleToggleFavorite = async () => {
    if (!isAuthenticated) return;

    const newFavoriteState = !movie.is_favorite;
    const actions = newFavoriteState ? ["make_favorite"] : [];

    const { data, error } = await apiCall(
      moviesAPI.addMovieActions,
      movie.id,
      actions,
    );

    if (data) {
      setMovie((prev) => ({ ...prev, is_favorite: newFavoriteState }));
    } else {
      console.error("Error toggling favorite:", error);
    }
  };

  const handleToggleWatched = async () => {
    if (!isAuthenticated) return;

    const newWatchedState = !movie.is_watched;
    const actions = newWatchedState ? ["make_watched"] : [];

    const { data, error } = await apiCall(
      moviesAPI.addMovieActions,
      movie.id,
      actions,
    );

    if (data) {
      setMovie((prev) => ({ ...prev, is_watched: newWatchedState }));
    } else {
      console.error("Error toggling watched:", error);
    }
  };

  const handleSubmitReview = async (e) => {
    e.preventDefault();
    if (!isAuthenticated || !reviewForm.review_text.trim()) return;

    setSubmittingReview(true);

    const { data, error } = await apiCall(reviewsAPI.createReview, movie.id, {
      review_text: reviewForm.review_text.trim(),
    });

    if (data) {
      setReviews((prev) => [data, ...prev]);
      setReviewForm({ review_text: "" });
    } else {
      alert("Error creating review: " + error);
    }

    setSubmittingReview(false);
  };

  const handleSubmitComment = async (e) => {
    e.preventDefault();
    if (!isAuthenticated || !commentForm.text.trim()) return;

    setSubmittingComment(true);

    const { data, error } = await apiCall(commentsAPI.createComment, movie.id, {
      text: commentForm.text.trim(),
    });

    if (data) {
      setComments((prev) => [data, ...prev]);
      setCommentForm({ text: "" });
    } else {
      alert("Error creating comment: " + error);
    }

    setSubmittingComment(false);
  };

  const handleRateReview = async (reviewId, rating) => {
    if (!isAuthenticated) return;

    const { data, error } = await apiCall(
      reviewsAPI.rateReview,
      reviewId,
      rating,
    );

    if (data) {
      // Update review in list
      setReviews((prev) =>
        prev.map((review) =>
          review.id === reviewId
            ? {
                ...review,
                rating: data.new_rating,
                rating_counter: data.rating_counter,
              }
            : review,
        ),
      );
    } else {
      alert("Error rating review: " + error);
    }
  };

  const handleRateComment = async (commentId, rating) => {
    if (!isAuthenticated) return;

    const { data, error } = await apiCall(
      commentsAPI.rateComment,
      commentId,
      rating,
    );

    if (data) {
      // Update comment in list
      setComments((prev) =>
        prev.map((comment) =>
          comment.id === commentId
            ? {
                ...comment,
                rating: data.new_rating,
                rating_count: data.rating_count,
              }
            : comment,
        ),
      );
    } else {
      alert("Error rating comment: " + error);
    }
  };

  if (loading) {
    return (
      <div className="movie-page">
        <div className="loading">Loading movie...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="movie-page">
        <div className="error-container">
          <h2>Movie not found</h2>
          <p>{error}</p>
          <button onClick={() => navigate("/")} className="btn btn-primary">
            <ArrowLeft size={18} />
            Back to Home
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="movie-page">
      <button onClick={() => navigate(-1)} className="back-button">
        <ArrowLeft size={18} />
        Back
      </button>

      <div className="movie-header">
        <div className="movie-poster-large">
          {movie.poster_url ? (
            <img src={movie.poster_url} alt={movie.title} />
          ) : (
            <div className="poster-placeholder-large">
              <span>No Image</span>
            </div>
          )}
        </div>

        <div className="movie-details">
          <div className="movie-title-section">
            <h1>{movie.title}</h1>
            {movie.original_title && movie.original_title !== movie.title && (
              <p className="original-title">{movie.original_title}</p>
            )}
          </div>

          <div className="movie-meta">
            {movie.release_year && (
              <div className="meta-item">
                <Calendar size={16} />
                <span>{movie.release_year}</span>
              </div>
            )}
            {movie.country && (
              <div className="meta-item">
                <MapPin size={16} />
                <span>{movie.country}</span>
              </div>
            )}
            <div className="meta-item">
              <Star size={16} fill="currentColor" />
              <span>{parseFloat(movie.avg_rating).toFixed(1)}</span>
              <span className="review-count">
                ({movie.review_count} reviews)
              </span>
            </div>
          </div>

          {movie.tags && movie.tags.length > 0 && (
            <div className="movie-tags-large">
              {movie.tags.map((tag) => (
                <span key={tag.id} className={`tag tag-${tag.type}`}>
                  <Tag size={14} />
                  {tag.name}
                </span>
              ))}
            </div>
          )}

          {movie.description && (
            <div className="movie-description">
              <p>{movie.description}</p>
            </div>
          )}

          {isAuthenticated && (
            <div className="movie-actions-large">
              <button
                className={`action-btn-large ${movie.is_favorite ? "active" : ""}`}
                onClick={handleToggleFavorite}
              >
                <Heart
                  size={18}
                  fill={movie.is_favorite ? "currentColor" : "none"}
                />
                {movie.is_favorite
                  ? "Remove from Favorites"
                  : "Add to Favorites"}
              </button>
              <button
                className={`action-btn-large ${movie.is_watched ? "active" : ""}`}
                onClick={handleToggleWatched}
              >
                <Eye
                  size={18}
                  fill={movie.is_watched ? "currentColor" : "none"}
                />
                {movie.is_watched ? "Mark as Not Watched" : "Mark as Watched"}
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="movie-content">
        <div className="movie-tabs">
          <button
            className={`tab-button ${activeTab === "overview" ? "active" : ""}`}
            onClick={() => setActiveTab("overview")}
          >
            Overview
          </button>
          <button
            className={`tab-button ${activeTab === "reviews" ? "active" : ""}`}
            onClick={() => setActiveTab("reviews")}
          >
            <FileText size={16} />
            Reviews ({reviews.length})
          </button>
          <button
            className={`tab-button ${activeTab === "comments" ? "active" : ""}`}
            onClick={() => setActiveTab("comments")}
          >
            <MessageCircle size={16} />
            Comments ({comments.length})
          </button>
        </div>

        <div className="tab-content">
          {activeTab === "overview" && (
            <div className="overview-tab">
              {similarMovies.length > 0 && (
                <div className="similar-movies-section">
                  <h3>Similar Movies</h3>
                  <div className="similar-movies-grid">
                    {similarMovies.slice(0, 4).map((similarMovie) => (
                      <div key={similarMovie.id} className="similar-movie-card">
                        <button
                          onClick={() => navigate(`/movie/${similarMovie.id}`)}
                          className="similar-movie-link"
                        >
                          <div className="similar-movie-poster">
                            {similarMovie.poster_url ? (
                              <img
                                src={similarMovie.poster_url}
                                alt={similarMovie.title}
                              />
                            ) : (
                              <div className="poster-placeholder-small">
                                <span>No Image</span>
                              </div>
                            )}
                          </div>
                          <div className="similar-movie-info">
                            <h4>{similarMovie.title}</h4>
                            <div className="similar-movie-rating">
                              <Star size={12} fill="currentColor" />
                              <span>
                                {parseFloat(similarMovie.avg_rating).toFixed(1)}
                              </span>
                            </div>
                          </div>
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {activeTab === "reviews" && (
            <div className="reviews-tab">
              {isAuthenticated && movie.is_watched && (
                <div className="review-form-section">
                  <h3>Write a Review</h3>
                  <form onSubmit={handleSubmitReview} className="review-form">
                    <div className="form-group">
                      <textarea
                        value={reviewForm.review_text}
                        onChange={(e) =>
                          setReviewForm({ review_text: e.target.value })
                        }
                        placeholder="Share your thoughts about this movie..."
                        className="form-textarea"
                        rows={4}
                        required
                        disabled={submittingReview}
                      />
                    </div>
                    <button
                      type="submit"
                      className="btn btn-primary"
                      disabled={
                        submittingReview || !reviewForm.review_text.trim()
                      }
                    >
                      <Send size={16} />
                      {submittingReview ? "Publishing..." : "Publish Review"}
                    </button>
                  </form>
                </div>
              )}

              {!isAuthenticated && (
                <div className="auth-prompt">
                  <p>Please log in to write a review.</p>
                  <button
                    onClick={() => navigate("/login")}
                    className="btn btn-primary"
                  >
                    Log In
                  </button>
                </div>
              )}

              {isAuthenticated && !movie.is_watched && (
                <div className="watch-prompt">
                  <p>Please mark this movie as watched to write a review.</p>
                </div>
              )}

              <div className="reviews-list">
                {reviews.length === 0 ? (
                  <div className="empty-state">
                    <FileText size={48} />
                    <h3>No reviews yet</h3>
                    <p>Be the first to review this movie!</p>
                  </div>
                ) : (
                  reviews.map((review) => (
                    <div key={review.id} className="review-card">
                      <div className="review-header">
                        <div className="reviewer-info">
                          <strong>{review.username || "Anonymous"}</strong>
                          <span className="review-date">
                            {new Date(review.created_at).toLocaleDateString()}
                          </span>
                        </div>
                        <div className="review-rating">
                          <Star size={16} fill="currentColor" />
                          <span>
                            {(
                              review.rating / (review.rating_counter || 1)
                            ).toFixed(1)}
                          </span>
                          <span className="rating-count">
                            ({review.rating_counter} ratings)
                          </span>
                        </div>
                      </div>
                      <div className="review-content">
                        <p>{review.review_text}</p>
                      </div>
                      {isAuthenticated && (
                        <div className="review-actions">
                          <button
                            onClick={() => handleRateReview(review.id, 8)}
                            className="rate-btn like-btn"
                          >
                            <ThumbsUp size={14} />
                            Helpful
                          </button>
                          <button
                            onClick={() => handleRateReview(review.id, 3)}
                            className="rate-btn dislike-btn"
                          >
                            <ThumbsDown size={14} />
                            Not Helpful
                          </button>
                        </div>
                      )}
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {activeTab === "comments" && (
            <div className="comments-tab">
              {isAuthenticated && movie.is_watched && (
                <div className="comment-form-section">
                  <h3>Add a Comment</h3>
                  <form onSubmit={handleSubmitComment} className="comment-form">
                    <div className="form-group">
                      <textarea
                        value={commentForm.text}
                        onChange={(e) =>
                          setCommentForm({ text: e.target.value })
                        }
                        placeholder="Share your thoughts..."
                        className="form-textarea"
                        rows={3}
                        required
                        disabled={submittingComment}
                      />
                    </div>
                    <button
                      type="submit"
                      className="btn btn-primary"
                      disabled={submittingComment || !commentForm.text.trim()}
                    >
                      <Send size={16} />
                      {submittingComment ? "Posting..." : "Post Comment"}
                    </button>
                  </form>
                </div>
              )}

              {!isAuthenticated && (
                <div className="auth-prompt">
                  <p>Please log in to add a comment.</p>
                  <button
                    onClick={() => navigate("/login")}
                    className="btn btn-primary"
                  >
                    Log In
                  </button>
                </div>
              )}

              {isAuthenticated && !movie.is_watched && (
                <div className="watch-prompt">
                  <p>Please mark this movie as watched to add a comment.</p>
                </div>
              )}

              <div className="comments-list">
                {comments.length === 0 ? (
                  <div className="empty-state">
                    <MessageCircle size={48} />
                    <h3>No comments yet</h3>
                    <p>Start the conversation!</p>
                  </div>
                ) : (
                  comments.map((comment) => (
                    <div key={comment.id} className="comment-card">
                      <div className="comment-header">
                        <div className="commenter-info">
                          <strong>{comment.username || "Anonymous"}</strong>
                          <span className="comment-date">
                            {new Date(comment.created_at).toLocaleDateString()}
                          </span>
                        </div>
                        <div className="comment-rating">
                          <Star size={14} fill="currentColor" />
                          <span>
                            {(
                              comment.rating / (comment.rating_count || 1)
                            ).toFixed(1)}
                          </span>
                          <span className="rating-count">
                            ({comment.rating_count})
                          </span>
                        </div>
                      </div>
                      <div className="comment-content">
                        <p>{comment.text}</p>
                      </div>
                      {isAuthenticated && (
                        <div className="comment-actions">
                          <button
                            onClick={() => handleRateComment(comment.id, 8)}
                            className="rate-btn like-btn"
                          >
                            <ThumbsUp size={14} />
                            Like
                          </button>
                          <button
                            onClick={() => handleRateComment(comment.id, 3)}
                            className="rate-btn dislike-btn"
                          >
                            <ThumbsDown size={14} />
                            Dislike
                          </button>
                        </div>
                      )}
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default MoviePage;
