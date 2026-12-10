from datetime import date, timedelta

import pandas as pd

from extract.core.loader import Loader
from extract.sources.mlb.client import get_schedule


class ScheduleLoader(Loader):
    table_name = "games"

    def __init__(self, start_date: str | None = None, end_date: str | None = None, days_back: int = 7):
        self.end_date = end_date or date.today().isoformat()
        self.start_date = start_date or (date.today() - timedelta(days=days_back)).isoformat()

    def get_data(self) -> pd.DataFrame:
        games = get_schedule(self.start_date, self.end_date)
        return pd.json_normalize(games)
