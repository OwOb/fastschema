from typing import Any, AnyStr, TypeVar
from collections.abc import Callable, Mapping
from textwrap import indent
import re


__all__ = [
    'SchemaError',
    'BaseSchema',
    'BaseSingleSchema',
    'BaseMultiSchema',
    'Schema',
    'AllSchema',
    'AnySchema',
    'TypeSchema',
    'DictSchema',
    'IterableSchema',
    'PatternSchema',
    'RegexSchema',
    'CallableSchema',
    'OptionalSchema',
    'LiteralSchema'
]


class SchemaError(Exception):
    '''
    Base exception type of error during Schema validation.
    '''

    MAX_LENGTH: int = 256

    def __init__(self, msg: str = '', *errors: Exception, **kwargs: Any) -> None:
        self.msg : str = msg.format(**{k: self._ellipsis(repr(v)) for k, v in kwargs.items()})
        self.errors: tuple[Exception, ...] = errors

    @classmethod
    def _ellipsis(cls, string: str) -> str:
        if len(string) <= cls.MAX_LENGTH:
            return string
        return f'<{string[:cls.MAX_LENGTH - 5]}...>'

    def __str__(self) -> str:
        ret: list[str] = []
        if self.msg:
            ret.append(self.msg)
        for err in self.errors:
            ret.append(indent(f'{type(err).__name__}: {err}', '  '))
        return '\n'.join(ret)


T = TypeVar('T')
Iter = list[T] | set[T] | frozenset[T] | tuple[T, ...]

def _validate_all(data: Any, schemas: tuple['BaseSchema', ...]) -> Any:
    for schema in schemas:
        data = schema.validate(data)
    return data

def _validate_any(data: Any, schemas: tuple['BaseSchema', ...]) -> Any:
    errors: list[Exception] = []
    for schema in schemas:
        try:
            return schema.validate(data)
        except SchemaError as err:
            errors.append(err)
    raise SchemaError(
        'No schema in {schemas} can validate {data}',
        *errors,
        schemas = schemas,
        data = data
    )

def _validate_type(data: Any, schema: type) -> Any:
    # bool is a subclass of int in Python, but we do not want to consider them the same type
    if isinstance(data, schema) and not (isinstance(data, bool) and schema is int):
        return data
    raise SchemaError(
        'Type of {data} should be {expected}, but got {actual}',
        data = data,
        expected = schema.__name__,
        actual = type(data).__name__
    )

def _validate_dict(data: Any, schema: dict[Any, Any]) -> dict:
    # check type
    cls: type[dict] = type(schema)
    _validate_type(data, cls)
    # validate
    new: dict = cls()
    for skey, subschema in schema.items():
        is_optional: bool = False
        # optional case
        if isinstance(skey, OptionalSchema):
            skey = skey.schema
            is_optional = True
        # int, str, and literal value can be found directly
        if isinstance(skey, (int, str, LiteralSchema)):
            if isinstance(skey, LiteralSchema):
                skey = skey.schema
            # found key
            if skey in data:
                new[skey] = subschema.validate(new[skey] if skey in new else data[skey])
                continue
            # key not found
            if is_optional:
                continue
            raise SchemaError(
                'Key {key} not found in {data}',
                key = skey,
                data = data
            )
        # otherwise find the keys can be validated
        has_valid_key: bool = False
        for dkey, dvalue in data.items():
            if skey.is_valid(dkey):
                new[dkey] = subschema.validate(new.get(dkey, dvalue))
                has_valid_key = True
        if is_optional or has_valid_key:
            continue
        # key not found
        raise SchemaError(
            'There is no key can be validated {schema} in {data}',
            schema = skey,
            data = data
        )
    if len(new) != len(data):
        redundant_keys = set(data) - set(new)
        raise SchemaError(
            'Redundant {keys} found in {data}',
            keys = redundant_keys,
            data = data
        )
    return new

def _validate_iterable(data: Any, schema: Iter['BaseSchema']) -> Iter[Any]:
    # check type
    _validate_type(data, type(schema))
    # validate
    schema_tuple: tuple[BaseSchema] = tuple(schema)
    return type(data)(_validate_any(d, schema_tuple) for d in data)

