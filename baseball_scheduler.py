from datetime import datetime, timedelta, date
import itertools
import calendar
import random
import hashlib

### 입력 및 올스타 날짜 관련 함수
def get_user_input():
    print("리그 구조를 선택하세요:")
    print("1. 단일 디비전")
    print("2. 2디비전")
    structure_choice = int(input("선택 (1 또는 2): "))
    
    if structure_choice == 1:
        num_teams = int(input("팀 수를 입력하세요 (예: 10): "))
        structure = [num_teams]
    else:
        div1_teams = int(input("디비전 1 팀 수를 입력하세요 (예: 5): "))
        div2_teams = int(input("디비전 2 팀 수를 입력하세요 (예: 5): "))
        num_teams = div1_teams + div2_teams
        structure = [div1_teams, div2_teams]
    
    opening_date_str = input("개막일을 입력하세요 (YYYY-MM-DD 형식): ")
    games_between_teams = int(input("각 팀 간 총 경기 수 (예: 16): "))
    allstar_week_n = int(input("올스타 주간은 7월 몇 번째 주인가요? (예: 2): "))
    opening_date = datetime.strptime(opening_date_str, "%Y-%m-%d").date()
    return num_teams, opening_date, games_between_teams, allstar_week_n, structure

def get_ootp_header_input():
    schedule_type = input("OOTP 스케줄 type을 입력하세요 (예: CUSTOM): ").strip()
    inter_league = "0"  # 단일리그는 인터리그 없음
    balanced_games = input("균형 일정 여부? (1=사용, 0=비사용): ").strip()
    return schedule_type, inter_league, balanced_games

def get_allstar_dates(year, week_num):
    # 7월의 모든 금요일을 찾고, 그 다음 토/일이 모두 7월인 경우 선택
    july_dates = []
    for day in range(1, 32):
        try:
            d = date(year, 7, day)
            july_dates.append(d)
        except ValueError:
            break
    
    valid_triples = []
    for fri in july_dates:
        if fri.weekday() != 4:  # 금요일이 아닌 경우 건너뜀
            continue
        sat = fri + timedelta(days=1)
        sun = fri + timedelta(days=2)
        if sat.month == 7 and sun.month == 7:
            valid_triples.append( (fri, sat, sun) )
    
    if week_num > len(valid_triples):
        raise ValueError(f"7월에는 {len(valid_triples)}개의 올스타 주간이 있습니다. {week_num}번째 주간은 존재하지 않습니다.")
    
    return valid_triples[week_num - 1]



### 시리즈 생성: 주어진 경기수를 2연전, 3연전 등으로 분할
def generate_series(total_games):
    result = []
    while total_games > 0:
        if total_games == 2:
            result.append(2)
            total_games -= 2
        elif total_games == 4:
            result.extend([2, 2])
            total_games -= 4
        else:
            result.append(3)
            total_games -= 3
    return result

### 올스타 및 월요일 등 휴식일을 제외한 사용 가능한 날짜 리스트 생성
def get_available_dates(opening_date, allstar_fri, allstar_sat, allstar_sun, count=500):
    excluded = {allstar_fri, allstar_sat, allstar_sun}
    dates = []
    i = 0
    while len(dates) < count:
        d = opening_date + timedelta(days=i)
        if d.weekday() != 0 and d not in excluded:
            dates.append(d)
        i += 1
    return dates


### 시리즈 시작 요일 조건: 2연전은 수/토, 3연전은 화/금
def is_valid_series_start(series_length, start_date):
    weekday = start_date.weekday()
    if series_length == 2:
        return weekday in (1, 3, 5)  # 화, 목, 토
    elif series_length == 3:
        return weekday in (1, 4)     # 화, 금 (그대로 유지)
    return False

