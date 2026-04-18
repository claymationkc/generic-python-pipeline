import pytest
from pipeline import InputType, ReturnType, Pipeline

# ideas for a few transforms and input , output difference
# maybe a column that comes across as str but needs to be converted to int
# an aggregation of some sort
# think of other things that will change the shape of the input to a different return type


# first create fixtures for the input type and the return type to use across transformation tests
@pytest.fixture
def input_type() -> InputType:
    return {}


@pytest.fixture
def return_type() -> ReturnType:
    return {}


# test to assert correct instantiation of the Pipeline class.

# test to assert that the .pipe method appends the function to the end of the transformations

# test to assert the input_type gets converted to the correct output_type

# test input type exception

# test return type exception
