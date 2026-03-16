"""
Binance Futures Testnet API Client.
Handles authentication, request signing, and API communication.
"""

import os
import hmac
import hashlib
import time
from typing import Dict, Any, Optional
from urllib.parse import urlencode
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .logging_config import logger


class BinanceFuturesClient:
    """
    Binance Futures Testnet API Client.

    Handles:
    - API authentication with HMAC SHA256 signature
    - Request retries and error handling
    - Rate limiting awareness
    - Testnet endpoint configuration
    """

    TESTNET_BASE_URL = "https://testnet.binancefuture.com"

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        """
        Initialize the client.

        Args:
            api_key: Binance API key (or from BINANCE_API_KEY env var)
            api_secret: Binance API secret (or from BINANCE_API_SECRET env var)
            base_url: Override base URL (default: testnet)
        """
        self.api_key = api_key or os.getenv('BINANCE_API_KEY')
        self.api_secret = api_secret or os.getenv('BINANCE_API_SECRET')
        self.base_url = base_url or self.TESTNET_BASE_URL

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials required. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET environment variables or pass to constructor."
            )

        # Setup session with retries
        self.session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)

        logger.info(f"BinanceFuturesClient initialized for {self.base_url}")

    def _generate_signature(self, query_string: str) -> str:
        """Generate HMAC SHA256 signature for request."""
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _get_timestamp(self) -> int:
        """Get current server timestamp or local timestamp."""
        return int(time.time() * 1000)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API.

        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint path
            params: Query parameters
            signed: Whether to sign the request

        Returns:
            JSON response as dictionary

        Raises:
            requests.RequestException: On API errors
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        # Add timestamp for signed requests
        if signed:
            params['timestamp'] = self._get_timestamp()
            query_string = urlencode(params)
            params['signature'] = self._generate_signature(query_string)

        headers = {
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        logger.debug(f"API Request: {method} {endpoint} | Params: {params}")

        try:
            if method.upper() == 'GET':
                response = self.session.get(url, params=params, headers=headers, timeout=10)
            elif method.upper() == 'POST':
                response = self.session.post(url, data=params, headers=headers, timeout=10)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, params=params, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status()
            result = response.json()

            logger.debug(f"API Response: {result}")
            return result

        except requests.exceptions.HTTPError as e:
            error_data = e.response.json() if e.response.text else {}
            error_msg = error_data.get('msg', str(e))
            error_code = error_data.get('code', 'unknown')
            logger.error(f"API HTTP Error {error_code}: {error_msg}")
            raise requests.exceptions.HTTPError(
                f"Binance API Error ({error_code}): {error_msg}",
                response=e.response
            )
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error: {str(e)}")
            raise

    def get_account_info(self) -> Dict[str, Any]:
        """Get futures account information."""
        return self._request('GET', '/fapi/v2/account', signed=True)

    def get_exchange_info(self) -> Dict[str, Any]:
        """Get exchange information including trading rules."""
        return self._request('GET', '/fapi/v1/exchangeInfo')

    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get specific symbol information."""
        info = self.get_exchange_info()
        for s in info.get('symbols', []):
            if s['symbol'] == symbol:
                return s
        return None

    def test_connectivity(self) -> bool:
        """Test API connectivity."""
        try:
            result = self._request('GET', '/fapi/v1/ping')
            return result == {}
        except Exception as e:
            logger.error(f"Connectivity test failed: {e}")
            return False
