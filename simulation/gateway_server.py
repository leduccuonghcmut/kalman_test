import json
from flask import Flask, render_template_string
from flask_cors import CORS
from flask_socketio import SocketIO

app = Flask(__name__)
CORS(app)

socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

@app.route('/')
def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>UWB Real-time Tracking</title>
        <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
        <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
        
        <style>
            body { font-family: 'Segoe UI', sans-serif; margin: 0; padding: 20px; background: #f0f2f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            
            /* Header đẹp */
            .header { background: white; padding: 15px 20px; border-radius: 10px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }
            
            /* Bảng thống kê */
            .stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 20px; }
            .stat-card { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.05); }
            .stat-label { font-size: 13px; color: #65676b; margin-bottom: 5px; text-transform: uppercase; }
            .stat-value { font-size: 24px; font-weight: bold; color: #1877f2; }
            
            /* Khung vẽ biểu đồ */
            #plot { 
                background: white; border-radius: 10px; 
                height: 600px; width: 100%;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }
            
            .status { padding: 5px 12px; border-radius: 15px; font-weight: 600; font-size: 14px;}
            .connected { background: #d1fae5; color: #065f46; }
            .disconnected { background: #fee2e2; color: #991b1b; }
            
            /* Chú thích màu sắc */
            .legend-text { font-size: 14px; margin-right: 15px; }
            .dot-raw { color: #ef4444; font-weight: bold; }
            .dot-filt { color: #3b82f6; font-weight: bold; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div>
                    <h2>📡 UWB Tracking Monitor</h2>
                    <div style="margin-top: 5px;">
                        <span class="legend-text"><span class="dot-raw">● Tag (Raw)</span></span>
                        <span class="legend-text"><span class="dot-filt">● Kalman (Filtered)</span></span>
                    </div>
                </div>
                <span id="status" class="status disconnected">Disconnected</span>
            </div>
            
            <div class="stats-grid">
                <div class="stat-card"><div class="stat-label">X (m)</div><div class="stat-value" id="x-pos">--</div></div>
                <div class="stat-card"><div class="stat-label">Y (m)</div><div class="stat-value" id="y-pos">--</div></div>
                <div class="stat-card"><div class="stat-label">Z (m)</div><div class="stat-value" id="z-pos">--</div></div>
                <div class="stat-card"><div class="stat-label">Speed (m/s)</div><div class="stat-value" id="speed">--</div></div>
            </div>
            
            <div id="plot"></div>
        </div>
        
        <script>
            const socket = io();
            
            // KHỞI TẠO BIỂU ĐỒ 2 LỚP
            const initPlot = () => {
                // Lớp 1: Dữ liệu thô (Tag) - Chỉ hiện chấm đỏ
                const traceRaw = {
                    x: [], y: [], z: [],
                    mode: 'markers',
                    type: 'scatter3d', 
                    name: 'Raw Tag',
                    marker: {size: 4, color: 'rgba(239, 68, 68, 0.6)', symbol: 'circle'}
                };
                
                // Lớp 2: Dữ liệu lọc (Pi) - Hiện đường và chấm xanh
                const traceFiltered = {
                    x: [], y: [], z: [],
                    mode: 'lines+markers',
                    type: 'scatter3d', 
                    name: 'Kalman Filter',
                    line: {color: '#3b82f6', width: 6},
                    marker: {size: 3, color: '#2563eb'}
                };

                const layout = {
                    title: '3D Trajectory Comparison',
                    scene: {
                        xaxis: {title: 'X', range: [0, 10]},
                        yaxis: {title: 'Y', range: [0, 10]},
                        zaxis: {title: 'Z', range: [0, 4]},
                        aspectmode: 'cube'
                    },
                    margin: {l: 0, r: 0, b: 0, t: 30},
                    showlegend: true
                };
                
                Plotly.newPlot('plot', [traceRaw, traceFiltered], layout);
            };
            
            initPlot();

            // XỬ LÝ KẾT NỐI
            socket.on('connect', () => {
                document.getElementById('status').textContent = "● Connected";
                document.getElementById('status').className = "status connected";
            });

            socket.on('disconnect', () => {
                document.getElementById('status').textContent = "Disconnected";
                document.getElementById('status').className = "status disconnected";
            });

            // NHẬN DỮ LIỆU
            socket.on('position_update', (data) => {
                // data.raw -> Dữ liệu thô
                // data.filt -> Dữ liệu đã lọc
                
                // 1. Cập nhật số liệu text (Dùng dữ liệu đã lọc cho chính xác)
                document.getElementById('x-pos').textContent = data.filt.x.toFixed(2);
                document.getElementById('y-pos').textContent = data.filt.y.toFixed(2);
                document.getElementById('z-pos').textContent = data.filt.z.toFixed(2);
                
                let v = Math.sqrt((data.filt.vx||0)**2 + (data.filt.vy||0)**2);
                document.getElementById('speed').textContent = v.toFixed(2);

                // 2. Vẽ lên biểu đồ (Cập nhật cả 2 trace)
                Plotly.extendTraces('plot', {
                    x: [[data.raw.x], [data.filt.x]],
                    y: [[data.raw.y], [data.filt.y]],
                    z: [[data.raw.z], [data.filt.z]]
                }, [0, 1]); // 0 là Raw, 1 là Filtered
            });
        </script>
    </body>
    </html>
    """
    return render_template_string(html)

def update_position(filtered, raw):
    
    payload = {
        'filt': filtered,
        'raw': raw
    }
    socketio.emit('position_update', payload)
    
    socketio.sleep(0)

def run_server():
    print("🌐 Server starting on http://localhost:5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)