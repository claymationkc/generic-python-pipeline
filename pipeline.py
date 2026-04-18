# first we will create a generic pipeline class. this pipeline should inject an extract, transform, load dependencies.
from typing import Protocol, Callable, TypeVar, Generic, Dict
from dataclasses import dataclass, make_dataclass, field
import logging


# this will be the input type for the pipeline. I assume we generate some type of dataclass? OR TODO should this just define a generic object structure and then we can pass specific types later
# ANSWER: both instincts are right, but they solve different problems.
# Plain class = a marker/label, not inspectable at runtime.
# @dataclass = gives you __annotations__ (field names + types) that you can inspect at runtime with dataclasses.fields().
# TypedDict = dict-compatible, good for JSON/record data, inspectable via __annotations__ too.
# The most extensible pattern: define InputType and ReturnType as @dataclass, then make Pipeline generic with TypeVar.
# Example shape: T = TypeVar("T") / R = TypeVar("R") / class Pipeline(Generic[T, R])
# Then InputType and ReturnType become concrete dataclasses you pass as the T and R — any schema, fully swappable.
T = TypeVar("T")
R = TypeVar("R")


# TODO make this an explicit dataclass with the correct shape we are expecting for all input types for this simple pipeline example
@dataclass
class InputType:
    name: str
    columns: Dict[dict[str, str]] = field(default_factory=dict)


# TODO make this an explicit dataclass with the correct shape we are expecting for all return types for this simple pipeline example
@dataclass
class ReturnType:
    name: str
    columns: Dict[dict[str, str]] = field(default_factory=dict)


class Pipeline(Generic[T, R]):

    def __init__(
        self,
        input_type: T,
        return_type: R,
        transformations: list[Callable[[dict], dict]] | None = None,
    ):
        # Made the default explicit to None for transformations
        self.transformations = transformations if transformations is not None else []
        self.input_type = input_type
        self.return_type = return_type

    def run(self, input: T) -> R:
        # DESIGN NOTE: output_type as a run() parameter vs a constructor parameter is a meaningful choice.
        # If the pipeline is generic (Pipeline[T, R]), the output type is fixed at construction — run() just returns R.
        # Passing output_type here makes it flexible but loses static type safety (mypy can't verify the return).
        # For the interview: pick one and be ready to explain the tradeoff.

        # some type of loop OR TODO we could use functools.reduce() output = reduce(lambda res, f: f(res), functions, input)
        # functools.reduce answer: yes, this is the idiomatic functional approach.
        # reduce(lambda acc, fn: fn(acc), self.transformations, input)
        # It's equivalent to your loop but expresses "fold a list of functions over a value" more explicitly.
        # Trade-off: reduce is harder to debug (no named loop variable); the loop is easier to add error context to.

        # make sure input is of the same shape as InputType. if input.shape != input_type then raise exception(TypeError)
        # SHAPE CHECKING: for a @dataclass, use isinstance(input, self.input_type) — that checks the type at runtime.
        # For field-level checking (right fields, right types): use dataclasses.fields(self.input_type) to get expected fields,
        # then check hasattr(input, field.name) for each. For deeper type checking per field, look at field.type vs type(getattr(input, field.name)).
        # TypedDict: check that all keys in input_type.__annotations__ exist in the dict and have matching value types.

        if not isinstance(input, self.input_type):
            raise Exception(TypeError)  # TODO make this more explicit for input_type

        output = input

        if self.transformations == []:
            return (
                output  # TODO - should we return here OR should we raise an exception?
            )

        for func in self.transformations:
            input = func(input)

            # MEMORY ANSWER: if each transform returns a new dict (functional/immutable style), yes — each step holds a full copy.
            # For small datasets in an interview: fine, prefer immutability for safety.
            # For large datasets: mutate in place (input[key] = new_value) to avoid copies, but you lose the ability to inspect intermediate states.
            # Generator answer: generators help when you have a *stream* of records (yield one at a time).
            # Here you have one record passing through N steps — a generator per step isn't the right tool.
            # Generators become powerful in Day 2 when you process thousands of events one at a time without loading all into memory.

            # COLUMN-SPECIFIC TRANSFORMS: the current signature Callable[[dict], dict] already supports this naturally.
            # A column transform is just a function that touches one key and returns the whole dict unchanged otherwise.
            # More explicit pattern: wrap column transforms as ColumnTransform(col="amount", fn=lambda x: x / 100)
            # where __call__ applies fn only to dict[col] and passes the rest through untouched.
            # This makes it self-documenting: you can log "applying ColumnTransform on 'amount'" in your error handling.

        if not isinstance(output, self.output_type):
            raise Exception(TypeError)  # TODO make this more explicit for output_type

        return output

    def pipe(
        self,
        fn: Callable[[dict], dict],
    ) -> "Pipeline":
        self.transformations.append(fn)
        return self


# TODO define transformation functions. we could pass them as lambdas but that would make testing much harder so let's define them
# ====================== TRANSFORMS ============================