def generate_schedule(num_teams, opening_date, games_between_teams, allstar_week_n, available_dates):
    year = opening_date.year
    allstar_fri, allstar_sat, allstar_sun = get_allstar_dates(year, allstar_week_n)
    teams = list(range(num_teams))
    pairings = list(itertools.combinations(teams, 2))
    all_series = []

    for home, away in pairings:
        home_games = games_between_teams // 2
        away_games = games_between_teams - home_games
        for l in generate_series(home_games):
            all_series.append({'home': home, 'away': away, 'length': l})
        for l in generate_series(away_games):
            all_series.append({'home': away, 'away': home, 'length': l})

    random.shuffle(all_series)
    
    # 홀수 팀인지 확인 (홀수 팀은 한 팀이 부전승으로 끝날 수 있음)
    is_odd_teams = num_teams % 2 == 1
    
    def get_recent_series_teams(schedule, current_date, days_back=7):
        """최근 N일 내에 같은 두 팀의 시리즈가 있었는지 확인"""
        recent_teams = set()
        for check_date in schedule:
            if (current_date - check_date).days <= days_back and (current_date - check_date).days > 0:
                for home, away in schedule[check_date]:
                    if home != '올스타' and away != '올스타':
                        recent_teams.add((min(home, away), max(home, away)))
        return recent_teams

    # 개막전 2연전 배정
    opening_2games = []
    used_teams = set()
    for s in all_series:
        if s['length'] == 2 and s['home'] not in used_teams and s['away'] not in used_teams:
            opening_2games.append(s)
            used_teams.update([s['home'], s['away']])
    for s in opening_2games:
        all_series.remove(s)

    # 종료 시리즈 미리 선정 (홀수 팀이 아닌 경우)
    closing_series = []
    if not is_odd_teams:
        print(f"🔧 종료 시리즈를 미리 선정합니다...")
        used_teams = set()
        for s in all_series:
            if s['home'] not in used_teams and s['away'] not in used_teams:
                closing_series.append(s)
                used_teams.update([s['home'], s['away']])
                if len(used_teams) == num_teams:
                    break
        for s in closing_series:
            all_series.remove(s)
        print(f"   ✅ 종료 시리즈 {len(closing_series)}개 선정 완료")

    schedule = {}
    team_busy = {t: set() for t in teams}

    # 개막전 배정
    for s in opening_2games:
        for offset in range(s['length']):
            date_ = available_dates[offset]
            schedule.setdefault(date_, []).append((s['home'], s['away']))
            team_busy[s['home']].add(date_)
            team_busy[s['away']].add(date_)

    start_idx = 2  # 개막전 이후부터 시작

    # 시리즈 분리
    three_game_series = [s for s in all_series if s['length'] == 3]
    two_game_series = [s for s in all_series if s['length'] == 2]

    # ⚾ 1단계: 3연전 먼저 배정
    for idx in range(start_idx, len(available_dates)):
        real_date = available_dates[idx]
        placed_today = []
        used_teams = set()

        for s in three_game_series[:]:
            if not is_valid_series_start(s['length'], real_date):
                continue

            days_needed = [idx + i for i in range(s['length'])]
            if any(d >= len(available_dates) for d in days_needed):
                continue

            dates_needed = [available_dates[d] for d in days_needed]
            if any((dates_needed[i+1] - dates_needed[i]).days != 1 for i in range(len(dates_needed) - 1)):
                continue

            if any(date in team_busy[s['home']] or date in team_busy[s['away']] for date in dates_needed):
                continue

            if s['home'] in used_teams or s['away'] in used_teams:
                continue

            # 같은 두 팀의 연속 시리즈 방지 (최근 7일 내)
            recent_series_teams = get_recent_series_teams(schedule, real_date, days_back=7)
            current_team_pair = (min(s['home'], s['away']), max(s['home'], s['away']))
            if current_team_pair in recent_series_teams:
                continue

            # 홀수 팀이 아닌 경우, 마지막 날에 모든 팀이 경기를 가져야 함
            if not is_odd_teams:
                # 현재 배정하려는 시리즈가 마지막 날에 끝나는지 확인
                series_end_date = dates_needed[-1]
                # 마지막 날에 이미 경기가 있는 팀들 확인
                teams_on_last_day = set()
                if series_end_date in schedule:
                    for h, a in schedule[series_end_date]:
                        if h != '올스타' and a != '올스타':
                            teams_on_last_day.add(h)
                            teams_on_last_day.add(a)
                
                # 현재 시리즈의 팀들이 마지막 날에 경기를 가지면 다른 팀들이 마지막 날에 경기를 가질 수 없게 될 수 있음
                # 이를 방지하기 위해 마지막 날 근처에서는 더 신중하게 배정
                if len(teams_on_last_day) + 2 > num_teams:
                    # 마지막 날에 너무 많은 팀이 경기를 가지게 되면 건너뛰기
                    continue

            for d_ in dates_needed:
                schedule.setdefault(d_, []).append((s['home'], s['away']))
                team_busy[s['home']].add(d_)
                team_busy[s['away']].add(d_)

            used_teams.update([s['home'], s['away']])
            placed_today.append(s)

        for s in placed_today:
            three_game_series.remove(s)

        if not three_game_series:
            break  # 3연전 다 배정됐으면 중단

    # ⚾ 2단계: 2연전 배정
    for idx in range(start_idx, len(available_dates)):
        real_date = available_dates[idx]
        placed_today = []
        used_teams = set()

        for s in two_game_series[:]:
            if not is_valid_series_start(s['length'], real_date):
                continue

            days_needed = [idx + i for i in range(s['length'])]
            if any(d >= len(available_dates) for d in days_needed):
                continue

            dates_needed = [available_dates[d] for d in days_needed]
            if any((dates_needed[i+1] - dates_needed[i]).days != 1 for i in range(len(dates_needed) - 1)):
                continue

            if any(date in team_busy[s['home']] or date in team_busy[s['away']] for date in dates_needed):
                continue

            if s['home'] in used_teams or s['away'] in used_teams:
                continue

            # 같은 두 팀의 연속 시리즈 방지 (최근 7일 내)
            recent_series_teams = get_recent_series_teams(schedule, real_date, days_back=7)
            current_team_pair = (min(s['home'], s['away']), max(s['home'], s['away']))
            if current_team_pair in recent_series_teams:
                continue

            # 홀수 팀이 아닌 경우, 마지막 날에 모든 팀이 경기를 가져야 함
            if not is_odd_teams:
                # 현재 배정하려는 시리즈가 마지막 날에 끝나는지 확인
                series_end_date = dates_needed[-1]
                # 마지막 날에 이미 경기가 있는 팀들 확인
                teams_on_last_day = set()
                if series_end_date in schedule:
                    for h, a in schedule[series_end_date]:
                        if h != '올스타' and a != '올스타':
                            teams_on_last_day.add(h)
                            teams_on_last_day.add(a)
                
                # 현재 시리즈의 팀들이 마지막 날에 경기를 가지면 다른 팀들이 마지막 날에 경기를 가질 수 없게 될 수 있음
                # 이를 방지하기 위해 마지막 날 근처에서는 더 신중하게 배정
                if len(teams_on_last_day) + 2 > num_teams:
                    # 마지막 날에 너무 많은 팀이 경기를 가지게 되면 건너뛰기
                    continue

            for d_ in dates_needed:
                schedule.setdefault(d_, []).append((s['home'], s['away']))
                team_busy[s['home']].add(d_)
                team_busy[s['away']].add(d_)

            used_teams.update([s['home'], s['away']])
            placed_today.append(s)

        for s in placed_today:
            two_game_series.remove(s)

        if not two_game_series:
            break  # 2연전도 모두 배정되면 종료

    # 종료 시리즈를 스케줄 바로 뒤에 붙이기 (홀수 팀이 아닌 경우)
    if not is_odd_teams and closing_series:
        print(f"🔧 종료 시리즈를 스케줄 바로 뒤에 붙입니다...")
        
        # 현재 스케줄의 마지막 경기일 찾기
        if schedule:
            last_schedule_date = max(d for d in schedule if schedule[d] and schedule[d] != [('올스타', '올스타')])
        else:
            last_schedule_date = opening_date
        
        # 종료 시리즈를 마지막 경기일 바로 다음부터 배정 (월요일 및 시리즈 시작 요일 제약조건 적용)
        current_date = last_schedule_date + timedelta(days=1)
        
        # 월요일이면 다음날로 이동
        while current_date.weekday() == 0:  # 월요일인 경우
            current_date += timedelta(days=1)
            print(f"   ⚠️ 월요일({current_date - timedelta(days=1)}) 피해서 {current_date}로 이동")
        
        # 종료 시리즈의 첫째 경기들이 3연전인 경우, 시리즈 시작 요일 제약조건 적용
        # 3연전은 화(1), 금(4)에만 시작 가능
        has_3game_series = any(series['length'] == 3 for series in closing_series)
        if has_3game_series:
            while current_date.weekday() not in (1, 4):  # 화요일(1) 또는 금요일(4)이 아닌 경우
                current_date += timedelta(days=1)
                print(f"   ⚠️ 3연전 시작 요일 제약조건으로 {current_date}로 이동")
        
        # 하루에 가능한 많은 경기를 배정하기 위해 종료 시리즈들을 효율적으로 배정
        # 먼저 종료 시리즈들의 첫째 경기들을 같은 날에 배정
        first_games_day = current_date
        for series in closing_series:
            schedule.setdefault(first_games_day, []).append((series['home'], series['away']))
            print(f"   ✅ 종료 시리즈 {series['home']} vs {series['away']} 첫째 경기 배정")
        
        # 3연전의 경우 둘째 경기도 배정 (월요일 피하기)
        current_date += timedelta(days=1)
        while current_date.weekday() == 0:  # 월요일인 경우
            current_date += timedelta(days=1)
            print(f"   ⚠️ 월요일({current_date - timedelta(days=1)}) 피해서 {current_date}로 이동")
        
        for series in closing_series:
            if series['length'] == 3:
                schedule.setdefault(current_date, []).append((series['home'], series['away']))
                print(f"   ✅ 종료 3연전 {series['home']} vs {series['away']} 둘째 경기 배정")
        
        # 마지막 경기들을 마지막 날에 배정 (월요일 피하기)
        final_day = current_date + timedelta(days=1)
        while final_day.weekday() == 0:  # 월요일인 경우
            final_day += timedelta(days=1)
            print(f"   ⚠️ 월요일({final_day - timedelta(days=1)}) 피해서 {final_day}로 이동")
        
        for series in closing_series:
            schedule.setdefault(final_day, []).append((series['home'], series['away']))
            print(f"   ✅ 종료 시리즈 {series['home']} vs {series['away']} 마지막 경기 배정")
        
        # 종료 시리즈 배정 후 확인
        last_game_date = max(d for d in schedule if schedule[d] and schedule[d] != [('올스타', '올스타')])
        teams_with_games_on_last_day = set()
        if last_game_date in schedule:
            for home, away in schedule[last_game_date]:
                if home != '올스타' and away != '올스타':
                    teams_with_games_on_last_day.add(home)
                    teams_with_games_on_last_day.add(away)
        
        if len(teams_with_games_on_last_day) == num_teams:
            print(f"✅ 성공! 모든 {num_teams}개 팀이 마지막 날({last_game_date})에 경기를 가집니다.")
        else:
            print(f"⚠️ 여전히 {len(teams_with_games_on_last_day)}개 팀만 마지막 날에 경기가 있습니다.")
            missing_teams = set(range(num_teams)) - teams_with_games_on_last_day
            print(f"   마지막 날에 경기가 없는 팀들: {missing_teams}")

    # 올스타전 배정
    schedule.setdefault(allstar_sat, []).append(('올스타', '올스타'))
    
    # 시즌 종료일 제약조건 확인 (홀수 팀이 아닌 경우)
    if not is_odd_teams:
        last_game_date = max(d for d in schedule if schedule[d] and schedule[d] != [('올스타', '올스타')])
        teams_with_games_on_last_day = set()
        if last_game_date in schedule:
            for home, away in schedule[last_game_date]:
                if home != '올스타' and away != '올스타':
                    teams_with_games_on_last_day.add(home)
                    teams_with_games_on_last_day.add(away)
        
        if len(teams_with_games_on_last_day) == num_teams:
            print(f"✅ 시즌 종료일 제약조건 만족: 모든 {num_teams}개 팀이 마지막 날({last_game_date})에 경기를 가집니다.")
        else:
            print(f"⚠️ 시즌 종료일 제약조건 위반: {len(teams_with_games_on_last_day)}개 팀만 마지막 날에 경기가 있습니다.")
    
    # 시즌을 170일 이상으로 늘리기
    print(f"\n🔧 시즌을 170일 이상으로 늘리는 중...")
    schedule = stretch_schedule(schedule, opening_date, 170, 180, allstar_week_n)
    
    return schedule


