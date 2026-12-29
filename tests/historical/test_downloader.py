from datetime import date
from io import BytesIO
from unittest.mock import Mock
from zipfile import ZipFile

import pandas as pd
import pytest

from lyft_bikes import read_historical_trips
from lyft_bikes.historical.downloader import DivvyDownloader
from lyft_bikes.live import BadRequest

MONTH = date(2021, 1, 1)


@pytest.fixture
def archive():
    buffer = BytesIO()
    with ZipFile(buffer, "w") as stream:
        stream.writestr("README.txt", "Not the trip data")
        stream.writestr(
            "202101-divvy-tripdata.csv",
            "ride_id,started_at\n001,2021-01-01\n002,2021-01-02\n",
        )
    return buffer.getvalue()


def test_download_returns_archive_without_parsing(archive):
    client = Mock()
    client.get.return_value.content = archive
    reader = Mock()
    downloader = DivvyDownloader(client, read_csv=reader)

    assert downloader.download(MONTH) == archive
    client.get.assert_called_once_with(downloader.url(MONTH))
    reader.assert_not_called()


def test_default_reader(archive):
    client = Mock()
    client.get.return_value.content = archive

    trips = DivvyDownloader(client).read(MONTH)

    assert trips["ride_id"].tolist() == [1, 2]


def test_custom_reader_receives_csv_before_date_filtering(archive, monkeypatch):
    get = Mock()
    get.return_value.content = archive
    monkeypatch.setattr("requests.get", get)
    reader = Mock(
        side_effect=lambda source: pd.read_csv(source, dtype={"ride_id": str})
    )

    trips = read_historical_trips(
        "2021-01-02", "Chicago", "2021-01-02", read_csv=reader
    )

    assert trips["ride_id"].tolist() == ["002"]
    reader.assert_called_once()
    assert reader.call_args.args[0].closed


def test_bad_response_does_not_call_reader():
    client = Mock()
    client.get.return_value.ok = False
    reader = Mock()
    with pytest.raises(BadRequest):
        DivvyDownloader(client, read_csv=reader).read(MONTH)
    reader.assert_not_called()


def test_reader_error_closes_csv(archive):
    client = Mock()
    client.get.return_value.content = archive
    reader = Mock(side_effect=ValueError("invalid column"))
    with pytest.raises(ValueError, match="invalid column"):
        DivvyDownloader(client, read_csv=reader).read(MONTH)
    assert reader.call_args.args[0].closed
