"""Version1 logical assessment schemas; technical text/decimal bounds, not clinical limits."""
from decimal import Decimal, InvalidOperation
import math
import unicodedata

from jsonschema import Draft202012Validator
from apps.engagements.commands import CommandError


TEXT = {'type': 'string', 'minLength': 1, 'maxLength': 2000}
DECIMAL = {'type': 'string', 'maxLength': 32, 'pattern': r'^(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$'}
BASE = {'age_years': {'type': 'integer', 'minimum': 0, 'maximum': 2147483647},
    'height_cm': DECIMAL, 'weight_kg': DECIMAL, 'goal': TEXT,
    'training_level': {'enum': ['BEGINNER','INTERMEDIATE','ADVANCED']}, 'experience_text': TEXT,
    'gender': {'type': 'string', 'maxLength': 80}, 'dietary_preferences': {'type': 'string', 'maxLength': 2000},
    'food_budget_toman': {'type': 'integer', 'minimum': 0}}
TRAINING = {'training_location': TEXT, 'equipment': {'oneOf': [TEXT, {'type': 'array', 'minItems': 1,
    'maxItems': 30, 'items': {'type':'string','minLength':1,'maxLength':160}}]},
    'available_days': {'type': 'array', 'minItems': 1, 'maxItems': 7, 'uniqueItems': True,
        'items': {'type':'integer','minimum':0,'maximum':6}}}
NUTRITION = {'activity_level': {'enum': ['SEDENTARY','LIGHT','MODERATE','HIGH']}}


def declared_age(value):
    # JSON Schema integers include integral JSON floats (17.0 / 17e0).
    # Normalize once before eligibility decisions so representation cannot
    # bypass the same age policy later used by schema validation.
    if type(value) not in (int,float) or (type(value) is float and (not math.isfinite(value) or not value.is_integer())):
        raise CommandError('INVALID_ASSESSMENT',400)
    if not 0 <= value <= 2147483647:
        raise CommandError('INVALID_ASSESSMENT',400)
    return int(value)


def initial_schema(service_type):
    if service_type not in {'TRAINING','NUTRITION'}:
        raise CommandError('INVALID_SERVICE',400)
    extra = TRAINING if service_type == 'TRAINING' else NUTRITION
    return {'$schema': 'https://json-schema.org/draft/2020-12/schema', 'type':'object',
        'properties': {**BASE, **extra}, 'additionalProperties':False,
        'required':['age_years','height_cm','weight_kg','goal','training_level','experience_text', *extra]}


def assessment_schema(kind,service_type,*,partial=False):
    if kind=='INITIAL':
        schema=initial_schema(service_type)
        if partial:schema={**schema,'required':[]}
        return schema
    if kind!='SENSITIVE':raise CommandError('NOT_FOUND',404)
    fields={'injuries':TEXT,'medical_limitations':TEXT}
    if service_type=='NUTRITION':fields['food_allergies']=TEXT
    return {'type':'object','properties':fields,'additionalProperties':False}


def validate_section(payload,kind,service_type,*,partial=False):
    schema=assessment_schema(kind,service_type,partial=partial)
    if not isinstance(payload,dict):raise CommandError('INVALID_ASSESSMENT',400)
    if kind=='INITIAL' and 'age_years' in payload:payload['age_years']=declared_age(payload['age_years'])
    if not Draft202012Validator(schema).is_valid(payload):raise CommandError('INVALID_ASSESSMENT',400)
    try:
        for field in ('height_cm','weight_kg'):
            if field in payload and (not Decimal(payload[field]).is_finite() or Decimal(payload[field])<=0):raise ValueError
        for value in payload.values():
            for text in value if isinstance(value,list) else [value]:
                if isinstance(text,str) and (not text.strip() or any(unicodedata.category(c) in {'Cc','Cs'} and c not in '\n\t' for c in text)):
                    raise ValueError
    except (InvalidOperation,ValueError):raise CommandError('INVALID_ASSESSMENT',400) from None
    return schema


def validate_initial(payload, service_type):
    return validate_section(payload,'INITIAL',service_type)
