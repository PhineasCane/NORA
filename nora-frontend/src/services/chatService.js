import axios from 'axios';

const API_BASE = import.meta.env.VITE_FLASK_BACKEND_URL || "http://localhost:5000";

export const sendMessage = async (data) => {
  try {
    console.log('📤 Sending message to API:', { 
      endpoint: `${API_BASE}/api/chat/message`,
      data: { ...data, message: data.message?.substring(0, 50) + '...' } // Log truncated message
    });
    
    const response = await axios.post(`${API_BASE}/api/chat/message`, data, {
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    console.log('✅ Message sent successfully:', {
      session_id: response.data.session_id,
      intent: response.data.intent,
      confidence: response.data.confidence
    });
    
    return response.data;
  } catch (error) {
    console.error('❌ API Error Details:', {
      message: error.message,
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data,
      config: {
        url: error.config?.url,
        method: error.config?.method,
      }
    });
    
    // Extract error message from response if available
    if (error.response) {
      const errorData = error.response.data;
      const errorMessage = errorData?.error || errorData?.details || 'Failed to send message';
      const errorType = errorData?.type || 'Unknown';
      console.error(`❌ Server Error (${error.response.status}):`, {
        type: errorType,
        message: errorMessage,
        fullResponse: errorData
      });
      throw new Error(`${errorMessage} (${errorType})`);
    } else if (error.request) {
      console.error('❌ Network Error: No response received from server');
      throw new Error('Network error: Could not reach the server');
    } else {
      console.error('❌ Request Setup Error:', error.message);
      throw new Error(error.message || 'An unexpected error occurred');
    }
  }
};

export const getConversation = async (sessionId) => {
  try {
    const response = await axios.get(`${API_BASE}/api/chat/conversation/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('API Error:', error);
    throw error;
  }
};

export const endConversation = async (sessionId, rating) => {
  try {
    const response = await axios.post(`${API_BASE}/api/chat/conversation/${sessionId}/end`, { satisfaction_rating: rating });
    return response.data;
  } catch (error) {
    console.error('API Error:', error);
    throw error;
  }
};

export const getQuickQuestions = async () => {
  try {
    const response = await axios.get(`${API_BASE}/api/chat/quick-questions`);
    return response.data.quick_questions;
  } catch (error) {
    console.error('API Error:', error);
    throw error;
  }
};