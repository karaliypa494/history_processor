# utils.py

import gspread
from gspread.utils import ValueRenderOption, ValueInputOption

from log_module import log


def setup_sheet(streadsheet_title, worksheet_title, creds_file):
    gc = gspread.service_account(filename=creds_file)
    spreadsheet = gc.open(streadsheet_title)
    return spreadsheet.worksheet(worksheet_title)


def update_sheet(sheet, range, output, start_row):
    end_row = start_row + len(output)
    range = f'B{start_row}:C{end_row}'
    res = sheet.update(
        values=output,
        range_name=range, 
        value_input_option=ValueInputOption.user_entered
    )
    return res
