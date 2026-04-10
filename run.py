from app import create_app
import os

if __name__ == '__main__':
    app = create_app()
    
    # Check if we are in production mode
    ENV = os.environ.get('FLASK_ENV', 'development')
    
    print("=" * 60)
    print("  UKF Polytechnic College – Timetable System")
    print(f"  Mode: {ENV.upper()}")
    
    if ENV == 'production':
        from waitress import serve
        print("  Starting Production Server (Waitress) at: http://127.0.0.1:5000")
        print("  Login: admin / admin123  |  teacher / teacher123")
        print("=" * 60)
        serve(app, host='127.0.0.1', port=5000)
    else:
        print("  Starting Development Server at: http://127.0.0.1:5000")
        print("  Login: admin / admin123  |  teacher / teacher123")
        print("=" * 60)
        app.run(debug=True, host='127.0.0.1', port=5000)
