# 🚀 Interactive Rate Limit Tester

A comprehensive Python tool for testing API rate limits with an interactive interface supporting both simple URL input and cURL command parsing.

## ✨ Features

### 🎯 **Dual Input Methods**
- **URL Mode**: Simple URL input with optional headers and body data
- **cURL Mode**: Parse complete cURL commands automatically

### 🛠️ **Comprehensive Testing**
- Concurrent request testing with configurable workers
- Real-time progress tracking
- Detailed response time statistics
- Automatic rate limiting detection
- Support for all HTTP methods (GET, POST, PUT, DELETE)
- Authentication support
- Custom headers and request bodies

### 📊 **Advanced Reporting**
- Status code distribution with percentages
- Response time statistics (min, max, average)
- Rate limiting detection (429, 503, 502, 504 codes)
- Formatted result tables
- Security-conscious output (masks sensitive headers)

## 🚀 Quick Start

### Prerequisites

```bash
pip install requests tabulate
```

### Basic Usage

```bash
python3 rate_limit_tester.py
```

The tool will present an interactive menu:
```
======================================================================
🚀 INTERACTIVE RATE LIMIT TESTER
======================================================================

Please select an option:
a. URL - Enter a simple URL with optional headers
b. cURL - Parse a complete cURL command

Enter your choice (a/b):
```

## 📖 Usage Examples

### URL Mode Example
```
Choice: a

📝 URL MODE
Enter the URL: https://api.example.com/users
Enter HTTP method (GET/POST/PUT/DELETE) [GET]: GET
Enter headers (format: 'Key: Value', press Enter twice to finish):
Header: Authorization: Bearer your-token
Header: Content-Type: application/json
Header: 

Total number of requests [1000]: 500
Number of concurrent workers [50]: 25
Request timeout in seconds [10]: 15
```

### cURL Mode Example
```
Choice: b

🔧 cURL MODE
Paste your cURL command: curl -X POST https://api.example.com/data \
  -H "Authorization: Bearer your-token" \
  -H "Content-Type: application/json" \
  -d '{"key": "value"}'
```

## 📊 Sample Output

```
================================================================================
TEST SUMMARY
================================================================================
Total Requests: 1000
Total Duration: 26.51 seconds
Requests per second: 37.72
Test completed at: 2025-08-20 20:56:58

Status Code Summary:
  200: 950 (95.0%)
  429: 50 (5.0%)

⚠️  RATE LIMITING DETECTED!
   50 requests were rate limited (5.0%)

Response Time Statistics:
  Average: 0.222s
  Min: 0.175s
  Max: 1.336s
```

## 🔧 Configuration Options

### Test Parameters
- **Total Requests**: Number of requests to send (default: 1000)
- **Concurrent Workers**: Number of parallel threads (default: 50)
- **Request Timeout**: Timeout for individual requests (default: 10s)

### Supported HTTP Methods
- GET
- POST
- PUT
- DELETE

### Request Body Formats
- JSON data
- Form data (application/x-www-form-urlencoded)
- Raw data

## 🛡️ Security Features

- Automatic masking of sensitive headers (auth, token, key, secret)
- Secure environment variable recommendations
- No plain-text credential logging

## 📁 Project Structure

```
ratelimit/
├── rate_limit_tester.py    # Interactive rate limit tester
├── ratelimit.py           # Original rate limit testing script
└── README.md              # This file
```

## 🚀 Advanced Features

### Rate Limiting Detection
Automatically detects and reports rate limiting based on:
- HTTP 429 (Too Many Requests)
- HTTP 503 (Service Unavailable)
- HTTP 502 (Bad Gateway)
- HTTP 504 (Gateway Timeout)

### cURL Command Parsing
Supports parsing of complex cURL commands including:
- HTTP methods (`-X`, `--request`)
- Headers (`-H`, `--header`)
- Request data (`-d`, `--data`, `--data-raw`, `--data-binary`)
- Authentication (`-u`, `--user`)
- URL extraction

## 📈 Use Cases

- **API Rate Limit Testing**: Determine rate limits for APIs
- **Load Testing**: Test application performance under load
- **Endpoint Validation**: Verify API endpoints respond correctly
- **Authentication Testing**: Test authenticated endpoints
- **Performance Monitoring**: Monitor response times and success rates

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve the tool.

## 📝 License

This project is open source and available under the MIT License.

## 🔗 Links

- [Python Requests Documentation](https://requests.readthedocs.io/)
- [Concurrent Futures Documentation](https://docs.python.org/3/library/concurrent.futures.html)
