import hmac
import hashlib
import time
import urllib.parse
import requests
import logging

class BinanceFuturesClient:
    """
    Direct REST API Client Wrapper for the Binance Futures Testnet (USDT-M).
    Handles authentication, signature generation, and secure communication.
    """
    def __init__(self, api_key: str, api_secret: str, base_url: str = "https://testnet.binancefuture.com"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        
        # Add required custom headers
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        
    def _generate_signature(self, query_string: str) -> str:
        """
        Generates HMAC-SHA256 signature required for Binance signed endpoints.
        """
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _get_server_time_offset(self) -> int:
        """
        Calculates client-server time offset to avoid timestamp synchronization errors.
        """
        url = f"{self.base_url}/fapi/v1/time"
        try:
            start_time = int(time.time() * 1000)
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            server_time = response.json().get("serverTime")
            end_time = int(time.time() * 1000)
            
            # Simple latency adjustment
            latency = (end_time - start_time) // 2
            offset = server_time - (start_time + latency)
            logging.debug("Binance server time sync: latency=%dms, offset=%dms", latency, offset)
            return offset
        except Exception as e:
            logging.warning("Could not sync server time, defaulting to 0 offset. Error: %s", str(e))
            return 0

    def post_signed(self, endpoint: str, params: dict) -> dict:
        """
        Sends a signed POST request (required for placing/canceling orders).
        """
        url = f"{self.base_url}{endpoint}"
        
        # Get synchronised timestamp
        offset = self._get_server_time_offset()
        timestamp = int(time.time() * 1000) + offset
        
        # Shallow copy and add timestamp
        payload = params.copy()
        payload["timestamp"] = timestamp
        payload["recvWindow"] = 6000  # 6 second tolerance window
        
        # Construct raw query string for signature
        query_string = urllib.parse.urlencode(payload)
        signature = self._generate_signature(query_string)
        
        # Concatenate signature to parameters
        payload["signature"] = signature
        
        logging.debug("Sending POST to %s with payload: %s", url, payload)
        
        try:
            # We send payload in the request body as form-encoded, as requested for POST order
            response = self.session.post(url, data=payload, timeout=15)
            
            logging.debug("HTTP Status: %d, Response Content: %s", response.status_code, response.text)
            
            # Check for HTTP Errors
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.HTTPError as http_err:
            # Attempt to parse detailed Binance error response code/msg
            try:
                err_data = response.json()
                msg = f"Binance API Error {err_data.get('code')}: {err_data.get('msg')}"
            except Exception:
                msg = f"HTTP Error {response.status_code}: {response.text}"
            
            logging.error("HTTP error during POST request: %s", msg)
            raise RuntimeError(msg)
            
        except requests.exceptions.RequestException as req_err:
            logging.error("Network/Connection failure: %s", str(req_err))
            raise RuntimeError(f"Network error: Unable to connect to Binance. Detail: {str(req_err)}")

    def get_signed(self, endpoint: str, params: dict) -> dict:
        """
        Sends a signed GET request (required for checking order status/account info).
        """
        url = f"{self.base_url}{endpoint}"
        
        offset = self._get_server_time_offset()
        timestamp = int(time.time() * 1000) + offset
        
        payload = params.copy()
        payload["timestamp"] = timestamp
        payload["recvWindow"] = 6000
        
        query_string = urllib.parse.urlencode(payload)
        signature = self._generate_signature(query_string)
        
        payload["signature"] = signature
        
        logging.debug("Sending GET to %s with params: %s", url, payload)
        
        try:
            response = self.session.get(url, params=payload, timeout=15)
            logging.debug("HTTP Status: %d, Response Content: %s", response.status_code, response.text)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as http_err:
            try:
                err_data = response.json()
                msg = f"Binance API Error {err_data.get('code')}: {err_data.get('msg')}"
            except Exception:
                msg = f"HTTP Error {response.status_code}: {response.text}"
            logging.error("HTTP error during GET request: %s", msg)
            raise RuntimeError(msg)
        except requests.exceptions.RequestException as req_err:
            logging.error("Network/Connection failure: %s", str(req_err))
            raise RuntimeError(f"Network error: Unable to connect to Binance. Detail: {str(req_err)}")
