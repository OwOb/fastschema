# fastschema

[schema](https://github.com/keleshev/schema) 的替代品。相較於 schema 在每次的驗證都需解析模式的結構，fastschema 會在建立的時候事先解析模式的結構，在複雜且大量的結構模式上，fastschema 能減少超過 10 倍的驗證時間。

## 安裝

你可以使用下列指令取得完整程式碼及測試檔：
```bash
git https://github.com/OwOb/fastschema
cd fastschema
```

## 範例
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
如果資料有效，`Schema.validate(data)` 會回傳已驗證的資料，否則將引發 `SchemaError` 異常。
如果您只想檢查資料是否有效，`Schema.is_valid(data)` 將傳回 `True` 或 `False`。

## 功能
### 類型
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

### 字典／可選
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

### 容器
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

### 函數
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

### 正規表達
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

### 字面量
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

### 任意／皆是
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

## 測試
在資料夾 `test` 中包含與 schema 一同測試的資料與程式，`test.json` 為測試資料，`json_schema.py` 建立 schema 的模式，`json_fastschema.py` 建立 fastschema 的模式，`test.py` 為測試程式。

### 結果
| 載入資料 | 使用 schema 驗證 | 使用 fastschema 驗證 |
| :---: | :---: | :---: |
| 0.37 秒 | 33.65 秒 | 2.94 秒 |
