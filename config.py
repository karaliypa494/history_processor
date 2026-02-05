# config.py

import os
from dotenv import load_dotenv
from dataclasses import dataclass, field
from utils import convert_into_ms


load_dotenv()

START_DATE = '2025-12-09'
END_DATE = '2026-01-18'

BYBIT = False

GOOGLE_SHEET = None if BYBIT else {
    'creds_file': 'creds.json',
    'streadsheet_title': '[lhjz grid trading history]: artemy_pagan-ltc_usdt 0.75%',
    'worksheet_title': '3',
    # 'start_row': 3
}


@dataclass
class lhjzConfig:
    base_currency: str
    quote_currency: str
    start_price: float
    grid_step_percent: float
    buy_value: float
    sell_value: float
    active_orders_count: int
    levels_count: int
    symbol: str = field(init=False)
    grid_step: float = field(init=False)
    api_key: str = os.getenv('api_key')
    api_secret: str = os.getenv('api_secret')
    
    def __post_init__(self):
        self.grid_step = self.grid_step_percent / 100
        self.symbol = f'{self.base_currency}{self.quote_currency}'
        # Перевірка наявності ключів
        if not self.api_key or not self.api_secret:
            import warnings
            warnings.warn("API keys not found in environment variables!")


config = lhjzConfig(
    base_currency='LTC',
    quote_currency='USDT',
    start_price=84.21,
    grid_step_percent=0.75,
    buy_value=5.05,
    sell_value=5.07,
    active_orders_count=2,
    levels_count=99
)


PARAMETERS = {
    'category': 'spot',
    'symbol': config.symbol,
    'orderType': 'Limit',
    'orderStatus': 'Filled',
    'startTime': convert_into_ms(START_DATE),
    'endTime': convert_into_ms(END_DATE),
    'limit': 100
}

