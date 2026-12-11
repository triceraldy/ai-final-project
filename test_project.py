from pathlib import Path

import pytest

import config
from main import 읽기, 정제


@pytest.fixture
def 운동_설정():
    return config.DOMAINS["운동기록"]


def test_정상_값과_시간_단위를_분으로_환산한다(운동_설정):
    남김, 버림 = 정제(
        [
            {"날짜": "2026-03-03", "종목": "달리기", "시간": "68"},
            {"날짜": "2026-03-11", "종목": "수영", "시간": "1.7시간"},
        ],
        운동_설정,
    )
    assert 남김 == [
        ("2026-03-03", "달리기", 68),
        ("2026-03-11", "수영", 102),
    ]
    assert sum(버림.values()) == 0


def test_빈값과_비정상_값을_걸러낸다(운동_설정):
    남김, 버림 = 정제(
        [
            {"날짜": "2026-03-21", "종목": "달리기", "시간": ""},
            {"날짜": "2026-03-22", "종목": "달리기", "시간": "abc"},
        ],
        운동_설정,
    )
    assert 남김 == []
    assert sum(버림.values()) == 2


def test_최댓값_경계_값을_처리한다(운동_설정):
    남김, 버림 = 정제(
        [
            {"날짜": "2026-04-11", "종목": "요가", "시간": "300분"},
            {"날짜": "2026-04-12", "종목": "요가", "시간": "301"},
        ],
        운동_설정,
    )
    assert 남김 == [("2026-04-11", "요가", 300)]
    assert sum(버림.values()) == 1


def test_없는_파일_읽기_예외가_발생한다(tmp_path):
    with pytest.raises(FileNotFoundError):
        읽기(str(tmp_path / "없는.csv"))


def test_운동기록_csv_정제_일관성을_확인한다(운동_설정):
    파일 = Path(__file__).resolve().parent / 운동_설정["파일"]
    행들 = 읽기(str(파일))
    남김, 버림 = 정제(행들, 운동_설정)
    assert len(행들) > 0
    assert len(남김) + sum(버림.values()) == len(행들)