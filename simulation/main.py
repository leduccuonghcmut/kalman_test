from simulation.uwb_data_generator import UWBDataGenerator
from simulation.robust_kalman_filter import RobustKalmanFilter
from simulation.gateway_server import run_server, update_position, socketio

def simulation_task():
    print("🚀 Simulation Started... (Update every 2 seconds)")
    
    # Khởi tạo, tăng nhiễu một chút để thấy rõ hiệu quả lọc
    tag = UWBDataGenerator(noise_level=0.5, outlier_probability=0.1)
    kalman = RobustKalmanFilter(process_noise=0.01, measurement_noise=0.5)
    
    while True:
        try:
            # Lấy dữ liệu thô từ Tag
            raw_measurement = tag.get_position()
            
            # Lọc nhiễu bằng Kalman
            kalman.predict()
            kalman.update(raw_measurement)
            filtered_position = kalman.get_position()
            
            update_position(filtered_position, raw_measurement)
            
            print(f"⏱️ 2s Update | Raw: ({raw_measurement['x']:.2f}, {raw_measurement['y']:.2f}) "
                  f"--> Filtered: ({filtered_position['x']:.2f}, {filtered_position['y']:.2f})")
            
            socketio.sleep(2.0)
            
        except Exception as e:
            print(f"⚠️ Error: {e}")
            socketio.sleep(1)

def main():
    print("=" * 60)
    print("UWB SYSTEM - SLOW MODE (2s/update)")
    print("=" * 60)
    
    socketio.start_background_task(simulation_task)
    
    run_server()

if __name__ == "__main__":
    main()