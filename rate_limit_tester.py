#!/usr/bin/env python3
"""
Interactive Rate Limit Tester
Allows users to choose between URL input or cURL command input for rate limiting tests.
"""

import sys
import re
import shlex
from urllib.parse import urlparse
import requests
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
from collections import Counter
from tabulate import tabulate


class RateLimitTester:
    def __init__(self):
        self.url = None
        self.method = "GET"
        self.headers = {}
        self.data = None
        self.json_data = None
        self.auth = None
        
    def print_banner(self):
        """Print application banner"""
        print("=" * 70)
        print("🚀 INTERACTIVE RATE LIMIT TESTER")
        print("=" * 70)
        print()
    
    def show_menu(self):
        """Display main menu options"""
        print("Please select an option:")
        print("a. URL - Enter a simple URL with optional headers")
        print("b. cURL - Parse a complete cURL command")
        print()
        
    def get_user_choice(self):
        """Get and validate user choice"""
        while True:
            choice = input("Enter your choice (a/b): ").lower().strip()
            if choice in ['a', 'b']:
                return choice
            print("❌ Invalid choice. Please enter 'a' or 'b'.")
    
    def setup_url_mode(self):
        """Setup configuration using URL mode"""
        print("\n📝 URL MODE")
        print("-" * 20)
        
        # Get URL
        while True:
            url = input("Enter the URL: ").strip()
            if self.validate_url(url):
                self.url = url
                break
            print("❌ Invalid URL format. Please try again.")
        
        # Get HTTP method
        method = input("Enter HTTP method (GET/POST/PUT/DELETE) [GET]: ").strip().upper()
        self.method = method if method in ['GET', 'POST', 'PUT', 'DELETE'] else 'GET'
        
        # Get headers
        print("\nEnter headers (format: 'Key: Value', press Enter twice to finish):")
        while True:
            header = input("Header: ").strip()
            if not header:
                break
            if ':' in header:
                key, value = header.split(':', 1)
                self.headers[key.strip()] = value.strip()
            else:
                print("❌ Invalid header format. Use 'Key: Value'")
        
        # Get request body for POST/PUT
        if self.method in ['POST', 'PUT']:
            body_type = input("Request body type (json/form/raw) [json]: ").lower()
            if body_type == 'json' or not body_type:
                json_input = input("Enter JSON data (or press Enter for empty): ").strip()
                if json_input:
                    try:
                        self.json_data = json.loads(json_input)
                    except json.JSONDecodeError:
                        print("❌ Invalid JSON format. Proceeding without body.")
            elif body_type == 'form':
                form_data = input("Enter form data (key=value&key2=value2): ").strip()
                if form_data:
                    self.data = form_data
            else:
                raw_data = input("Enter raw data: ").strip()
                if raw_data:
                    self.data = raw_data
    
    def setup_curl_mode(self):
        """Setup configuration using cURL mode"""
        print("\n🔧 cURL MODE")
        print("-" * 20)
        
        curl_command = input("Paste your cURL command: ").strip()
        
        if not curl_command.startswith('curl'):
            curl_command = 'curl ' + curl_command
        
        self.parse_curl(curl_command)
    
    def validate_url(self, url):
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def parse_curl(self, curl_command):
        """Parse cURL command and extract parameters"""
        try:
            # Split the command into tokens
            tokens = shlex.split(curl_command)
            
            i = 1  # Skip 'curl'
            while i < len(tokens):
                token = tokens[i]
                
                if token in ['-X', '--request']:
                    self.method = tokens[i + 1].upper()
                    i += 2
                elif token in ['-H', '--header']:
                    header = tokens[i + 1]
                    if ':' in header:
                        key, value = header.split(':', 1)
                        self.headers[key.strip()] = value.strip()
                    i += 2
                elif token in ['-d', '--data', '--data-raw']:
                    data = tokens[i + 1]
                    try:
                        self.json_data = json.loads(data)
                    except:
                        self.data = data
                    i += 2
                elif token in ['--data-binary']:
                    self.data = tokens[i + 1]
                    i += 2
                elif token in ['-u', '--user']:
                    auth_str = tokens[i + 1]
                    if ':' in auth_str:
                        username, password = auth_str.split(':', 1)
                        self.auth = (username, password)
                    i += 2
                elif not token.startswith('-'):
                    # This should be the URL
                    self.url = token
                    i += 1
                else:
                    i += 1
            
            if not self.url:
                raise ValueError("No URL found in cURL command")
                
        except Exception as e:
            print(f"❌ Error parsing cURL command: {e}")
            print("Please try again with a valid cURL command.")
            sys.exit(1)
    
    def show_configuration(self):
        """Display current configuration"""
        print("\n📋 CONFIGURATION SUMMARY")
        print("-" * 30)
        print(f"URL: {self.url}")
        print(f"Method: {self.method}")
        print(f"Headers: {len(self.headers)} header(s)")
        for key, value in self.headers.items():
            # Mask potentially sensitive headers
            if any(sensitive in key.lower() for sensitive in ['auth', 'token', 'key', 'secret']):
                print(f"  {key}: {'*' * min(len(value), 8)}")
            else:
                print(f"  {key}: {value}")
        
        if self.json_data:
            print("JSON Data: Present")
        elif self.data:
            print("Form/Raw Data: Present")
        
        if self.auth:
            print(f"Authentication: {self.auth[0]}:***")
        
        print()
    
    def get_test_parameters(self):
        """Get test parameters from user"""
        print("🧪 TEST PARAMETERS")
        print("-" * 20)
        
        # Number of requests
        while True:
            try:
                total_requests = int(input("Total number of requests [1000]: ") or "1000")
                if total_requests > 0:
                    break
                print("❌ Please enter a positive number.")
            except ValueError:
                print("❌ Please enter a valid number.")
        
        # Number of workers
        while True:
            try:
                max_workers = int(input("Number of concurrent workers [50]: ") or "50")
                if max_workers > 0:
                    break
                print("❌ Please enter a positive number.")
            except ValueError:
                print("❌ Please enter a valid number.")
        
        # Timeout
        while True:
            try:
                timeout = int(input("Request timeout in seconds [10]: ") or "10")
                if timeout > 0:
                    break
                print("❌ Please enter a positive number.")
            except ValueError:
                print("❌ Please enter a valid number.")
        
        return total_requests, max_workers, timeout
    
    def make_request(self):
        """Make a single HTTP request"""
        try:
            kwargs = {
                'url': self.url,
                'method': self.method,
                'headers': self.headers,
                'timeout': 10
            }
            
            if self.json_data:
                kwargs['json'] = self.json_data
            elif self.data:
                kwargs['data'] = self.data
            
            if self.auth:
                kwargs['auth'] = self.auth
            
            response = requests.request(**kwargs)
            return response.status_code, response.elapsed.total_seconds()
            
        except Exception as e:
            return str(e), 0
    
    def run_test(self, total_requests, max_workers, timeout):
        """Run the rate limiting test"""
        print(f"\n🚀 Starting rate limit test with {total_requests} requests using {max_workers} workers...")
        print(f"Test started at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        start_time = time.time()
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_request = {executor.submit(self.make_request): i for i in range(total_requests)}
            
            for future in as_completed(future_to_request):
                request_num = future_to_request[future]
                try:
                    status_code, response_time = future.result(timeout=timeout)
                    results.append({
                        'request_num': request_num + 1,
                        'status_code': status_code,
                        'response_time': response_time,
                        'timestamp': time.time()
                    })
                except Exception as e:
                    results.append({
                        'request_num': request_num + 1,
                        'status_code': f"Exception: {str(e)}",
                        'response_time': 0,
                        'timestamp': time.time()
                    })
                
                # Progress indicator
                if len(results) % 100 == 0:
                    print(f"Progress: {len(results)}/{total_requests} requests completed")
        
        end_time = time.time()
        total_duration = end_time - start_time
        
        self.display_results(results, total_duration)
    
    def display_results(self, results, total_duration):
        """Display test results"""
        print("\n" + "=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        
        # Basic stats
        total_requests = len(results)
        print(f"Total Requests: {total_requests}")
        print(f"Total Duration: {total_duration:.2f} seconds")
        print(f"Requests per second: {total_requests / total_duration:.2f}")
        print(f"Test completed at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Status code summary
        status_codes = [r['status_code'] for r in results]
        status_summary = Counter(status_codes)
        print(f"\nStatus Code Summary:")
        for status, count in status_summary.most_common():
            percentage = (count / total_requests) * 100
            print(f"  {status}: {count} ({percentage:.1f}%)")
        
        # Rate limiting detection
        rate_limited_codes = [429, 503, 502, 504]
        rate_limited_count = sum(1 for r in results if isinstance(r['status_code'], int) and r['status_code'] in rate_limited_codes)
        
        if rate_limited_count > 0:
            print(f"\n⚠️  RATE LIMITING DETECTED!")
            print(f"   {rate_limited_count} requests were rate limited ({(rate_limited_count/total_requests)*100:.1f}%)")
        else:
            print(f"\n✅ No obvious rate limiting detected")
        
        # Response time stats (for successful requests)
        response_times = [r['response_time'] for r in results if isinstance(r['response_time'], (int, float)) and r['response_time'] > 0]
        
        if response_times:
            print(f"\nResponse Time Statistics:")
            print(f"  Average: {sum(response_times)/len(response_times):.3f}s")
            print(f"  Min: {min(response_times):.3f}s")
            print(f"  Max: {max(response_times):.3f}s")
        
        # Show sample of results
        print("\nSample Results (first 10):")
        sample_data = []
        for r in results[:10]:
            sample_data.append([
                r['request_num'],
                r['status_code'],
                f"{r['response_time']:.3f}s" if isinstance(r['response_time'], (int, float)) else "N/A",
                time.strftime('%H:%M:%S', time.localtime(r['timestamp']))
            ])
        
        print(tabulate(sample_data, 
                      headers=['Request #', 'Status Code', 'Response Time', 'Timestamp'],
                      tablefmt='grid'))
    
    def run(self):
        """Main application loop"""
        self.print_banner()
        
        self.show_menu()
        choice = self.get_user_choice()
        
        if choice == 'a':
            self.setup_url_mode()
        else:
            self.setup_curl_mode()
        
        self.show_configuration()
        
        # Confirm before proceeding
        confirm = input("Proceed with the test? (y/n) [y]: ").lower().strip()
        if confirm and confirm != 'y':
            print("Test cancelled.")
            return
        
        total_requests, max_workers, timeout = self.get_test_parameters()
        
        self.run_test(total_requests, max_workers, timeout)


def main():
    """Main function"""
    try:
        tester = RateLimitTester()
        tester.run()
    except KeyboardInterrupt:
        print("\n\n❌ Test interrupted by user.")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")


if __name__ == "__main__":
    main()
