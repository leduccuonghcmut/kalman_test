import numpy as np

class RobustKalmanFilter:
    """
    Robust Kalman Filter với Huber M-estimator
    Tự động loại bỏ outliers trong dữ liệu UWB
    """
    
    def __init__(self, process_noise=0.01, measurement_noise=0.5):
        # State vector: [x, y, z, vx, vy, vz]
        self.state = np.array([5.0, 5.0, 2.0, 0.0, 0.0, 0.0])
        
        # Covariance matrix
        self.P = np.eye(6) * 1.0
        
        # Noise parameters
        self.Q = process_noise  # Process noise
        self.R = measurement_noise  # Measurement noise
        
        # Time step
        self.dt = 0.1
        
        # Huber threshold for outlier rejection
        self.huber_threshold = 2.0
        
    def predict(self):
        """Prediction step: estimate next state"""
        # Simple motion model: position += velocity * dt
        self.state[0] += self.state[3] * self.dt
        self.state[1] += self.state[4] * self.dt
        self.state[2] += self.state[5] * self.dt
        
        # Increase uncertainty
        for i in range(6):
            self.P[i, i] += self.Q
            
    def update(self, measurement):
        """
        Update step with robust estimation
        measurement: dict or array with x, y, z
        """
        if isinstance(measurement, dict):
            z = np.array([measurement['x'], measurement['y'], measurement['z']])
        else:
            z = np.array(measurement)
        
        # Innovation (measurement residual)
        innovation = z - self.state[:3]
        innovation_magnitude = np.linalg.norm(innovation)
        
        # Huber weight for robust estimation
        if innovation_magnitude > self.huber_threshold:
            weight = self.huber_threshold / innovation_magnitude
        else:
            weight = 1.0
        
        # Weighted Kalman gain
        for i in range(3):
            K = self.P[i, i] / (self.P[i, i] + self.R / weight)
            self.state[i] += K * innovation[i]
            self.P[i, i] *= (1 - K)
        
        # Update velocity estimate
        self.state[3:6] = self.state[3:6] * 0.9 + innovation * weight * 0.1
        
    def get_position(self):
        """Return current filtered position"""
        return {
            'x': float(self.state[0]),
            'y': float(self.state[1]),
            'z': float(self.state[2]),
            'vx': float(self.state[3]),
            'vy': float(self.state[4]),
            'vz': float(self.state[5])
        }