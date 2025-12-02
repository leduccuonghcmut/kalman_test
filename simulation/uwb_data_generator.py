import time
import math
import random
import json
from datetime import datetime

class UWBDataGenerator:
    """
    Mô phỏng Tag UWB gửi dữ liệu vị trí với nhiễu
    Giống như đọc từ BLE trong thực tế
    """
    
    def __init__(self, noise_level=0.3, outlier_probability=0.05):
        self.noise_level = noise_level
        self.outlier_probability = outlier_probability
        self.time_step = 0
        
    def _generate_true_position(self, t):
        """Tạo궤적 chuyển động thực tế (vòng tròn + dao động Z)"""
        x = 5 + 3 * math.cos(t * 0.1)
        y = 5 + 3 * math.sin(t * 0.1)
        z = 2 + 0.5 * math.sin(t * 0.05)
        return x, y, z
    
    def _add_noise(self, value):
        """Thêm nhiễu Gaussian + outliers ngẫu nhiên"""
        # Nhiễu Gaussian
        noise = random.gauss(0, self.noise_level)
        
        # Ngẫu nhiên có outlier (nhiễu lớn)
        if random.random() < self.outlier_probability:
            noise *= 5  # Outlier gấp 5 lần
            
        return value + noise
    
    def get_position(self):
        """
        Đọc vị trí từ tag (giả lập)
        Returns: dict với x, y, z, timestamp
        """
        # Vị trí thực tế
        true_x, true_y, true_z = self._generate_true_position(self.time_step)
        
        # Thêm nhiễu
        noisy_x = self._add_noise(true_x)
        noisy_y = self._add_noise(true_y)
        noisy_z = self._add_noise(true_z)
        
        self.time_step += 1
        
        return {
            'x': noisy_x,
            'y': noisy_y,
            'z': noisy_z,
            'timestamp': datetime.now().isoformat(),
            'true_position': {'x': true_x, 'y': true_y, 'z': true_z}  # Chỉ để debug
        }