# chart.py
import numpy as np
from note import Note, NoteType
from analyzer import SongAnalysis
from typing import List

# 판정 기준 (초 단위)
PERFECT_WINDOW = 0.07   # ±70ms
GREAT_WINDOW   = 0.12   # ±120ms
GOOD_WINDOW    = 0.20   # ±200ms

# 롱노트 강도 임계값
LONG_NOTE_THRESHOLD = 0.75

class Chart:
    def __init__(self, analysis: SongAnalysis, lane_count: int = 4):
        self.analysis   = analysis
        self.lane_count = lane_count
        self.notes: List[Note] = []
        self._last_lane: int = -1   # 같은 레인 연속 방지

    def _pick_lane(self, strength: float) -> int:
        """강도 기반으로 레인 선택 (연속 중복 방지)"""
        available = list(range(self.lane_count))
        if self._last_lane in available and len(available) > 1:
            available.remove(self._last_lane)
        lane = int(np.random.choice(available))
        self._last_lane = lane
        return lane

    def _find_long_end(self, idx: int, min_duration: float = 0.3) -> float:
        """롱노트 끝 시간 계산 — 다음 onset까지, 최소 min_duration 보장"""
        onsets = self.analysis.onset_times
        if idx + 1 < len(onsets):
            gap = onsets[idx + 1] - onsets[idx]
            duration = min(gap * 0.8, 0.6)   # 다음 노트의 80%, 최대 0.6초
            return onsets[idx] + max(duration, min_duration)
        return onsets[idx] + min_duration

    def generate(self, density: float = 1.0) -> List[Note]:
        """
        채보 생성
        density: 0.0~1.0 (1.0 = onset 전부 사용, 0.5 = 절반만)
        """
        onsets    = self.analysis.onset_times
        strengths = self.analysis.onset_strength
        notes     = []

        np.random.seed(42)  # 재현 가능한 레인 배치

        for i, (t, s) in enumerate(zip(onsets, strengths)):
            # density 필터 — 확률적으로 노트 생략
            if np.random.random() > density:
                continue

            lane = self._pick_lane(s)

            if s >= LONG_NOTE_THRESHOLD:
                end_t = self._find_long_end(i)
                note  = Note(
                    lane      = lane,
                    time      = t,
                    note_type = NoteType.LONG,
                    strength  = s,
                    end_time  = end_t
                )
            else:
                note = Note(
                    lane      = lane,
                    time      = t,
                    note_type = NoteType.NORMAL,
                    strength  = s
                )

            notes.append(note)

        self.notes = notes
        return notes

    def get_notes_in_window(self, current_time: float, window: float = 2.0) -> List[Note]:
        """현재 시간 기준 앞뒤 window초 안의 활성 노트만 반환 (렌더링 최적화)"""
        return [
            n for n in self.notes
            if n.is_active and abs(n.time - current_time) <= window
        ]

    def stats(self) -> dict:
        normal_count = sum(1 for n in self.notes if not n.is_long)
        long_count   = sum(1 for n in self.notes if n.is_long)
        return {
            "total" : len(self.notes),
            "normal": normal_count,
            "long"  : long_count,
        }


# 단독 테스트용
if __name__ == "__main__":
    import sys
    from analyzer import MusicAnalyzer

    if len(sys.argv) < 2:
        print("사용법: python chart.py <mp3파일경로>")
        sys.exit(1)

    analyzer = MusicAnalyzer(sys.argv[1])
    analysis = analyzer.analyze()

    chart = Chart(analysis, lane_count=4)
    notes = chart.generate(density=1.0)

    print(f"\n=== 채보 생성 결과 ===")
    s = chart.stats()
    print(f"총 노트: {s['total']}개")
    print(f"일반 노트: {s['normal']}개")
    print(f"롱노트: {s['long']}개")
    print(f"\n처음 10개 노트:")
    for n in notes[:10]:
        kind = "LONG  " if n.is_long else "NORMAL"
        print(f"  [{kind}] 레인:{n.lane} | 시간:{n.time:.3f}s | 강도:{n.strength:.2f}")