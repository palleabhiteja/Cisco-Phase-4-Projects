# 🍔 Zomato - Quick Start Guide

## ✅ Application is Running!

Your **Zomato** food delivery application is now up and running!

### 🌐 Access Points

| Component | URL | Port |
|-----------|-----|------|
| **Frontend** | http://localhost:8000 | 8000 |
| **Backend API** | http://localhost:5000 | 5000 |

### 📱 What You Can Do

#### 1. **Browse Restaurants**
   - Visit http://localhost:8000
   - View featured restaurants with ratings and delivery info
   - Restaurants available:
     - 🍔 Burger Palace (American)
     - 🌶️ Spice Garden (Indian)
     - 🍝 Pasta House (Italian)

#### 2. **Place Orders**
   - Click "Order Now" on any restaurant
   - Orders are placed and tracked in real-time
   - View order status and details

#### 3. **API Testing**
   - Use curl or Postman to test endpoints:
   
   ```bash
   # Get all restaurants
   curl http://localhost:5000/api/restaurants
   
   # Get API health status
   curl http://localhost:5000/api/health
   
   # Get menu items for restaurant (ID: 1)
   curl http://localhost:5000/api/restaurants/1/menu
   ```

### 📂 Project Structure

```
Restaurant/
├── app/              # Backend (Flask)
├── frontend/         # Frontend (HTML/CSS/JS)
├── tests/            # Test suite
├── knowledge_base/   # Documentation
└── screenshots/      # Captured screenshots
```

### 🛠️ Common Commands

#### Stop the Application
```bash
# Find and kill the Flask server (port 5000)
lsof -ti:5000 | xargs kill -9

# Find and kill the HTTP server (port 8000)
lsof -ti:8000 | xargs kill -9
```

#### Restart the Application
```bash
# Terminal 1 - Backend
cd /Users/papalle/Desktop/Restaurant/app
python3 app.py

# Terminal 2 - Frontend
cd /Users/papalle/Desktop/Restaurant/frontend
python3 -m http.server 8000
```

#### Run Tests
```bash
cd /Users/papalle/Desktop/Restaurant
pytest tests/
```

### 🔌 API Endpoints

**Restaurants:**
- `GET /api/restaurants` - List all restaurants
- `POST /api/restaurants` - Create new restaurant
- `GET /api/restaurants/<id>` - Get restaurant details

**Menu:**
- `GET /api/restaurants/<id>/menu` - Get restaurant menu
- `POST /api/menu-items` - Add menu item

**Orders:**
- `POST /api/orders` - Place new order
- `GET /api/orders/<id>` - Get order status
- `PUT /api/orders/<id>/status` - Update order status

### 💾 Database

- SQLite database: `app/zomato.db`
- Automatically created on first run
- Sample data loaded automatically

### 🐛 Troubleshooting

**Port Already in Use?**
- Backend: `lsof -ti:5000 | xargs kill -9`
- Frontend: `lsof -ti:8000 | xargs kill -9`

**CORS Issues?**
- Ensure frontend requests go to `http://localhost:5000`
- CORS is already enabled in the Flask app

**Module Not Found?**
```bash
pip install -r requirements.txt
```

### 🎉 Ready to Explore!

Open your browser and go to: **http://localhost:8000**

Enjoy your Zomato food delivery experience! 🍕🍜🍱

---

For more details, see [README.md](../README.md)
