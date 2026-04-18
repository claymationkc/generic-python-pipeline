# first we will create a generic pipeline class. this pipeline should inject an extract, transform, load dependencies.
from typing import Protocol, Callable

# I actually think the below is a good design maybe but it's not what the prompt is asking for. Just now realizing I should build a pipeline that runs end to end and expects a very specific schema type and produces a clear return that matches the defined return type.
# class Extractor(Protocol):
#     def extract(self, source) -> None: ...  # what is a generic type for source?


# class Transformer(Protocol):
#     def transform(self, records: list[dict]) -> None: ...


# class Loader(Protocol):
#     def load(self, records: list[dict]) -> None: ...


# class Pipeline:
#     def __init__(self, extractor: Extractor, transformer: Transformer, loader: Loader):
#         self.extractor = extractor
#         self.transformer = transformer
#         self.loader = loader

#     def run(self, source, destination):
#         extracted = self.extractor.extract()
#         transformed = self.transformer.transform()
#         loaded = self.loader.load()


# this will be the input type for the pipeline. I assume we generate some type of dataclass? OR TODO should this just define a generic object structure and then we can pass specific types later
class InputType:
    pass


# this will be the return type for the pipeline. I assume we generate some type of dataclass? OR TODO should this just define a generic object structure and then we can pass specific types later
class ReturnType:
    pass


# not sure we need this heavy lifting right now. can just pass a direct function for now and then decide later if we want to formalize the transformation definition
# an actual class that defines the transformation. should be a dict with a name, description describing the transformation, and the actual function implemenation. We should create a transformation factory.
# class TransformerType:
#     pass


# # here is where the transformation factory will be implemented
# class TransformationFactory:
#     pass


class Pipeline:

    def __init__(
        self,
        transformations: list[Callable[[dict], dict]],
        input_type: InputType,
        return_type: ReturnType,
    ):
        self.transformations = (
            transformations | []
        )  # TODO is this the right way to default?
        self.input_type = input_type
        self.return_type = return_type

    def run(self, input: InputType, output_type: ReturnType) -> ReturnType:
        # some type of loop OR TODO we could use functools.reduce() output = reduce(lambda res, f: f(res), functions, input)
        # make sure input is of the same shape as InputType. if input.shape != input_type then raise exception(TypeError)
        for func in self.transformations:
            output = func(
                input
            )  # how is this materializing? should a generator be used in some way? the original dataset is already in memory but what about each transformation step? are we basically holding a copy in memory for each transform step?
        # TODO if output shape == output_type then return otherwise raise
        return output  # TODO obviously need some type checking here to make sure data matches the ReturnType
        # raise exception(TypeError) - python syntax

    def pipe(
        self,
        fn: Callable[[dict], dict],
    ):  # TODO this function is to add transforms. should we allow transforms on instantiation and here or just here? does it matter?
        self.transformations.append(fn)
        return self  # this allows methods to be chained for cleaner transformation additions, what does it do if no chaining happens?


# TODO define transformation functions. we could pass them as lambdas but that would make testing much harder so let's define them
# ====================== TRANSFORMS ============================
