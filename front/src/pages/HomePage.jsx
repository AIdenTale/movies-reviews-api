import React, { useState, useEffect } from 'react'
import { useAuth } from '../hooks/useAuth'
import { moviesAPI, apiCall } from '../services/api'
import MovieCard from '../components/MovieCard'
import { Search, Filter } from 'lucide-react'

const HomePage = () => {
  const { isAuthenticated } = useAuth()
  const [movies, setMovies] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedFilter, setSelectedFilter] = useState('all')

  useEffect(() => {
    loadMovies()
  }, [])

  const loadMovies = async () => {
    setLoading(true)
    setError(null)

    // Since we don't have a general movies endpoint, we'll simulate with test data
    // In a real app, you'd have an endpoint like /movies or /movies/popular
    try {
      // For now, let's create some mock data or fetch individual movies
      const mockMovies = [
        {
          id: 1,
          title: 'Test Movie',
          original_title: 'Test Movie Original',
          release_year: 2023,
          poster_url: null,
          avg_rating: '7.5',
          review_count: 10,
          tags: [
            { id: 1, name: 'Action', type: 'genre' },
            { id: 2, name: 'Drama', type: 'genre' }
          ],
          is_favorite: false,
          is_watched: false
        },
        {
          id: 2,
          title: 'Another Movie',
          original_title: 'Another Movie Original',
          release_year: 2024,
          poster_url: null,
          avg_rating: '8.2',
          review_count: 15,
          tags: [
            { id: 2, name: 'Drama', type: 'genre' },
            { id: 3, name: 'Comedy', type: 'genre' }
          ],
          is_favorite: false,
          is_watched: false
        }
      ]

      // Try to get actual movie data from API
      const movie1 = await apiCall(moviesAPI.getMovie, 1)
      const movie2 = await apiCall(moviesAPI.getMovie, 2)

      const actualMovies = []
      if (movie1.data) actualMovies.push(movie1.data)
      if (movie2.data) actualMovies.push(movie2.data)

      setMovies(actualMovies.length > 0 ? actualMovies : mockMovies)
    } catch (err) {
      console.error('Error loading movies:', err)
      setError('Failed to load movies')
    } finally {
      setLoading(false)
    }
  }

  const handleToggleFavorite = async (movieId, isFavorite) => {
    if (!isAuthenticated) return

    const actions = isFavorite ? ['make_favorite'] : []
    const { data, error } = await apiCall(moviesAPI.addMovieActions, movieId, actions)

    if (data) {
      setMovies(prevMovies =>
        prevMovies.map(movie =>
          movie.id === movieId ? { ...movie, is_favorite: isFavorite } : movie
        )
      )
    } else {
      console.error('Error toggling favorite:', error)
    }
  }

  const handleToggleWatched = async (movieId, isWatched) => {
    if (!isAuthenticated) return

    const actions = isWatched ? ['make_watched'] : []
    const { data, error } = await apiCall(moviesAPI.addMovieActions, movieId, actions)

    if (data) {
      setMovies(prevMovies =>
        prevMovies.map(movie =>
          movie.id === movieId ? { ...movie, is_watched: isWatched } : movie
        )
      )
    } else {
      console.error('Error toggling watched:', error)
    }
  }

  const filteredMovies = movies.filter(movie => {
    const matchesSearch = movie.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         (movie.original_title && movie.original_title.toLowerCase().includes(searchTerm.toLowerCase()))

    switch (selectedFilter) {
      case 'favorites':
        return matchesSearch && movie.is_favorite
      case 'watched':
        return matchesSearch && movie.is_watched
      case 'unwatched':
        return matchesSearch && !movie.is_watched
      default:
        return matchesSearch
    }
  })

  if (loading) {
    return (
      <div className="home-page">
        <div className="loading">
          <p>Loading movies...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="home-page">
        <div className="error">
          <p>{error}</p>
          <button onClick={loadMovies} className="btn btn-primary">
            Try Again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="home-page">
      <div className="page-header">
        <h1>Movies</h1>
        <p>Discover and review your favorite movies</p>
      </div>

      <div className="search-filters">
        <div className="search-box">
          <Search size={20} />
          <input
            type="text"
            placeholder="Search movies..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
        </div>

        <div className="filter-box">
          <Filter size={20} />
          <select
            value={selectedFilter}
            onChange={(e) => setSelectedFilter(e.target.value)}
            className="filter-select"
          >
            <option value="all">All Movies</option>
            {isAuthenticated && (
              <>
                <option value="favorites">Favorites</option>
                <option value="watched">Watched</option>
                <option value="unwatched">Not Watched</option>
              </>
            )}
          </select>
        </div>
      </div>

      {filteredMovies.length === 0 ? (
        <div className="no-movies">
          <p>No movies found.</p>
          {searchTerm && (
            <button
              onClick={() => setSearchTerm('')}
              className="btn btn-secondary"
            >
              Clear Search
            </button>
          )}
        </div>
      ) : (
        <div className="movies-grid">
          {filteredMovies.map((movie) => (
            <MovieCard
              key={movie.id}
              movie={movie}
              showUserActions={isAuthenticated}
              onToggleFavorite={handleToggleFavorite}
              onToggleWatched={handleToggleWatched}
            />
          ))}
        </div>
      )}
    </div>
  )
}

export default HomePage
