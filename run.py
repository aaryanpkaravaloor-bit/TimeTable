from app import create_app
import os

if __name__ == '__main__':
    app = create_app()
    
    print("=" * 60)
    print("  UKF Polytechnic College – Timetable System")
    print("  Starting Production Server (Waitress) at: http://127.0.0.1:5000")
    print("  Login: admin / admin123  |  teacher / teacher123")
    print("=" * 60)
    
    from waitress import serve
    serve(app, host='127.0.0.1', port=5000)
