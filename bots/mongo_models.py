from mongoengine import Document, StringField, BooleanField, DateTimeField, ListField, ReferenceField, DictField
import datetime


class Block(Document):
    title = StringField(required=True, max_length=100)
    type = StringField(choices=["start_block", "conditional_block", "midia_block", "tag_block", "opition_block", "input_block","contact_block", "end_block"], required=True)
    media = StringField(default=True, max_length=250)
    priority = BooleanField(default=False)
    is_active = BooleanField(default=True)

class Flux(Document):
    title = StringField(required=True, max_length=100)
    description = StringField(required=True, max_length=280)
    is_active = BooleanField(default=True)
    created_at = DateTimeField(default=datetime.now())
    blocks = ListField(ReferenceField('Block'))

class Session(Document):
    id_user = StringField(required=True)
    flux = ReferenceField(Flux, required=True)
    current_block = ReferenceField(Block)
    variables = DictField(default=dict)
    is_active = BooleanField(default=True)
    updated_at = DateTimeField(default=datetime.now())

class Transaction(Document):
    from_block = ReferenceField(Block)
    to_block = ReferenceField(Block)
    condition = StringField()