# main.py

from pybit.unified_trading import HTTP
import gspread
from gspread.utils import ValueInputOption

from config import config, PARAMETERS, GOOGLE_SHEET
from google_sheets import setup_sheet
from utils import get_filled_limit_orders, process_data
from uid import assign_uids
from pnl import calculate_pnl
from utils import get_templates
from log_module import log


def main():
    bybit_session = HTTP(api_key=config.api_key, api_secret=config.api_secret)
    orders = get_filled_limit_orders(bybit_session, PARAMETERS)
    data = process_data(config, orders)
    trades_with_uids = get_templates(data)
    uids = assign_uids(data)
    for i, uid in zip(data, uids):
        i.append(uid)
        trades_with_uids.append(i)

    values = calculate_pnl(trades_with_uids, 3)
    for i in values:
        log.info(i)

    sheet = setup_sheet(**GOOGLE_SHEET)
    range = 'A3:K'
    sheet.update(
        values=values,
        range_name=range, 
        value_input_option=ValueInputOption.user_entered
    )


if __name__ == '__main__':
    main()