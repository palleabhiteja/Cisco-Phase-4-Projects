import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.app import app, db
import json

def test_health_check():
    with app.test_client() as client:
        response = client.get('/api/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'status' in data
        assert 'Zomato' in data['status']

def test_get_restaurants():
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            response = client.get('/api/restaurants')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert isinstance(data, list)
