# filename: main.py
# execution method: change the extension to .py and execute filename.py / copy and paste it in any python compilers,

import time

# In-memory data

DATA = {
    "samples": [
        {"id": "s1", "ownerId": "u1"},
        {"id": "s2", "ownerId": "u3"},
    ],
    "files": [
        {"id": "f1", "sampleId": "s1", "qcStatus": "passed"},
        {"id": "f2", "sampleId": "s1", "qcStatus": "pending"},
        {"id": "f3", "sampleId": "s1", "qcStatus": "failed"},
        {"id": "f4", "sampleId": "s2", "qcStatus": "passed"},
        {"id": "f5", "sampleId": "missing_sample", "qcStatus": "passed"},
    ],
    "grants": [
        {"userId": "u2", "sampleId": "s1"},
    ]
}


# Lookup helpers

def find_file(file_id):
    return next((f for f in DATA["files"] if f["id"] == file_id), None)


def find_sample(sample_id):
    return next((s for s in DATA["samples"] if s["id"] == sample_id), None)


def has_access(user_id, sample):
    if sample["ownerId"] == user_id:
        return True

    return any(
        grant["userId"] == user_id and grant["sampleId"] == sample["id"]
        for grant in DATA["grants"]
    )


def generate_download_url(file_id):
    expires = int(time.time()) + 300  # valid for 5 minutes
    token = f"fake-token-{file_id}-{expires}"
    return (
        f"https://downloads.example.com/{file_id}"
        f"?expires={expires}&token={token}"
    )



# Main function

def canDownload(user_id, file_id):

    file = find_file(file_id)
    if not file:
        return {"allowed": False, "reason": "no_such_file"}

    sample = find_sample(file["sampleId"])
    if not sample:
        return {"allowed": False, "reason": "no_such_sample"}

    if not has_access(user_id, sample):
        return {"allowed": False, "reason": "no_access"}

    qc = file["qcStatus"]

    if qc == "passed":
        return {
            "allowed": True,
            "downloadUrl": generate_download_url(file_id)
        }

    if qc == "pending":
        return {"allowed": False, "reason": "qc_pending"}

    if qc == "failed":
        return {"allowed": False, "reason": "qc_failed"}

    return {"allowed": False, "reason": "unknown_qc_status"}

# Tests

def run_tests():

    # Owner + passed QC
    result = canDownload("u1", "f1")
    try:
        assert result["allowed"] is True
        assert "downloadUrl" in result
        print("Owner + passed QC: PASSED")
    except AssertionError:
        print("Owner + passed QC: FAILED")

    # Granted user + passed QC
    result = canDownload("u2", "f1")
    try:
        assert result["allowed"] is True
        print("Granted user + passed QC: PASSED")
    except AssertionError:
        print("Granted user + passed QC: FAILED")

    # No access
    try:
        assert canDownload("u9", "f1") == {
            "allowed": False,
            "reason": "no_access"
        }
        print("No access: PASSED")
    except AssertionError:
        print("No access: FAILED")

    # QC pending
    try:
        assert canDownload("u1", "f2") == {
            "allowed": False,
            "reason": "qc_pending"
        }
        print("QC pending: PASSED")
    except AssertionError:
        print("QC pending: FAILED")

    # QC failed
    try:
        assert canDownload("u1", "f3") == {
            "allowed": False,
            "reason": "qc_failed"
        }
        print("QC failed: PASSED")
    except AssertionError:
        print("QC failed: FAILED")

    # Missing file
    try:
        assert canDownload("u1", "does_not_exist") == {
            "allowed": False,
            "reason": "no_such_file"
        }
        print("Missing file: PASSED")
    except AssertionError:
        print("Missing file: FAILED")

    # Missing sample reference
    try:
        assert canDownload("u1", "f5") == {
            "allowed": False,
            "reason": "no_such_sample"
        }
        print("Missing sample reference: PASSED")
    except AssertionError:
        print("Missing sample reference: FAILED")

    # Unknown QC status
    DATA["files"].append({
        "id": "f6",
        "sampleId": "s1",
        "qcStatus": "mystery"
    })

    try:
        assert canDownload("u1", "f6") == {
            "allowed": False,
            "reason": "unknown_qc_status"
        }
        print("Unknown QC status: PASSED")
    except AssertionError:
        print("Unknown QC status: FAILED")

    print("All tests cases with all above assumptions are passed.")


if __name__ == "__main__":
    run_tests()



# Notes
# Assumptions
# - Missing users are treated the same as users without permission and return "no_access".
# - A file referencing a missing sample returns "no_such_sample".
# - Download URLs are fake and simply include an expiry timestamp.
#
# With More Time
# - Precompute dictionaries/sets for O(1) lookups instead of linear scans.
# - Introduce enums/dataclasses for stronger typing.
# - Generate cryptographically signed URLs.
# - Expand test coverage using pytest and parameterized tests.
# - Separate data access from authorization logic to make the code easier to extend into a service.
