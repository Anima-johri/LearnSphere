import os
from app import create_app
from app.extensions import db
from app.models import User

# Get configuration from environment
config_name = os.getenv('FLASK_ENV', 'development')
app = create_app(config_name)
print(app.url_map)
@app.cli.command('init-db')
def init_db():
    """Initialize the database."""
    with app.app_context():
        db.create_all()
        print('✅ Database initialized successfully!')

@app.cli.command('seed-db')
def seed_db():
    """Seed the database with sample data."""
    from app.extensions import bcrypt
    
    with app.app_context():
        # Check if users already exist
        if User.query.filter_by(email='educator@learnsphere.com').first():
            print('⚠️  Sample users already exist!')
            return
        
        # Create sample educator
        educator = User(
            email='educator@learnsphere.com',
            password_hash=bcrypt.generate_password_hash('Password123').decode('utf-8'),
            name='Sample Educator',
            role='Educator',
            is_verified=True
        )
        
        # Create sample student
        student = User(
            email='student@learnsphere.com',
            password_hash=bcrypt.generate_password_hash('Password123').decode('utf-8'),
            name='Sample Student',
            role='Student',
            is_verified=True
        )
        
        db.session.add(educator)
        db.session.add(student)
        db.session.commit()
        
        print('✅ Database seeded with sample users!')
        print('📧 Educator: educator@learnsphere.com / Password123')
        print('📧 Student: student@learnsphere.com / Password123')

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=(config_name == 'development')
    )