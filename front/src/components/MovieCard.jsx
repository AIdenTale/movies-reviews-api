import React from 'react'
import { Link } from 'react-router-dom'
import { Star, Heart, Eye } from 'lucide-react'

const MovieCard = ({ movie, showUserActions = false, onToggleFavorite, onToggleWatched }) => {
  const {
    id,
    title,
    original_title,
    release_year,
    poster_url,
    avg_rating,
    review_count,
    tags = [],
    is_favorite,
    is_watched
  } = movie

  const handleFavoriteClick = (e) => {
    e.preventDefault()
    if (onToggleFavorite) {
      onToggleFavorite(id, !is_favorite)
    }
  }

  const handleWatchedClick = (e) => {
    e.preventDefault()
    if (onToggleWatched) {
      onToggleWatched(id, !is_watched)
    }
  }

  return (
    <div className="movie-card">
      <Link to={`/movie/${id}`} className="movie-card-link">
        <div className="movie-poster">
          {poster_url ? (
            <img src={poster_url} alt={title} />
          ) : (
            <div className="poster-placeholder">
              <span>No Image</span>
            </div>
          )}

          {showUserActions && (
            <div className="movie-actions">
              <button
                className={`action-btn favorite-btn ${is_favorite ? 'active' : ''}`}
                onClick={handleFavoriteClick}
                title={is_favorite ? 'Remove from favorites' : 'Add to favorites'}
              >
                <Heart size={16} fill={is_favorite ? 'currentColor' : 'none'} />
              </button>
              <button
                className={`action-btn watched-btn ${is_watched ? 'active' : ''}`}
                onClick={handleWatchedClick}
                title={is_watched ? 'Mark as not watched' : 'Mark as watched'}
              >
                <Eye size={16} fill={is_watched ? 'currentColor' : 'none'} />
              </button>
            </div>
          )}
        </div>

        <div className="movie-info">
          <h3 className="movie-title">{title}</h3>
          {original_title && original_title !== title && (
            <p className="movie-original-title">{original_title}</p>
          )}

          <div className="movie-meta">
            {release_year && (
              <span className="release-year">{release_year}</span>
            )}

            <div className="rating-info">
              <Star size={14} fill="currentColor" />
              <span>{parseFloat(avg_rating).toFixed(1)}</span>
              <span className="review-count">({review_count} reviews)</span>
            </div>
          </div>

          {tags.length > 0 && (
            <div className="movie-tags">
              {tags.slice(0, 3).map((tag) => (
                <span key={tag.id} className={`tag tag-${tag.type}`}>
                  {tag.name}
                </span>
              ))}
              {tags.length > 3 && (
                <span className="tag tag-more">+{tags.length - 3}</span>
              )}
            </div>
          )}
        </div>
      </Link>
    </div>
  )
}

export default MovieCard