### 후처리: 전체 일정 기간을 최소 170일로 "스트레칭" (골고루 분포)
from datetime import timedelta

from datetime import timedelta

def stretch_schedule(schedule, opening_date, min_span=170, max_span=180, allstar_week_n=None):
    """
    1. 최단 스케줄을 생성한 뒤,
    2. 시리즈 사이에 휴식일(월요일 제외)을 균등하게 삽입하여
    3. 전체 시즌 길이가 170~180일이 되도록 맞춘다.
    """
    from datetime import timedelta

    if allstar_week_n is None:
        allstar_week_n = 3  # 기본값

    allstar_fri, allstar_sat, allstar_sun = get_allstar_dates(opening_date.year, allstar_week_n)
    print("\n🟡 stretch: 휴식일 균등 삽입 방식")
    print("  금요일:", allstar_fri)
    print("  토요일:", allstar_sat)
    print("  일요일:", allstar_sun)

    # 개막일부터 7일은 고정 (개막 주간)
    fixed_opening_dates = set(opening_date + timedelta(days=i) for i in range(7))
    excluded_dates = {allstar_fri, allstar_sat, allstar_sun} | fixed_opening_dates

    # 시리즈 단위로 묶기
    date_to_games = {d: schedule[d] for d in schedule if d not in excluded_dates}
    dates_sorted = sorted(date_to_games.keys())

    series_list = []
    buffer = []
    prev_date = None
    prev_game_set = None

    for d in dates_sorted:
        games = date_to_games[d]
        game_set = frozenset(games)
        if not buffer:
            buffer.append((d, games))
            prev_date = d
            prev_game_set = game_set
        elif (d - prev_date).days == 1 and game_set == prev_game_set:
            buffer.append((d, games))
            prev_date = d
        else:
            series_list.append(buffer)
            buffer = [(d, games)]
            prev_date = d
            prev_game_set = game_set
    if buffer:
        series_list.append(buffer)

    if not series_list:
        return schedule

    total_series = len(series_list)
    total_games_days = sum(len(s) for s in series_list)
    intervals = total_series - 1

    # 1. 최단 스케줄의 실제 기간 계산
    first_game = min(d for d in date_to_games)
    last_game = max(d for d in date_to_games)
    min_span_actual = (last_game - first_game).days + 1

    # 2. 목표 시즌 길이(170~180)에서 최단 스케줄 기간을 뺀 만큼 휴식일 삽입
    for target_span in range(min_span, max_span+1):
        needed_rest_days = target_span - min_span_actual
        if needed_rest_days < 0:
            continue
        # 시리즈 사이에 삽입할 휴식일 개수
        if intervals == 0:
            continue
        base_gap = needed_rest_days // intervals
        extra = needed_rest_days % intervals
        print(f"\n📊 stretch 시도: 시즌 {target_span}일, 시리즈 {total_series}개, 실제기간 {min_span_actual}일, 삽입휴식일 {needed_rest_days}일")
        print(f"   시리즈 사이 기본 gap: {base_gap}일, 추가 gap: {extra}개")

        new_schedule = {}
        used_dates = set(excluded_dates)
        current_day = opening_date + timedelta(days=7)  # 개막 주간 이후
        success = True

        for i, series in enumerate(series_list):
            # 시리즈 배치
            for (_, games) in series:
                # 월요일/올스타/개막주간/이미 사용된 날짜는 skip
                while current_day.weekday() == 0 or current_day in used_dates:
                    current_day += timedelta(days=1)
                new_schedule.setdefault(current_day, []).extend(games)
                used_dates.add(current_day)
                current_day += timedelta(days=1)
            # 시리즈 끝나고 gap만큼 휴식일 삽입
            if i < intervals:
                gap = base_gap + (1 if i < extra else 0)
                inserted = 0
                while inserted < gap:
                    # 휴식일 후보: 월요일/올스타/개막주간/이미 사용된 날짜는 skip
                    if current_day.weekday() != 0 and current_day not in used_dates:
                        used_dates.add(current_day)
                        inserted += 1
                    current_day += timedelta(days=1)
        # 배치가 끝나면 실제 시즌 길이 확인
        all_days = [d for d in new_schedule.keys() if d not in excluded_dates]
        if not all_days:
            continue
        actual_span = (max(all_days) - min(all_days)).days + 1
        if min_span <= actual_span <= max_span:
            # 고정된 날짜 복원
            new_schedule[allstar_fri] = []  # 금요일은 경기 없음
            new_schedule[allstar_sun] = []  # 일요일도 없음
            new_schedule[allstar_sat] = [('올스타', '올스타')]  # 토요일은 올스타전
            for d in fixed_opening_dates:
                if d in schedule:
                    new_schedule[d] = schedule[d]
            print(f"✅ stretch 성공: 시즌 {actual_span}일에 배치 완료!")
            return new_schedule
        else:
            print(f"❌ stretch 실패: 시즌 {target_span}일에 배치 불가, 다음 길이로 시도...")
    print(f"⚠️ 170~180일 내에 배치 실패, 기존 스케줄 반환")
    return schedule

