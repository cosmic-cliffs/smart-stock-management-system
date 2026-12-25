from ssms.inventory import safety_line, classify_tier, stock_alert, adjusted_safety_line

def test_report_safety_line_example():
    assert safety_line(2, 10, 1.2) == 24

def test_tier_mapping():
    assert classify_tier(3) == "BASICS"
    assert classify_tier(4) == "TRENDS"
    assert classify_tier(10) == "TESTS"

def test_alert_boundary():
    assert stock_alert(24, 24) == "ORDER NOW"
    assert stock_alert(25, 24) == "SAFE"

def test_adjustment():
    assert adjusted_safety_line(24, 1.5) == 36
