# fastschema

An alternative to [schema](https://github.com/keleshev/schema). Compared to schema, which requires parsing the schema structure every time it validates, fastschema parses the schema structure beforehand during creation. For complex and extensive schemas, fastschema can reduce validation time by more than 10 times.

## Install
You can use the following command to get the full code and testing files:
```bash
git https://github.com/OwOb/fastschema
cd fastschema
```

## Example
```python3
from fastschema import (
    Schema,
    AllSchema as All,
    AnySchema as Any,
    OptionalSchema as Optional,
    SchemaError
)

schema = Schema(
    [
        {
            "name": And(str, len),
            "age": And(int, lambda n: 18 <= n <= 99),
            Optional("gender"): Any('male', 'female'),
        }
    ]
)

data = [
    {'name': 'Amy', 'age': 28, 'gender': 'female'},
    {'name': 'Bob', 'age': 42, 'gender': 'male'},
    {'name': 'Cat', 'age': 20}
]

valid_data = schema.validate(data)
assert schema.is_valid(data)
```
If the data is valid, `Schema.validate(data)` will return the validated data; otherwise, it will raise a `SchemaError` exception.
If you just want to check whether the data is valid, `Schema.is_valid(data)` will return `True` or `False`.

## Usage
### Types
```python3
>>> from fastschema import Schema

>>> Schema(int).validate(123)
123

>>> Schema(int).validate('123')
Traceback (most recent call last):
...
fastschema.SchemaError: Type of '123' should be 'int', but got 'str'

>>> Schema(str).validate('owo')
'owo'
```

### Dictionary / Optional
```python3
>>> from fastschema import (
    Schema,
    OptionalSchema as Optional
)

>>> data = {'integer': 123, 'string': 'owo'}

>>> Schema({'integer': int, 'string': str}).validate(data)
{'integer': 123, 'string': 'owo'}

>>> Schema({'integer': str, 'string': str}).validate(data)
Traceback (most recent call last):
...
fastschema.SchemaError: Type of 123 should be 'str', but got 'int'

>>> Schema({'integer': str}).validate(data)
Traceback (most recent call last):
...
fastschema.SchemaError: Redundant {'string'} found in {'integer': 123, 'string': 'owo'}

>>> Schema({'integer': int, 'string': str, 'list': list}).validate(data)
Traceback (most recent call last):
...
fastschema.SchemaError: Key 'list' not found in {'integer': 123, 'string': 'owo'}

>>> Schema({'integer': int, 'string': str, Optional('list'): list}).validate(data)
{'integer': 123, 'string': 'owo'}
```

### Container
```python3
>>> from fastschema import Schema

>>> Schema([int, str]).validate([123, 'owo', 456, 'ouo'])
[123, 'owo', 456, 'ouo']

>>> Schema({int, str}).validate({1, 2, 3, 4})
{1, 2, 3, 4}

>>> Schema([int, list]).validate([123, 'owo', 456, 'ouo'])
Traceback (most recent call last):
...
fastschema.SchemaError: No schema in (TypeSchema(<class 'int'>),) can validate 'owo'
  SchemaError: Type of 'owo' should be 'int', but got 'str'
```

### Callable
```python3
>>> from fastschema import Schema

>>> Schema(len).validate([123, 456])
[123, 456]

>>> Schema(lambda n: n > 100).validate(123)
123

>>> Schema(str.isdigit).validate('owo')
Traceback (most recent call last):
...
schema.SchemaError: isdigit('owo') should evaluate to True
```

### Regex
```python3
>>> import re

>>> from fastschema import (
    Schema,
    RegexSchema as Regex
)

>>> Schema(re.compile(r'\w+')).validate('owo')

>>> Schema([Regex(r'\w+')]).validate(['owo', 'ouo', 'oxo'])
['owo', 'ouo', 'oxo']

>>> Schema(Regex(r'\d+')).validate('owo')
Traceback (most recent call last):
...
fastschema.SchemaError: 'owo' dose not fully match '\\d+'
```

### Literal
```python3
>>> from fastschema import Schema

>>> Schema(123).validate(123)
123

>>> Schema(123).validate('owo')
Traceback (most recent call last):
...
fastschema.SchemaError: 'owo' does not equal 123

>>> Schema(['ouo', 'owo']).validate(['ouo', 'owo', 'owo', 'ouo'])
['ouo', 'owo', 'owo', 'ouo']
```

### Any / All
```python3
>>> from fastschema import (
    Schema,
    AllSchema as All,
    AnySchema as Any
)

>>> Schema(All(int, object, lambda n: n > 0)).validate(123)
123

>>> Schema(All(int, lambda n: n < 0)).validate(123)
Traceback (most recent call last):
...
fastschema.SchemaError: '<lambda>'(123) should return to True

>>> Schema(Any(int, str, list)).validate('owo')
'owo'

>>> Schema(Any(int, str, list)).validate({})
Traceback (most recent call last):
...
fastschema.SchemaError: No schema in (TypeSchema(<class 'int'>), TypeSchema(<class 'str'>), TypeSchema(<class 'list'>)) can validate {}
  SchemaError: Type of {} should be 'int', but got 'dict'
  SchemaError: Type of {} should be 'str', but got 'dict'
  SchemaError: Type of {} should be 'list', but got 'dict'
```

## Testing
The `test` directoy contains testing data and programs with both schema and fastschema. `test.json` is the test data, `json_schema.py` creates schema, `json_fastschema.py` creates fastschema schema, and `test.py` is the testing program.

### Result
| Load data | Use schema | Use fastschema |
| :---: | :---: | :---: |
| 0.37 s | 33.65 s | 2.94 s |
