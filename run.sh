#!/bin/bash

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Starting Metal Intelligence Dashboard..."
echo "Dashboard will auto-refresh every 60 seconds"
echo ""
streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --server.enableCORS false --server.enableXsrfProtection false