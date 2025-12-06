import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { Film, User, Heart, Eye, LogOut, LogIn, UserPlus } from 'lucide-react'

const Navbar = () => {
  const { user, isAuthenticated, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <nav className="navbar">
      <div className="nav-container">
        <Link to="/" className="nav-logo">
          <Film size={24} />
          <span>MovieReview</span>
        </Link>

        <div className="nav-links">
          <Link to="/" className="nav-link">
            Home
          </Link>

          {isAuthenticated ? (
            <>
              <div className="nav-dropdown">
                <button className="nav-link dropdown-toggle">
                  <User size={18} />
                  <span>{user?.username || 'Profile'}</span>
                </button>
                <div className="dropdown-menu">
                  <Link to="/profile" className="dropdown-item">
                    <User size={16} />
                    Profile
                  </Link>
                  <Link to="/profile?tab=favorites" className="dropdown-item">
                    <Heart size={16} />
                    Favorites
                  </Link>
                  <Link to="/profile?tab=watched" className="dropdown-item">
                    <Eye size={16} />
                    Watched
                  </Link>
                  <hr className="dropdown-divider" />
                  <button onClick={handleLogout} className="dropdown-item logout-btn">
                    <LogOut size={16} />
                    Logout
                  </button>
                </div>
              </div>
            </>
          ) : (
            <>
              <Link to="/login" className="nav-link">
                <LogIn size={18} />
                <span>Login</span>
              </Link>
              <Link to="/register" className="nav-link register-link">
                <UserPlus size={18} />
                <span>Register</span>
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}

export default Navbar
