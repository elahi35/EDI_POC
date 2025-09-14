import pytest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))

from utils.edi_parser import EDIParser
from utils.ai_helper import AIHelper
from utils.xslt_generator import XSLTGenerator

class TestEDIParser:
    def setup_method(self):
        self.parser = EDIParser()
        self.sample_edi = """ISA*00*          *00*          *ZZ*SENDER         *ZZ*RECEIVER       *210301*1200*U*00401*000000001*0*P*>~
GS*PO*SENDER*RECEIVER*20210301*1200*1*X*004010~
ST*850*0001~
BEG*00*SA*PO12345***20210301~
SE*4*0001~
GE*1*1~
IEA*1*000000001~"""
    
    def test_detect_type(self):
        """Test EDI type detection"""
        result = self.parser._detect_type(self.sample_edi)
        assert result == 'X12'
    
    def test_split_segments(self):
        """Test segment splitting"""
        segments = self.parser._split_segments(self.sample_edi)
        assert len(segments) == 7
        assert segments[0].startswith('ISA*')
    
    def test_parse_segment(self):
        """Test individual segment parsing"""
        segment = "ST*850*0001"
        result = self.parser._parse_segment(segment)
        assert result['segment_id'] == 'ST'
        assert result['elements'] == ['850', '0001']
    
    def test_parse_content(self):
        """Test full content parsing"""
        result = self.parser._parse_content(self.sample_edi)
        assert result['file_type'] == 'X12'
        assert len(result['segments']) == 7
        assert result['transaction_info']['transaction_type'] == '850'

class TestAIHelper:
    def setup_method(self):
        self.ai_helper = AIHelper()
        self.sample_data = {
            'file_type': 'X12',
            'segments': [
                {'segment_id': 'ST', 'elements': ['850', '0001'], 'element_count': 2}
            ],
            'transaction_info': {'transaction_type': '850'},
            'segment_count': 1
        }
    
    def test_basic_mapping_generation(self):
        """Test basic mapping generation"""
        result = self.ai_helper._generate_basic_mapping(self.sample_data)
        assert 'mapping_rules' in result
        assert 'transformation_rules' in result
        assert len(result['mapping_rules']) > 0

class TestXSLTGenerator:
    def setup_method(self):
        self.generator = XSLTGenerator()
        self.sample_schema = {
            'mapping_rules': [
                {'source_segment': 'ST', 'target_element': 'TransactionHeader', 'transformation': 'direct'}
            ]
        }
        self.sample_edi_data = {
            'transaction_info': {'transaction_type': '850'}
        }
    
    def test_xslt_generation(self):
        """Test XSLT generation"""
        result = self.generator.generate_xslt(self.sample_schema, self.sample_edi_data)
        assert '<?xml version="1.0" encoding="UTF-8"?>' in result
        assert 'xsl:stylesheet' in result
        assert 'TransactionHeader' in result

if __name__ == "__main__":
    pytest.main([__file__])