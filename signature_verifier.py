
import cv2
import numpy as np

from skimage.metrics import structural_similarity
from preprocessing import preprocess_signature


def compare_signatures(reference_path, submitted_path):

    reference = preprocess_signature(reference_path)
    submitted = preprocess_signature(submitted_path)

    # 1. Structural similarity
    ssim_score = structural_similarity(
        reference,
        submitted,
        data_range=255
    )

    # 2. Shape similarity using image moments
    ref_moments = cv2.moments(reference)
    sub_moments = cv2.moments(submitted)

    ref_hu = cv2.HuMoments(ref_moments).flatten()
    sub_hu = cv2.HuMoments(sub_moments).flatten()

    ref_hu = -np.sign(ref_hu) * np.log10(
        np.maximum(np.abs(ref_hu), 1e-30)
    )

    sub_hu = -np.sign(sub_hu) * np.log10(
        np.maximum(np.abs(sub_hu), 1e-30)
    )

    distance = np.linalg.norm(ref_hu - sub_hu)

    shape_score = 1 / (1 + distance)

    # 3. Combined demo score
    combined_score = (
        0.75 * max(0, ssim_score) +
        0.25 * shape_score
    )

    return round(float(combined_score) * 100, 2)


def verify_signature(reference_paths, submitted_path):

    if not reference_paths:
        raise ValueError("No registered signatures found.")

    results = []

    for reference_path in reference_paths:
        score = compare_signatures(
            reference_path,
            submitted_path
        )

        results.append(score)

    best_score = max(results)

    # Illustrative demo threshold only.
    # Must be calibrated using representative validation data.
    if best_score >= 75:
        status = "LIKELY MATCH - MANUAL REVIEW STILL REQUIRED"
    else:
        status = "LOW SIMILARITY - MANUAL REVIEW REQUIRED"

    return {
        "best_score": best_score,
        "individual_scores": results,
        "status": status
    }
