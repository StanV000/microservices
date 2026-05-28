#!/usr/bin/env python
"""
Microservices Verification Test Script
Tests all microservices endpoints to ensure they are working correctly.
"""

import requests
import sys

class ServiceTester:
    def __init__(self):
        self.results = {
            'passed': [],
            'failed': [],
            'skipped': []
        }
        self.services = {
            'Event Service': {'url': 'http://localhost:8001', 'port': 8001},
            'Booking Service': {'url': 'http://localhost:8002', 'port': 8002},
            'Notification Service': {'url': 'http://localhost:8004', 'port': 8004},
            'Log Service': {'url': 'http://localhost:8005', 'port': 8005},
            'Gateway': {'url': 'http://localhost:8080', 'port': 8080},
        }
    
    def test_endpoint(self, service_name, endpoint, method='GET', expected_status=200):
        """Test a specific endpoint"""
        try:
            url = endpoint
            if method == 'GET':
                response = requests.get(url, timeout=5)
            else:
                response = requests.post(url, timeout=5)
            
            if response.status_code == expected_status:
                print(f"PASS: {service_name} - {endpoint}")
                self.results['passed'].append(f"{service_name} - {endpoint}")
                return True
            else:
                print(f"FAIL: {service_name} - {endpoint} (Expected {expected_status}, got {response.status_code})")
                self.results['failed'].append(f"{service_name} - {endpoint}")
                return False
        
        except requests.exceptions.ConnectionError:
            print(f"FAIL: {service_name} - {endpoint} (Connection refused)")
            self.results['failed'].append(f"{service_name} - {endpoint}")
            return False
        except Exception as e:
            print(f"FAIL: {service_name} - {endpoint} ({str(e)})")
            self.results['failed'].append(f"{service_name} - {endpoint}")
            return False
    
    def run_tests(self):
        """Run all tests"""
        # Test Event Service
        self.test_endpoint("Event Service", "http://localhost:8001/")
        self.test_endpoint("Event Service", "http://localhost:8001/events")
        
        # Test Gateway
        self.test_endpoint("Gateway", "http://localhost:8080/")
        self.test_endpoint("Gateway", "http://localhost:8080/health")
        self.test_endpoint("Gateway", "http://localhost:8080/bookings")
        
        # Test Booking Service
        self.test_endpoint("Booking Service", "http://localhost:8002/")
        
        # Test Notification Service
        self.test_endpoint("Notification Service", "http://localhost:8004/")
        
        # Test Log Service
        self.test_endpoint("Log Service", "http://localhost:8005/")
        
        # Print Summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        total = len(self.results['passed']) + len(self.results['failed'])
        
        print(f"\nTotal Tests: {total}")
        print(f"Passed: {len(self.results['passed'])}")
        print(f"Failed: {len(self.results['failed'])}")
        
        if len(self.results['failed']) == 0 and len(self.results['passed']) > 0:
            print("All tests passed")
            return 0
        else:
            print("Some tests failed")
            return 1

def main():
    tester = ServiceTester()
    exit_code = tester.run_tests()
    sys.exit(exit_code)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Tests interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"Error during testing: {str(e)}")
        sys.exit(1)
