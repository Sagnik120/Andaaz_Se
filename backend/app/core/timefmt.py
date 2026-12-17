def mmss(seconds: float) -> str:
    """Format seconds as m:ss (e.g. 78.4 -> '1:18')."""
    s = max(0, int(round(seconds)))
    return f"{s // 60}:{s % 60:02d}"
