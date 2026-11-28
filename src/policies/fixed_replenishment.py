def fixed_replenishment(current_stock, threshold, order_quantity):

    if current_stock <= threshold:
        return order_quantity

    return 0