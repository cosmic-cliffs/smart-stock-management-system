from ssms.trends import classify_trend, growth_rate, trend_multiplier

def test_spike():
    result = classify_trend(100, 160, 260)
    assert result.status == "SPIKE WARNING"

def test_fall():
    result = classify_trend(100, 60, 30)
    assert result.status == "FALL WARNING"

def test_zero_previous():
    assert growth_rate(0, 10) == 1.0

def test_multiplier():
    assert trend_multiplier("SPIKE WARNING", "rising") == 2.0
    assert trend_multiplier("FALL WARNING", "stable") == 0.7
