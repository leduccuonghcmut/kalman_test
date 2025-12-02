class Config:
    # Server settings
    SERVER_HOST = '0.0.0.0'
    SERVER_PORT = 5000
    
    # UWB Tag simulation
    NOISE_LEVEL = 0.3  
    OUTLIER_PROBABILITY = 0.1 
    
    # Kalman Filter parameters
    PROCESS_NOISE = 0.01
    MEASUREMENT_NOISE = 0.5
    
    # Update rate
    UPDATE_INTERVAL = 0.1 
    
    # History
    MAX_HISTORY_SIZE = 1000