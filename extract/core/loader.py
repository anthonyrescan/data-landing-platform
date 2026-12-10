import logging

import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


class Loader:
    """Base class for landing one dataset from any source into raw.<table_name>.

    Subclasses implement get_data() and set table_name. Loads are append-only
    (each row is tagged with _loaded_at) — the raw layer is a landing zone,
    not a current-state table. Deduplication and "latest wins" logic belong
    in dbt staging models, not here. This contract is identical regardless of
    which source package (extract/sources/<name>/) a loader lives in.
    """

    table_name: str
    schema = "raw"

    def get_data(self) -> pd.DataFrame:
        raise NotImplementedError

    def load(self, engine: Engine) -> None:
        df = self.get_data()
        if df.empty:
            logger.info("%s: no rows returned, skipping", self.table_name)
            return

        df["_loaded_at"] = pd.Timestamp.utcnow()

        with engine.begin() as conn:
            conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{self.schema}"'))
            df.to_sql(
                self.table_name,
                conn,
                schema=self.schema,
                if_exists="append",
                index=False,
            )

        logger.info("%s: loaded %d rows", self.table_name, len(df))
