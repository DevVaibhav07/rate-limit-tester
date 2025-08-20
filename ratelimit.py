import concurrent.futures
import requests
import time
from collections import Counter
from datetime import datetime
import threading
from tabulate import tabulate

# Endpoint and headers from your curl
url = "https://test.travel.us1.juspay.io/ardra/user_bulkUpload"
headers = {
    "accept": "*/*",
    "accept-language": "en-US,en;q=0.9",
    "origin": "https://test.travel.us1.juspay.io",
    "priority": "u=1, i",
    "referer": "https://test.travel.us1.juspay.io/usermanagement",
    "sec-ch-ua": '"Not;A=Brand";v="99", "Google Chrome";v="139", "Chromium";v="139"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"macOS"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
    "x-jusbiz-module": "common",
    "Cookie": "hubspotutk=264b375e439dd844dc8f1859fee6ca10; didomi_dcs=CGX6kOmdNYyeq9PrwmUBRA0FEM8i0FEM8iwAEEAACAABAAAgAAAA; _ga=GA1.1.1006881568.1751981991; _fbp=fb.1.1751981992166.177392510610682508; _gcl_au=1.1.535966059.1751981994; __hssrc=1; _ga_84V8CCD9YV=GS2.1.s1755113948$o9$g0$t1755113949$j60$l0$h0; __hstc=245254554.264b375e439dd844dc8f1859fee6ca10.1749826329996.1754130212600.1755113950389.11; x-session-id=43e09333ea34462e95cc3428fc6f7e49; mp_3d2eedd5c29531ec8c248d95e0e75fab_mixpanel=%7B%22distinct_id%22%3A%20%221985fba533e3d-0e5cacc63421fd-17525636-1d73c0-1985fba533fa5a%22%2C%22%24device_id%22%3A%20%221985fba533e3d-0e5cacc63421fd-17525636-1d73c0-1985fba533fa5a%22%2C%22%24initial_referrer%22%3A%20%22%24direct%22%2C%22%24initial_referring_domain%22%3A%20%22%24direct%22%7D"
}

# File and form fields
file_path = "/Users/vaibhav.kubade/Desktop/JB_Users_2025-08-14T12_47_22Z.xlsx"  # Updated to actual file path
form_data = {
    "filename": 'JB_Users_2025-08-14T12_47_22Z.xlsx'
}

# Test config
TOTAL_REQUESTS = 4000  # Increased from 3200 to 4000
MAX_WORKERS = 300  # High concurrency to push limits

# Global list to store request details
request_details = []
lock = threading.Lock()
rate_limit_counter = 0

def send_request(request_id):
    start_time = datetime.now()
    start_timestamp = start_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    
    try:
        with open(file_path, "rb") as f:
            files = {"records": f}
            response = requests.post(url, headers=headers, data=form_data, files=files, timeout=10)
        
        end_time = datetime.now()
        end_timestamp = end_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        duration = (end_time - start_time).total_seconds()
        status_code = response.status_code
        
        # Store request details
        with lock:
            global rate_limit_counter
            if status_code == 429:
                rate_limit_counter += 1
                rate_limit_value = rate_limit_counter
            else:
                rate_limit_value = 0  # Not rate limited
            
            request_details.append({
                'Endpoint': url.split('/')[-1],  # Extract endpoint name
                'Time_Started': start_timestamp,
                'Time_Ended': end_timestamp,
                'Status_Code': f"{status_code} ({duration:.3f}s)",
                'Rate_Limited': rate_limit_value
            })
        
        return status_code
    except Exception as e:
        end_time = datetime.now()
        end_timestamp = end_time.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        duration = (end_time - start_time).total_seconds()
        
        # Store error details
        with lock:
            request_details.append({
                'Endpoint': url.split('/')[-1],
                'Time_Started': start_timestamp,
                'Time_Ended': end_timestamp,
                'Status_Code': f"Exception ({duration:.3f}s)",
                'Rate_Limited': 'Error'
            })
        
        return str(e)

def main():
    print(f"Starting rate limit test with {TOTAL_REQUESTS} requests using {MAX_WORKERS} workers...")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    overall_start_time = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        results = list(executor.map(send_request, range(TOTAL_REQUESTS)))
    overall_end_time = time.time()

    # Display summary
    print(f"\n{'='*80}")
    print(f"TEST SUMMARY")
    print(f"{'='*80}")
    print(f"Total Requests: {TOTAL_REQUESTS}")
    print(f"Total Duration: {overall_end_time - overall_start_time:.2f} seconds")
    print(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Status Code Summary: {Counter(results)}")
    
    # Display detailed table
    print(f"\n{'='*80}")
    print(f"DETAILED REQUEST TRACKING TABLE")
    print(f"{'='*80}")
    
    if request_details:
        print(tabulate(request_details, headers="keys", tablefmt="grid", stralign="left"))
        
        # Count rate limited requests
        rate_limited_count = len([r for r in request_details if isinstance(r['Rate_Limited'], int) and r['Rate_Limited'] > 0])
        error_count = len([r for r in request_details if r['Rate_Limited'] == 'Error'])
        success_count = len([r for r in request_details if r['Rate_Limited'] == 0])
        
        print(f"\n{'='*80}")
        print(f"RATE LIMIT STATISTICS")
        print(f"{'='*80}")
        print(f"Total Requests Sent: {len(request_details)}")
        print(f"Successful Requests: {success_count}")
        print(f"Rate Limited Requests (429): {rate_limited_count}")
        print(f"Error/Exception Requests: {error_count}")
        print(f"Rate Limit Percentage: {(rate_limited_count/len(request_details)*100):.2f}%")
    else:
        print("No request details recorded.")

if __name__ == "__main__":
    main()
