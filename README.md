# StemCell Atlas Explorer

> Cell Atlas 시각화 · 연구 포털 — **From Transcriptomes to Cell Fate.**

줄기세포 전사체 분석 결과를 탐색하는 공개 웹 서비스다.

**분석을 여기서 하지 않는다.** [stemcell-atlas-ai](https://github.com/heesohee/stemcell-atlas-ai) 가
만든 산출물을 읽어서 보여줄 뿐이다
([ADR-005](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/docs/adr/ADR-005-separation-of-analysis-and-visualization.md)).

---

## 현재 상태

**미착수.** 저장소에 `LICENSE` 와 `.gitignore` 뿐이다.

[Data Contract](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/contracts/DATA_CONTRACT.md) 가
`1.0.0` 으로 확정되고 표준화된 테스트 데이터가 나오면 개발을 시작한다 (Phase 04).

**계약 확정 전에 프론트를 먼저 만들지 않는다.** 계약이 바뀔 때마다 다시 만들게 된다.

---

## 저장소 셋 중 하나

| 저장소 | 역할 |
|---|---|
| [stemcell-atlas-ecosystem](https://github.com/heesohee/stemcell-atlas-ecosystem) | **공통 설계 · 표준 · Data Contract · ADR** |
| [stemcell-atlas-ai](https://github.com/heesohee/stemcell-atlas-ai) | 연구 · 분석 엔진 |
| **stemcell-atlas-explorer** (여기) | Cell Atlas 웹 서비스 |

**공통 표준은 ecosystem 에만 정의한다.** 여기서 다시 정의하지 않는다.

| 알고 싶은 것 | 보는 곳 |
|---|---|
| 화면 구성 · API · 배포 | [서비스 아키텍처](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/docs/architecture/service_architecture.md) |
| 읽어야 할 산출물 명세 | [Data Contract](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/contracts/DATA_CONTRACT.md) |
| 전체 시스템 흐름 | [시스템 아키텍처](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/docs/architecture/system_architecture.md) |
| 단계별 계획 | [ROADMAP](https://github.com/heesohee/stemcell-atlas-ecosystem/blob/main/ROADMAP.md) |

---

## 하게 될 일

| 화면 | 보여주는 것 | 읽는 산출물 |
|---|---|---|
| Dataset Explorer | 데이터셋 검색 · 필터 · 상세 | `dataset_catalog`, `sample_metadata` |
| Data Quality Explorer | QC 지표, 배치 분포, 결측 | `sample_metadata` |
| Knowledge Explorer | 온톨로지 용어 · 매핑 · 근거 | `knowledge_entities`, `knowledge_relations` |
| Cell Atlas | UMAP · 세포 유형 | `umap_embeddings`, `cell_metadata` |
| Gene Expression Explorer | 유전자별 발현 | `expression.zarr` |
| Cell Fate Explorer | 분화 궤적 · 예측 상태 | `trajectory`, `model_metrics` |
| Pathway Explorer | 경로 활성 · enrichment | `pathway_results` |
| ML Experiment Explorer | 실험 목록 · 파라미터 | MLflow API |
| Model Performance Explorer | 지표 · 혼동행렬 · SHAP | `model_metrics` |
| Research Reports | 연구 서술 | 정적 문서 |

---

## 기술 스택

| 구분 | 선택 |
|---|---|
| Frontend | Next.js + TypeScript |
| Styling | Tailwind CSS |
| Backend | FastAPI (OpenAPI 자동 생성) |
| 시각화 | Plotly.js (고급: D3.js · deck.gl) |
| 메타데이터 질의 | DuckDB |
| 단일세포 | AnnData · H5AD · Zarr |
| 인프라 | Docker Compose |
| CI/CD | GitHub Actions |

Streamlit 은 내부 프로토타입에만 쓴다. 공개 Explorer 는 Next.js + FastAPI 다.
UI/UX 는 CELLxGENE, Human Protein Atlas, UCSC Cell Browser 를 참고한다.

---

## 지켜야 할 규칙

1. **계산하지 않는다.** 필터 · 정렬 · 집계 · 다운샘플까지만. 통계 검정 · 정규화 · 모델 추론은 금지.
2. **계약 버전이 안 맞으면 적재를 거부한다.** 조용히 넘어가지 않는다 —
   낡은 데이터를 새 UI 로 보여주는 것이 가장 찾기 어려운 오류다.
3. **MLflow 서버를 공개 웹에 노출하지 않는다.** FastAPI 가 앞에 서서 승인된 정보만 중계한다.
4. **`validated` 모델만 노출한다.** 등록됐다는 것과 믿어도 된다는 것은 다르다.
5. **Synthetic Demo Data 를 화면에 표시한다** (`manifest.is_synthetic`).
   데모와 실제 결과가 섞이면 플랫폼 전체의 신뢰가 깨진다.
6. 데이터셋의 출처 · 라이선스를 화면에 보인다.
7. 문서는 한글, 코드와 이름은 영어.

---

## 라이선스

MIT. 표시하는 데이터는 각 출처의 라이선스를 따른다.
