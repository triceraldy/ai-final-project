# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
from decimal import Decimal

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정, 제외행=None):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행번호, 행 in enumerate(행들, start=1):
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            if 제외행 is not None:
                제외행.append((행번호, 원값, "수치가 비어 있음"))
            continue

        try:
            텍스트 = 원값.strip()
            if 텍스트.endswith("분"):
                값 = int(텍스트[:-1].strip())
            elif 텍스트.endswith("시간"):
                분값 = Decimal(텍스트[:-2].strip()) * 60
                if 분값 != 분값.to_integral_value():
                    raise ValueError
                값 = int(분값)
            else:
                값 = int(텍스트)
        except (ValueError, ArithmeticError):
            버림["숫자가 아님"] += 1
            if 제외행 is not None:
                제외행.append((행번호, 원값, "숫자가 아님"))
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            if 제외행 is not None:
                제외행.append((행번호, 원값, "범위 밖"))
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def _분류별_집계(남김):
    통계 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 통계:
            통계[분류] = {"합계": 0, "건수": 0, "최댓값": 값}
        통계[분류]["합계"] += 값
        통계[분류]["건수"] += 1
        if 값 > 통계[분류]["최댓값"]:
            통계[분류]["최댓값"] = 값
    return 통계


def _분류별_출력(통계, 제목, 항목, 단위):
    print()
    print(제목)
    for 분류 in sorted(통계, key=lambda k: -통계[k][항목]):
        print(
            "  %-12s %10s %s"
            % (분류, format(통계[분류][항목], ","), 단위)
        )

   

def 그래프_저장하기(통계, 단위, 경로="결과.png"):
    """분류별 합계를 막대그래프로 PNG 파일에 저장한다."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.family"] = "Malgun Gothic"
    plt.rcParams["axes.unicode_minus"] = False

    분류들 = sorted(통계, key=lambda k: -통계[k]["합계"])
    합계들 = [통계[분류]["합계"] for 분류 in 분류들]

    그림, 축 = plt.subplots()
    축.bar(분류들, 합계들)
    축.set_title("분류별 합계")
    축.set_xlabel("분류")
    축.set_ylabel("합계 (%s)" % 단위)
    그림.tight_layout()
    그림.savefig(경로)
    plt.close(그림)


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    통계 = _분류별_집계(남김)

    _분류별_출력(통계, "[분류별 합계]", "합계", 단위)
    _분류별_출력(통계, "[분류별 건수]", "건수", "건")
    _분류별_출력(통계, "[분류별 최댓값]", "최댓값", 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")

    그래프_저장하기(통계, 단위)


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    제외행 = []
    남김, 버림 = 정제(행들, 설정, 제외행)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    print("-" * 35)
    print("[정제 과정에서 제외된 행]")
    print("제외 행 수: %d" % len(제외행))
    if 제외행:
        for 행번호, 원값, 사유 in 제외행:
            print("  데이터 %d행: %r (%s)" % (행번호, 원값, 사유))
    else:
        print("  없음")


if __name__ == "__main__":
    main()
