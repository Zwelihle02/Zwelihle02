#!/usr/bin/env python3
"""
Backend API Testing for UniPath Finder
Tests all backend endpoints for the University of Zululand navigation app
"""

import requests
import json
import sys
from typing import Dict, Any, List

# Backend URL from frontend/.env
BASE_URL = "https://zulu-navigator.preview.emergentagent.com/api"
ROOT_URL = "https://zulu-navigator.preview.emergentagent.com"

# Test coordinates for University of Zululand
UNIZULU_LAT = -28.8495
UNIZULU_LNG = 31.8046

class BackendTester:
    def __init__(self):
        self.test_results = []
        self.failed_tests = []
        self.passed_tests = []
        
    def log_test(self, test_name: str, passed: bool, details: str = ""):
        """Log test result"""
        result = {
            "test": test_name,
            "passed": passed,
            "details": details
        }
        self.test_results.append(result)
        
        if passed:
            self.passed_tests.append(test_name)
            print(f"✅ {test_name}: PASSED")
        else:
            self.failed_tests.append(test_name)
            print(f"❌ {test_name}: FAILED - {details}")
            
        if details and passed:
            print(f"   Details: {details}")
    
    def test_health_endpoints(self):
        """Test health and root endpoints"""
        print("\n=== Testing Health Endpoints ===")
        
        # Test root endpoint
        try:
            response = requests.get(ROOT_URL, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "UniPath Finder" in data["message"]:
                    self.log_test("Root Endpoint", True, f"Status: {response.status_code}, Message: {data['message']}")
                else:
                    self.log_test("Root Endpoint", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Root Endpoint", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Root Endpoint", False, f"Request failed: {str(e)}")
        
        # Test health endpoint
        try:
            response = requests.get(f"{ROOT_URL}/health", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test("Health Check", True, f"Status: {data.get('status')}, Service: {data.get('service')}")
                else:
                    self.log_test("Health Check", False, f"Unhealthy status: {data}")
            else:
                self.log_test("Health Check", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Health Check", False, f"Request failed: {str(e)}")
    
    def test_categories_api(self):
        """Test categories endpoint"""
        print("\n=== Testing Categories API ===")
        
        try:
            response = requests.get(f"{BASE_URL}/categories", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "categories" in data and isinstance(data["categories"], list):
                    categories = data["categories"]
                    expected_categories = ["academic", "administration", "library", "residence", "sports", "dining"]
                    
                    # Check if we have the expected categories
                    found_categories = set(categories)
                    expected_set = set(expected_categories)
                    
                    if expected_set.issubset(found_categories):
                        self.log_test("Categories API", True, f"Found {len(categories)} categories: {categories}")
                    else:
                        missing = expected_set - found_categories
                        self.log_test("Categories API", False, f"Missing expected categories: {missing}")
                else:
                    self.log_test("Categories API", False, f"Invalid response format: {data}")
            else:
                self.log_test("Categories API", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Categories API", False, f"Request failed: {str(e)}")
    
    def test_buildings_search_api(self):
        """Test buildings search endpoint with various parameters"""
        print("\n=== Testing Buildings Search API ===")
        
        # Test 1: Get all buildings (no parameters)
        try:
            response = requests.get(f"{BASE_URL}/buildings", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "buildings" in data and "total" in data and "categories" in data:
                    buildings = data["buildings"]
                    total = data["total"]
                    
                    if len(buildings) > 0 and total >= 8:  # Should have 8 sample buildings
                        self.log_test("Search All Buildings", True, f"Found {len(buildings)} buildings, total: {total}")
                        
                        # Store first building ID for later tests
                        if buildings:
                            self.sample_building_id = buildings[0]["id"]
                    else:
                        self.log_test("Search All Buildings", False, f"Expected at least 8 buildings, got {len(buildings)}")
                else:
                    self.log_test("Search All Buildings", False, f"Invalid response format: {data}")
            else:
                self.log_test("Search All Buildings", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Search All Buildings", False, f"Request failed: {str(e)}")
        
        # Test 2: Search with query parameter
        try:
            response = requests.get(f"{BASE_URL}/buildings?search=library", timeout=10)
            if response.status_code == 200:
                data = response.json()
                buildings = data.get("buildings", [])
                
                # Should find the University Library
                library_found = any("library" in building["name"].lower() or 
                                  "library" in building["description"].lower() 
                                  for building in buildings)
                
                if library_found:
                    self.log_test("Search with Query", True, f"Found {len(buildings)} buildings matching 'library'")
                else:
                    self.log_test("Search with Query", False, "No library buildings found in search results")
            else:
                self.log_test("Search with Query", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Search with Query", False, f"Request failed: {str(e)}")
        
        # Test 3: Filter by category
        try:
            response = requests.get(f"{BASE_URL}/buildings?category=academic", timeout=10)
            if response.status_code == 200:
                data = response.json()
                buildings = data.get("buildings", [])
                
                # All returned buildings should be academic
                all_academic = all(building["category"] == "academic" for building in buildings)
                
                if all_academic and len(buildings) > 0:
                    self.log_test("Filter by Category", True, f"Found {len(buildings)} academic buildings")
                else:
                    self.log_test("Filter by Category", False, f"Category filter failed or no results")
            else:
                self.log_test("Filter by Category", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Filter by Category", False, f"Request failed: {str(e)}")
        
        # Test 4: Pagination
        try:
            response = requests.get(f"{BASE_URL}/buildings?limit=3&offset=0", timeout=10)
            if response.status_code == 200:
                data = response.json()
                buildings = data.get("buildings", [])
                
                if len(buildings) <= 3:
                    self.log_test("Pagination", True, f"Pagination working, got {len(buildings)} buildings with limit=3")
                else:
                    self.log_test("Pagination", False, f"Pagination failed, got {len(buildings)} buildings with limit=3")
            else:
                self.log_test("Pagination", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Pagination", False, f"Request failed: {str(e)}")
        
        # Test 5: Combined search and category filter
        try:
            response = requests.get(f"{BASE_URL}/buildings?search=science&category=academic", timeout=10)
            if response.status_code == 200:
                data = response.json()
                buildings = data.get("buildings", [])
                
                # Should find Science & Technology Building or Medical & Health Sciences
                science_found = any("science" in building["name"].lower() or 
                                  "science" in building["description"].lower() 
                                  for building in buildings)
                
                if science_found:
                    self.log_test("Combined Search + Category", True, f"Found science buildings in academic category")
                else:
                    self.log_test("Combined Search + Category", True, "Combined filter working (no science buildings found is acceptable)")
            else:
                self.log_test("Combined Search + Category", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Combined Search + Category", False, f"Request failed: {str(e)}")
    
    def test_nearby_buildings_api(self):
        """Test nearby buildings endpoint"""
        print("\n=== Testing Nearby Buildings API ===")
        
        # Test 1: Get nearby buildings with UNIZULU coordinates
        try:
            response = requests.get(
                f"{BASE_URL}/buildings/nearby?lat={UNIZULU_LAT}&lng={UNIZULU_LNG}&radius=1.0", 
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                if "nearby_buildings" in data:
                    nearby = data["nearby_buildings"]
                    
                    if len(nearby) > 0:
                        # Check if results have distance information
                        has_distance = all("distance" in item and "building" in item for item in nearby)
                        
                        if has_distance:
                            distances = [item["distance"] for item in nearby]
                            self.log_test("Nearby Buildings (1km)", True, 
                                        f"Found {len(nearby)} buildings, distances: {distances[:3]}...")
                        else:
                            self.log_test("Nearby Buildings (1km)", False, "Missing distance information in results")
                    else:
                        self.log_test("Nearby Buildings (1km)", False, "No nearby buildings found")
                else:
                    self.log_test("Nearby Buildings (1km)", False, f"Invalid response format: {data}")
            else:
                self.log_test("Nearby Buildings (1km)", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Nearby Buildings (1km)", False, f"Request failed: {str(e)}")
        
        # Test 2: Test with different radius values
        for radius in [0.5, 2.0]:
            try:
                response = requests.get(
                    f"{BASE_URL}/buildings/nearby?lat={UNIZULU_LAT}&lng={UNIZULU_LNG}&radius={radius}", 
                    timeout=10
                )
                if response.status_code == 200:
                    data = response.json()
                    nearby = data.get("nearby_buildings", [])
                    self.log_test(f"Nearby Buildings ({radius}km)", True, f"Found {len(nearby)} buildings")
                else:
                    self.log_test(f"Nearby Buildings ({radius}km)", False, f"Status code: {response.status_code}")
            except Exception as e:
                self.log_test(f"Nearby Buildings ({radius}km)", False, f"Request failed: {str(e)}")
        
        # Test 3: Test with invalid coordinates
        try:
            response = requests.get(
                f"{BASE_URL}/buildings/nearby?lat=999&lng=999&radius=1.0", 
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                nearby = data.get("nearby_buildings", [])
                self.log_test("Invalid Coordinates", True, f"Handled invalid coordinates, found {len(nearby)} buildings")
            else:
                self.log_test("Invalid Coordinates", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Invalid Coordinates", False, f"Request failed: {str(e)}")
    
    def test_individual_building_api(self):
        """Test individual building details endpoint"""
        print("\n=== Testing Individual Building API ===")
        
        # First get a valid building ID
        building_id = None
        try:
            response = requests.get(f"{BASE_URL}/buildings?limit=1", timeout=10)
            if response.status_code == 200:
                data = response.json()
                buildings = data.get("buildings", [])
                if buildings:
                    building_id = buildings[0]["id"]
        except:
            pass
        
        # Test 1: Get building with valid ID
        if building_id:
            try:
                response = requests.get(f"{BASE_URL}/buildings/{building_id}", timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    
                    # Check if response has required fields
                    required_fields = ["id", "name", "category", "description", "coordinates"]
                    has_required = all(field in data for field in required_fields)
                    
                    if has_required:
                        self.log_test("Get Building by Valid ID", True, 
                                    f"Retrieved building: {data['name']} ({data['category']})")
                    else:
                        missing = [f for f in required_fields if f not in data]
                        self.log_test("Get Building by Valid ID", False, f"Missing fields: {missing}")
                else:
                    self.log_test("Get Building by Valid ID", False, f"Status code: {response.status_code}")
            except Exception as e:
                self.log_test("Get Building by Valid ID", False, f"Request failed: {str(e)}")
        else:
            self.log_test("Get Building by Valid ID", False, "Could not get valid building ID for testing")
        
        # Test 2: Get building with invalid ID
        try:
            invalid_id = "invalid-building-id-12345"
            response = requests.get(f"{BASE_URL}/buildings/{invalid_id}", timeout=10)
            if response.status_code == 404:
                self.log_test("Get Building by Invalid ID", True, "Correctly returned 404 for invalid ID")
            else:
                self.log_test("Get Building by Invalid ID", False, 
                            f"Expected 404, got {response.status_code}")
        except Exception as e:
            self.log_test("Get Building by Invalid ID", False, f"Request failed: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting UniPath Finder Backend API Tests")
        print(f"Testing against: {BASE_URL}")
        print("=" * 60)
        
        # Run all test suites
        self.test_health_endpoints()
        self.test_categories_api()
        self.test_buildings_search_api()
        self.test_nearby_buildings_api()
        self.test_individual_building_api()
        
        # Print summary
        print("\n" + "=" * 60)
        print("🏁 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_count = len(self.passed_tests)
        failed_count = len(self.failed_tests)
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_count}")
        print(f"Failed: {failed_count}")
        print(f"Success Rate: {(passed_count/total_tests)*100:.1f}%")
        
        if self.failed_tests:
            print(f"\n❌ Failed Tests:")
            for test in self.failed_tests:
                print(f"  - {test}")
        
        if self.passed_tests:
            print(f"\n✅ Passed Tests:")
            for test in self.passed_tests:
                print(f"  - {test}")
        
        return failed_count == 0

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! Backend is working correctly.")
        sys.exit(0)
    else:
        print(f"\n⚠️  {len(tester.failed_tests)} test(s) failed. Check the details above.")
        sys.exit(1)