# Sales Analytics Dashboard

A Django web app that turns sales CSV files into charts and business insights.

## Features
- Register, log in and log out
- CSV upload with data cleaning using Pandas
- Revenue, profit and units sold cards
- Filters by date, region and category
- Charts for region, category and monthly trend
- Top products table
- Excel report export
- Each user sees only their own data

## Tech stack
Python, Django, Pandas, SQLite, Bootstrap, Chart.js, openpyxl

## Run it locally (Windows)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -c "import secrets; open('.env','w').write('SECRET_KEY=' + secrets.token_urlsafe(50))"
python manage.py migrate
python manage.py runserver
```
Then open http://127.0.0.1:8000/register/

## CSV format
```
order_id,order_date,product,category,region,quantity,unit_price,cost
ORD001,2026-12-01,Laptop,Electronics,South,2,45000,38000
```

## Tests
```
python manage.py test dashboard
```
**Live demo:** https://sales-analytics-dashboard-bck1.onrender.com

## Analytics Features

- Profit margin and average revenue per unit
- Month-over-month revenue growth
- Monthly revenue vs. profit trend
- Profit by region and by category
- Top and bottom products by revenue
- Units sold by product
- Best and worst revenue month
- Automatic key insights
- Monthly sales target tracking
- Basic next-month revenue forecast
- PDF report through browser printing
- Chart downloads as PNG
- Dark and light mode