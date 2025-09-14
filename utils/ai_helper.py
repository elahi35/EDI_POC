import openai
import json
from typing import Dict, Any, List

class AIHelper:
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        if api_key:
            openai.api_key = api_key
        self.model = "gpt-3.5-turbo"
    
    def generate_mapping_schema(self, edi_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate mapping schema using AI"""
        
        if not self.api_key:
            print("   ⚠️ No API key found, using basic mapping")
            return self._generate_basic_mapping(edi_data)
        
        try:
            prompt = self._create_mapping_prompt(edi_data)
            
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an EDI mapping expert. Create JSON mapping schemas for EDI transformations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            mapping_text = response.choices[0].message.content
            mapping_schema = json.loads(mapping_text)
            
            print("   🎯 AI mapping generated successfully")
            return mapping_schema
            
        except Exception as e:
            print(f"   ⚠️ AI mapping failed ({str(e)}), using basic mapping")
            return self._generate_basic_mapping(edi_data)
    
    def _create_mapping_prompt(self, edi_data: Dict[str, Any]) -> str:
        """Create prompt for AI mapping generation"""
        
        segments_summary = []
        for segment in edi_data.get('segments', [])[:10]:  # First 10 segments
            segments_summary.append({
                'id': segment['segment_id'],
                'element_count': segment['element_count']
            })
        
        transaction_type = edi_data.get('transaction_info', {}).get('transaction_type', 'Unknown')
        
        prompt = f"""
        Analyze this EDI {edi_data.get('file_type', 'X12')} document and create a mapping schema:
        
        Transaction Type: {transaction_type}
        Total Segments: {edi_data.get('segment_count', 0)}
        
        Key Segments:
        {json.dumps(segments_summary, indent=2)}
        
        Create a JSON mapping schema with:
        1. "mapping_rules": Array of segment-to-XML mappings
        2. "transformation_rules": Data transformation rules
        3. "validation_rules": Field validation requirements
        4. "business_rules": Business logic to apply
        
        Focus on common EDI-to-XML transformations. Return only valid JSON.
        """
        
        return prompt
    
    def _generate_basic_mapping(self, edi_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate basic mapping without AI"""
        
        transaction_type = edi_data.get('transaction_info', {}).get('transaction_type', '850')
        
        # Basic mapping rules based on transaction type
        mapping_rules = []
        
        if transaction_type == '850':  # Purchase Order
            mapping_rules = [
                {"source_segment": "ST", "target_element": "TransactionHeader", "transformation": "direct"},
                {"source_segment": "BEG", "target_element": "BeginningSegment", "transformation": "direct"},
                {"source_segment": "DTM", "target_element": "DateTime", "transformation": "date_format"},
                {"source_segment": "N1", "target_element": "PartyIdentification", "transformation": "direct"},
                {"source_segment": "PO1", "target_element": "BaselineItemData", "transformation": "direct"}
            ]
        else:
            # Generic mapping
            mapping_rules = [
                {"source_segment": "ST", "target_element": "TransactionSet", "transformation": "direct"},
                {"source_segment": "SE", "target_element": "TransactionTrailer", "transformation": "direct"}
            ]
        
        return {
            "mapping_rules": mapping_rules,
            "transformation_rules": [
                {"type": "date_format", "from": "YYMMDD", "to": "YYYY-MM-DD"},
                {"type": "currency", "decimal_places": 2}
            ],
            "validation_rules": [
                {"field": "transaction_type", "required": True},
                {"field": "control_number", "required": True, "type": "numeric"}
            ],
            "business_rules": [
                {"rule": "validate_party_codes", "description": "Ensure valid trading partner codes"},
                {"rule": "check_item_quantities", "description": "Validate item quantities are positive"}
            ]
        }
    
    def generate_test_cases(self, edi_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate test cases for validation"""
        
        test_cases = [
            {
                "name": "Valid Document Structure",
                "description": "Check if document has required segments",
                "test_type": "structure",
                "expected": True
            },
            {
                "name": "Segment Count Validation",
                "description": "Verify segment count matches trailer",
                "test_type": "count",
                "expected": edi_data.get('segment_count', 0)
            },
            {
                "name": "Transaction Type Validation",
                "description": "Verify transaction type is supported",
                "test_type": "transaction_type",
                "expected": edi_data.get('transaction_info', {}).get('transaction_type')
            }
        ]
        
        return test_cases