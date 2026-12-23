class CovidStats:
    """Calculations on the Covid table."""

    def __init__(self, df):
        self.df = df.copy()          # a copy, so the original table is not changed

    def death_rate(self):
        """Deaths as a percentage of all cases."""
        cases = self.df["cases"].sum()
        if cases == 0:
            return 0.0               # avoids dividing by zero
        return round(self.df["deaths"].sum() / cases * 100, 2)

    def worst_death_rates(self, n=10):
        """The n countries with the highest death rate."""
        cases = self.df["cases"].where(self.df["cases"] > 0)   # 0 becomes empty
        self.df["death_rate"] = (self.df["deaths"] / cases * 100).round(2)
        return self.df.nlargest(n, "death_rate")[["country", "death_rate"]]