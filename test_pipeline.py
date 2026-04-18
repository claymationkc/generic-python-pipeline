import pytest
from pipeline import InputType, ReturnType, Pipeline

# ideas for a few transforms and input , output difference
# maybe a column that comes across as str but needs to be converted to int
# an aggregation of some sort
# think of other things that will change the shape of the input to a different return type
# SCHEMA IDEAS:
#   raw record: {"account_id": "123", "amount": "150.00", "status": "active", "timestamp": "2024-01-15"}
#   cleaned record: {"account_id": 123, "amount": 150.0, "is_active": True, "year": 2024}
#   Steps: str->int coercion, str->float coercion, status flag to bool, timestamp to year extraction


# first create fixtures for the input type and the return type to use across transformation tests
@pytest.fixture
def input_type() -> InputType:
    return {}


@pytest.fixture
def return_type() -> ReturnType:
    return {}


# TESTING ACROSS MANY SCHEMA EXPECTATIONS:
#
#   @pytest.mark.parametrize("raw,expected", [
#       ({"amount": "100"}, {"amount": 100.0}),
#       ({"amount": "0"},   {"amount": 0.0}),
#       ({"amount": "-5"},  {"amount": -5.0}),
#   ])
#   def test_amount_coercion(raw, expected): ...


# test to assert correct instantiation of the Pipeline class.
# HINT: check that self.transformations is an empty list (or equals the list you passed in), not None or something else.

# test to assert that the .pipe method appends the function to the end of the transformations
# HINT: check len(pipeline.transformations) before and after .pipe(), and check that the last element is the function you added.

# test to assert the input_type gets converted to the correct output_type

# test input type exception
# with pytest.raises(TypeError):
#   pipeline.run(wrong_input)
#

# test return type exception
# pipeline.pipe(add_column) so it intentionally produces the wrong
# pipeline.pipe(coerce_wrong_column) so it intentially breaks the contract
# with pytest.raises(TypeError):
#   pipeline.run(wrong_input)
