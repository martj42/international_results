import csv
import datetime
import pathlib
import zipfile

HEADERS = {
    "results.csv": "date,home_team,away_team,home_score,away_score,tournament,city,country,neutral",
    "goalscorers.csv": "date,home_team,away_team,team,scorer,minute,own_goal,penalty,assist",
    "shootouts.csv": "date,home_team,away_team,winner,first_shooter",
    "former_names.csv": "current,former,start_date,end_date",
    "squads.csv": "match_date,home_team,away_team,team,player_name,shirt_no,position,starter,captain",
}


def validate(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    with path.open(encoding="utf-8", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        header = next(rows, [])
        if header != HEADERS[path.name].split(","):
            raise ValueError(f"Unexpected header in {path}")
        count = 0
        latest = datetime.date.min
        for count, row in enumerate(rows, 1):
            if len(row) != len(header) or not all(row[:3]):
                raise ValueError(f"Bad row in {path} at line {rows.line_num}")
            for key, value in zip(header, row):
                if key.endswith("date"):
                    latest = max(latest, datetime.date.fromisoformat(value))
            if path.name == "results.csv":
                scores = row[3:5]
                if scores != ["NA", "NA"] and not all(s.isdecimal() for s in scores):
                    raise ValueError(f"Invalid scores at line {rows.line_num}")
                if row[8] not in ("TRUE", "FALSE"):
                    raise ValueError(f"Invalid neutral flag at line {rows.line_num}")
        if not count:
            raise ValueError(f"Empty dataset: {path}")
        return count, latest


if __name__ == "__main__":
    with zipfile.ZipFile("results.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for name in HEADERS:
            count, latest = validate(pathlib.Path(name))
            if name == "results.csv":
                pathlib.Path("release-notes.txt").write_text(
                    f"{count} matches through {latest}.\n"
                )
            archive.write(name)
