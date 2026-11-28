from src.policies.fixed_replenishment import fixed_replenishment
from src.policies.reorder_point import reorder_point_policy
from src.policies.forecast_based import forecast_based_policy


def test_fixed_replenishment_orders_below_threshold():
    assert fixed_replenishment(20, 50, 100) == 100


def test_fixed_replenishment_no_order_above_threshold():
    assert fixed_replenishment(80, 50, 100) == 0


def test_reorder_point_calculates_order_quantity():
    assert reorder_point_policy(20, 50, 150) == 130


def test_reorder_point_no_order_above_threshold():
    assert reorder_point_policy(80, 50, 150) == 0


def test_forecast_based_calculates_order_quantity():
    assert forecast_based_policy(100, 20, 5, 30) == 30


def test_forecast_based_no_order_when_stock_is_sufficient():
    assert forecast_based_policy(200, 20, 5, 30) == 0


def test_fixed_replenishment_at_threshold():
    assert fixed_replenishment(50, 50, 100) == 100


def test_reorder_point_at_threshold():
    assert reorder_point_policy(50, 50, 150) == 100


def test_reorder_point_stock_above_target():
    assert reorder_point_policy(200, 50, 150) == 0


def test_forecast_based_zero_stock():
    assert forecast_based_policy(0, 20, 5, 30) == 130