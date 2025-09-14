import os
from pathlib import Path

class Config:
    # API Settings
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = 'gpt-3.5-turbo'
    AI_TEMPERATURE = 0.1
    MAX_TOKENS = 2000
    
    # EDI Settings
    DEFAULT_EDI_FORMAT = 'X12'
    OUTPUT_FORMAT = 'XML'
    SEGMENT_SEPARATOR = '~'
    ELEMENT_SEPARATOR = '*'
    
    # Directories
    BASE_DIR = Path(__file__).parent
    INPUT_DIR = BASE_DIR / 'input'
    OUTPUT_DIR = BASE_DIR / 'output'
    TEMPLATE_DIR = BASE_DIR / 'templates'
    TESTS_DIR = BASE_DIR / 'tests'
    
    # Processing Settings
    RUN_TESTS = True
    VALIDATE_OUTPUT = True
    CREATE_BACKUP = True
    
    # Supported Transaction Types
    SUPPORTED_TRANSACTIONS = {
        '850': 'Purchase Order',
        '810': 'Invoice',
        '856': 'Advance Ship Notice',
        '997': 'Functional Acknowledgment'
    }