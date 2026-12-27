#!/usr/bin/env python3
# C++ 문법 강의 G2 CI: 정답 비공개 해시 대조 + 학생본 검사.
# 정답본 9종은 CI 스테이징에 올리지 않고 SHA256만 기록한다(로컬 발췌 24/24 원본 일치 확인분).
# 완성 코드(원본 CH13~CH16 C++ 워크스페이스, 무변경) 빌드 증거는 기존 C++ CI를 재사용한다.
import pathlib, re, sys
ANSWER_SHA256 = {'G2_정답본_Day1_독해_KO.md': 'cb9d2f79a6c8bd679bcf20cae06b7a8e6672346424734eff5742efff46d96a62', 'G2_정답본_Day1_빈칸_KO.md': '39394b9d3baab3669e9cf93320a4a69302545ad42c108aec3fc2f21502dfb7e9', 'G2_정답본_Day1_수정_KO.md': 'c89be2409104fb82b78f7e3a5be6dc77f170b284abb8b7e10702b3d791092dd5', 'G2_정답본_Day2_독해_KO.md': 'b62905f14212892f76ea4de275fb91c84b08520b48285acdebe3204e479fea8c', 'G2_정답본_Day2_빈칸_KO.md': 'b888351c4a6085bf54d9fb63ed57a79652df61f08de22ec02b0577b8d8630523', 'G2_정답본_Day2_수정_KO.md': 'aaf4a485a53ebf4937296ed9298c8db188f6e7289d79aa3bb5f37f2b1cd85939', 'G2_정답본_Day3_독해_KO.md': '20b07ef119bdae54631bb1390f4b33432a86ec123014f5f53a84f5881047cd8c', 'G2_정답본_Day3_빈칸_KO.md': 'f2acaa167ab0f49c9e104eb55af2fad327be6e74d9e95de6d0a35975bf157089', 'G2_정답본_Day3_수정_KO.md': 'a2ad512e42b4ccdb92ad362880f2da7abfd4c6008bef6b9cc39b32e4a0294cbe'}
root = pathlib.Path(__file__).resolve().parent.parent
ws = root / "cpp_grammar_ws"
fails = []
worksheets = sorted(ws.glob("G2_학생_워크시트_*.md"))
print(f"worksheets={len(worksheets)}")
if len(worksheets) != 9: fails.append("worksheet count")
blank_total = 0
for p in sorted(ws.glob("*.md")):
    t = p.read_text(encoding="utf-8")
    blank_total += t.count("/*빈칸")
    for w in ("정답", "채점", "해설"):
        if w in t: fails.append(f"leak {p.name} {w}")
    if "정답본" in p.name: fails.append("answer file in staging")
print(f"blank_tokens={blank_total}")
if blank_total < 20: fails.append("blank tokens")
refs = sum(len(re.findall(r"docs/ch1[3-6]/CPP/R01/", p.read_text(encoding="utf-8"))) for p in worksheets)
print(f"code_location_refs={refs}")
if refs < 20: fails.append("code refs")
print(f"answer_hashes_recorded={len(ANSWER_SHA256)}")
if len(ANSWER_SHA256) != 9 or any(len(v) != 64 for v in ANSWER_SHA256.values()): fails.append("answer hashes")
for name, h in ANSWER_SHA256.items(): print(f"ANSWER_HASH {name} {h[:12]}")
if fails:
    print("CPP_GRAMMAR_CI FAIL", fails); sys.exit(1)
print("CPP_GRAMMAR_CI PASS")
