def reorder_point_policy(current_stock, reorder_point, target_stock):

    if current_stock <= reorder_point:
        return max(0, target_stock - current_stock)

    return 0