# 스트리밍 알고리즘 비교 실험

## 과제 개요
본 프로젝트는 대용량 데이터 스트림 환경에서 전체 데이터를 저장하지 않고 근사 계산을 수행하는 스트리밍 알고리즘을 구현하고, 정확도·메모리·처리시간 측면에서 비교 분석하기 위한 실험 코드입니다.

구현 알고리즘:
- Bloom Filter
- Count-Min Sketch

사용 데이터셋:
- MovieLens 1M
- 다운로드: https://files.grouplens.org/datasets/movielens/ml-1m.zip

## 폴더 구조

```text
streaming_algorithm_assignment/
├─ data/
│  └─ ml-1m/
│     └─ ratings.dat
├─ src/
│  ├─ bloom_filter.py
│  ├─ count_min_sketch.py
│  ├─ data_loader.py
│  ├─ metrics.py
│  └─ experiment.py
├─ results/
│  ├─ bloom_filter_results.csv
│  ├─ count_min_sketch_results.csv
│  ├─ summary.txt
│  └─ graphs/
├─ requirements.txt
└─ README.md
```

## 실행 방법

1. MovieLens 1M 데이터셋을 다운로드합니다.
2. 압축을 푼 뒤 `ratings.dat` 파일을 아래 경로에 넣습니다.

```text
data/ml-1m/ratings.dat
```

3. 필요한 패키지를 설치합니다.

```bash
pip install -r requirements.txt
```

4. 실험을 실행합니다.

```bash
python src/experiment.py
```

## 실험 결과

실험 실행 후 `results/` 폴더에 CSV 결과와 그래프가 생성됩니다.

- `bloom_filter_results.csv`
- `count_min_sketch_results.csv`
- `summary.txt`
- `graphs/bloom_filter_fpr.png`
- `graphs/count_min_sketch_error.png`
- `graphs/bloom_filter_time.png`
- `graphs/count_min_sketch_time.png`

## 보고서 작성 시 참고

보고서에는 다음 항목을 포함하면 됩니다.

- 데이터셋 설명
- 선택한 알고리즘 개요
- 구현 방식
- 실험 환경
- 파라미터 설정
- 정확도 비교 결과
- 메모리 사용량 비교 결과
- 처리 시간 비교 결과
- 알고리즘별 장단점 분석
- 결론
