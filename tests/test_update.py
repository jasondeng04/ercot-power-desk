"""V4 tests: src/ercot_desk/update.py (no network: fixtures copy ERCOT's formats)."""

import pandas as pd
import pytest

from ercot_desk import config
from ercot_desk.update import parse_dam_csv, parse_doc_list, update_store

DOC_LIST = {
    "ListDocsByRptTypeRes": {
        "DocumentList": [
            {"Document": {"DocID": "1293909989", "FriendlyName": "DAMSPNP4190_csv", "Extension": "zip",
                          "PublishDate": "2026-11-02T12:32:55-06:00", "ReportTypeID": "12331",
                          "ConstructedName": "cdr.00012331.0000000000000000.20261102.123256787.DAMSPNP4190_csv.zip"}},
            {"Document": {"DocID": "1293910163", "FriendlyName": "DAMSPNP4190_xml", "Extension": "zip",
                          "PublishDate": "2026-11-02T12:32:55-06:00", "ReportTypeID": "12331",
                          "ConstructedName": "cdr.00012331.0000000000000000.20261102.123256605.DAMSPNP4190_xml.zip"}},
            {"Document": {"DocID": "1293000001", "FriendlyName": "DAMSPNP4190_csv", "Extension": "zip",
                          "PublishDate": "2026-11-01T12:31:10-06:00", "ReportTypeID": "12331",
                          "ConstructedName": "cdr.00012331.0000000000000000.20261101.123110000.DAMSPNP4190_csv.zip"}},
        ]
    }
}


def daily_csv(date="11/03/2026", base=30.0) -> pd.DataFrame:
    """One day of the daily CSV, in the column names config.DAM_CSV_COLUMNS expects."""
    rows = []
    for h in range(1, 25):
        for j, point in enumerate(["HB_HOUSTON", "LZ_WEST", "SOME_PLANT_RN"]):
            rows.append({"DeliveryDate": date, "HourEnding": f"{h:02d}:00", "SettlementPoint": point,
                         "SettlementPointPrice": base + h + j, "DSTFlag": "N"})
    return pd.DataFrame(rows)


def test_parse_doc_list():
    docs = parse_doc_list(DOC_LIST)
    assert len(docs) == 2, "keep only the _csv files"
    assert {"doc_id", "friendly_name", "publish_time", "name"} <= set(docs.columns)
    assert docs["doc_id"].tolist() == ["1293909989", "1293000001"], "newest first"
    assert docs["publish_time"].dt.tz is not None


def test_parse_dam_csv():
    out = parse_dam_csv(daily_csv())
    assert list(out.columns) == config.STORE_COLUMNS
    assert set(out["point"]) == {"HB_HOUSTON", "LZ_WEST"}, "resource nodes are dropped"
    assert len(out) == 48 and pd.api.types.is_float_dtype(out["price"])


def test_update_store_appends_and_is_idempotent():
    day1, day2 = parse_dam_csv(daily_csv("11/03/2026")), parse_dam_csv(daily_csv("11/04/2026"))
    once = update_store(day1, day2)
    assert len(once) == 96
    twice = update_store(once, day2)
    pd.testing.assert_frame_equal(once, twice)


def test_update_store_keeps_corrected_prices():
    day1 = parse_dam_csv(daily_csv("11/03/2026", base=30.0))
    corrected = parse_dam_csv(daily_csv("11/03/2026", base=31.0))
    out = update_store(day1, corrected)
    assert len(out) == 48
    first = out[(out["point"] == "HB_HOUSTON") & (out["hour"] == 0)]["price"].iloc[0]
    assert first == pytest.approx(32.0), "the newer posting wins"
