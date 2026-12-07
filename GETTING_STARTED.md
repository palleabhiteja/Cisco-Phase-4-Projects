# 🍔 Zomato - Getting Started Guide

## ✅ Application Status: RUNNING

Your Zomato restaurant delivery application is fully set up and running!

---

## 🌐 Access Your Application

### Frontend (Web Interface)
- **URL:** http://localhost:8000
- **Open this in your browser to:**
  - Browse restaurants
  - Place orders
  - View order status
  - Check API health

### Backend (REST API)
- **URL:** http://localhost:5000/api
- **Use for:**
  - API integration
  - Testing endpoints
  - Backend development

---

## 🎯 What You Can Do Right Now

### 1. Browse Restaurants
Visit http://localhost:8000 to see:
- 🍔 **Burger Palace** (American) - 4.5⭐ - 30 min delivery
- 🌶️ **Spice Garden** (Indian) - 4.7⭐ - 25 min delivery  
- 🍝 **Pasta House** (Italian) - 4.4⭐ - 35 min delivery

### 2. Place an Order
- Click "Order Now" on any restaurant
- Order is created instantly in the database
- View order status in real-time

### 3. Test the API
Using your terminal with curl:

```bash
# Check API health
curl http://localhost:5000/api/health

# Get all restaurants
curl http://localhost:5000/api/restaurants

# Get specific restaurant
curl http://localhost:5000/api/restaurants/1

# Get restaurant menu
curl http://localhost:5000/api/restaurants/1/menu

# Get restaurant details
curl http://localhost:5000/api/restaurants/1 | python3 -m json.tool
```

---

## 📂 Project Organization

```
Restaurant/
├── app/                    # Backend (Flask)
│   ├── app.py             # Main Flask application
│   └── zomato.db          # Database (auto-created)
├── frontend/              # Frontend (HTML/CSS/JS)
│   ├── index.html         # Main page
│   ├── style.css          # Styling
│   └── app.js             # JavaScript logic
├── tests/                 # Test suite
├── knowledge_base/        # Documentation
└── [Configuration files]
```

---

## 🔌 API Endpoints Reference

### Health Check
```
GET /api/health
Response: {"status": "Zomato API is running!", "message": "Welcome to Zomato"}
```

### Restaurants
```
GET  /api/restaurants              # List all restaurants
POST /api/restaurants              # Create new restaurant
GET  /api/restaurants/<id>         # Get restaurant details
GET  /api/restaurants/<id>/menu    # Get menu items
```

### Menu Items
```
POST /api/menu-items               # Add menu item
```

### Orders
```
POST /api/orders                   # Place new order
GET  /api/orders/<id>              # Get order details
PUT  /api/orders/<id>/status       # Update order status
```

---

## 🛠️ Common Tasks

### View Running Servers
```bash
# Check if servers are running
ps aux | grep -E "python.*app.py|http.server"
```

### Stop the Application
```bash
# Stop backend (port 5000)
lsof -ti:5000 | xargs kill -9

# Stop frontend (port 8000)
lsof -ti:8000 | xargs kill -9
```

### Restart the Application
**Terminal 1 - Backend:**
```bash
cd /Users/papalle/Desktop/Restaurant/app
python3 app.py
```

**Terminal 2 - Frontend:**
```bash
cd /Users/papalle/Desktop/Restaurant/frontend
python3 -m http.server 8000
```

### Run Tests
```bash
cd /Users/papalle/Desktop/Restaurant
pytest tests/
```

### View Database
The SQLite database is located at:
```
/Users/papalle/Desktop/Restaurant/app/zomato.db
```

You can view it with:
```bash
sqlite3 /Users/papalle/Desktop/Restaurant/app/zomato.db
# Then run SQL queries like: SELECT * FROM restaurants;
```

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| **README.md** | Full project documentation |
| **QUICKSTART.md** | Quick reference guide |
| **SUMMARY.txt** | Quick summary |
| **STATUS.md** | Detailed status report |
| **STARTUP.txt** | Startup information |
| **.env** | Environment configuration |
| **.env.example** | Example environment file |

---

## 🎨 Frontend Features

✅ Responsive design (works on mobile, tablet, desktop)
✅ Real-time restaurant browsing
✅ Order placement UI
✅ API health indicator
✅ Interactive buttons
✅ Dynamic content loading with JavaScript

---

## ⚙️ Backend Features

✅ RESTful API architecture
✅ Restaurant CRUD operations
✅ Menu management
✅ Order placement and tracking
✅ SQLAlchemy ORM
✅ CORS support
✅ Sample data initialization
✅ Error handling

---

## 🧪 Testing

The project includes test cases:
```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_api.py::test_health_check

# Run with verbose output
pytest -v tests/
```

---

## 🔧 Configuration

The `.env` file contains:
```
FLASK_APP=app.py
FLASK_ENV=development
DATABASE_URL=sqlite:///zomato.db
SECRET_KEY=zomato-secret-key-2024
```

---

## 🚀 Next Steps

1. **Explore the Code**
   - Check `app/app.py` to understand the backend
   - Check `frontend/index.html` and `frontend/app.js` for frontend

2. **Add Features**
   - Add user authentication
   - Implement shopping cart
   - Add payment integration
   - Create admin panel

3. **Customize**
   - Change restaurant data
   - Modify UI design
   - Add more API endpoints
   - Deploy to production

4. **Testing**
   - Write more tests
   - Load testing
   - API testing with Postman

---

## 🆘 Troubleshooting

### Port Already in Use
```bash
# Find process using port
lsof -i :5000  # For backend
lsof -i :8000  # For frontend

# Kill the process
kill -9 <PID>
```

### CORS Errors
- Ensure frontend requests go to `http://localhost:5000`
- CORS is already enabled in the Flask app

### Database Errors
- Delete `zomato.db` and restart the app to reinitialize
- Check database connection in `.env`

### Module Not Found
```bash
pip install -r requirements.txt
```

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Start backend | `cd app && python3 app.py` |
| Start frontend | `cd frontend && python3 -m http.server 8000` |
| Run tests | `pytest tests/` |
| Stop backend | `lsof -ti:5000 \| xargs kill -9` |
| Stop frontend | `lsof -ti:8000 \| xargs kill -9` |
| Check API | `curl http://localhost:5000/api/health` |
| View restaurants | `curl http://localhost:5000/api/restaurants` |

---

## 🎉 You're All Set!

Your Zomato application is:
- ✅ Fully functional
- ✅ Running on your machine
- ✅ Ready for use
- ✅ Ready for customization

**Start exploring at:** http://localhost:8000

---

**Happy ordering with Zomato! 🍕🍜🍱**

---

*Last Updated: December 6, 2024*
*Status: All Systems Operational ✅*