### HTML 시각화: 간단한 vs 2 @ 1 포맷, 색상 추가
import hashlib
import calendar
from datetime import date


def save_schedule_to_html(schedule, opening_date, num_teams):
    import os
    import hashlib
    import calendar
    from datetime import date

    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    file_path = os.path.join(desktop, "calendar_schedule.html")

    html = """<html><head><meta charset="UTF-8"><title>경기 일정 달력</title>
    <style>
    body { font-family: Arial; }
    table { border-collapse: collapse; margin-bottom: 30px; }
    th, td { border: 1px solid #999; padding: 5px; vertical-align: top; width: 14.2%; }
    .game { margin: 2px 0; padding: 2px; border-radius: 4px; color: white; font-size: 12px; }
    .allstar { background-color: gold !important; color: black !important; font-weight: bold; }
    select { margin: 10px 0; padding: 5px; }
    .hidden { display: none; }
    </style>
    <script>
    function filterTeam() {
        const selected = document.getElementById("teamSelect").value;
        const allGames = document.querySelectorAll(".game");
        let home = 0, away = 0;

        allGames.forEach(g => {
            const h = g.getAttribute("data-home");
            const a = g.getAttribute("data-away");

            if (selected === "all") {
                g.classList.remove("hidden");
                g.innerText = `${parseInt(h)+1} VS ${parseInt(a)+1}`;
            } else {
                if (h === selected) {
                    g.classList.remove("hidden");
                    g.innerText = `VS${parseInt(a)+1}`;
                    home += 1;
                } else if (a === selected) {
                    g.classList.remove("hidden");
                    g.innerText = `@${parseInt(h)+1}`;
                    away += 1;
                } else {
                    g.classList.add("hidden");
                }
            }
        });

        const stat = document.getElementById("statLine");
        if (selected === "all") {
            stat.innerText = "";
        } else {
            const total = home + away;
            stat.innerText = `총 ${total}경기 (홈 ${home}, 원정 ${away})`;
        }
    }
    </script></head><body>
    <h1>경기 일정 달력</h1>
    <label for="teamSelect">팀 선택:</label>
    <select id="teamSelect" onchange="filterTeam()">
      <option value="all">전체 보기</option>"""

    for t in range(num_teams):
        html += f'<option value="{t}">팀 {t+1}</option>'
    html += "</select>\n<div id='statLine' style='margin: 10px 0; font-weight: bold;'></div>"

    def color_for_series(home, away):
        uid = f"{min(home, away)}_{max(home, away)}"
        hex_code = hashlib.md5(uid.encode()).hexdigest()[:6]
        return f"#{hex_code}"

    cal = calendar.HTMLCalendar(calendar.SUNDAY)
    months = sorted(set((d.year, d.month) for d in schedule))
    for year, month in months:
        html += f"<h2>{year}년 {month}월</h2><table><tr>"
        headers = ['일', '월', '화', '수', '목', '금', '토']
        html += ''.join(f"<th>{h}</th>" for h in headers) + "</tr>"
        month_days = cal.monthdayscalendar(year, month)
        for week in month_days:
            html += "<tr>"
            for day in week:
                if day == 0:
                    html += "<td></td>"
                    continue
                this_date = date(year, month, day)
                html += f"<td><strong>{day}</strong><br>"
                for g in schedule.get(this_date, []):
                    if g == ('올스타', '올스타'):
                        html += '<div class="game allstar" data-home="all" data-away="all">🌟 올스타전</div>'
                    else:
                        h, a = g
                        color = color_for_series(h, a)
                        html += f'<div class="game" data-home="{h}" data-away="{a}" style="background-color:{color}">{h+1} VS {a+1}</div>'
                html += "</td>"
            html += "</tr>"
        html += "</table>"

    html += "</body></html>"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n📅 최종 달력 저장 완료: {file_path}")

