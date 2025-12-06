import React, { useState, useEffect } from 'react'
import { useAuth } from '../hooks/useAuth'
import { useSearchParams, Navigate } from 'react-router-dom'
import { moviesAPI, apiCall } from '../services/api'
import MovieCard from '../components/MovieCard'
import { User, Heart, Eye, Info, Edit, Save, X } from 'lucide-react'

const ProfilePage = () => {
  const { user, isAuthenticated, isLoading } = useAuth()
  const [searchParams, setSearchParams] = useSearchParams()
  const activeTab = searchParams.get('tab') || 'info'

  const [favoriteMovies, setFavoriteMovies] = useState([])
  const [watchedMovies, setWatchedMovies] = useState([])
  const [loadingFavorites, setLoadingFavorites] = useState(false)
  const [loadingWatched, setLoadingWatched] = useState(false)
  const [error, setError] = useState(null)
  const [isEditing, setIsEditing] = useState(false)
  const [editForm, setEditForm] = useState({
    username: user?.username || '',
    email: user?.email || '',
    age: user?.age || '',
    city: user?.city || ''
  })

  // Redirect if not authenticated
  if (!isAuthenticated && !isLoading) {
    return <Navigate to="/login" replace />
  }

  useEffect(() => {
    if (isAuthenticated) {
      setEditForm({
        username: user?.username || '',
        email: user?.email || '',
        age: user?.age || '',
        city: user?.city || ''
      })
    }
  }, [user, isAuthenticated])

  useEffect(() => {
    if (activeTab === 'favorites') {
      loadFavoriteMovies()
    } else if (activeTab === 'watched') {
      loadWatchedMovies()
    }
  }, [activeTab, isAuthenticated])

  const loadFavoriteMovies = async () => {
    setLoadingFavorites(true)
    setError(null)

    const { data, error } = await apiCall(moviesAPI.getFavoriteMovies)

    if (data) {
      setFavoriteMovies(data)
    } else {
      setError('Failed to load favorite movies: ' + error)
    }

    setLoadingFavorites(false)
  }

  const loadWatchedMovies = async () => {
    setLoadingWatched(true)
    setError(null)

    const { data, error } = await apiCall(moviesAPI.getWatchedMovies)

    if (data) {
      setWatchedMovies(data)
    } else {
      setError('Failed to load watched movies: ' + error)
    }

    setLoadingWatched(false)
  }

  const handleToggleFavorite = async (movieId, isFavorite) => {
    const actions = isFavorite ? ['make_favorite'] : []
    const { data, error } = await apiCall(moviesAPI.addMovieActions, movieId, actions)

    if (data) {
      if (activeTab === 'favorites') {
        // If removing from favorites, remove from list
        if (!isFavorite) {
          setFavoriteMovies(prev => prev.filter(movie => movie.id !== movieId))
        }
      }
    } else {
      console.error('Error toggling favorite:', error)
    }
  }

  const handleToggleWatched = async (movieId, isWatched) => {
    const actions = isWatched ? ['make_watched'] : []
    const { data, error } = await apiCall(moviesAPI.addMovieActions, movieId, actions)

    if (data) {
      if (activeTab === 'watched') {
        // If removing from watched, remove from list
        if (!isWatched) {
          setWatchedMovies(prev => prev.filter(movie => movie.id !== movieId))
        }
      }
    } else {
      console.error('Error toggling watched:', error)
    }
  }

  const handleTabChange = (tab) => {
    setSearchParams({ tab })
    setError(null)
  }

  const handleEditToggle = () => {
    if (isEditing) {
      // Reset form to original values
      setEditForm({
        username: user?.username || '',
        email: user?.email || '',
        age: user?.age || '',
        city: user?.city || ''
      })
    }
    setIsEditing(!isEditing)
  }

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setEditForm(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSaveProfile = async () => {
    // In a real app, you'd have an API endpoint to update user profile
    // For now, we'll just simulate saving
    console.log('Saving profile:', editForm)
    setIsEditing(false)
    // You would update the user context here with the new data
  }

  if (isLoading) {
    return (
      <div className="profile-page">
        <div className="loading">Loading profile...</div>
      </div>
    )
  }

  return (
    <div className="profile-page">
      <div className="profile-header">
        <div className="profile-avatar">
          <User size={48} />
        </div>
        <div className="profile-info">
          <h1>{user?.username}</h1>
          <p className="profile-subtitle">Movie Enthusiast</p>
        </div>
      </div>

      <div className="profile-tabs">
        <button
          className={`tab-button ${activeTab === 'info' ? 'active' : ''}`}
          onClick={() => handleTabChange('info')}
        >
          <Info size={18} />
          Profile Info
        </button>
        <button
          className={`tab-button ${activeTab === 'favorites' ? 'active' : ''}`}
          onClick={() => handleTabChange('favorites')}
        >
          <Heart size={18} />
          Favorites
          {favoriteMovies.length > 0 && (
            <span className="tab-count">{favoriteMovies.length}</span>
          )}
        </button>
        <button
          className={`tab-button ${activeTab === 'watched' ? 'active' : ''}`}
          onClick={() => handleTabChange('watched')}
        >
          <Eye size={18} />
          Watched
          {watchedMovies.length > 0 && (
            <span className="tab-count">{watchedMovies.length}</span>
          )}
        </button>
      </div>

      <div className="profile-content">
        {activeTab === 'info' && (
          <div className="profile-info-section">
            <div className="section-header">
              <h2>Profile Information</h2>
              <button
                className="btn btn-secondary"
                onClick={isEditing ? handleSaveProfile : handleEditToggle}
              >
                {isEditing ? (
                  <>
                    <Save size={16} />
                    Save
                  </>
                ) : (
                  <>
                    <Edit size={16} />
                    Edit
                  </>
                )}
              </button>
              {isEditing && (
                <button
                  className="btn btn-secondary cancel-btn"
                  onClick={handleEditToggle}
                >
                  <X size={16} />
                  Cancel
                </button>
              )}
            </div>

            <div className="profile-form">
              <div className="form-group">
                <label>Username</label>
                {isEditing ? (
                  <input
                    type="text"
                    name="username"
                    value={editForm.username}
                    onChange={handleInputChange}
                    className="form-input"
                  />
                ) : (
                  <p className="form-value">{user?.username || 'Not provided'}</p>
                )}
              </div>

              <div className="form-group">
                <label>Email</label>
                {isEditing ? (
                  <input
                    type="email"
                    name="email"
                    value={editForm.email}
                    onChange={handleInputChange}
                    className="form-input"
                  />
                ) : (
                  <p className="form-value">{user?.email || 'Not provided'}</p>
                )}
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Age</label>
                  {isEditing ? (
                    <input
                      type="number"
                      name="age"
                      value={editForm.age}
                      onChange={handleInputChange}
                      className="form-input"
                      min="1"
                      max="150"
                    />
                  ) : (
                    <p className="form-value">{user?.age || 'Not provided'}</p>
                  )}
                </div>

                <div className="form-group">
                  <label>City</label>
                  {isEditing ? (
                    <input
                      type="text"
                      name="city"
                      value={editForm.city}
                      onChange={handleInputChange}
                      className="form-input"
                    />
                  ) : (
                    <p className="form-value">{user?.city || 'Not provided'}</p>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'favorites' && (
          <div className="movies-section">
            <div className="section-header">
              <h2>Favorite Movies</h2>
              <p className="section-description">
                Movies you've marked as favorites
              </p>
            </div>

            {error && (
              <div className="error-message">
                {error}
                <button
                  onClick={loadFavoriteMovies}
                  className="btn btn-primary btn-sm"
                >
                  Try Again
                </button>
              </div>
            )}

            {loadingFavorites ? (
              <div className="loading">Loading favorite movies...</div>
            ) : favoriteMovies.length === 0 ? (
              <div className="empty-state">
                <Heart size={48} />
                <h3>No favorite movies yet</h3>
                <p>Start adding movies to your favorites to see them here.</p>
              </div>
            ) : (
              <div className="movies-grid">
                {favoriteMovies.map((movie) => (
                  <MovieCard
                    key={movie.id}
                    movie={{ ...movie, is_favorite: true }}
                    showUserActions={true}
                    onToggleFavorite={handleToggleFavorite}
                    onToggleWatched={handleToggleWatched}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === 'watched' && (
          <div className="movies-section">
            <div className="section-header">
              <h2>Watched Movies</h2>
              <p className="section-description">
                Movies you've marked as watched
              </p>
            </div>

            {error && (
              <div className="error-message">
                {error}
                <button
                  onClick={loadWatchedMovies}
                  className="btn btn-primary btn-sm"
                >
                  Try Again
                </button>
              </div>
            )}

            {loadingWatched ? (
              <div className="loading">Loading watched movies...</div>
            ) : watchedMovies.length === 0 ? (
              <div className="empty-state">
                <Eye size={48} />
                <h3>No watched movies yet</h3>
                <p>Mark movies as watched to keep track of what you've seen.</p>
              </div>
            ) : (
              <div className="movies-grid">
                {watchedMovies.map((movie) => (
                  <MovieCard
                    key={movie.id}
                    movie={{ ...movie, is_watched: true }}
                    showUserActions={true}
                    onToggleFavorite={handleToggleFavorite}
                    onToggleWatched={handleToggleWatched}
                  />
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default ProfilePage
