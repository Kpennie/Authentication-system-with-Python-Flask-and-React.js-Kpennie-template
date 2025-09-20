import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const Private = () => {
  const [protectedData, setProtectedData] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const { isAuthenticated, user, loading: authLoading } = useAuth();

  useEffect(() => {
    if (!authLoading) {
      if (!isAuthenticated) {
        navigate('/login');
        return;
      }

      fetchProtectedData();
    }
  }, [isAuthenticated, authLoading, navigate]);

  const fetchProtectedData = async () => {
    try {
      const token = sessionStorage.getItem('token');
      const response = await fetch('http://localhost:5000/api/protected', {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setProtectedData(data);
      } else {
        navigate('/login');
      }
    } catch (error) {
      console.error('Error fetching protected data:', error);
      navigate('/login');
    } finally {
      setLoading(false);
    }
  };

  if (authLoading || loading) {
    return (
      <div className='loading-container'>
        <div className='spinner'>🔄</div>
        <p>Checking your membership card...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className='private-container'>
      <div className='vip-room'>
        <h1>🎉 Welcome to the VIP Room!</h1>
        <div className='member-info'>
          <h3>👤 Member Information</h3>
          <p>
            <strong>Email:</strong> {user?.email}
          </p>
          <p>
            <strong>Status:</strong> ✅ Verified Member
          </p>
        </div>

        {protectedData && (
          <div className='protected-content'>
            <h3>🏆 Exclusive Content</h3>
            <div className='content-card'>
              <p>{protectedData.message}</p>
              <div className='special-features'>
                <h4>🌟 VIP Features Available:</h4>
                <ul>
                  <li>🎮 Access to exclusive games</li>
                  <li>📚 Premium learning materials</li>
                  <li>💬 Private member chat rooms</li>
                  <li>🎁 Special member rewards</li>
                  <li>📈 Advanced analytics dashboard</li>
                </ul>
              </div>
            </div>
          </div>
        )}

        <div className='member-activities'>
          <h3>🎯 Member Activities</h3>
          <div className='activities-grid'>
            <div className='activity-card'>
              <h4>📊 Dashboard</h4>
              <p>View your member statistics and progress</p>
              <button className='activity-btn'>Open Dashboard</button>
            </div>
            <div className='activity-card'>
              <h4>⚙️ Settings</h4>
              <p>Customize your clubhouse experience</p>
              <button className='activity-btn'>Open Settings</button>
            </div>
            <div className='activity-card'>
              <h4>📞 Support</h4>
              <p>Get help from our VIP support team</p>
              <button className='activity-btn'>Contact Support</button>
            </div>
          </div>
        </div>

        <div className='member-status'>
          <p>
            🎪 You are successfully authenticated and can access all VIP
            features!
          </p>
          <p>🕐 Session started at: {new Date().toLocaleTimeString()}</p>
        </div>
      </div>
    </div>
  );
};

export default Private;
