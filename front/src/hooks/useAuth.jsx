import React, { createContext, useContext, useState, useEffect } from 'react'
import { authAPI, apiCall } from '../services/api'

const AuthContext = createContext(null)

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    // Check if user is already logged in on app start
    const token = localStorage.getItem('authToken')
    const userData = localStorage.getItem('user')

    if (token && userData) {
      setUser(JSON.parse(userData))
      setIsAuthenticated(true)
    }

    setIsLoading(false)
  }, [])

  const login = async (credentials) => {
    setIsLoading(true)

    const { data, error } = await apiCall(authAPI.login, credentials)

    if (data) {
      // Store token
      localStorage.setItem('authToken', data.access_token)

      // For now, we'll create a simple user object
      // In a real app, you might want to fetch user details from another endpoint
      const userData = {
        username: credentials.username,
        // We don't have user details from login response,
        // so we'll set basic info or fetch it separately
      }

      localStorage.setItem('user', JSON.stringify(userData))
      setUser(userData)
      setIsAuthenticated(true)
      setIsLoading(false)

      return { success: true }
    } else {
      setIsLoading(false)
      return { success: false, error }
    }
  }

  const register = async (userData) => {
    setIsLoading(true)

    const { data, error } = await apiCall(authAPI.register, userData)

    if (data) {
      // Auto-login after successful registration
      const loginResult = await login({
        username: userData.username,
        password: userData.password
      })

      return loginResult
    } else {
      setIsLoading(false)
      return { success: false, error }
    }
  }

  const logout = () => {
    localStorage.removeItem('authToken')
    localStorage.removeItem('user')
    setUser(null)
    setIsAuthenticated(false)
  }

  const value = {
    user,
    isAuthenticated,
    isLoading,
    login,
    register,
    logout
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
