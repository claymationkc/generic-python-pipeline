# first we will create a generic pipeline class. this pipeline should inject an extract, transform, load dependencies.
from typing import Protocol, Callable, TypeVar, Generic, Dict
from dataclasses import dataclass, make_dataclass, fields, field, asdict
import logging
from datetime import date

logging.basicConfig(
    level=logging.DEBUG,
    filename="pipeline.log",
    filemode="a",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

T = TypeVar("T")
R = TypeVar("R")


class Pipeline(Generic[T, R]):

    def __init__(
        self,
        input_type: type[T],
        output_type: type[R],
        transformations: list[Callable[[dict], dict]] | None = None,
    ):
        # Made the default explicit to None for transformations
        self.transformations = transformations if transformations is not None else []
        self.input_type = input_type
        self.output_type = output_type

    def run(self, input: T) -> R:

        # reduce(lambda acc, fn: fn(acc), self.transformations, input)

        if not isinstance(input, self.input_type):
            raise TypeError(f"expected {self.input_type} but got {type(input)}")

        expected_fields = fields(self.input_type)

        for field in expected_fields:
            if not hasattr(input, field.name):
                raise TypeError(f"field {field.name} not in input")
            if not field.type == type(getattr(input, field.name)):
                raise TypeError(
                    f"field {input[field.name]} is not of the expected type"
                )

        input = asdict(input)
        logging.info(f"{input}")
        output = input

        if self.transformations == [] and self.input_type != self.output_type:
            raise ValueError(
                f"no transforms. the input_type does not match the output_type"
            )

        for func in self.transformations:
            input = func(input)

        try:
            output = self.output_type(**input)
        except TypeError as e:
            raise e

        return output

    def pipe(
        self,
        fn: Callable[[dict], dict],
    ) -> "Pipeline":
        self.transformations.append(fn)
        return self


# ====================== TRANSFORMS ============================
def coerce_column(column_name: str, dic: dict, from_type: type, to_type: type) -> dict:
    if column_name not in dic:
        raise KeyError

    if not isinstance(dic[column_name], from_type):
        raise ValueError(
            f"column type: {type(dic[column_name])}, column_name: {column_name} is not of type {from_type}"
        )

    try:
        dic[column_name] = to_type(dic[column_name])
    except ValueError as e:
        raise e

    return dic


def drop_column(column_name: str, dic: dict) -> dict:
    if dic.get(column_name, None):
        del dic[column_name]

    return dic


def convert_field_enum_to_boolean(
    true_values: tuple[str], dic: dict, old_column_name: str, new_column_name: str
) -> dict:
    dic[new_column_name] = True if dic[old_column_name] in true_values else False
    dic = drop_column(old_column_name, dic)
    return dic


def convert_codes_to_descriptions(
    enums: tuple[str], d: dict, mapping: list[dict[str], str]
) -> dict: ...


# ====================== DATACLASS DEFS ============================
@dataclass
class LoanInput:
    serial: str
    amount: str
    open_date: str
    status: str
    person_serial: str
    type: str
    garbage_column: str


@dataclass
class LoanOutput:
    serial: str
    amount: float
    open_date: date
    is_active: bool
    person_serial: str
    type: str


@dataclass
class PersonInput:
    serial: str
    amount: str
    birth_day: str
    status: str
    type: str


@dataclass
class PersonOutput:
    serial: str
    amount: float
    birth_date: date
    is_active: bool
    type: str


# ====================== MAIN ============================
def main():
    pipeline = Pipeline(
        LoanInput,
        LoanOutput,
        transformations=[
            lambda d: coerce_column("amount", d, str, float),
            lambda d: coerce_column("open_date", d, str, date.fromisoformat),
            lambda d: drop_column("garbage_column", d),
            lambda d: convert_field_enum_to_boolean(
                ("active"), d, "status", "is_active"
            ),
        ],
    )

    loans = [
        LoanInput(
            serial="L-00123",
            amount="15000.00",
            open_date="2023-04-01",
            status="active",
            person_serial="M-88901",
            type="mortgage",
            garbage_column="drop_me",
        ),
        LoanInput(
            serial="L-00456",
            amount="5500.50",
            open_date="2024-01-15",
            status="inactive",
            person_serial="M-88902",
            type="auto",
            garbage_column="junk",
        ),
        LoanInput(
            serial="L-00789",
            amount="250000.00",
            open_date="2022-06-20",
            status="active",
            person_serial="M-88903",
            type="home",
            garbage_column="trash",
        ),
        LoanInput(
            serial="L-01012",
            amount="0.00",
            open_date="2025-02-10",
            status="pending",
            person_serial="M-88904",
            type="personal",
            garbage_column="remove",
        ),
    ]

    results = []
    for i, loan in enumerate(loans):
        run = i + 1
        logging.info(f"Run {run} start")
        output = pipeline.run(loan)
        results.append(output)
        logging.info(f"Run {run} done")

    for result in results:
        print(result)


if __name__ == "__main__":
    main()
