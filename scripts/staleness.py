# -*- coding: utf-8 -*-
"""
수집 실패를 언제 '알림'으로 올릴지 정한다.

공공데이터포털(data.go.kr)은 GitHub 서버에서 몇 분~몇 시간씩 아예 응답하지 않는 때가 있다.
그때마다 job 을 실패로 끝내면 거의 매일 실패 메일이 와서 진짜 문제가 묻힌다.
그래서 마지막 성공이 STALE_DAYS(기본 7일) 안이면 경고만 남기고 정상 종료(0)하고,
그보다 오래 성공이 없을 때만 실패(1)로 끝내 GitHub 실패 알림이 가게 한다.
"""
import os, datetime as dt

KST = dt.timezone(dt.timedelta(hours=9))
STALE_DAYS = int(os.getenv("STALE_DAYS", "7"))


def now_kst():
    return dt.datetime.now(KST)


def exit_code_for_failure(what, last_success_iso, now=None):
    """실패했을 때의 종료 코드. 마지막 성공을 모르면 안전하게 실패(1)로 본다."""
    now = now or now_kst()
    if not last_success_iso:
        print(f"::error::{what} 수집 실패 — 마지막 성공 기록이 없어 실패로 알림")
        return 1
    try:
        last = dt.datetime.fromisoformat(last_success_iso)
    except ValueError:
        print(f"::error::{what} 수집 실패 — 마지막 성공 기록을 읽지 못함({last_success_iso})")
        return 1
    if last.tzinfo is None:
        last = last.replace(tzinfo=KST)
    age = now - last
    if age >= dt.timedelta(days=STALE_DAYS):
        print(f"::error::{what} {age.days}일째 갱신 실패(마지막 성공 {last_success_iso}) — {STALE_DAYS}일 기준 초과")
        return 1
    print(f"::warning::{what} 이번 회차 실패, 기존 데이터 유지(마지막 성공 {last_success_iso}, {age.days}일 전). "
          f"{STALE_DAYS}일 넘게 실패하면 알림")
    return 0
