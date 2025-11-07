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


def categorise_order(stock, order):
    if order.is_buy:
        stock.buy_book.categorise(order)
    else:
        stock.sell_book.categorise(order)