def _validate_pattern(data: Any, schema: re.Pattern[AnyStr]) -> AnyStr:
    # check type
    _validate_type(data, type(schema.pattern))
    # matched
    if schema.fullmatch(data) is not None:
        return data
    # not matched
    raise SchemaError(
        '{data} dose not fully match {pattern}',
        data = data,
        pattern = schema.pattern
    )

def _validate_callable(data: Any, schema: Callable[[Any], bool]) -> Any:
    # call function
    if schema(data):
        return data
    # return false
    raise SchemaError(
        '{func}({data}) should return to True',
        func = schema.__name__,
        data = data
    )

def _validate_literal(data: Any, schema: Any) -> Any:
    # check equal, but bool and int are not equal
    if data == schema and not (isinstance(schema, bool) and type(schema) is int):
        return data
    # not equal
    raise SchemaError(
        '{data} does not equal {expected}',
        data = data,
        expected = schema
    )

def _build_validation(schema: Any) -> 'BaseSchema':
    # schema case
    if isinstance(schema, BaseSchema):
        return schema
    # type case
    if isinstance(schema, type):
        return TypeSchema(schema)
    # dict case
    if isinstance(schema, dict):
        return DictSchema(schema)
    # iterable case
    if isinstance(schema, (list, tuple, set, frozenset)):
        return IterableSchema(schema)
    # pattern case
    if isinstance(schema, re.Pattern):
        return PatternSchema(schema)
    # callable case
    if callable(schema):
        return CallableSchema(schema)
    # literal case
    return LiteralSchema(schema)


class BaseSchema:
    '''
    A base class of all types of schemas.
    '''

    def __repr__(self) -> str:
        return f'{type(self).__name__}()'

    def validate(self, data: Any) -> Any:
        '''Validate the data using schema, raise SchemaError when data is not valid'''
        raise NotImplementedError(f'Can not validate within {type(self).__name__}')

    def is_valid(self, data: Any) -> bool:
        '''Retuen the data can be valudated or not'''
        try:
            self.validate(data)
        except SchemaError:
            return False
        else:
            return True


class BaseSingleSchema(BaseSchema):
    '''
    A base class of schemas which only use one schema.
    '''

    def __init__(self, schema: Any) -> None:
        self._schema: Any = schema

    def __repr__(self) -> str:
        return f'{type(self).__name__}({repr(self._schema)})'

    def __hash__(self) -> int:
        return hash(self._schema)

    def __eq__(self, other: Any) -> bool:
        return type(self) is type(other) and self._schema == other._schema

    @property
    def schema(self) -> Any:
        '''Get the schema'''
        return self._schema


class BaseMultiSchema(BaseSchema):
    '''
    A base class of schemas which use multiple schemas.
    '''

    def __init__(self, *schemas: Any) -> None:
        self._schemas: tuple[BaseSchema, ...] = (
            tuple(_build_validation(schema) for schema in schemas)
        )

    def __repr__(self) -> str:
        return f'{type(self).__name__}({", ".join(map(repr, self._schemas))})'

    def __hash__(self) -> int:
        return hash(self._schemas)

    def __eq__(self, other: Any) -> bool:
        return type(self) is type(other) and self._schemas == other._schemas

    @property
    def schemas(self) -> tuple[BaseSchema, ...]:
        '''Get the schemas'''
        return self._schemas


class Schema(BaseSingleSchema):
    '''
    A schema for the data that will be validated.
    '''

    def __init__(self, schema: Any) -> None:
        self._schema: BaseSchema = _build_validation(schema)

    def validate(self, data: Any) -> Any:
        return self._schema.validate(data)


class AllSchema(BaseMultiSchema):
    '''
    Validate all schemas where all must be valid.
    '''

    def validate(self, data: Any) -> Any:
        return _validate_all(data, self._schemas)


class AnySchema(BaseMultiSchema):
    '''
    Validate all schemas where at least one must be valid.
    '''

    def validate(self, data: Any) -> Any:
        return _validate_any(data, self._schemas)


