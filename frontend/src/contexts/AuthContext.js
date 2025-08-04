import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext({});

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Demo user data
  const demoUser = {
    id: 'demo-user-123',
    email: 'demo@sentinelx.com',
    user_metadata: {
      full_name: 'Demo User',
      avatar_url: null
    },
    created_at: new Date().toISOString()
  };

  const demoProfile = {
    id: 'demo-user-123',
    full_name: 'Demo User',
    email: 'demo@sentinelx.com',
    role: 'admin',
    department: 'Emergency Response',
    location: 'San Francisco, CA',
    phone: '+1-555-0123',
    emergency_contact: '+1-555-0456',
    certifications: ['First Aid', 'Emergency Response', 'Crisis Management'],
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString()
  };

  useEffect(() => {
    // Initialize demo mode after a short delay to simulate loading
    const initializeDemo = () => {
      setTimeout(() => {
        setLoading(false);
      }, 500);
    };

    initializeDemo();
  }, []);

  const demoLogin = async () => {
    try {
      setLoading(true);
      // Simulate API call delay
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setUser(demoUser);
      setProfile(demoProfile);
      setError(null);
      return { user: demoUser, profile: demoProfile };
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const login = async (email, password) => {
    // In demo mode, always use demo login
    return demoLogin();
  };

  const signup = async (email, password, metadata = {}) => {
    // In demo mode, always use demo login
    return demoLogin();
  };

  const logout = async () => {
    try {
      setLoading(true);
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setUser(null);
      setProfile(null);
      setError(null);
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const resetPassword = async (email) => {
    // Demo mode - just simulate success
    await new Promise(resolve => setTimeout(resolve, 1000));
    return { success: true, message: 'Password reset email sent (demo mode)' };
  };

  const updateProfile = async (updates) => {
    try {
      setLoading(true);
      await new Promise(resolve => setTimeout(resolve, 500));
      
      const updatedProfile = { ...profile, ...updates, updated_at: new Date().toISOString() };
      setProfile(updatedProfile);
      return updatedProfile;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const refreshSession = async () => {
    // In demo mode, just return current user
    return { user: user, profile: profile };
  };

  const value = {
    user,
    profile,
    loading,
    error,
    login,
    signup,
    logout,
    resetPassword,
    updateProfile,
    refreshSession,
    demoLogin,
    // Demo mode indicators
    isDemoMode: true,
    isAuthenticated: !!user
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};