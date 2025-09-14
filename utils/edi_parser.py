import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Any
from pathlib import Path

class EDIParser:
    def __init__(self):
        self.segment_patterns = {
            'ISA': r'ISA\*.*?~',
            'GS': r'GS\*.*?~',
            'ST': r'ST\*.*?~',
            'SE': r'SE\*.*?~',
            'GE': r'GE\*.*?~',
            'IEA': r'IEA\*.*?~'
        }
    
    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """Parse EDI file and return structured data"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            return self._parse_content(content)
        
        except Exception as e:
            raise Exception(f"Failed to parse EDI file: {str(e)}")
    
    def _parse_content(self, content: str) -> Dict[str, Any]:
        """Parse EDI content into structured format"""
        
        # Detect EDI type
        edi_type = self._detect_type(content)
        
        # Split into segments
        segments = self._split_segments(content)
        
        # Parse each segment
        parsed_segments = []
        for segment in segments:
            if segment.strip():
                parsed_segment = self._parse_segment(segment)
                if parsed_segment:
                    parsed_segments.append(parsed_segment)
        
        # Extract transaction info
        transaction_info = self._extract_transaction_info(parsed_segments)
        
        return {
            'file_type': edi_type,
            'segments': parsed_segments,
            'transaction_info': transaction_info,
            'segment_count': len(parsed_segments),
            'raw_content': content
        }
    
    def _detect_type(self, content: str) -> str:
        """Detect EDI format type"""
        if 'ISA*' in content and 'GS*' in content:
            return 'X12'
        elif 'UNA:' in content or 'UNB+' in content:
            return 'EDIFACT'
        else:
            return 'UNKNOWN'
    
    def _split_segments(self, content: str) -> List[str]:
        """Split content into segments"""
        return [seg.strip() for seg in content.split('~') if seg.strip()]
    
    def _parse_segment(self, segment: str) -> Dict[str, Any]:
        """Parse individual segment"""
        elements = segment.split('*')
        if not elements:
            return None
        
        segment_id = elements[0]
        data_elements = elements[1:] if len(elements) > 1 else []
        
        return {
            'segment_id': segment_id,
            'elements': data_elements,
            'raw': segment,
            'element_count': len(data_elements)
        }
    
    def _extract_transaction_info(self, segments: List[Dict]) -> Dict[str, Any]:
        """Extract transaction metadata"""
        info = {
            'transaction_type': None,
            'control_number': None,
            'sender': None,
            'receiver': None,
            'date': None
        }
        
        for segment in segments:
            seg_id = segment['segment_id']
            elements = segment['elements']
            
            if seg_id == 'ISA' and len(elements) >= 13:
                info['sender'] = elements[5].strip()
                info['receiver'] = elements[7].strip()
                info['date'] = elements[8].strip()
            
            elif seg_id == 'ST' and len(elements) >= 2:
                info['transaction_type'] = elements[0].strip()
                info['control_number'] = elements[1].strip()
        
        return info
    
    def to_xml(self, edi_data: Dict[str, Any]) -> str:
        """Convert parsed EDI data to XML"""
        root = ET.Element("EDIDocument")
        root.set("type", edi_data.get('file_type', 'UNKNOWN'))
        
        # Add transaction info
        trans_elem = ET.SubElement(root, "TransactionInfo")
        for key, value in edi_data.get('transaction_info', {}).items():
            if value:
                elem = ET.SubElement(trans_elem, key.title())
                elem.text = str(value)
        
        # Add segments
        segments_elem = ET.SubElement(root, "Segments")
        for segment in edi_data.get('segments', []):
            seg_elem = ET.SubElement(segments_elem, "Segment")
            seg_elem.set("id", segment['segment_id'])
            
            for i, element in enumerate(segment['elements']):
                elem = ET.SubElement(seg_elem, f"Element{i+1:02d}")
                elem.text = element
        
        return ET.tostring(root, encoding='unicode', xml_declaration=True)
    
    def validate_edi(self, edi_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate EDI structure"""
        validation_results = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Check required segments
        segment_ids = [seg['segment_id'] for seg in edi_data.get('segments', [])]
        
        if 'ISA' not in segment_ids:
            validation_results['errors'].append("Missing ISA header segment")
            validation_results['is_valid'] = False
        
        if 'IEA' not in segment_ids:
            validation_results['errors'].append("Missing IEA trailer segment")
            validation_results['is_valid'] = False
        
        # Check segment count
        if len(segment_ids) < 3:
            validation_results['warnings'].append("Very short EDI document")
        
        return validation_results