def export_schedule_to_ootp_xml(
    schedule,
    opening_date,
    num_teams,
    allstar_sat,
    schedule_type="CUSTOM",
    inter_league="1",
    balanced_games="0",
    filename="ootp_schedule.lsdl"
):
    import random
    from xml.etree.ElementTree import Element, SubElement, tostring
    import xml.dom.minidom
    import holidays

    # ✅ OOTP 요일 변환: 월=0 → 2, 화=1 → 3, 수=2 → 4, 목=3 → 5, 금=4 → 6, 토=5 → 7, 일=6 → 1
    weekday_map = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 7, 6: 1}
    start_dow = weekday_map[opening_date.weekday()]

    # ✅ allstar_game_day 계산
    allstar_day_num = (allstar_sat - opening_date).days + 1

    # ✅ 팀당 경기 수 계산
    total_games = sum(
        len(games) for d, games in schedule.items()
        if games and games[0] != ('올스타', '올스타')
    )
    games_per_team = total_games * 2 // num_teams

    # ✅ 공휴일 목록 생성 (대한민국)
    kr_holidays = holidays.KR(years=opening_date.year)

    # ✅ XML 루트 생성
    root = Element("SCHEDULE", {
        "type": schedule_type,
        "inter_league": inter_league,
        "balanced_games": balanced_games,
        "games_per_team": str(games_per_team),
        "start_month": str(opening_date.month),
        "start_day": str(opening_date.day),
        "start_day_of_week": str(start_dow),
        "allstar_game_day": str(allstar_day_num)
    })

    games_tag = SubElement(root, "GAMES")

    all_dates = sorted(schedule.keys())
    date_to_daynum = {d: (d - opening_date).days + 1 for d in all_dates}

    for game_date in all_dates:
        daynum = date_to_daynum[game_date]
        for game in schedule[game_date]:
            if game == ('올스타', '올스타'):
                continue

            home, away = game
            weekday = game_date.weekday()
            month = game_date.month

            # ✅ 시간 배정 로직
            if game_date in kr_holidays:
                time = "1700"
            elif weekday in (5, 6):  # 토/일
                time = "1700"
            else:
                time = "1830"

            # ✅ 봄/가을 1700인 날 → 50% 확률로 1400
            if time == "1700" and not (6 <= month <= 8) and game_date not in kr_holidays:
                time = random.choice(["1400", "1700"])

            SubElement(games_tag, "GAME", {
                "day": str(daynum),
                "time": time,
                "home": str(home + 1),
                "away": str(away + 1)
            })

    # ✅ XML 저장
    raw_xml = tostring(root, encoding="utf-8")
    pretty_xml = xml.dom.minidom.parseString(raw_xml).toprettyxml(indent="  ")

    with open(filename, "w", encoding="utf-8") as f:
        f.write(pretty_xml)

    print(f"\n📤 OOTP XML 스케줄 저장 완료: {filename}")

