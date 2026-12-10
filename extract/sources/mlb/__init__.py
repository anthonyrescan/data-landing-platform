from extract.sources.mlb.loaders.schedule import ScheduleLoader
from extract.sources.mlb.loaders.teams import TeamsLoader

DATASETS = {
    "teams": lambda args: TeamsLoader(),
    "schedule": lambda args: ScheduleLoader(
        start_date=args.start_date, end_date=args.end_date, days_back=args.days_back
    ),
}
