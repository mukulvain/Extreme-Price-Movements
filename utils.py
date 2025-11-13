def add_order(stock, order):
    if order.is_buy:
        stock.buy_book.add(order)
    else:
        stock.sell_book.add(order)


def delete_order(stock, order):
    if order.is_buy:
        stock.buy_book.delete(order.order_number, order.is_stop_loss)
    else:
        stock.sell_book.delete(order.order_number, order.is_stop_loss)


def categorise(stock, buy_order, sell_order, volume):
    buy_time = buy_order.order_time
    buy_is_HFT = buy_order.client == 2 and buy_order.algo

    sell_time = sell_order.order_time
    sell_is_HFT = sell_order.client == 2 and sell_order.algo

    seller_initiated = buy_time < sell_time

    stock.buy_book.categorise(volume, seller_initiated, buy_is_HFT)
    stock.sell_book.categorise(volume, seller_initiated, sell_is_HFT)
