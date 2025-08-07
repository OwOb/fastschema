import json
import time

from fastschema import Schema as FSchema, SchemaError as FSchemaError
from schema import Schema, SchemaError

from json_fastschema import ytLiveChatTextMessageRendererSchema as ytLiveChatTextMessageRendererFSchema
from json_schema import ytLiveChatTextMessageRendererSchema



def main() -> None:
    """Main function"""
    # load testing json data
    load_start_time = time.time()
    with open('test.json', 'r', encoding='utf-8') as f:
        chat_list = json.load(f)
    load_end_time = time.time()
    print(f'Load data time: {load_end_time - load_start_time}')

    # prepare schema and fastschema
    sc = Schema([ytLiveChatTextMessageRendererSchema])
    fsc = FSchema([ytLiveChatTextMessageRendererFSchema])

    # testing schema
    schema_start_time = time.time()
    sc.validate(chat_list)
    schema_end_time = time.time()
    print(f'Schema time: {schema_end_time - schema_start_time}')

    # testing fastschema
    fastschema_start_time = time.time()
    fsc.validate(chat_list)
    fastschema_end_time = time.time()
    print(f'FSchema time: {fastschema_end_time - fastschema_start_time}')


if __name__ == '__main__':
    main()