def main():
    # 사용자 입력 받기
    num_teams, opening_date, games_between_teams, allstar_week_n, structure = get_user_input()

    # 올스타 날짜 계산
    allstar_fri, allstar_sat, allstar_sun = get_allstar_dates(opening_date.year, allstar_week_n)

    # 팀 조합 및 시리즈 생성
    teams = list(range(num_teams))
    pairings = list(itertools.combinations(teams, 2))
    all_series = []
    for home, away in pairings:
        home_games = games_between_teams // 2
        away_games = games_between_teams - home_games
        for l in generate_series(home_games):
            all_series.append({'home': home, 'away': away, 'length': l})
        for l in generate_series(away_games):
            all_series.append({'home': away, 'away': home, 'length': l})

    # 사용 가능한 날짜 계산
    total_game_days = sum(s['length'] for s in all_series)
    date_buffer = 20
    available_dates = get_available_dates(
        opening_date, allstar_fri, allstar_sat, allstar_sun, total_game_days + date_buffer
    )

    # 스케줄 생성
    schedule = generate_schedule(
        num_teams,
        opening_date,
        games_between_teams,
        allstar_week_n,
        available_dates
    )

    # stretch 적용 여부
    use_stretch = input("경기 일정을 최소 170일로 늘리는 stretch 기능을 사용할까요? (Y/N): ").strip().lower() == 'y'
    if use_stretch:
        print("\n🔧 stretch 기능 적용 중...")
        schedule = stretch_schedule(schedule, opening_date, 170, 180, allstar_week_n)
    else:
        print("\n✅ stretch 미적용, 가능한 한 촘촘히 배정합니다.")
        rest_days = [d for d in sorted(schedule)
                     if d.weekday() != 0 and d not in {allstar_fri, allstar_sat, allstar_sun}
                     and not schedule[d]]
        if rest_days:
            print(f"⚠️ 경기 없는 날이 {len(rest_days)}일 있습니다: 예시 → {[d.strftime('%Y-%m-%d') for d in rest_days[:3]]}")
        else:
            print("🎉 경기 없는 날 없이 촘촘하게 구성됐습니다.")

    # 일정 콘솔 출력
    print("\n✅ 최종 생성된 일정:")
    for d in sorted(schedule):
        print(f"\n{d.strftime('%Y-%m-%d')} ({'월화수목금토일'[d.weekday()]}):")
        for g in schedule[d]:
            if g == ('올스타', '올스타'):
                print("  🌟 올스타전")
            else:
                h, a = g
                print(f"  vs 팀 {a+1} @ 팀 {h+1}")

    # HTML 시각화 저장
    save_schedule_to_html(schedule, opening_date, num_teams)

    # OOTP XML 속성 입력
    schedule_type, inter_league, balanced_games = get_ootp_header_input()

    # 스케줄 타입 자동 생성
    auto_schedule_type = generate_type_attribute(games_between_teams, structure, num_teams)
    if schedule_type == "CUSTOM":
        schedule_type = auto_schedule_type

    # OOTP XML 저장
    # 팀당 경기 수 계산
    games_per_team = games_between_teams * (num_teams - 1)
    filename = f"KBO_{opening_date.year}_{games_per_team}G.lsdl"
    
    # OOTP 표준 스케줄 타입 생성
    if len(structure) == 2:
        # 2디비전: ILN_BGN_G80_SL1_D1_T3_D2_T3
        schedule_type = f"ILN_BGN_G{games_per_team}_SL1_D1_T{structure[0]}_D2_T{structure[1]}"
    else:
        # 1디비전: ILN_BGN_G80_SL1_D1_T6
        schedule_type = f"ILN_BGN_G{games_per_team}_SL1_D1_T{num_teams}"
    
    export_schedule_to_ootp_xml(
        schedule,
        opening_date,
        num_teams,
        allstar_sat,
        schedule_type=schedule_type,
        inter_league=inter_league,
        balanced_games=balanced_games,
        filename=filename
    )

def generate_type_attribute(games_per_team, structure, num_teams):
    # OOTP 스케줄 타입 명명 규칙에 따른 생성
    # 형식: ILN_BGN_G{총경기수}_SL{리그수}D{디비전수}T{팀수}
    total_games = games_per_team * (num_teams - 1)
    
    if len(structure) == 2:
        # 단일리그 2디비전
        return f"ILN_BGN_G{total_games}_SL1D2T{num_teams}"
    else:
        # 단일리그 1디비전
        return f"ILN_BGN_G{total_games}_SL1D1T{num_teams}"



if __name__ == '__main__':
    main()
