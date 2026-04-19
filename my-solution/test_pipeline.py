import pytest
from pipeline import (
    LoanInput,
    LoanOutput,
    Pipeline,
    coerce_column,
    drop_column,
    convert_field_enum_to_boolean,
)
from datetime import date
from dataclasses import asdict


# =================== FIXTURES ===========================
@pytest.fixture
def loan_input() -> LoanInput:
    return LoanInput


@pytest.fixture
def loan_output() -> LoanOutput:
    return LoanOutput


@pytest.fixture
def pipeline(loan_input, loan_output) -> Pipeline:
    return Pipeline(loan_input, loan_output)


@pytest.fixture
def valid_input() -> LoanInput:
    return LoanInput(
        serial="L-00123",
        amount="15000.00",
        open_date="2023-04-01",
        status="active",
        person_serial="M-88901",
        type="mortgage",
        garbage_column="drop_me",
    )


# =================== FIXTURES ===========================


# =================== HAPPY PATHS ===========================
def test_pipeline_init(pipeline):
    assert pipeline.transformations == []


# test to assert that the .pipe method appends the function to the end of the transformations
def test_pipe(pipeline):
    pipeline.pipe(drop_column)
    assert len(pipeline.transformations) == 1
    assert pipeline.transformations[-1] is drop_column

    pipeline.pipe(coerce_column)
    assert len(pipeline.transformations) == 2
    assert pipeline.transformations[-1] is coerce_column


def test_pipe_chaining(pipeline):
    result = pipeline.pipe(lambda d: drop_column("col", d)).pipe(
        lambda d: coerce_column("col2", d, str, int)
    )

    assert len(pipeline.transformations) == 2
    assert result is pipeline


@pytest.mark.parametrize(
    "raw,expected",
    [
        ({"amount": "100"}, {"amount": 100.0}),
        ({"amount": "0"}, {"amount": 0.0}),
        ({"amount": "-5"}, {"amount": -5.0}),
    ],
)
def test_amount_coercion(raw, expected):
    result = coerce_column("amount", raw, str, float)
    assert result == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        ({"open_date": "2024-02-01"}, {"open_date": date(2024, 2, 1)}),
        ({"open_date": "2025-01-01"}, {"open_date": date(2025, 1, 1)}),
        ({"open_date": "2023-11-25"}, {"open_date": date(2023, 11, 25)}),
    ],
)
def test_date_coercion(raw, expected):
    result = coerce_column("open_date", raw, str, date.fromisoformat)
    assert result == expected


# test coercion exception


def test_drop_column():
    input = {"amount": 100, "bad_column": "12345"}
    result = drop_column("bad_column", input)
    assert result == {"amount": 100}


# test input type exception
def test_pipeline_input_dataclass_shape_exception():
    with pytest.raises(TypeError):
        input = LoanInput(
            "12345",
            "20000.00",
            "2025-01-01",
            "active",
            "123456",
            "auto",
            "garbage",
            "extra",
        )


def test_pipeline_success(pipeline, valid_input):

    pipeline.pipe(lambda d: coerce_column("amount", d, str, float)).pipe(
        lambda d: coerce_column("open_date", d, str, date.fromisoformat)
    ).pipe(lambda d: drop_column("garbage_column", d)).pipe(
        lambda d: convert_field_enum_to_boolean(("active"), d, "status", "is_active")
    )

    assert len(pipeline.transformations) == 4

    output = pipeline.run(valid_input)

    assert output == LoanOutput(
        serial="L-00123",
        amount=15000.00,
        open_date=date(2023, 4, 1),
        is_active=True,
        person_serial="M-88901",
        type="mortgage",
    )


@pytest.mark.parametrize(
    "raw,expected",
    [
        ({"amount": "0.0"}, {"amount": 0.0}),
        ({"amount": "-5"}, {"amount": -5.0}),
    ],
)
def test_falsy_but_valid_values(raw, expected):
    output = coerce_column("amount", raw, str, float)
    assert output == expected


def test_drop_column_missing_key(valid_input):
    input = asdict(valid_input)
    output = drop_column("nonexistent", input)
    assert "nonexistent" not in output


def test_convert_field_enum_to_boolean_false():
    input = {"status": "inactive"}
    output = convert_field_enum_to_boolean(("active"), input, "status", "is_active")
    assert output.get("is_active") is not None
    assert output.get("status", None) is None
    assert output["is_active"] is False


def test_convert_field_enum_to_boolean_true():
    input = {"status": "active"}
    output = convert_field_enum_to_boolean(("active"), input, "status", "is_active")
    assert output.get("is_active") is not None
    assert output.get("status", None) is None
    assert output["is_active"] is True


# =================== HAPPY PATHS ===========================


# =================== SAD PATHS ===========================
def test_coerce_column_unconvertible_value():
    """Test ValueError is surfaced when a type can't be coerced"""
    input = {"amount": "abc"}
    with pytest.raises(ValueError):
        output = coerce_column("amount", input, str, float)


def test_coercion_exception():
    input = {"amount": 100.00}
    with pytest.raises(ValueError):
        result = coerce_column("amount", input, str, float)


def test_pipeline_dirty_input_exception(pipeline):
    input = {"amount": "123453.00", "loan_serial": "12345"}
    with pytest.raises(TypeError):
        pipeline.run(input)


def test_pipeline_output_contract_broken(pipeline, valid_input):

    pipeline.pipe(lambda d: coerce_column("amount", d, str, float)).pipe(
        lambda d: coerce_column("open_date", d, str, date.fromisoformat)
    ).pipe(lambda d: drop_column("garbage_column", d)).pipe(
        lambda d: convert_field_enum_to_boolean(("active"), d, "status", "is_active")
    ).pipe(
        lambda d: {**d, "bad_column": "bad_data"}
    )

    with pytest.raises(TypeError):
        output = pipeline.run(valid_input)


def test_pipeline_no_transforms(pipeline, valid_input):
    with pytest.raises(ValueError):
        output = pipeline.run(valid_input)
