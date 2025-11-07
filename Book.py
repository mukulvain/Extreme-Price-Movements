from sortedcontainers import SortedDict

from reader import order_repository


class Book:
    def __init__(self, buy=True):
        self.buy = buy
        self.queue = SortedDict()
        self.orders = {}
        self.stop_loss_orders = {}
        self.demand = {"HFT": 0, "nHFT": 0, "HFT_vol": 0, "nHFT_vol": 0}
        self.demand_cum = {"HFT": 0, "nHFT": 0, "HFT_vol": 0, "nHFT_vol": 0}
        self.supply = {"HFT": 0, "nHFT": 0, "HFT_vol": 0, "nHFT_vol": 0}
        self.supply_cum = {"HFT": 0, "nHFT": 0, "HFT_vol": 0, "nHFT_vol": 0}

    # Fetches the best price of the queue
    def fetch_price(self):
        if self.buy:
            return self.queue.peekitem()[0]
        else:
            return self.queue.peekitem(0)[0]

    def add(self, order):
        # Adds order to stop loss queue
        if order.is_stop_loss:
            if order.order_number in self.stop_loss_orders:
                del self.stop_loss_orders[order.order_number]
                order.is_stop_loss = False

                self.categorise(order)
                if order.is_market_order:
                    del order_repository[order.order_number]
                else:
                    order_repository[order.order_number].is_stop_loss = False
                    self.add(order)
            else:
                self.stop_loss_orders[order.order_number] = order
        # Adds order to the queue
        else:
            self.categorise(order)
            self.orders[order.order_number] = order.limit_price
            if order.limit_price not in self.queue:
                self.queue[order.limit_price] = [order]
            else:
                self.queue[order.limit_price].append(order)

    def delete(self, order_number, is_stop_loss, volume=0):
        if is_stop_loss:
            del self.stop_loss_orders[order_number]
            del order_repository[order_number]

        # Removes order from queue
        elif order_number in self.orders:
            if not volume:
                self.categorise(order_repository[order_number], False)
            price = self.orders[order_number]
            for i in range(len(self.queue[price])):
                if self.queue[price][i].order_number == order_number:
                    if not volume or self.queue[price][i].volume_original == volume:
                        self.queue[price].pop(i)
                        del self.orders[order_number]
                        del order_repository[order_number]
                    else:
                        self.queue[price][i].volume_original -= volume
                    break
            if not len(self.queue[price]):
                del self.queue[price]

    def categorise(self, order, is_added=True):
        multiplier = 2 * is_added - 1
        volume = order.volume_original * multiplier
        num = multiplier

        if order.is_market_order or order.is_ioc:
            if order.client == 2 and order.algo:
                self.demand["HFT"] += num
                self.demand["HFT_vol"] += volume
            else:
                self.demand["nHFT"] += num
                self.demand["nHFT_vol"] += volume
        else:
            if order.client == 2 and order.algo:
                self.supply["HFT"] += num
                self.supply["HFT_vol"] += volume
            else:
                self.supply["nHFT"] += num
                self.supply["nHFT_vol"] += volume

    def cumulate_liquidity(self):
        self.demand_cum = {k: self.demand_cum[k] + v for k, v in self.demand.items()}
        self.demand = {k: 0 for k in self.demand}
        self.supply_cum = {k: self.supply_cum[k] + v for k, v in self.supply.items()}
        self.supply = {k: 0 for k in self.supply}
