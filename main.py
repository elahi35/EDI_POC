
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from config import Config
from utils.edi_parser import EDIParser
from utils.ai_helper import AIHelper
from utils.xslt_generator import XSLTGenerator
import json
from pathlib import Path

class EDIAIProcessor:
    def __init__(self):
        self.config = Config()
        self.edi_parser = EDIParser()
        self.ai_helper = AIHelper(self.config.OPENAI_API_KEY)
        self.xslt_generator = XSLTGenerator()
        
        # Create directories
        Path(self.config.INPUT_DIR).mkdir(exist_ok=True)
        Path(self.config.OUTPUT_DIR).mkdir(exist_ok=True)
        Path(self.config.TEMPLATE_DIR).mkdir(exist_ok=True)
    
    def process_workflow(self, input_file: str):
        """Complete EDI processing workflow"""
        print("🤖 Starting EDI AI Processing...")
        
        try:
            # Step 1: Parse EDI file
            print("📖 Step 1: Parsing EDI file...")
            edi_data = self.edi_parser.parse_file(input_file)
            print(f"   Found {len(edi_data.get('segments', []))} segments")
            
            # Step 2: Generate mapping with AI
            print("🧠 Step 2: Generating AI mapping...")
            mapping_schema = self.ai_helper.generate_mapping_schema(edi_data)
            
            # Step 3: Generate XSLT
            print("⚙️ Step 3: Creating XSLT transformation...")
            xslt_content = self.xslt_generator.generate_xslt(mapping_schema, edi_data)
            
            # Step 4: Convert to XML
            print("📄 Step 4: Converting to XML...")
            xml_output = self.edi_parser.to_xml(edi_data)
            
            # Step 5: Save outputs
            print("💾 Step 5: Saving output files...")
            self._save_outputs(mapping_schema, xslt_content, xml_output)
            
            print("✅ Processing completed successfully!")
            self._show_results()
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    def _save_outputs(self, schema, xslt, xml):
        """Save all output files"""
        output_dir = Path(self.config.OUTPUT_DIR)
        
        # Save mapping schema
        with open(output_dir / 'mapping_schema.json', 'w') as f:
            json.dump(schema, f, indent=2)
        
        # Save XSLT
        with open(output_dir / 'transformation.xslt', 'w') as f:
            f.write(xslt)
        
        # Save XML
        with open(output_dir / 'output.xml', 'w') as f:
            f.write(xml)
    
    def _show_results(self):
        """Show generated files"""
        print("\n📁 Generated Files:")
        for file in Path(self.config.OUTPUT_DIR).glob('*'):
            print(f"   ✓ {file.name}")

def main():
    """Main execution"""
    processor = EDIAIProcessor()
    
    # Create sample EDI file if it doesn't exist
    sample_file = Path(Config.INPUT_DIR) / 'sample.edi'
    if not sample_file.exists():
        print("📝 Creating sample EDI file...")
        sample_content = """ISA*00*          *00*          *ZZ*SENDER         *ZZ*RECEIVER       *210301*1200*U*00401*000000001*0*P*>~
GS*PO*SENDER*RECEIVER*20210301*1200*1*X*004010~
ST*850*0001~
BEG*00*SA*PO12345***20210301~
DTM*002*20210301~
N1*ST*ACME CORP~
N3*123 BUSINESS ST~
N4*CHICAGO*IL*60601*US~
PO1*1*100*EA*25.50**BP*WIDGET001*VN*SUPPLIER123~
CTT*1~
SE*9*0001~
GE*1*1~
IEA*1*000000001~"""
        
        sample_file.parent.mkdir(exist_ok=True)
        with open(sample_file, 'w') as f:
            f.write(sample_content)
        print(f"   Created: {sample_file}")
    
    # Process the EDI file
    processor.process_workflow(str(sample_file))

if __name__ == "__main__":
    main()