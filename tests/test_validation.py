# StartupIQ --- AI-powered startup success prediction with explainable intelligence.
# Copyright (C) 2026 PawanSimha
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import datetime

import pytest
from pydantic import ValidationError as PydanticError

from src.schemas import StartupFeatures


_VALID = {
    "funding_total_usd": 5_000_000,
    "funding_rounds": 4,
    "country_code": "USA",
    "category_list": "software|saas",
    "founded_at": "2015-03-01",
    "first_funding_at": "2016-01-15",
    "last_funding_at": "2021-06-30",
}


def test_valid_input():
    s = StartupFeatures.model_validate(_VALID)
    assert s.funding_total_usd == 5_000_000
    assert s.country_code == "USA"


def test_invalid_country():
    with pytest.raises(PydanticError) as exc:
        StartupFeatures.model_validate({**_VALID, "country_code": "INVALID"})
    err = str(exc.value)
    assert "country_code" in err
    assert len(err) > 0


def test_lowercase_country_accepts():
    s = StartupFeatures.model_validate({**_VALID, "country_code": "usa"})
    assert s.country_code == "USA"


def test_legacy_country_tan():
    s = StartupFeatures.model_validate({**_VALID, "country_code": "tan"})
    assert s.country_code == "TZA"


def test_negative_funding():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({**_VALID, "funding_total_usd": -1})


def test_excessive_funding():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({**_VALID, "funding_total_usd": 20_000_000_000})


def test_excessive_rounds():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({**_VALID, "funding_rounds": 25})


def test_empty_category():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({**_VALID, "category_list": ""})


def test_founded_in_future():
    far = str(datetime.date.today().year + 10) + "-01-01"
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({**_VALID, "founded_at": far})


def test_founded_too_early():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({**_VALID, "founded_at": "1800-01-01"})


def test_date_ordering_first_before_founded():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({
            **_VALID,
            "founded_at": "2020-01-01",
            "first_funding_at": "2019-01-01",
        })


def test_date_ordering_last_before_first():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({
            **_VALID,
            "first_funding_at": "2020-01-01",
            "last_funding_at": "2019-01-01",
        })


def test_bad_date_format():
    with pytest.raises(PydanticError):
        StartupFeatures.model_validate({**_VALID, "founded_at": "01-01-2020"})


def test_unknown_optionals_default_in_to_model_row():
    s = StartupFeatures.model_validate(_VALID)
    row = s.to_model_row()
    assert row.get("state_code", "") == "unknown"
    assert row.get("region", "") == "unknown"


def test_to_model_row_keeps_provided_optionals():
    s = StartupFeatures.model_validate({**_VALID, "state_code": "CA", "region": "us"})
    row = s.to_model_row()
    assert row["state_code"] == "CA"
    assert row["region"] == "us"