class TypeSchema(BaseSingleSchema):
    '''
    A schema just for type
    '''

    def __init__(self, schema: type) -> None:
        if not isinstance(schema, type):
            raise TypeError(f'Type of schema must be \'type\', but got \'{type(schema).__name__}\'')
        self._schema: type = schema

    def __repr__(self) -> str:
        return f'{type(self).__name__}({repr(self._schema)})'

    def validate(self, data: Any) -> Any:
        return _validate_type(data, self._schema)


class DictSchema(BaseSingleSchema):
    '''
    A schema just for dict
    '''

    def __init__(self, schema: dict[Any, Any]) -> None:
        if not isinstance(schema, dict):
            raise TypeError(f'Type of schema must be \'dict\', but got \'{type(schema).__name__}\'')
        self._schema: dict[int | str | OptionalSchema | LiteralSchema, BaseSchema] = type(schema)()
        for skey, sval in schema.items():
            if not isinstance(skey, (int, str, OptionalSchema, LiteralSchema)):
                skey = _build_validation(skey)
            self._schema[skey] = _build_validation(sval)

    def validate(self, data: Any) -> dict[Any, Any]:
        return _validate_dict(data, self._schema)


class IterableSchema(BaseSingleSchema):
    '''
    A schema just for iterable type
    '''

    def __init__(self, schema: Iter[Any]) -> None:
        if not isinstance(schema, (list, tuple, set, frozenset)):
            raise TypeError(
                f'Type of schema must be \'list\', \'tuple\', \'set\', '
                f'or \'frozenset\', but got \'{type(schema).__name__}\''
            )
        self._schema: Iter[BaseSchema] = type(schema)(_build_validation(s) for s in schema)

    def validate(self, data: Any) -> Iter:
        return _validate_iterable(data, self._schema)


class PatternSchema(BaseSingleSchema):
    '''
    A pattern that must be fully matched.
    '''

    def __init__(self, schema: re.Pattern[str | bytes]) -> None:
        if not isinstance(schema, re.Pattern):
            raise TypeError(
                f'Type of schema must be \'re.Pattern\', but got \'{type(schema).__name__}\''
            )
        self._schema: re.Pattern[str | bytes] = schema

    def __repr__(self) -> str:
        return f'{type(self).__name__}({repr(self._schema.pattern)})'

    @property
    def pattern(self) -> str | bytes:
        '''Get the pattern of the schema'''
        return self._schema.pattern

    def validate(self, data: Any) -> str | bytes:
        return _validate_pattern(data, self._schema)


class RegexSchema(PatternSchema):
    '''
    A regex pattern that must be fully matched.
    '''

    def __init__(self, schema: str | bytes, flags: int = 0) -> None:
        if not isinstance(schema, (str, bytes)):
            raise TypeError(
                f'Type of schema must be \'str\' or \'byte\', but got \'{type(schema).__name__}\''
            )
        self._schema: re.Pattern[str | bytes] = re.compile(schema, flags=flags)


class CallableSchema(BaseSingleSchema):
    '''
    A schema just for iterable type
    '''

    def __init__(self, schema: Callable[[Any], bool]) -> None:
        if not callable(schema):
            raise TypeError('The schema must be callable')
        self._schema = schema

    def __repr__(self) -> str:
        return f'{type(self).__name__}({repr(self._schema.__name__)})'

    def validate(self, data: Any) -> Any:
        return _validate_callable(data, self._schema)


class OptionalSchema(BaseSingleSchema):
    '''
    An optional key in a dict or data is None or can be validated.
    '''

    def __init__(self, schema: Any):
        if isinstance(schema, OptionalSchema):
            schema = schema._schema
        self._schema: int | str | BaseSchema = (
            schema if isinstance(schema, (int, str, LiteralSchema))
            else _build_validation(schema)
        )

    def validate(self, data: Any) -> Any:
        if data is None:
            return None
        return self._schema.validate(data)


class LiteralSchema(BaseSingleSchema):
    '''
    Use literal data in validation, not schema format.
    '''

    def validate(self, data: Any) -> Any:
        return _validate_literal(data, self._schema)
