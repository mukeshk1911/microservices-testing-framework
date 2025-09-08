#!/usr/bin/env python3
"""
Mock server for testing the microservices testing framework.
This server simulates the "Generate Aggregated Deals" service for demonstration purposes.
"""

from flask import Flask, request, jsonify
from datetime import datetime
import re

app = Flask(__name__)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})


@app.route('/api/v1/deals/generate-aggregated', methods=['POST'])
def generate_aggregated_deals():
    """Mock implementation of Generate Aggregated Deals service."""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        required_params = ['ManagerCode', 'BoxDate', 'UserName', 'UserEmail']
        for param in required_params:
            if param not in data:
                return jsonify({'error': f'Missing required parameter: {param}'}), 400
        
        manager_code = data['ManagerCode']
        box_date = data['BoxDate']
        user_name = data['UserName']
        user_email = data['UserEmail']
        
        if not isinstance(manager_code, int) or manager_code < 1000 or manager_code > 9999:
            return jsonify({'error': 'Invalid manager code'}), 400
        
        try:
            parsed_date = datetime.strptime(box_date, '%Y-%m-%d')
        except ValueError:
            return jsonify({'error': 'Invalid date format'}), 400
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, user_email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        if not isinstance(user_name, str) or len(user_name) < 3 or len(user_name) > 50:
            return jsonify({'error': 'Invalid username length'}), 400
        
        username_pattern = r'^[a-zA-Z0-9_]+$'
        if not re.match(username_pattern, user_name):
            return jsonify({'error': 'Invalid username format'}), 400
        
        response_data = {'success': True}
        if parsed_date > datetime.now():
            response_data['warning'] = 'Future date provided'
        
        response_data.update({
            'manager_code': manager_code,
            'box_date': box_date,
            'user_name': user_name,
            'user_email': user_email,
            'processed_at': datetime.now().isoformat(),
            'deals_generated': 42,  # Mock data
            'processing_time_ms': 150
        })
        
        return jsonify(response_data), 200
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


@app.route('/api/v1/deals/status/<int:manager_code>', methods=['GET'])
def get_deals_status(manager_code):
    """Mock endpoint to get deals status for a manager."""
    if manager_code < 1000 or manager_code > 9999:
        return jsonify({'error': 'Invalid manager code'}), 400
    
    return jsonify({
        'manager_code': manager_code,
        'status': 'active',
        'last_processed': '2023-12-15T10:30:00Z',
        'total_deals': 156
    }), 200


if __name__ == '__main__':
    print("Starting mock server for Generate Aggregated Deals service...")
    print("Available endpoints:")
    print("  GET  /health")
    print("  POST /api/v1/deals/generate-aggregated")
    print("  GET  /api/v1/deals/status/<manager_code>")
    print("\nServer running on http://localhost:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
