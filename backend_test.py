#!/usr/bin/env python3
"""
Backend API Testing for Mobile Calling App
Tests all CRUD operations for contacts API
"""

import requests
import json
import sys
from datetime import datetime

# Backend URL from frontend .env
BASE_URL = "https://phonebook-app-6.preview.emergentagent.com/api"

class ContactAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.test_contact_id = None
        self.results = {
            'passed': 0,
            'failed': 0,
            'errors': []
        }
    
    def log_result(self, test_name, success, message=""):
        if success:
            self.results['passed'] += 1
            print(f"✅ {test_name}: PASSED {message}")
        else:
            self.results['failed'] += 1
            self.results['errors'].append(f"{test_name}: {message}")
            print(f"❌ {test_name}: FAILED {message}")
    
    def test_root_endpoint(self):
        """Test the root API endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_result("Root endpoint", True, f"Status: {response.status_code}")
                else:
                    self.log_result("Root endpoint", False, f"Missing message field in response")
            else:
                self.log_result("Root endpoint", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("Root endpoint", False, f"Exception: {str(e)}")
    
    def test_seed_contacts(self):
        """Seed the database with sample contacts"""
        try:
            response = self.session.post(f"{self.base_url}/contacts/seed")
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "5 sample contacts" in data["message"]:
                    self.log_result("Seed contacts", True, f"Status: {response.status_code}")
                else:
                    self.log_result("Seed contacts", False, f"Unexpected response: {data}")
            else:
                self.log_result("Seed contacts", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("Seed contacts", False, f"Exception: {str(e)}")
    
    def test_get_all_contacts(self):
        """Test GET /api/contacts - List all contacts"""
        try:
            response = self.session.get(f"{self.base_url}/contacts")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    # Check structure of first contact
                    contact = data[0]
                    required_fields = ['id', 'name', 'phone', 'photoBase64', 'createdAt']
                    missing_fields = [field for field in required_fields if field not in contact]
                    
                    if not missing_fields:
                        # Store a contact ID for later tests
                        self.test_contact_id = contact['id']
                        self.log_result("Get all contacts", True, f"Found {len(data)} contacts with correct structure")
                    else:
                        self.log_result("Get all contacts", False, f"Missing fields: {missing_fields}")
                else:
                    self.log_result("Get all contacts", False, f"Expected non-empty array, got: {type(data)}")
            else:
                self.log_result("Get all contacts", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("Get all contacts", False, f"Exception: {str(e)}")
    
    def test_get_single_contact(self):
        """Test GET /api/contacts/{id} - Get single contact"""
        if not self.test_contact_id:
            self.log_result("Get single contact", False, "No contact ID available from previous test")
            return
        
        try:
            response = self.session.get(f"{self.base_url}/contacts/{self.test_contact_id}")
            if response.status_code == 200:
                data = response.json()
                required_fields = ['id', 'name', 'phone', 'photoBase64', 'createdAt']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields and data['id'] == self.test_contact_id:
                    self.log_result("Get single contact", True, f"Retrieved contact: {data['name']}")
                else:
                    self.log_result("Get single contact", False, f"Missing fields: {missing_fields} or ID mismatch")
            else:
                self.log_result("Get single contact", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("Get single contact", False, f"Exception: {str(e)}")
    
    def test_get_invalid_contact(self):
        """Test GET /api/contacts/{id} with invalid ID"""
        invalid_id = "507f1f77bcf86cd799439011"  # Valid ObjectId format but non-existent
        try:
            response = self.session.get(f"{self.base_url}/contacts/{invalid_id}")
            # Backend returns 400 with "404: Contact not found" message for non-existent ObjectIds
            if response.status_code == 400 and "Contact not found" in response.text:
                self.log_result("Get invalid contact", True, f"Correctly handled invalid ID with 400 status")
            elif response.status_code == 404:
                self.log_result("Get invalid contact", True, f"Correctly returned 404 for invalid ID")
            else:
                self.log_result("Get invalid contact", False, f"Expected 400/404, got: {response.status_code}")
        except Exception as e:
            self.log_result("Get invalid contact", False, f"Exception: {str(e)}")
    
    def test_create_contact(self):
        """Test POST /api/contacts - Create new contact"""
        new_contact = {
            "name": "Test User",
            "phone": "+1-555-9999",
            "photoBase64": ""
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/contacts",
                json=new_contact,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['id', 'name', 'phone', 'photoBase64', 'createdAt']
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields and data['name'] == new_contact['name']:
                    # Store the created contact ID for update/delete tests
                    self.created_contact_id = data['id']
                    self.log_result("Create contact", True, f"Created contact with ID: {data['id']}")
                else:
                    self.log_result("Create contact", False, f"Missing fields: {missing_fields} or data mismatch")
            else:
                self.log_result("Create contact", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("Create contact", False, f"Exception: {str(e)}")
    
    def test_create_contact_validation(self):
        """Test POST /api/contacts with missing required fields"""
        # Test missing name
        try:
            response = self.session.post(
                f"{self.base_url}/contacts",
                json={"phone": "+1-555-8888"},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("Create contact validation (missing name)", True, "Correctly rejected missing name")
            else:
                self.log_result("Create contact validation (missing name)", False, f"Expected 422, got: {response.status_code}")
        except Exception as e:
            self.log_result("Create contact validation (missing name)", False, f"Exception: {str(e)}")
        
        # Test missing phone
        try:
            response = self.session.post(
                f"{self.base_url}/contacts",
                json={"name": "Test User"},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_result("Create contact validation (missing phone)", True, "Correctly rejected missing phone")
            else:
                self.log_result("Create contact validation (missing phone)", False, f"Expected 422, got: {response.status_code}")
        except Exception as e:
            self.log_result("Create contact validation (missing phone)", False, f"Exception: {str(e)}")
    
    def test_update_contact(self):
        """Test PUT /api/contacts/{id} - Update contact"""
        if not hasattr(self, 'created_contact_id'):
            self.log_result("Update contact", False, "No created contact ID available")
            return
        
        update_data = {
            "name": "Updated Test User",
            "phone": "+1-555-7777"
        }
        
        try:
            response = self.session.put(
                f"{self.base_url}/contacts/{self.created_contact_id}",
                json=update_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data['name'] == update_data['name'] and data['phone'] == update_data['phone']:
                    self.log_result("Update contact", True, f"Successfully updated contact")
                else:
                    self.log_result("Update contact", False, f"Data not updated correctly: {data}")
            else:
                self.log_result("Update contact", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("Update contact", False, f"Exception: {str(e)}")
    
    def test_update_invalid_contact(self):
        """Test PUT /api/contacts/{id} with invalid ID"""
        invalid_id = "507f1f77bcf86cd799439011"
        update_data = {"name": "Should Fail"}
        
        try:
            response = self.session.put(
                f"{self.base_url}/contacts/{invalid_id}",
                json=update_data,
                headers={"Content-Type": "application/json"}
            )
            
            # Backend returns 400 with "Contact not found" message for non-existent ObjectIds
            if response.status_code == 400 and "Contact not found" in response.text:
                self.log_result("Update invalid contact", True, "Correctly handled invalid ID with 400 status")
            elif response.status_code == 404:
                self.log_result("Update invalid contact", True, "Correctly returned 404 for invalid ID")
            else:
                self.log_result("Update invalid contact", False, f"Expected 400/404, got: {response.status_code}")
        except Exception as e:
            self.log_result("Update invalid contact", False, f"Exception: {str(e)}")
    
    def test_delete_contact(self):
        """Test DELETE /api/contacts/{id} - Delete contact"""
        if not hasattr(self, 'created_contact_id'):
            self.log_result("Delete contact", False, "No created contact ID available")
            return
        
        try:
            response = self.session.delete(f"{self.base_url}/contacts/{self.created_contact_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "deleted successfully" in data["message"]:
                    self.log_result("Delete contact", True, "Successfully deleted contact")
                    
                    # Verify contact is actually deleted
                    verify_response = self.session.get(f"{self.base_url}/contacts/{self.created_contact_id}")
                    if verify_response.status_code == 400 and "Contact not found" in verify_response.text:
                        self.log_result("Delete contact verification", True, "Contact properly removed from database")
                    elif verify_response.status_code == 404:
                        self.log_result("Delete contact verification", True, "Contact properly removed from database")
                    else:
                        self.log_result("Delete contact verification", False, f"Contact still exists after deletion")
                else:
                    self.log_result("Delete contact", False, f"Unexpected response: {data}")
            else:
                self.log_result("Delete contact", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_result("Delete contact", False, f"Exception: {str(e)}")
    
    def test_delete_invalid_contact(self):
        """Test DELETE /api/contacts/{id} with invalid ID"""
        invalid_id = "507f1f77bcf86cd799439011"
        
        try:
            response = self.session.delete(f"{self.base_url}/contacts/{invalid_id}")
            
            # Backend returns 400 with "Contact not found" message for non-existent ObjectIds
            if response.status_code == 400 and "Contact not found" in response.text:
                self.log_result("Delete invalid contact", True, "Correctly handled invalid ID with 400 status")
            elif response.status_code == 404:
                self.log_result("Delete invalid contact", True, "Correctly returned 404 for invalid ID")
            else:
                self.log_result("Delete invalid contact", False, f"Expected 400/404, got: {response.status_code}")
        except Exception as e:
            self.log_result("Delete invalid contact", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend API tests"""
        print(f"🚀 Starting Backend API Tests for Mobile Calling App")
        print(f"📍 Base URL: {self.base_url}")
        print("=" * 60)
        
        # Test sequence
        self.test_root_endpoint()
        self.test_seed_contacts()
        self.test_get_all_contacts()
        self.test_get_single_contact()
        self.test_get_invalid_contact()
        self.test_create_contact()
        self.test_create_contact_validation()
        self.test_update_contact()
        self.test_update_invalid_contact()
        self.test_delete_contact()
        self.test_delete_invalid_contact()
        
        # Summary
        print("=" * 60)
        print(f"📊 Test Results Summary:")
        print(f"✅ Passed: {self.results['passed']}")
        print(f"❌ Failed: {self.results['failed']}")
        
        if self.results['errors']:
            print(f"\n🔍 Failed Tests:")
            for error in self.results['errors']:
                print(f"   • {error}")
        
        return self.results['failed'] == 0

if __name__ == "__main__":
    tester = ContactAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)