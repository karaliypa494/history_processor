class ConsistencyFixer:
    def __init__(self, data):
        self.data = data
        self.expected = {
            'sell': data[0][2] + 1,
            'buy': data[0][2] - 1
        }
        self.checked = data[:1]


    def _get_odd_info(self, side, idx):

        if side == 'Buy':
            difference = abs(self.expected['buy'] - idx)
            if idx < self.expected['buy']:
                return {'insert_buys': difference}
            if idx > self.expected['buy']:
                return {'insert_sells': difference}
            
        if side == 'Sell':
            difference = abs(self.expected['sell'] - idx)
            if idx > self.expected['sell']:
                return {'insert_sells': difference}
            if idx < self.expected['sell']:
                return {'insert_buys': difference}

        return None


    def _validate_trade(self, side, idx):
        if side == 'Buy' and idx == self.expected['buy']:
            return True
        if side == 'Sell' and idx == self.expected['sell']:
            return True
        return False


    def fix_consistency(self, grid):
        for trade in self.data[1:]:
            exec_side = 'Buy' if trade[3] > 0 else 'Sell'
            exec_idx = trade[2]
            ok = self._validate_trade(exec_side, exec_idx)
            if ok:
                self.checked.append(trade)
                self.expected['sell'] = trade[2] + 1
                self.expected['buy'] = trade[2] - 1
            else:
                tag = self._get_odd_info(exec_side, exec_idx)
                if 'insert_buys' in tag:
                    for count in range(tag['insert_buys']):
                        idx = self.expected['buy'] - count
                        buy_template = [f'{f'[fixed]':>21}', grid[idx], idx, 1e-99, 0, 0]
                        self.checked.append(buy_template)
                    self.checked.append(trade)
                    self.expected['sell'] = trade[2] + 1
                    self.expected['buy'] = trade[2] - 1
                    continue

                if 'insert_sells' in tag:
                    for count in range(tag['insert_sells']):
                        idx = self.expected['sell'] + count
                        buy_template = [f'{f'[fixed]':>21}', grid[idx], idx, -1e-99, 0, 0]
                        self.checked.append(buy_template)
                    self.checked.append(trade)
                    self.expected['sell'] = trade[2] + 1
                    self.expected['buy'] = trade[2] - 1

        return self.checked

