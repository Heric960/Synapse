from mongo_models import Block
from typing import Optional, Any, Dict

class Block:
    def __init__(
                    self, 
                    title: str, 
                    type: str, 
                    is_active: bool,
                    next_block_id: Optional[str] = None,
                    media: Optional[str] = None,
                    priority: Optional[str] = None,
                    options: Optional[Dict[str, str]] = None,
                    conditons: Optional[Any] = None
                ):
        
        
        self.title = title
        self.type = type
        self.is_active = is_active

        self.next_block_id = next_block_id
        self.media = media
        self.priority = priority
        self.options = options
        self.conditons = conditons

        self.block_handlers = {
            "start_block": self._handle_start_block,
            "conditional_block": self._handle_conditional_block,
            "midia_block": self._handle_midia_block,
            "tag_block": self._handle_tag_block,
            "opition_block": self._handle_opition_block,
            "input_block": self._handle_input_block,
            "contact_block": self._handle_contact_block,
            "end_block": self._handle_end_block,
        }

    def process_block(self, client_intent: str = None, context_data: Dict[str, Any] = None) -> Optional[str]:
        if not self.is_active:
            return self.next_block_id
        
        handler = self.block_handlers.get(self.type)

        if not handler:
            raise ValueError(f"Invalid type: {self.type}")
        
        return handler(client_intent, context_data)
    
    def _handle_start_block(self, client_intent, context_date: Dict[str, Any]) -> Optional[str]:
        if client_intent:
            return self.next_block_id
        
        return None
            
    def _handle_conditional_block(self, client_intent: str, context_data: Dict[str, Any]) -> Optional[str]:
        if not self.conditons:
            raise ValueError("Conditional block requires 'conditions' logic.")
        
        key = self.conditons['if_key']
        expected_value = self.conditons['is_value']

        if context_data.get(key) == expected_value:
            return self.conditons.get('true_id')
        else: 
            return self.conditons.get('false_id')

    def _handle_midia_block(self, client_intent: str, context_data: Dict[str, Any]) -> Optional[str]:
        return self.media, self.next_block_id

    def _handle_tag_block(self, client_intent: str, context_data: Dict[str, Any]) -> Optional[str]:
        tag_value = self.title or self.priority

        if tag_value is None:
            return self.next_block_id

        context_data['flow_priority'] = tag_value

        if 'flow_tags' not in context_data:
            context_data['flow_tags'] = []

        if tag_value not in context_data['flow_tags']:
            context_data['flow_tags'].append(tag_value)

        return self.next_block_id   

    def _handle_opition_block(self, client_intent: str, context_data: Dict[str, Any]) -> Optional[str]:
        if not self.options:
            return self.next_block_id
        key = self.options['if_key']
        if not key:
            return self.next_block_id
        
        user_value = context_data.get(key)
        if not user_value:
            return self.next_block_id
            

    def _handle_input_block(self, client_intent=None, block=None):
        if client_intent:
            self.next_block(block)
            return client_intent 
        
        return
    
    def _handle_contact_block(self, attendant=None, block=None):
        return
