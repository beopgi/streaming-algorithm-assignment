import random
import time
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from bloom_filter import BloomFilter
from count_min_sketch import CountMinSketch
from data_loader import iter_movielens_ratings
from metrics import relative_error, bytes_to_kb


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "ml-1m" / "ratings.dat"
RESULT_DIR = BASE_DIR / "results"
GRAPH_DIR = RESULT_DIR / "graphs"

RESULT_DIR.mkdir(parents=True, exist_ok=True)
GRAPH_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
random.seed(RANDOM_SEED)


def load_stream_records():
    """
    실험의 편의를 위해 이벤트 키와 영화 ID만 리스트에 담는다.
    보고서에서는 알고리즘 처리 자체가 한 줄씩 진행된다는 점과
    Ground Truth 비교를 위해 정확한 set/dict를 별도로 계산했다는 점을 구분해서 설명하면 된다.
    """
    event_keys = []
    movie_ids = []

    for record in iter_movielens_ratings(str(DATA_PATH)):
        event_keys.append(record["event_key"])
        movie_ids.append(record["movie_id"])

    return event_keys, movie_ids


def run_bloom_filter_experiment(event_keys):
    """
    Bloom Filter 실험.

    실험 방식:
    - 전체 이벤트 중 70%를 Bloom Filter에 삽입한다.
    - 삽입되지 않은 나머지 30%를 음성 테스트 데이터로 사용한다.
    - 실제로 삽입하지 않은 원소인데 Bloom Filter가 있다고 판단한 비율을 False Positive Rate로 계산한다.
    """
    split_index = int(len(event_keys) * 0.7)
    train_items = event_keys[:split_index]
    test_negative_items = event_keys[split_index:]

    bit_sizes = [50_000, 100_000, 500_000, 1_000_000, 2_000_000]
    hash_counts = [3, 5, 7]

    rows = []

    for bit_size in bit_sizes:
        for hash_count in hash_counts:
            bloom = BloomFilter(bit_size=bit_size, hash_count=hash_count)

            start = time.perf_counter()

            for item in train_items:
                bloom.add(item)

            false_positive = 0

            for item in test_negative_items:
                if item in bloom:
                    false_positive += 1

            elapsed = time.perf_counter() - start
            false_positive_rate = false_positive / len(test_negative_items)
            throughput = (len(train_items) + len(test_negative_items)) / elapsed

            rows.append({
                "algorithm": "Bloom Filter",
                "bit_size": bit_size,
                "hash_count": hash_count,
                "inserted_count": len(train_items),
                "test_count": len(test_negative_items),
                "false_positive": false_positive,
                "false_positive_rate": false_positive_rate,
                "memory_bytes": bloom.memory_bytes(),
                "memory_kb": bytes_to_kb(bloom.memory_bytes()),
                "processing_time_sec": elapsed,
                "throughput_records_per_sec": throughput,
            })

    return pd.DataFrame(rows)


def run_count_min_sketch_experiment(movie_ids):
    """
    Count-Min Sketch 실험.

    실험 방식:
    - movie_id를 스트림 원소로 보고 빈도를 추정한다.
    - Ground Truth는 Counter로 정확한 빈도를 계산한다.
    - 전체 영화에 대한 평균 상대오차와 최대 상대오차를 계산한다.
    - 추가로 Top-20 인기 영화 기준 평균 상대오차도 계산한다.
    """
    ground_truth = Counter(movie_ids)

    widths = [500, 1_000, 5_000, 10_000]
    depths = [3, 5, 7]

    rows = []

    for width in widths:
        for depth in depths:
            cms = CountMinSketch(width=width, depth=depth)

            start = time.perf_counter()

            for movie_id in movie_ids:
                cms.add(movie_id)

            elapsed = time.perf_counter() - start

            errors = []
            absolute_errors = []

            for movie_id, true_count in ground_truth.items():
                estimated_count = cms.estimate(movie_id)
                errors.append(relative_error(estimated_count, true_count))
                absolute_errors.append(abs(estimated_count - true_count))

            top20_items = ground_truth.most_common(20)
            top20_errors = [
                relative_error(cms.estimate(movie_id), true_count)
                for movie_id, true_count in top20_items
            ]

            throughput = len(movie_ids) / elapsed

            rows.append({
                "algorithm": "Count-Min Sketch",
                "width": width,
                "depth": depth,
                "unique_movie_count": len(ground_truth),
                "average_relative_error": sum(errors) / len(errors),
                "max_relative_error": max(errors),
                "average_absolute_error": sum(absolute_errors) / len(absolute_errors),
                "top20_average_relative_error": sum(top20_errors) / len(top20_errors),
                "memory_bytes": cms.memory_bytes(),
                "memory_kb": bytes_to_kb(cms.memory_bytes()),
                "processing_time_sec": elapsed,
                "throughput_records_per_sec": throughput,
            })

    return pd.DataFrame(rows)


