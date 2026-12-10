import pandas as pd

from extract.core.loader import Loader
from extract.sources.mlb.client import get_teams


class TeamsLoader(Loader):
    table_name = "teams"

    def get_data(self) -> pd.DataFrame:
        return pd.json_normalize(get_teams())
