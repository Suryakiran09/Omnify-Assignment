import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000/api"

class FitnessStudioAPITester:
    def __init__(self):
        self.token = None
        self.test_results = []
        
    def log_test(self, test_name, success, message=""):
        status = "✓ PASS" if success else "✗ FAIL"
        result = f"{status}: {test_name}"
        if message:
            result += f" - {message}"
        print(result)
        self.test_results.append({
            'test': test_name,
            'success': success,
            'message': message
        })
        
    def print_summary(self):
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        print(f"\n{'='*50}")
        print(f"TEST SUMMARY: {passed}/{total} tests passed")
        print(f"{'='*50}")
        
        for result in self.test_results:
            if not result['success']:
                print(f"FAILED: {result['test']} - {result['message']}")

    def test_authentication_success(self):
        """Test successful authentication"""
        print("\n🔐 Testing Authentication...")
        
        auth_data = {
            "username": "john_doe",
            "password": "password123"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/token", json=auth_data)
            if response.status_code == 200:
                token_data = response.json()
                self.token = token_data['token']
                self.log_test("Authentication Success", True, f"Token: {self.token[:20]}...")
                return True
            else:
                self.log_test("Authentication Success", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Authentication Success", False, str(e))
            return False

    def test_authentication_failure(self):
        """Test authentication with wrong credentials"""
        auth_data = {
            "username": "john_doe",
            "password": "wrongpassword"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/token", json=auth_data)
            if response.status_code == 400:
                self.log_test("Authentication Failure", True, "Correctly rejected wrong password")
                return True
            else:
                self.log_test("Authentication Failure", False, f"Expected 400, got {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Authentication Failure", False, str(e))
            return False

    def test_get_classes_no_auth(self):
        """Test getting classes without authentication"""
        print("\n📋 Testing GET /api/classes (No Auth Required)...")
        
        try:
            response = requests.get(f"{BASE_URL}/classes")
            if response.status_code == 200:
                data = response.json()
                self.log_test("Get Classes No Auth", True, f"Found {len(data)} classes")
                return True
            else:
                self.log_test("Get Classes No Auth", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Classes No Auth", False, str(e))
            return False

    def test_book_class_with_auth(self):
        """Test booking a class with authentication"""
        print("\n📅 Testing POST /api/book (With Auth)...")
        
        if not self.token:
            self.log_test("Book Class With Auth", False, "No token available")
            return False
            
        headers = {'Authorization': f'Token {self.token}'}
        data = {
            "class_id": 13,
            "client_name": "John Doe"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/book", json=data, headers=headers)
            if response.status_code == 201:
                result = response.json()
                self.log_test("Book Class With Auth", True, 
                            f"Booked {result['class_name']} with {result['instructor']}")
                return True
            else:
                self.log_test("Book Class With Auth", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Book Class With Auth", False, str(e))
            return False

    def test_book_class_without_auth(self):
        """Test booking a class without authentication"""
        data = {
            "class_id": 13,
            "client_name": "John Doe"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/book", json=data)
            if response.status_code == 401:
                self.log_test("Book Class Without Auth", True, "Correctly rejected unauthenticated request")
                return True
            else:
                self.log_test("Book Class Without Auth", False, f"Expected 401, got {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Book Class Without Auth", False, str(e))
            return False

    def test_get_bookings_with_auth(self):
        """Test getting bookings with authentication"""
        print("\n📖 Testing GET /api/bookings (With Auth)...")
        
        if not self.token:
            self.log_test("Get Bookings With Auth", False, "No token available")
            return False
            
        headers = {'Authorization': f'Token {self.token}'}
        
        try:
            response = requests.get(f"{BASE_URL}/bookings", headers=headers)
            if response.status_code == 200:
                data = response.json()
                self.log_test("Get Bookings With Auth", True, f"Found {len(data)} bookings")
                return True
            else:
                self.log_test("Get Bookings With Auth", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Bookings With Auth", False, str(e))
            return False

    def test_get_bookings_without_auth(self):
        """Test getting bookings without authentication"""
        try:
            response = requests.get(f"{BASE_URL}/bookings")
            if response.status_code == 401:
                self.log_test("Get Bookings Without Auth", True, "Correctly rejected unauthenticated request")
                return True
            else:
                self.log_test("Get Bookings Without Auth", False, f"Expected 401, got {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Bookings Without Auth", False, str(e))
            return False

    def test_duplicate_booking(self):
        """Test booking the same class twice"""
        print("\n🔄 Testing Duplicate Booking...")
        
        if not self.token:
            self.log_test("Duplicate Booking", False, "No token available")
            return False
            
        headers = {'Authorization': f'Token {self.token}'}
        data = {
            "class_id": 14,
            "client_name": "John Doe"
        }
        
        try:
            # First booking
            response1 = requests.post(f"{BASE_URL}/book", json=data, headers=headers)
            if response1.status_code != 201:
                self.log_test("Duplicate Booking", False, f"First booking failed: {response1.status_code}")
                return False
                
            # Second booking (should fail)
            response2 = requests.post(f"{BASE_URL}/book", json=data, headers=headers)
            if response2.status_code == 400:
                self.log_test("Duplicate Booking", True, "Correctly prevented duplicate booking")
                return True
            else:
                self.log_test("Duplicate Booking", False, f"Expected 400, got {response2.status_code}")
                return False
        except Exception as e:
            self.log_test("Duplicate Booking", False, str(e))
            return False

    def test_book_invalid_class(self):
        """Test booking with invalid class ID"""
        print("\n❌ Testing Invalid Class Booking...")
        
        if not self.token:
            self.log_test("Invalid Class Booking", False, "No token available")
            return False
            
        headers = {'Authorization': f'Token {self.token}'}
        data = {
            "class_id": 999,
            "client_name": "John Doe"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/book", json=data, headers=headers)
            if response.status_code == 400:
                self.log_test("Invalid Class Booking", True, "Correctly rejected invalid class ID")
                return True
            else:
                self.log_test("Invalid Class Booking", False, f"Expected 400, got {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Invalid Class Booking", False, str(e))
            return False

    def test_book_missing_fields(self):
        """Test booking with missing required fields"""
        print("\n📝 Testing Missing Fields...")
        
        if not self.token:
            self.log_test("Missing Fields", False, "No token available")
            return False
            
        headers = {'Authorization': f'Token {self.token}'}
        
        # Test missing client_name
        data1 = {"class_id": 13}
        try:
            response1 = requests.post(f"{BASE_URL}/book", json=data1, headers=headers)
            if response1.status_code == 400:
                self.log_test("Missing Fields", True, "Correctly rejected missing client_name")
                return True
            else:
                self.log_test("Missing Fields", False, f"Expected 400, got {response1.status_code}")
                return False
        except Exception as e:
            self.log_test("Missing Fields", False, str(e))
            return False

    def test_book_class_no_slots(self):
        """Test booking a class with no available slots"""
        print("\n🚫 Testing No Slots Available...")
        
        if not self.token:
            self.log_test("No Slots Available", False, "No token available")
            return False
            
        headers = {'Authorization': f'Token {self.token}'}
        
        # First, book all available slots for class 18 (has 10 slots)
        data = {"class_id": 18, "client_name": "Test User"}
        
        try:
            # Book multiple times to exhaust slots
            for i in range(15):  # Try to book 15 times to exhaust 10 slots
                response = requests.post(f"{BASE_URL}/book", json=data, headers=headers)
                if response.status_code != 201:
                    break
                    
            # Try to book again (should fail)
            response = requests.post(f"{BASE_URL}/book", json=data, headers=headers)
            if response.status_code == 400:
                self.log_test("No Slots Available", True, "Correctly rejected when no slots available")
                return True
            else:
                self.log_test("No Slots Available", False, f"Expected 400, got {response.status_code}")
                return False
        except Exception as e:
            self.log_test("No Slots Available", False, str(e))
            return False

    def test_different_user_bookings(self):
        """Test that different users see their own bookings"""
        print("\n👥 Testing Different User Bookings...")
        
        # Get token for second user
        auth_data = {
            "username": "jane_smith",
            "password": "password123"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/token", json=auth_data)
            if response.status_code == 200:
                token_data = response.json()
                second_user_token = token_data['token']
                
                headers = {'Authorization': f'Token {second_user_token}'}
                
                # Book a class for second user
                booking_data = {"class_id": 16, "client_name": "Jane Smith"}
                response = requests.post(f"{BASE_URL}/book", json=booking_data, headers=headers)
                
                if response.status_code == 201:
                    # Check bookings for second user
                    response = requests.get(f"{BASE_URL}/bookings", headers=headers)
                    if response.status_code == 200:
                        data = response.json()
                        self.log_test("Different User Bookings", True, f"Second user has {len(data)} bookings")
                        return True
                    else:
                        self.log_test("Different User Bookings", False, f"Failed to get bookings: {response.status_code}")
                        return False
                else:
                    self.log_test("Different User Bookings", False, f"Failed to book class: {response.status_code}")
                    return False
            else:
                self.log_test("Different User Bookings", False, "Failed to get second user token")
                return False
        except Exception as e:
            self.log_test("Different User Bookings", False, str(e))
            return False

    def run_all_tests(self):
        """Run all API tests"""
        print("🏋️ Fitness Studio API - Comprehensive Test Suite")
        print("=" * 60)
        
        # Authentication tests
        self.test_authentication_success()
        self.test_authentication_failure()
        
        # Public endpoint tests
        self.test_get_classes_no_auth()
        
        # Protected endpoint tests
        self.test_book_class_with_auth()
        self.test_book_class_without_auth()
        self.test_get_bookings_with_auth()
        self.test_get_bookings_without_auth()
        
        # Error case tests
        self.test_duplicate_booking()
        self.test_book_invalid_class()
        self.test_book_missing_fields()
        self.test_book_class_no_slots()
        
        # Multi-user tests
        self.test_different_user_bookings()
        
        # Print summary
        self.print_summary()

if __name__ == "__main__":
    tester = FitnessStudioAPITester()
    tester.run_all_tests() 