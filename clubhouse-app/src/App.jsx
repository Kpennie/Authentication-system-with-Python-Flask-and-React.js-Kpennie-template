import React from 'react';
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom';
import Navbar from './front/components/Navbar.jsx';
import Login from './front/components/Login.jsx';
import Signup from './front/components/Signup.jsx';
import Private from './front/components/Private.jsx';
import Home from './front/components/Home.jsx';
import { AuthProvider } from './contexts/AuthContext.js';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <Router>
        <div className='App'>
          <Navbar />
          <div className='container'>
            <Routes>
              <Route path='/' element={<Home />} />
              <Route path='/signup' element={<Signup />} />
              <Route path='/login' element={<Login />} />
              <Route path='/private' element={<Private />} />
              <Route path='*' element={<Navigate to='/' />} />
            </Routes>
          </div>
        </div>
      </Router>
    </AuthProvider>
  );
}

export default App;
