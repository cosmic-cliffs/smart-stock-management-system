from datetime import date
from ssms.festivals import festival_order_quantity, festival_status
from ssms.analytics import dead_stock_phase, stock_health_score

def test_festival_minimum():
    assert festival_order_quantity(4, 2.0) == 15

def test_festival_status():
    assert festival_status(20) == "ORDER NOW"
    assert festival_status(35) == "PREPARE SOON"
    assert festival_status(60) == "MONITOR"

def test_dead_stock_phase():
    assert dead_stock_phase(45, 1) == "Phase 1 — Watch"
    assert dead_stock_phase(100, 1) == "Phase 2 — Promotion"
    assert dead_stock_phase(130, 5) == "Phase 3 — Clearance"

def test_stock_health():
    assert stock_health_score(2, 10) == 20
