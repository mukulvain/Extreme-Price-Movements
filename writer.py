import csv

import numpy as np


def write_header(filename, period=True):
    sides = ["Buy", "Ask"]
    liquidity = ["Demand", "Supply"]
    vars = ["Num", "Vol"]
    is_algo = ["HFT", "nHFT"]
    header_list = ["BestBid", "BestAsk", "Spread", "Midpoint"]
    for side in sides:
        for liq in liquidity:
            for var in vars:
                for algo in is_algo:
                    header_list.append(side + liq + var + algo)
    if period:
        header_list.append("period")
    header_list.append("date")
    header_list.append("symbol")
    with open(filename, mode="w", newline="") as file:
        csv.DictWriter(file, delimiter=",", fieldnames=header_list).writeheader()


def flatten(d):
    return [d["HFT"], d["nHFT"], d["HFT_vol"], d["nHFT_vol"]]


def write_line(stock, date, filename, period=-1):
    if bool(stock.buy_book.queue) and bool(stock.sell_book.queue):
        buy_demand = stock.buy_book.demand
        buy_supply = stock.buy_book.supply
        sell_demand = stock.sell_book.demand
        sell_supply = stock.sell_book.supply

        stock.buy_book.cumulate_liquidity()
        stock.sell_book.cumulate_liquidity()

        best_bid = stock.buy_book.fetch_price()
        best_ask = stock.sell_book.fetch_price()
        spread = best_ask - best_bid
        midpoint = (best_ask + best_bid) / 2
        if period == -1:
            element = []
        else:
            element = [period]

        row = (
            [best_bid, best_ask, spread, midpoint]
            + flatten(buy_demand)
            + flatten(buy_supply)
            + flatten(sell_demand)
            + flatten(sell_supply)
            + element
        )

        row = np.where(np.isinf(row), 0, row)
        row = row.astype(int)
        row = np.hstack((row, [date, stock.code]))
        with open(filename, mode="a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(row)