# config.py
import json
import os

from paths import user_dir
_CONFIG_PATH = os.path.join(user_dir(), "syncnode_config.json")

BTN_NAMES = {
    0:  "A",    1:  "B",    2:  "X",    3:  "Y",
    4:  "L1",   5:  "R1",   6:  "L2",   7:  "R2",
    8:  "SEL",  9:  "STA",  10: "L3",   11: "R3",
}

_DEFAULT = [[0, 6], [1, 4], [2, 5], [3, 7]]


def load() -> list:
    """저장된 lane_buttons 반환. 파일 없으면 기본값."""
    try:
        with open(_CONFIG_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        lb = data.get("lane_buttons", _DEFAULT)
        if isinstance(lb, list) and len(lb) == 4:
            return [list(map(int, x)) for x in lb]
    except Exception:
        pass
    return [list(x) for x in _DEFAULT]


def save(lane_buttons: list):
    """lane_buttons를 파일에 저장."""
    try:
        data = _read_raw()
        data["lane_buttons"] = lane_buttons
        with open(_CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def load_volumes() -> tuple:
    """(music_volume, bgm_volume) 반환. 없으면 기본값."""
    try:
        data = _read_raw()
        mv = float(data.get("music_volume", 1.0))
        bv = float(data.get("bgm_volume",   0.6))
        return (max(0.0, min(1.0, mv)), max(0.0, min(1.0, bv)))
    except Exception:
        return (1.0, 0.6)


def save_volumes(music_vol: float, bgm_vol: float):
    """음량 설정을 파일에 저장."""
    try:
        data = _read_raw()
        data["music_volume"] = round(music_vol, 2)
        data["bgm_volume"]   = round(bgm_vol,   2)
        with open(_CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def _read_raw() -> dict:
    try:
        with open(_CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _song_key(song_path: str) -> str:
    return os.path.splitext(os.path.basename(song_path))[0]


def load_scores() -> dict:
    """전체 스코어 딕셔너리 반환. {song_key: {score, max_combo, grade, counts, date}}"""
    try:
        return dict(_read_raw().get("scores", {}))
    except Exception:
        return {}


def save_score(song_path: str, result: dict, grade: str) -> bool:
    """결과를 저장. 기존 최고 점수보다 높을 때만 갱신. 새 최고면 True 반환."""
    key  = _song_key(song_path)
    data = _read_raw()
    scores = data.get("scores", {})
    prev_best = scores.get(key, {}).get("score", -1)
    is_best   = result["score"] > prev_best
    if is_best:
        import datetime
        scores[key] = {
            "score":     result["score"],
            "max_combo": result["max_combo"],
            "grade":     grade,
            "counts":    result["counts"],
            "date":      datetime.date.today().isoformat(),
        }
        data["scores"] = scores
        try:
            with open(_CONFIG_PATH, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass
    return is_best


def best_for(song_path: str) -> dict | None:
    """해당 곡의 최고 기록 반환. 없으면 None."""
    return load_scores().get(_song_key(song_path))


def to_button_map(lane_buttons: list) -> dict:
    """{버튼번호: 레인번호} 딕셔너리 반환."""
    mapping = {}
    for lane, buttons in enumerate(lane_buttons):
        for btn in buttons:
            mapping[int(btn)] = lane
    return mapping
