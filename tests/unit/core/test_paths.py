from backend.paths import (
    BASE_DIR,
    DATA_DIR,
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    TEMP_DATA_DIR,
    EVALUATION_DIR,
    EVALUATION_RESULTS_DIR,
)


def test_project_root():

    assert (BASE_DIR / "backend").is_dir()

    assert (BASE_DIR / "tests").is_dir()

    assert (BASE_DIR / "requirements.txt").is_file()


def test_data_directory():

    assert DATA_DIR == BASE_DIR / "data"


def test_raw_data_directory():

    assert RAW_DATA_DIR == DATA_DIR / "raw"


def test_processed_data_directory():

    assert PROCESSED_DATA_DIR == DATA_DIR / "processed"


def test_temp_data_directory():

    assert TEMP_DATA_DIR == DATA_DIR / "temp"


def test_evaluation_directory():

    assert EVALUATION_DIR == BASE_DIR / "evaluation"


def test_evaluation_results_directory():

    assert EVALUATION_RESULTS_DIR == (
        EVALUATION_DIR / "results"
    )