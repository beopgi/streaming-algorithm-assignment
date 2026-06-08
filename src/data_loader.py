from pathlib import Path


def iter_movielens_ratings(path: str):
    """
    MovieLens 1M ratings.dat 파일을 한 줄씩 읽어 스트림처럼 반환한다.

    ratings.dat 형식:
    UserID::MovieID::Rating::Timestamp
    """
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"ratings.dat 파일을 찾을 수 없습니다: {file_path}\n"
            "MovieLens 1M 데이터셋을 다운로드한 뒤 data/ml-1m/ratings.dat 위치에 넣어주세요."
        )

    with file_path.open("r", encoding="latin-1") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            user_id, movie_id, rating, timestamp = line.split("::")

            yield {
                "user_id": user_id,
                "movie_id": movie_id,
                "rating": int(rating),
                "timestamp": int(timestamp),
                "event_key": f"{user_id}:{movie_id}",
            }
