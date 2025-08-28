"""
config.py

Handles configuration for Empathetic Code Reviewer.
Supports CLI args, environment variables, and default values.
"""
import os
from typing import Optional

def get_config():
    """Return a config dict with all supported parameters."""
    return {
        'developer_level': os.getenv('DEVELOPER_LEVEL', 'junior'),
        'persona': os.getenv('PERSONA', 'mentor'),
        'self_critique_passes': int(os.getenv('SELF_CRITIQUE_PASSES', '1')),
        'pedagogy_depth': float(os.getenv('PEDAGOGY_DEPTH', '0.8')),
        'output_format': os.getenv('OUTPUT_FORMAT', 'markdown'),
        'batch_input': os.getenv('BATCH_INPUT', ''),  # path to batch input file
        'emit_json': os.getenv('EMIT_JSON', 'false').lower() == 'true',
    }
