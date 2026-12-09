# 화면 초안 (mockup)

```bash
python3 drafts/build_drafts.py --ai ../stemcell-atlas-ai
```

→ `drafts/explorer_draft.html` (정적 HTML 한 장, 의존성 없음, 브라우저로 바로 연다)

## 왜 Next.js 가 아니라 정적 HTML 인가

[Data Contract](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/contracts/DATA_CONTRACT.md)
가 아직 `0.1.0-draft` 다. 계약이 서기 전에 Next.js 로 만들면 **계약이 바뀔 때마다 다시 만든다.**

초안의 목적은 예쁜 화면이 아니라 **어떤 산출물이 필요한지 일찍 드러내는 것**이다.
화면을 그려 보면 계약에 무엇이 빠졌는지 보인다 — 실제로 아래 네 가지가 드러났다.

## 이 초안이 드러낸 것

| 발견 | 뜻 |
|---|---|
| 7개 화면은 **이미 있는 데이터로 채워진다** | 계약만 서면 바로 만들 수 있다 |
| 3개 화면(Cell Atlas · Gene Expression · Cell Fate)은 **데이터 자체가 없다** | 세포 수준 산출물이 전제다 |
| Knowledge Explorer 에 **CL ID 열이 비어 있다** | 외부 데이터와 이어지지 않는다 (AI-05) |
| Model Performance 가 **빈 표다** | 등록된 모델이 없다. 보여줄 게 없는 게 정상이다 |

## 화면 10개

| 화면 | 데이터 | 읽는 것 |
|---|---|---|
| Dataset Explorer | 실제 | 데이터셋 108개, 필터 · 정렬 · 검색 |
| Data Quality Explorer | 실제 | 결측, **주석 판정 기준 통과 여부 (현재 3/8)** |
| Knowledge Explorer | 실제 | 세포 유형 33개, 배지 성분 매핑 36개 |
| Cell Atlas | **합성** + 실제 조성 | 산점도는 가짜, 샘플별 조성 막대는 진짜 |
| Gene Expression Explorer | **합성** | 발현 행렬이 아직 산출물로 없다 |
| Cell Fate Explorer | **합성** | trajectory 는 Phase 07 |
| Pathway Explorer | 실제 | 경로 좌표 23개, 조건 64개 |
| ML Experiment Explorer | 실제 | T00 기준선 |
| Model Performance Explorer | 실제 (비어 있음) | 등록된 모델 없음 |
| Research Reports | 실제 | 문서 목록 |

## 규칙을 초안에서도 지킨다

- **합성 데이터는 화면에 표시한다.** 노란 배너 + 좌측 메뉴의 `합성` 꼬리표.
  실제 Explorer 에서는 `manifest.is_synthetic` 으로 같은 일을 한다.
- **없는 것은 비워 둔다.** 그럴듯한 가짜 모델 지표를 만들지 않는다.
- **계산하지 않는다.** 필터 · 정렬 · 집계까지만 ([ADR-005](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/docs/adr/ADR-005-separation-of-analysis-and-visualization.md)).

## 지금은 ai 저장소를 직접 읽는다

계약 산출물이 아직 없어서 `--ai` 로 받은 경로의 CSV 를 임시로 읽는다.
**이건 초안에서만 허용한다.** 계약이 서면 `manifest.json` 기반으로 바꾸고,
그때부터 explorer 는 ai 저장소를 전혀 참조하지 않는다.
