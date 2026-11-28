def forecast_based_policy(current_stock, forecast_daily_demand, lead_time, safety_stock):

    target_stock = (forecast_daily_demand * lead_time) + safety_stock

    order_quantity = max(0, target_stock - current_stock)

    return round(order_quantity)