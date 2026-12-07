import csv
import math
from pathlib import Path


def calculate_leveling(
    bm_elevation: float,
    backsight_sum: float,
    foresight_sum: float,
    distance_km: float,
    allowable_mm_per_sqrt_km: float = 10.0,
) -> dict:
    """
    수준측량 후시합(BS)과 전시합(FS)을 바탕으로
    고차(ΔH), 계산 지반고, 폐합오차(mm), 허용오차(mm) 및 적합 여부를 계산합니다.
    """
    delta_h = backsight_sum - foresight_sum
    calculated_elevation = bm_elevation + delta_h

    # 폐합오차(mm 단위 변환): (계산된 지반고 - 기준점 표고) * 1000
    closure_error_mm = (calculated_elevation - bm_elevation) * 1000.0

    # 허용오차(mm): k * sqrt(S_km)
    allowable_error_mm = allowable_mm_per_sqrt_km * math.sqrt(max(distance_km, 0.0))
    is_acceptable = abs(closure_error_mm) <= allowable_error_mm

    return {
        "delta_h_m": round(delta_h, 4),
        "calculated_elevation_m": round(calculated_elevation, 4),
        "closure_error_mm": round(closure_error_mm, 2),
        "allowable_error_mm": round(allowable_error_mm, 2),
        "is_acceptable": is_acceptable,
    }


def load_legs_from_csv(csv_path: str) -> list[dict]:
    """
    CSV 파일에서 측선(leg)별 후시(bs_m), 전시(fs_m), 거리(dist_km)를 읽어옵니다.
    컬럼 예시: section,bs_m,fs_m,dist_km
    """
    rows = []
    with open(csv_path, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(
                {
                    "section": row["section"].strip(),
                    "bs_m": float(row["bs_m"]),
                    "fs_m": float(row["fs_m"]),
                    "dist_km": float(row["dist_km"]),
                }
            )
    return rows


def run_demo() -> None:
    print("=== 왕복/폐합 수준측량 계산 및 오차 검증기 ===")

    sample_path = Path("sample_leveling.csv")
    if not sample_path.exists():
        sample_path.write_text(
            "section,bs_m,fs_m,dist_km\n"
            "BM1-TP1,1.452,1.120,0.25\n"
            "TP1-TP2,1.380,1.295,0.30\n"
            "TP2-BM1,1.190,1.625,0.25\n",
            encoding="utf-8",
        )

    bm_elevation = 25.4300  # 기준점(BM) 표고 (m)
    allowable_k = 10.0  # 허용오차 계수 k (mm * sqrt(km))

    legs = load_legs_from_csv(str(sample_path))
    total_bs = sum(item["bs_m"] for item in legs)
    total_fs = sum(item["fs_m"] for item in legs)
    total_dist_km = sum(item["dist_km"] for item in legs)

    result = calculate_leveling(
        bm_elevation=bm_elevation,
        backsight_sum=total_bs,
        foresight_sum=total_fs,
        distance_km=total_dist_km,
        allowable_mm_per_sqrt_km=allowable_k,
    )

    print(f"기준점 표고(BM): {bm_elevation:.4f} m")
    print(f"총 거리: {total_dist_km:.3f} km")
    print(f"후시 합계(∑BS): {total_bs:.4f} m / 전시 합계(∑FS): {total_fs:.4f} m")
    print(f"고차(ΔH): {result['delta_h_m']:+.4f} m")
    print(f"계산 표고: {result['calculated_elevation_m']:.4f} m")
    print(f"폐합 오차: {result['closure_error_mm']:+.2f} mm (허용 오차: ±{result['allowable_error_mm']:.2f} mm)")

    if result["is_acceptable"]:
        print("판정: [적합] 허용 오차 범위 이내입니다.")
    else:
        print("판정: [부적합] 허용 오차를 초과했습니다. 재측 또는 야장을 확인하세요.")


if __name__ == "__main__":
    run_demo()