def save_graphs(bloom_df, cms_df):
    """
    보고서에 넣기 좋은 기본 그래프를 생성한다.
    """

    bf_grouped = bloom_df.groupby("bit_size")["false_positive_rate"].mean().reset_index()

    plt.figure()
    plt.plot(bf_grouped["bit_size"], bf_grouped["false_positive_rate"], marker="o")
    plt.xlabel("Bit array size")
    plt.ylabel("False Positive Rate")
    plt.title("Bloom Filter: Bit Size vs False Positive Rate")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(GRAPH_DIR / "bloom_filter_fpr.png", dpi=200)
    plt.close()

    cms_grouped = cms_df.groupby("width")["average_relative_error"].mean().reset_index()

    plt.figure()
    plt.plot(cms_grouped["width"], cms_grouped["average_relative_error"], marker="o")
    plt.xlabel("Width")
    plt.ylabel("Average Relative Error")
    plt.title("Count-Min Sketch: Width vs Average Relative Error")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(GRAPH_DIR / "count_min_sketch_error.png", dpi=200)
    plt.close()

    bloom_time = bloom_df.groupby("bit_size")["processing_time_sec"].mean().reset_index()

    plt.figure()
    plt.plot(bloom_time["bit_size"], bloom_time["processing_time_sec"], marker="o")
    plt.xlabel("Bloom Filter Bit Size")
    plt.ylabel("Processing Time(sec)")
    plt.title("Bloom Filter Processing Time")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(GRAPH_DIR / "bloom_filter_time.png", dpi=200)
    plt.close()

    cms_time = cms_df.groupby("width")["processing_time_sec"].mean().reset_index()

    plt.figure()
    plt.plot(cms_time["width"], cms_time["processing_time_sec"], marker="o")
    plt.xlabel("Count-Min Sketch Width")
    plt.ylabel("Processing Time(sec)")
    plt.title("Count-Min Sketch Processing Time")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(GRAPH_DIR / "count_min_sketch_time.png", dpi=200)
    plt.close()


def save_summary(bloom_df, cms_df, total_records):
    best_bloom = bloom_df.sort_values("false_positive_rate").iloc[0]
    best_cms = cms_df.sort_values("average_relative_error").iloc[0]

    summary = f"""
스트리밍 알고리즘 비교 실험 요약

총 레코드 수: {total_records:,}

[실험 알고리즘]
1. Bloom Filter
2. Count-Min Sketch

[Bloom Filter 최저 False Positive Rate 설정]
- bit_size: {int(best_bloom['bit_size']):,}
- hash_count: {int(best_bloom['hash_count'])}
- False Positive Rate: {best_bloom['false_positive_rate']:.6f}
- Memory: {best_bloom['memory_kb']:.2f} KB
- Processing Time: {best_bloom['processing_time_sec']:.4f} sec

[Count-Min Sketch 최저 평균 상대오차 설정]
- width: {int(best_cms['width']):,}
- depth: {int(best_cms['depth'])}
- Average Relative Error: {best_cms['average_relative_error']:.6f}
- Top-20 Average Relative Error: {best_cms['top20_average_relative_error']:.6f}
- Memory: {best_cms['memory_kb']:.2f} KB
- Processing Time: {best_cms['processing_time_sec']:.4f} sec

[보고서 결론 작성 방향]
- 메모리를 늘리면 해시 충돌이 줄어 정확도는 개선되는 경향이 있다.
- 그러나 파라미터 증가가 항상 효율적인 성능 향상으로 이어지는 것은 아니다.
- Bloom Filter는 포함 여부 판정에 적합하고, Count-Min Sketch는 빈도 추정에 적합하다.
- 실제 서비스 로그 분석에서는 클릭 수, 조회 수, 검색어 빈도 등 빈도 기반 분석이 중요하므로 Count-Min Sketch가 더 범용적으로 실용적이다.
"""

    (RESULT_DIR / "summary.txt").write_text(summary.strip(), encoding="utf-8")


def main():
    print("데이터를 로드합니다.")
    event_keys, movie_ids = load_stream_records()

    print(f"총 레코드 수: {len(event_keys):,}")

    print("Bloom Filter 실험을 실행합니다.")
    bloom_df = run_bloom_filter_experiment(event_keys)

    print("Count-Min Sketch 실험을 실행합니다.")
    cms_df = run_count_min_sketch_experiment(movie_ids)

    bloom_df.to_csv(RESULT_DIR / "bloom_filter_results.csv", index=False, encoding="utf-8-sig")
    cms_df.to_csv(RESULT_DIR / "count_min_sketch_results.csv", index=False, encoding="utf-8-sig")

    print("그래프를 저장합니다.")
    save_graphs(bloom_df, cms_df)

    print("요약 파일을 저장합니다.")
    save_summary(bloom_df, cms_df, total_records=len(event_keys))

    print("실험 완료")
    print(f"결과 폴더: {RESULT_DIR}")


if __name__ == "__main__":
    main()
